import { defineConfig, mergeConfig } from 'vite';
import base from './vite.config';
export default defineConfig(async env => mergeConfig(typeof base === 'function' ? await base(env) : base, { cacheDir: '/private/tmp/claude-501/s/308413058962/scratchpad/vite-cache' }));
