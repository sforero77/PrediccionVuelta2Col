import { defineConfig } from "vite";
import { resolve } from "path";

export default defineConfig({
  base: "./",
  build: {
    target: "es2022",
    chunkSizeWarningLimit: 4000,
    rollupOptions: {
      input: {
        historia: resolve(__dirname, "historia.html"),
        index: resolve(__dirname, "index.html"),
        resultado: resolve(__dirname, "resultado.html"),
      },
    },
  },
});
