import { cloudflare } from "@cloudflare/vite-plugin";
import { defineConfig } from "vite";

// Build Worker untuk `cf deploy` (docs/specs/cloudflare.md). Aplikasi web-nya sendiri ada di kontainer Python.
export default defineConfig({ plugins: [cloudflare()] });
