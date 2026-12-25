/**
 * Worker produksi Belajar Excel 365 di Cloudflare (docs/specs/cloudflare.md, ADR 0009).
 *
 * - Semua permintaan diteruskan ke SATU instance kontainer ("utama") yang menjalankan aplikasi FastAPI.
 * - Dari dalam kontainer, http://d1.internal dan http://r2.internal dicegat (outbound intercept) dan
 *   dijawab entrypoint di bawah dengan binding D1/R2. Kontainer tidak memegang token API dan tidak punya
 *   akses internet. Kontrak permintaannya sama dengan tiruan di tests/gudang_palsu.py.
 */
import { DurableObject, WorkerEntrypoint } from "cloudflare:workers";

const PORT = 8000;
const NAMA_INSTANCE = "utama";
const TIDUR_MS = 10 * 60 * 1000; // kontainer tidur setelah 10 menit tanpa permintaan; memori ditagih selama menyala
const POLA_KUNCI = /^laporan\/[0-9]+\.xlsx$/;

function json(data: unknown, status = 200): Response {
  return Response.json(data, { status });
}

/** http://d1.internal/query  {sql, params} -> {columns, rows, meta} */
export class D1Gudang extends WorkerEntrypoint<Env> {
  async fetch(request: Request): Promise<Response> {
    if (request.method !== "POST" || new URL(request.url).pathname !== "/query") {
      return json({ error: "tidak dikenal" }, 404);
    }
    let sql: string;
    let params: unknown[];
    try {
      const badan = (await request.json()) as { sql: string; params?: unknown[] };
      sql = badan.sql;
      params = badan.params ?? [];
    } catch {
      return json({ error: "badan JSON tidak sah" }, 400);
    }
    try {
      const stmt = this.env.DB.prepare(sql).bind(...params);
      if (/^\s*(select|with)\b/i.test(sql)) {
        // raw() menjaga urutan kolom, supaya baris bisa dibaca lewat indeks seperti sqlite3
        const [columns = [], ...rows] = await stmt.raw({ columnNames: true });
        return json({ columns, rows, meta: { last_row_id: null, changes: 0 } });
      }
      const hasil = await stmt.run();
      return json({
        columns: [],
        rows: [],
        meta: { last_row_id: hasil.meta.last_row_id, changes: hasil.meta.changes },
      });
    } catch (e) {
      return json({ error: e instanceof Error ? e.message : String(e) }, 400);
    }
  }
}

/** http://r2.internal/laporan/<id>.xlsx  PUT | GET | DELETE */
export class R2Gudang extends WorkerEntrypoint<Env> {
  async fetch(request: Request): Promise<Response> {
    const kunci = new URL(request.url).pathname.slice(1);
    if (!POLA_KUNCI.test(kunci)) return json({ error: "kunci tidak sah" }, 400);
    switch (request.method) {
      case "PUT":
        await this.env.LAMPIRAN.put(kunci, await request.arrayBuffer());
        return new Response(null, { status: 204 });
      case "GET": {
        const obj = await this.env.LAMPIRAN.get(kunci);
        return obj ? new Response(obj.body) : new Response(null, { status: 404 });
      }
      case "DELETE":
        await this.env.LAMPIRAN.delete(kunci);
        return new Response(null, { status: 204 });
      default:
        return new Response(null, { status: 405 });
    }
  }
}

/** Durable Object pemilik kontainer aplikasi. */
export class Aplikasi extends DurableObject<Env> {
  private menyala: Promise<void> | undefined;
  private imageDicek = false;

  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env);
    const kontainer = ctx.container;
    if (kontainer?.running) {
      // Durable Object bisa restart saat kontainernya masih jalan: pasang lagi batas tidurnya.
      void ctx.blockConcurrencyWhile(() => kontainer.setInactivityTimeout(TIDUR_MS));
    }
  }

  async fetch(request: Request): Promise<Response> {
    this.menyala ??= this.nyalakan().finally(() => {
      this.menyala = undefined;
    });
    await this.menyala;

    const url = new URL(request.url);
    url.protocol = "http:";
    url.host = "container";
    const diteruskan = new Request(url, request);
    diteruskan.headers.delete("host");
    return this.ctx.container!.getTcpPort(PORT).fetch(diteruskan);
  }

  private async nyalakan(): Promise<void> {
    const kontainer = this.ctx.container!;
    if (!this.imageDicek) {
      // Kebijakan "durable-object": deploy tidak mengganti kontainer yang sedang jalan. Deploy me-restart
      // Durable Object, jadi pemeriksaan sekali per umur objek cukup: bila image berbeda dari image terbaru,
      // hentikan kontainer lama supaya dinyalakan ulang dengan image baru di bawah.
      // inspect() memberi image "" saat kontainer sedang menyala; kasus itu dilewati.
      const info = await kontainer.inspect();
      if (info && info.image !== "" && info.image !== kontainer.images.base) {
        await kontainer.destroy();
      }
      this.imageDicek = true;
    }
    if (!kontainer.running) {
      // Pencegatan berlaku sampai kontainer berhenti, jadi dipasang setiap kali kontainer dinyalakan.
      await kontainer.interceptOutboundHttp("d1.internal", this.ctx.exports.D1Gudang({ props: {} }));
      await kontainer.interceptOutboundHttp("r2.internal", this.ctx.exports.R2Gudang({ props: {} }));
      kontainer.start({
        image: kontainer.images.base,
        instance: "basic", // 1 GiB: openpyxl memuat seluruh workbook ke memori (docs/specs/cloudflare.md)
        enableInternet: false, // akun email belum aktif (ADR 0010), jadi tidak perlu SMTP keluar
        env: {
          APP_ENV: "produksi",
          APP_SECRET: this.env.APP_SECRET,
          ADMIN_TOKEN: this.env.ADMIN_TOKEN,
          APP_BASE_URL: this.env.APP_BASE_URL,
          DB_DRIVER: "d1",
          PERCAYA_CF_IP: "1",
          PORT: String(PORT),
        },
      });
    }
    await kontainer.setInactivityTimeout(TIDUR_MS);

    // running berarti start sudah diminta, belum tentu server HTTP siap.
    const port = kontainer.getTcpPort(PORT);
    for (let i = 0; i < 150; i++) {
      try {
        const r = await port.fetch("http://container/robots.txt", { signal: AbortSignal.timeout(1000) });
        await r.body?.cancel();
        if (r.ok) return;
      } catch {
        // port belum mendengarkan
      }
      await scheduler.wait(200);
    }
    throw new Error(`Kontainer tidak siap di port ${PORT}`);
  }
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    if (url.protocol === "http:") {
      // Tanpa mengubah setelan zona (domain utama dipakai situs lain): alihkan sendiri ke HTTPS.
      url.protocol = "https:";
      return Response.redirect(url.toString(), 301);
    }
    return env.APLIKASI.getByName(NAMA_INSTANCE).fetch(request);
  },
} satisfies ExportedHandler<Env>;
