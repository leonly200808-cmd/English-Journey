import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

const projectDir = fileURLToPath(new URL(".", import.meta.url));
const certDir = resolve(projectDir, ".cert");
const certFile = resolve(certDir, "localhost.pem");
const keyFile = resolve(certDir, "localhost-key.pem");
const localHttps = existsSync(certFile) && existsSync(keyFile)
  ? { key: readFileSync(keyFile), cert: readFileSync(certFile) }
  : undefined;

export default defineConfig({
  plugins: [react()],
  server: {
    host: "0.0.0.0",
    port: 8000,
    strictPort: true,
    https: localHttps,
    proxy: {
      "/api": "http://127.0.0.1:8001",
    },
  },
});
