import { defineConfig } from "vite";

// Les fichiers de ../traces (world.json, traces des algorithmes) sont servis à la racine du site.
export default defineConfig({
  publicDir: "../traces",
});
