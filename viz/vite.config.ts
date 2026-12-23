import { defineConfig } from "vite";

// base "./": the built dist/ folder also works from any sub-path or simple file server.
export default defineConfig({
  base: "./",
  build: { chunkSizeWarningLimit: 900 },
});
