import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { labelFormatsPlugin } from './vite-plugin-label-formats'

export default defineConfig({
  plugins: [react(), labelFormatsPlugin()],
  base: '/Commande-Etiquettes/', // 👈 Remplace "nom-de-ton-depot" par le nom exact de ton dépôt GitHub
});
