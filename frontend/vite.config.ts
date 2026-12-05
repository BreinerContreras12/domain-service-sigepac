import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

/**
 * Proxy de desarrollo: el navegador solo habla con http://localhost:5173 (un único origen),
 * y Vite reenvía cada petición al servicio que corresponde. Así no hay problemas de CORS
 * y no hubo que tocar el código de los backends.
 *
 *   /api/auth/**  ->  AuthCore        (puerto 8081)  login y usuarios
 *   /api/**       ->  Domain Service  (puerto 8082)  negocios, deudas, pagos
 *
 * El orden importa: la regla más específica (/api/auth) va primero.
 */
const AUTHCORE_URL = process.env.AUTHCORE_URL ?? 'http://localhost:8081'
const DOMAIN_URL = process.env.DOMAIN_URL ?? 'http://localhost:8082'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api/auth': { target: AUTHCORE_URL, changeOrigin: true },
      '/api': { target: DOMAIN_URL, changeOrigin: true },
    },
  },
})
