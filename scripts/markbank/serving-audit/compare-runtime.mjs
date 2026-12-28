import { readFile, writeFile } from 'node:fs/promises';
import { groupsNotCaptured } from './live-subjects.mjs';
const [source, live] = await Promise.all(process.argv.slice(2, 4).map(async p => JSON.parse(await readFile(p, 'utf8'))));
const results = source.decks.map(deck => {
  const deployed = live.decks.find(d => d.subjectId === deck.subjectId && d.level === deck.level);
  const current = new Map(deck.cards.map(c => [c.id, c]));
  const served = new Map((deployed?.cards ?? []).map(c => [c.id, c]));
  return { subjectId: deck.subjectId, level: deck.level, sourceCount: current.size, liveCount: served.size,
    notLive: [...current.keys()].filter(id => !served.has(id)),
    onlyLive: [...served.keys()].filter(id => !current.has(id)),
    changed: [...current].filter(([id,c]) => served.has(id) && served.get(id).hash !== c.hash).map(([id]) => id),
    fallbackMenu: deck.fallbackMenu, missingFromMenu: deck.missingFromMenu, missingFromStudio: deck.missingFromStudio };
});
const notCaptured = groupsNotCaptured(source.decks, live.decks, live.subjectsWithoutDecks);
const report = { capturedAt:new Date().toISOString(), liveEntry:live.main, notCaptured, results,
  onlyLiveDecks:live.decks.filter(d=>!source.decks.some(s=>s.subjectId===d.subjectId&&s.level===d.level)).map(d=>`${d.subjectId}/${d.level}`) };
await writeFile(process.argv[4], JSON.stringify(report,null,2)+'\n');
for (const row of results) console.log(`${row.subjectId}/${row.level}: ${row.sourceCount} source, ${row.liveCount} live; ${row.notLive.length} not live, ${row.changed.length} changed, ${row.onlyLive.length} only live; ${row.missingFromMenu.length + row.missingFromStudio.length} missing routes`);
for (const name of notCaptured) console.error(`${name}: no live deck was read, so this comparison does not cover it`);
if (notCaptured.length || live.failures.length || results.some(r => r.fallbackMenu || r.missingFromMenu.length || r.missingFromStudio.length)) process.exitCode = 1;
