import { defineConfig } from 'vitest/config'

export default defineConfig({
  base: './',
  build: { target: 'es2023', assetsInlineLimit: 0 },
  test: {
    environment: 'jsdom',
    setupFiles: './src/test-setup.ts',
    restoreMocks: true,
    unstubGlobals: true,
    coverage: { include: ['src/**'], thresholds: { lines: 80 } },
  },
})
