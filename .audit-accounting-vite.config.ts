import { realpathSync } from 'node:fs';
import { defineConfig, mergeConfig } from 'vite';
import applicationConfig from './vite.config';

// Review-only: this sparse worktree borrows node_modules through a symlink.
// Permit the real dependency directory so the unchanged PDF worker can load.
export default defineConfig(async env => {
  const application = typeof applicationConfig === 'function'
    ? await applicationConfig(env) : await applicationConfig;
  return mergeConfig(application, {
    server: { fs: { allow: [process.cwd(), realpathSync('node_modules')] } },
  });
});
