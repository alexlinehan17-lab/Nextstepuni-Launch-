import assert from 'node:assert/strict';
import test from 'node:test';
import { discoverLiveChunks } from './live-assets.mjs';

test('follows a prefetch import when tool chunks move out of the entry', async () => {
  const files = {
    '/assets/main-a.js': 'import { load } from "./prefetch-b.js";const deps=["assets/curriculum-c.js"];',
    '/assets/prefetch-b.js': 'const deps=["assets/atlasModel-d.js","assets/studyQuizPlan-e.js"];',
  };
  const result = await discoverLiveChunks(async path => ({ text: files[path] }), '/assets/main-a.js', ['curriculum', 'atlasModel', 'studyQuizPlan']);
  assert.deepEqual(result.assets, { curriculum: '/assets/curriculum-c.js', atlasModel: '/assets/atlasModel-d.js', studyQuizPlan: '/assets/studyQuizPlan-e.js' });
  assert.deepEqual(result.traversed, ['/assets/main-a.js', '/assets/prefetch-b.js']);
});

test('rejects conflicting chunk versions instead of selecting the first', async () => {
  await assert.rejects(discoverLiveChunks(async () => ({ text: 'const deps=["assets/curriculum-a.js","assets/curriculum-b.js"];' }), '/assets/main.js', ['curriculum']), /ambiguous deployed chunks/);
});

test('bounds traversal and handles cycles without silently omitting a role', async () => {
  const files = { '/assets/main-a.js': 'import "./other-b.js";', '/assets/other-b.js': 'import "./main-a.js";' };
  await assert.rejects(discoverLiveChunks(async path => ({ text: files[path] }), '/assets/main-a.js', ['atlasModel']), /Missing deployed chunks after 2 assets: atlasModel/);
});
