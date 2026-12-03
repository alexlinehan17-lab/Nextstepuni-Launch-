import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdir, readFile, realpath, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';

const manifest = JSON.parse(await readFile('scripts/markbank/audit-20261130/accounting-priced-review-cases-20261203.json'));
const root = await realpath(process.cwd());
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const reports = [];
for (const [file, expected] of Object.entries(manifest.pdfs)) {
  let bytes;
  try { bytes = await readFile(file); } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  if (bytes) {
    assert.equal(sha(bytes), expected, file);
    reports.push({ file, sha256: expected, source: 'existing exact original' });
    continue;
  }
  await mkdir('paper-trail-corpus', { recursive: true });
  assert.equal(await realpath('paper-trail-corpus'), resolve(root, 'paper-trail-corpus'),
    'Never write through a borrowed corpus alias');
  const [, folder, year, filename] = file.split('/');
  assert.ok(['exampapers', 'markingschemes', 'deferredexams', 'deferredmarkingschemes'].includes(folder));
  const kind = /markingschemes$/.test(folder) ? 'scheme' : 'paper';
  const remoteName = folder.startsWith('deferred') ? filename.replace(/\.pdf$/, '-deferred.pdf') : filename;
  const key = `papers/lc/accounting/${year}/${kind}/${remoteName}`;
  const url = `https://firebasestorage.googleapis.com/v0/b/nextstepuni-app.firebasestorage.app/o/${encodeURIComponent(key)}?alt=media`;
  const response = await fetch(url, { signal: AbortSignal.timeout(60000) });
  assert.ok(response.ok, `${key}: HTTP ${response.status}`);
  bytes = Buffer.from(await response.arrayBuffer());
  assert.equal(sha(bytes), expected, `${key}: public original must equal reviewed PDF`);
  await mkdir(dirname(file), { recursive: true });
  await writeFile(file, bytes, { flag: 'wx' });
  reports.push({ file, sha256: expected, source: 'public delivery matched reviewed original', key });
}
assert.equal(reports.length, 32);
console.log(JSON.stringify({ status: 'PASS_32_EXACT_ORIGINAL_PDFS', sourceHead: manifest.sourceHead, reports }));
