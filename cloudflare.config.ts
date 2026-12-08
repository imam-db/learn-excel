// Konfigurasi produksi di Cloudflare (docs/specs/cloudflare.md, ADR 0009). Dipakai oleh CLI `cf`.
import { bindings, defineConfig, defineContainer, exports } from "cf/config";
import * as entrypoint from "./cloudflare/worker.ts" with { type: "cf-worker" };

const NAMA_WORKER = "belajar-excel";
// Domain produksi (dipakai untuk custom domain Worker, sitemap.xml, robots.txt, dan tautan absolut).
const DOMAIN = "learnexcel.vvizh.com";
const APP_BASE_URL = `https://${DOMAIN}`;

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
    domains: [DOMAIN],
    env: {
      APLIKASI: bindings.durableObject({ worker: NAMA_WORKER, exportName: "Aplikasi" }),
      DB: bindings.d1({ name: "belajar-excel", id: "17331d08-1d8a-4274-9d94-c25838c7772a" }), // dibuat 2026-12-08, APAC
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
