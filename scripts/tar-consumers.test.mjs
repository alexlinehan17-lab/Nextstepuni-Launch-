import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFile } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, mkdir, readFile, writeFile, rm, lstat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';
import { gzipSync } from 'node:zlib';
import test from 'node:test';
const require = createRequire(import.meta.url);
const tar = require('tar');
const run = promisify(execFile);
const version = '22.22.2';
const prefix = `node-v${version}`;

// Independent ustar fixtures: do not ask the library under test to sanitise them.
function archive(entries) {
  const chunks = [];
  for (const { path, body = '', type = '0', link = '' } of entries) {
    const data = Buffer.from(body);
    const h = Buffer.alloc(512);
    h.write(path, 0, 100); h.write('0000644\0', 100); h.write('0000000\0', 108); h.write('0000000\0', 116);
    h.write(data.length.toString(8).padStart(11, '0') + '\0', 124);
    h.write('00000000000\0', 136); h.fill(32, 148, 156); h.write(type, 156); h.write(link, 157, 100);
    h.write('ustar\0', 257); h.write('00', 263);
    h.write([...h].reduce((a, b) => a + b, 0).toString(8).padStart(6, '0') + '\0 ', 148);
    chunks.push(h, data, Buffer.alloc((512 - data.length % 512) % 512));
  }
  return gzipSync(Buffer.concat([...chunks, Buffer.alloc(1024)]));
}
const headers = archive([
  { path: `${prefix}/include/node/node.h`, body: '/* fixture header */\n' },
  { path: `${prefix}/include/node/config.gypi`, body: '{"variables":{}}\n' },
  { path: `${prefix}/README.txt`, body: 'must be filtered out' },
]);
async function scratch(t) {
  const dir = await mkdtemp(join(tmpdir(), 'nsu-tar-test-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  return dir;
}
async function headerServer(t, bytes, checksum = createHash('sha256').update(bytes).digest('hex')) {
  const requests = [];
  const server = createServer((req, res) => {
    requests.push(req.url);
    if (req.url === `/v${version}/${prefix}-headers.tar.gz`) res.end(bytes);
    else if (req.url === `/v${version}/SHASUMS256.txt`) res.end(`${checksum}  ${prefix}-headers.tar.gz\n`);
    else { res.statusCode = 404; res.end('unexpected request'); }
  });
  server.listen(0, '127.0.0.1'); await once(server, 'listening');
  t.after(() => new Promise(resolve => { server.close(resolve); server.closeAllConnections(); }));
  return { url: `http://127.0.0.1:${server.address().port}`, requests };
}
async function install(dir, args) {
  return run(process.execPath, [require.resolve('node-gyp/bin/node-gyp.js'), 'install', version, '--devdir', dir, ...args], { timeout: 20000 });
}

test('all three tool consumers resolve the fixed upstream tar', () => {
  for (const consumer of ['node-gyp', '@capacitor/cli', 'firebase-tools']) {
    const toolRequire = createRequire(require.resolve(`${consumer}/package.json`));
    assert.equal(toolRequire('tar/package.json').version, '8.0.5');
  }
});

test('node-gyp downloads, checksums, strips and filters headers using the new stream input', async t => {
  const dir = await scratch(t); const server = await headerServer(t, headers);
  await install(dir, ['--dist-url', server.url]);
  assert.equal(await readFile(join(dir, version, 'include/node/node.h'), 'utf8'), '/* fixture header */\n');
  assert.equal(await readFile(join(dir, version, 'include/node/config.gypi'), 'utf8'), '{"variables":{}}\n');
  await assert.rejects(lstat(join(dir, version, 'README.txt')), { code: 'ENOENT' });
  assert.deepEqual(server.requests, [`/v${version}/${prefix}-headers.tar.gz`, `/v${version}/SHASUMS256.txt`]);
});

test('node-gyp still rejects a checksum mismatch and removes the failed installation', async t => {
  const dir = await scratch(t); const server = await headerServer(t, headers, '0'.repeat(64));
  await assert.rejects(install(dir, ['--dist-url', server.url]), /checksum/);
  await assert.rejects(lstat(join(dir, version)), { code: 'ENOENT' });
});

test('node-gyp local tarball extraction still works', async t => {
  const dir = await scratch(t); const file = join(dir, 'headers.tgz'); await writeFile(file, headers);
  await install(join(dir, 'cache'), ['--tarball', file]);
  assert.equal(await readFile(join(dir, 'cache', version, 'include/node/node.h'), 'utf8'), '/* fixture header */\n');
});

test('node-gyp treats unsafe archive warnings as installation failures', async t => {
  const dir = await scratch(t);
  const unsafe = archive([
    { path: `${prefix}/include/node/node.h`, body: '/* fixture header */\n' },
    { path: `${prefix}/include/node/escape.h`, type: '2', link: 'nested/../../../outside' },
  ]);
  const server = await headerServer(t, unsafe);
  await assert.rejects(install(dir, ['--dist-url', server.url]), /fatal problem while downloading\/extracting/);
  await assert.rejects(lstat(join(dir, version)), { code: 'ENOENT' });
});

test('Firebase creates an archive which Capacitor extracts through their actual tool APIs', async t => {
  const dir = await scratch(t); const src = join(dir, 'src'); const out = join(dir, 'out');
  await mkdir(src); await writeFile(join(src, 'template.txt'), 'template content\n');
  const { createLocalBuildTarArchive } = require('firebase-tools/lib/deploy/apphosting/util.js');
  const { extractTemplate } = require('@capacitor/cli/dist/util/template.js');
  const file = await createLocalBuildTarArchive({ backendId: 'nsu-compat-test' }, src, ['template.txt']);
  t.after(() => rm(file, { force: true }));
  await extractTemplate(file, out);
  assert.equal(await readFile(join(out, 'template.txt'), 'utf8'), 'template content\n');
});

for (const [name, entries] of Object.entries({
  'nested symlink and parent traversal': [
    { path: 'pivot', type: '2', link: 'nested/..' },
    { path: 'escape', type: '2', link: 'pivot/../outside' },
  ],
  'link entry ending in slash-dot': [{ path: 'escape/.', type: '2', link: '../outside' }],
  'backslash separator differential': [{ path: 'escape', type: '2', link: '..\\outside' }],
})) {
  test(`fixed tar rejects ${name} without creating an escaping link`, async t => {
    const dir = await scratch(t); const dest = join(dir, 'extract'); const outside = join(dir, 'outside');
    await mkdir(dest); await mkdir(outside); await writeFile(join(outside, 'sentinel'), 'unchanged');
    const warnings = [];
    await tar.extract({ input: archive(entries), cwd: dest, onwarn: (...args) => warnings.push(args) });
    assert.ok(warnings.length, 'Unsafe archive must report a warning');
    await assert.rejects(lstat(join(dest, 'escape')), { code: 'ENOENT' });
    assert.equal(await readFile(join(outside, 'sentinel'), 'utf8'), 'unchanged');
  });
}
