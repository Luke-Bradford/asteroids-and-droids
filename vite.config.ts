import { defineConfig } from 'vitest/config';

export default defineConfig({
  server: { port: 5173, strictPort: true },
  test: {
    include: ['src/**/*.test.ts'],
    // Worker threads, not child processes: forked workers cannot be killed cleanly here.
    pool: 'threads',
  },
});
