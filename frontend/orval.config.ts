import { defineConfig } from 'orval';

export default defineConfig({
  api: {
    input: '../backend/schema.yaml',
    output: {
      target: './src/api/generated.ts',
      client: 'vue-query',
      mode: 'tags-split',
      schemas: './src/api/model',
      override: {
        mutator: {
          path: './src/api/axios-instance.ts',
          name: 'customInstance',
        },
        query: {
          version: 5
        }
      },
    },
  },
});
