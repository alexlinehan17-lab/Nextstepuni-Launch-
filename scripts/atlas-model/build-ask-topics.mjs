// Write data/atlasModel/<subject>.json, the one topic record per ask that the Mark Bank and the Topic Atlas both read.
// Usage: node scripts/atlas-model/build-ask-topics.mjs [subject…]   (default: every subject with a filing)
// Generated: never edit the JSON by hand. test/atlasModelChecks.test.ts re-derives it and fails when it lags.
import { createServer } from 'vite';
import { writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../../', import.meta.url));
const server = await createServer({ root, configFile: false, cacheDir: 'node_modules/.vite-atlas-model', server: { middlewareMode: true, watch: null, hmr: false, ws: false }, optimizeDeps: { noDiscovery: true, include: [] }, appType: 'custom', logLevel: 'error' });
try {
  // Records are kept for the subjects switched on (MODEL_SUBJECTS); a filed subject gets its record when it is.
  const { deriveAskTopics, MODEL_SUBJECTS: ON } = await server.ssrLoadModule('/scripts/atlas-model/askTopics.ts');
  for (const subjectId of process.argv.slice(2).length ? process.argv.slice(2) : ON) {
    const { file, problems } = await deriveAskTopics(subjectId);
    if (problems.length) { console.error(problems.slice(0, 20).join('\n')); throw new Error(`${subjectId}: ${problems.length} cards have no topic record`); }
    await writeFile(new URL(`../../data/atlasModel/${subjectId}.json`, import.meta.url), `${JSON.stringify(file)}\n`);
    const asks = file.questions.reduce((n, q) => n + q[5].length, 0);
    const multi = file.questions.filter(q => new Set(q[5].flatMap(a => a[1])).size > 1).length;
    console.log(`${subjectId}: ${asks + file.unplaced.length} asks (${file.unplaced.length} not yet in the Atlas) in ${file.questions.length} printed questions (${multi} with parts under more than one heading), ${file.topics.length} headings.`);
  }
  // The eager manifest: every subject the app reads, with its one heading list and which Atlas subject shows each
  // group. The asks themselves stay in data/atlasModel/<subject>.json and load when the subject opens.
  const { MODEL_SUBJECTS } = await server.ssrLoadModule('/scripts/atlas-model/askTopics.ts');
  const { atlasSubjectFor } = await server.ssrLoadModule('/scripts/atlas-model/checks.ts');
  const { readFile } = await import('node:fs/promises');
  const subjects = [];
  for (const subjectId of [...MODEL_SUBJECTS].sort()) {
    const file = JSON.parse(await readFile(new URL(`../../data/atlasModel/${subjectId}.json`, import.meta.url), 'utf8'));
    const home = atlasSubjectFor(subjectId) ?? subjectId;
    const used = file.groups.map(g => new Set(file.questions.filter(q => q[5].some(([, t]) => t.some(i => g.topics.includes(i)))).map(q => q[0])));
    // A group's label names its level and course in the Atlas's own taxonomy ("Higher Level · New Course · Strand 1:
    // …"); the level is shown by the screen and there is one course, so the label keeps only the group's own name.
    const strip = label => label.replace(/^(?:(?:Higher|Ordinary|Common|Foundation) Level|(?:New|Old) Course)(?: · |$)/, '');
    const levelName = level => (level === 'all' ? 'Topics' : `${level[0].toUpperCase()}${level.slice(1)} Level`);
    const clean = (label, level) => strip(strip(strip(label))) || levelName(level);
    const groups = file.groups.map((g, i) => ({ ...g, label: clean(g.label, g.level), atlasId: [...used[i]].sort()[0] ?? home }));
    // The shelf and incoming links are available before a subject's asks have loaded.
    // Keep only indices and printed addresses here. Part membership remains lazy.
    const extra = {};
    if (file.listeningOnly) extra.listeningOnly = file.listeningOnly;
    if (file.previous || file.topics.some(t => t.id.startsWith('former-'))) {
      const byCard = new Map([...file.questions.flatMap(q => q[5]), ...file.unplaced]);
      if (file.previous) extra.previous = Object.fromEntries(Object.entries(file.previous).map(([id, parts]) => [
        id, [...new Set(parts.flatMap(part => byCard.get(part) ?? []))].sort((a, b) => a - b),
      ]));
      const archived = i => file.topics[i].id.startsWith('former-');
      const rows = [...file.questions.map(q => [...q.slice(0, 5), q[5].map(([id]) => id)]), ...file.aliases ?? []];
      // A mixed question still counts in the Atlas. Never draw the whole row for a random mock.
      for (const [name, test] of [['formerQuestions', ids => ids.every(archived)], ['mixedQuestions', ids => ids.some(archived) && !ids.every(archived)]]) {
        const addresses = rows.filter(q => test(q[5].flatMap(id => byCard.get(id)))).map(q => q.slice(0, 5));
        if (addresses.length) extra[name] = addresses;
      }
    }
    subjects.push({ subjectId, atlasIds: [...new Set([home, ...groups.map(g => g.atlasId)])], headingSource: file.headingSource, groups, topics: file.topics, ...extra });
  }
  await writeFile(new URL('../../data/atlasModel/headings.json', import.meta.url), `${JSON.stringify({ v: 1, subjects })}\n`);
  console.log(`headings.json: ${subjects.length} subjects the app reads (${subjects.map(s => s.subjectId).join(', ')}).`);
} finally { await server.close(); }
