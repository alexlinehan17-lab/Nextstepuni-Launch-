// Run through the lane's heavy.sh from the clean integrated canonical checkout.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [expectedHead, outputFile, receiptFile] = process.argv.slice(2);
assert.match(expectedHead, /^[a-f0-9]{40}$/);
const git = (...args) => execFileSync('git', args, { encoding: 'utf8' }).trim();
const check = () => {
  assert.equal(git('rev-parse', 'HEAD'), expectedHead);
  assert.equal(git('status', '--porcelain', '-uno'), '');
};
check();
const { build } = await import(pathToFileURL(resolve('node_modules/esbuild/lib/main.js')).href);
const temporary = await mkdtemp(join(tmpdir(), 'classical-next28-runtime-'));
try {
  const outfile = join(temporary, 'cards.mjs');
  await build({
    stdin: {
      resolveDir: process.cwd(), sourcefile: 'classical-next28-runtime.ts', loader: 'ts',
      contents: `
        import { loadCards } from './components/MarkBank/deck';
        import source from './scripts/markbank/authoring/reviews/classical-2011-higher-next28-20261203/cards.json';
        const all = await loadCards('classical-studies', 'higher');
        export default source.map(proposal => {
          const card = all.find(card => card.id === proposal.id);
          if (!card) throw new Error('Missing reviewed card ' + proposal.id);
          return card;
        });
      `,
    },
    bundle: true, platform: 'node', format: 'esm', outfile, logLevel: 'warning',
  });
  const { default: cards } = await import(pathToFileURL(outfile).href);
  assert.equal(cards.length, 28);
  check();
  const canonical = value => Array.isArray(value) ? value.map(canonical)
    : value && typeof value === 'object'
      ? Object.fromEntries(Object.keys(value).sort().map(key => [key, canonical(value[key])])) : value;
  const hash = data => createHash('sha256').update(data).digest('hex');
  const bytes = JSON.stringify(cards, null, 2) + '\n';
  await writeFile(outputFile, bytes, { flag: 'wx' });
  const receipt = {
    at: new Date().toISOString(), head: expectedHead,
    cardsSha256: hash(bytes),
    wholeObjectHashes: Object.fromEntries(cards.map(card => [card.id, hash(JSON.stringify(canonical(card)))])),
    pictureCutsSha256: hash(await readFile('components/MarkBank/cards/pictures/classical-studies.json')),
  };
  await writeFile(receiptFile, JSON.stringify(receipt, null, 2) + '\n', { flag: 'wx' });
  console.log(JSON.stringify({ head: expectedHead, cards: cards.length, cardsSha256: receipt.cardsSha256 }));
} finally {
  await rm(temporary, { recursive: true, force: true });
}
