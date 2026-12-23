import js from '@eslint/js';
import tseslint from 'typescript-eslint';

export default tseslint.config(
  {
    ignores: ['game', 'dist', 'node_modules', 'playwright-report', 'test-results', '.superpowers'],
  },
  js.configs.recommended,
  ...tseslint.configs.strict,
  {
    // Node scripts that also hand small functions to a browser page.
    files: ['scripts/**/*.mjs'],
    languageOptions: {
      globals: { window: 'readonly', document: 'readonly', console: 'readonly' },
    },
  },
  {
    // Game rules and content must stay free of graphics and browser code.
    files: ['src/sim/**/*.ts', 'src/content/**/*.ts'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          patterns: [
            {
              group: ['three', 'three/*', '**/render/**', '**/ui/**', '**/input/**', '**/app/**'],
              message: 'Rules and content may not import rendering, UI, input or app code.',
            },
          ],
        },
      ],
      'no-restricted-globals': ['error', 'window', 'document', 'localStorage', 'navigator'],
    },
  },
);
