/** Bundle the actual data loaders in a temporary directory, then inventory them.
 * Run on CI: this intentionally loads every subject, not a student's session.
 */
import { build } from 'esbuild';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const temporary = await mkdtemp(join(tmpdir(), 'markbank-serving-'));
try {
  const outfile = join(temporary, 'inventory.mjs');
  await build({
    stdin: { resolveDir: process.cwd(), sourcefile: 'serving-inventory.ts', loader: 'ts', contents: `
      import { readFile, writeFile } from 'node:fs/promises';
      import { createHash } from 'node:crypto';
      import { builtDecks, deckSize, isShownDeck, loadCards, SUBJECTS, JUNIOR_SUBJECTS, markBankSubjectsForCycle } from './components/MarkBank/deck';
      import { askRecord, modelHeadingGroups, registerAtlasModelFile } from './components/PaperTrail/atlasModel';
      import { cardsForMenuTopic, markBankCurriculumMenu, menuTopicIds } from './components/MarkBank/curriculumMenu';
      import { listeningSittings, LISTENING_SUBJECT_IDS } from './components/ListeningStudio/model';
      const canonical = value => Array.isArray(value) ? value.map(canonical)
        : value && typeof value === 'object' ? Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])])) : value;
      const hash = value => createHash('sha256').update(JSON.stringify(canonical(value))).digest('hex');
      const decks = [];
      // The audit covers what a student is served: a Junior Cycle deck joins it when it is released.
      for (const { subjectId, level } of builtDecks().filter(deck => isShownDeck(deck.subjectId))) {
        const cards = await loadCards(subjectId, level);
        // esbuild does not expand Vite's glob; use the model's supported script
        // registration path. The route test separately exercises Vite loading.
        registerAtlasModelFile(JSON.parse(await readFile('data/atlasModel/' + subjectId + '.json', 'utf8')));
        const written = cards.filter(c => !c.audioMaterial);
        // Keep the full non-audio inventory for release provenance. A printed
        // listening task without its recording cannot be practised as writing.
        const unpublishedRecordingIds = written.filter(c => c.sourceMaterial?.recordingUnpublished ||
          c.additionalSourceMaterials?.some(source => source.recordingUnpublished)).map(c => c.id);
        const menu = markBankCurriculumMenu(subjectId, level, '2027-06-09', written);
        const topics = new Set(menu.strands.flatMap(g => g.topics.map(t => t.id)));
        const sittings = listeningSittings(cards);
        const studio = new Set(sittings.flatMap(s => s.sections.flatMap(section => section.cards.map(c => c.id))));
        decks.push({ subjectId, level, title: [...SUBJECTS, ...JUNIOR_SUBJECTS, ...markBankSubjectsForCycle('lca')].find(s => s.id === subjectId).title,
          advertisedCount: deckSize(subjectId, level), loadedCount: cards.length,
          writtenCount: written.length, listeningCount: cards.length - written.length, unpublishedRecordingIds,
          fallbackMenu: !menu.model,
          routeHashes: {
            // Approved Maths nests these exact headings under Paper 1/2.
            // Compare the shared heading/ask semantics, preserving that UI.
            menu: hash(modelHeadingGroups(subjectId, level)),
            filings: hash(written.map(c => ({ id: c.id, ask: askRecord(c.id) }))),
            studio: hash(sittings),
          },
          presentationMenuHash: hash(menu.strands),
          misroutedMenuTopics: [...topics].filter(id =>
            hash(cardsForMenuTopic(id, written, menu).map(c => c.id)) !==
            hash(written.filter(c => menuTopicIds(c, menu).includes(id)).map(c => c.id))),
          missingFromMenu: written.filter(c => !menuTopicIds(c, menu).some(id => topics.has(id))).map(c => c.id),
          missingFromStudio: cards.filter(c => c.audioMaterial && (!LISTENING_SUBJECT_IDS.includes(subjectId) || !studio.has(c.id))).map(c => c.id),
          cards: cards.map(c => ({ id: c.id, conceptId: c.conceptId, subjectId: c.subjectId,
            level: c.level, year: c.year, topicId: c.topicId, audio: Boolean(c.audioMaterial), hash: hash(c) })) });
      }
      await writeFile(process.env.SERVING_SOURCE_OUTPUT, JSON.stringify({capturedAt:new Date().toISOString(), decks}, null, 2) + '\\n');
      console.log(JSON.stringify({subjects:new Set(decks.map(d=>d.subjectId)).size, decks:decks.length, cards:decks.reduce((n,d)=>n+d.loadedCount,0)}));
    ` },
    bundle: true, platform: 'node', format: 'esm', outfile, logLevel: 'warning',
  });
  process.env.SERVING_SOURCE_OUTPUT = resolve(process.argv[2]);
  await import(pathToFileURL(outfile).href);
} finally {
  await rm(temporary, { recursive: true, force: true });
}
