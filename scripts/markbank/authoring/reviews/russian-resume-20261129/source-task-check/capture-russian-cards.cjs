// Read the real Russian exports at a fixed Git commit without changing a checkout.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const child = require('node:child_process');
const [app, commit, destination] = process.argv.slice(2);
if (!app || !commit || !destination) throw new Error('app commit destination required');
const esbuild = require(path.join(app, 'node_modules/esbuild'));
const files = new Map();
const fields = ['id', 'subjectId', 'year', 'level', 'conceptId', 'questionRef', 'questionText', 'totalMarks', 'paperFileid'];
(async () => {
  fs.mkdirSync(destination, {recursive: true});
  const outfile = path.join(destination, 'capture.cjs');
  await esbuild.build({
    stdin: {contents: `import {CARDS as h} from './components/MarkBank/cards/russian/higher'; import {CARDS as o} from './components/MarkBank/cards/russian/ordinary'; export const cards = [...h, ...o];`, resolveDir: app, sourcefile: 'russian-capture.ts', loader: 'ts'},
    outfile, bundle: true, platform: 'node', format: 'cjs', logLevel: 'error',
    plugins: [{name: 'pinned-git-files', setup(build) {
      build.onLoad({filter: /\.(?:tsx?|jsx?|json)$/}, args => {
        const relative = path.relative(app, args.path);
        if (relative.startsWith('..') || relative.split(path.sep).includes('node_modules')) throw new Error(`Unpinned dependency ${relative}`);
        const raw = child.execFileSync('git', ['show', `${commit}:${relative}`], {cwd: app, maxBuffer: 30 * 1024 * 1024});
        files.set(relative, {path: relative, bytes: raw.length, sha256: crypto.createHash('sha256').update(raw).digest('hex')});
        const extension = path.extname(relative).slice(1);
        return {contents: raw.toString('utf8'), loader: extension, resolveDir: path.dirname(args.path)};
      });
    }}]
  });
  const cards = require(outfile).cards;
  if (!Array.isArray(cards) || !cards.every(c => c.subjectId === 'russian')) throw new Error('Invalid Russian exports');
  const snapshot = cards.map(c => Object.fromEntries(fields.map(k => [k, c[k]])));
  fs.writeFileSync(path.join(destination, 'cards.json'), JSON.stringify(snapshot, null, 2) + '\n');
  fs.writeFileSync(path.join(destination, 'capture-manifest.json'), JSON.stringify({commit, cards: cards.length, fields, dependencies: [...files.values()].sort((a,b) => a.path.localeCompare(b.path))}, null, 2) + '\n');
  fs.unlinkSync(outfile);
  console.log(JSON.stringify({commit, cards: cards.length, dependencies: files.size}));
})().catch(e => {console.error(e); process.exitCode = 1;});
