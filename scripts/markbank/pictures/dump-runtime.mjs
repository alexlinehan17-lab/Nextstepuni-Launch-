// Writes every Mark Bank card the app can load, deck by deck, as JSON, for the picture tools to measure.
//   node scripts/markbank/pictures/dump-runtime.mjs <out.json> [authored|shown]
// "authored" (the default) is each deck before picture cuts; "shown" is what the app shows (cuts applied).
// It bundles the app's own deck loader, so it always reads what the app reads.
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { build } from 'esbuild';

const [out, which = 'authored'] = process.argv.slice(2);
if (!out || !['authored', 'shown'].includes(which)) {
  console.error('usage: node scripts/markbank/pictures/dump-runtime.mjs <out.json> [authored|shown]');
  process.exit(2);
}
const dir = await mkdtemp(join(tmpdir(), 'markbank-pictures-'));
try {
  const outfile = join(dir, 'decks.mjs');
  await build({
    stdin: { resolveDir: process.cwd(), loader: 'ts', contents: "export { builtDecks, loadCards, loadAuthoredCards } from './components/MarkBank/deck';" },
    bundle: true, platform: 'node', format: 'esm', outfile, logLevel: 'warning',
  });
  const { builtDecks, loadCards, loadAuthoredCards } = await import(pathToFileURL(outfile).href);
  const load = which === 'shown' ? loadCards : loadAuthoredCards;
  const decks = [];
  let cards = 0;
  for (const { subjectId, level } of builtDecks()) {
    const list = await load(subjectId, level);
    cards += list.length;
    decks.push({ subjectId, level, cards: list });
  }
  await writeFile(out, JSON.stringify(decks));
  console.log(JSON.stringify({ which, decks: decks.length, cards }));
} finally {
  await rm(dir, { recursive: true, force: true });
}
