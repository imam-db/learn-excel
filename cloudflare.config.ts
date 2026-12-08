// Konfigurasi produksi di Cloudflare (docs/specs/cloudflare.md, ADR 0009). Dipakai oleh CLI `cf`.
import { bindings, defineConfig, defineContainer, exports } from "cf/config";
import * as entrypoint from "./cloudflare/worker.ts" with { type: "cf-worker" };

const NAMA_WORKER = "belajar-excel";
// GANTI dengan domain produksi sebelum deploy (dipakai untuk sitemap.xml, robots.txt, dan tautan absolut).
const APP_BASE_URL = "https://belajar-excel.example";

const aplikasi = defineContainer({
  name: "belajar-excel-aplikasi",
  schedulingPolicy: "durable-object",
  images: {
    base: { dockerfile: "./Dockerfile" },
  },
});

export default defineConfig({
  worker: {
    name: NAMA_WORKER,
    entrypoint,
    compatibilityDate: "2026-12-07",
    env: {
      APLIKASI: bindings.durableObject({ worker: NAMA_WORKER, exportName: "Aplikasi" }),
      DB: bindings.d1({ name: "belajar-excel" }),
      LAMPIRAN: bindings.r2({ name: "belajar-excel-lampiran" }),
      APP_BASE_URL: bindings.text(APP_BASE_URL),
      APP_SECRET: bindings.secret(),
      ADMIN_TOKEN: bindings.secret(),
    },
    exports: {
      Aplikasi: exports.durableObject({ storage: "sqlite", container: aplikasi }),
    },
    observability: { enabled: true, logs: { invocationLogs: true } },
  },
  containers: [aplikasi],
});
