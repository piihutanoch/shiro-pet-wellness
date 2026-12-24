import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173, //matches the origin in backend
    strictPort: true, //if port 5173 is busy it doesnt silently switch to a diff port
  },
})
