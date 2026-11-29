import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { defineConfig } from 'vite';
import base from '../../../../../../vite.config.ts';

export default defineConfig(env => {
  const config = typeof base === 'function' ? base(env) : base;
  return { ...config, cacheDir: path.join(os.tmpdir(), 'nsu-lcvp-three-boundaries-20261129-vite'),
    server: { ...config.server, fs: { allow: [process.cwd(), fs.realpathSync('node_modules')] } } };
});
