import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import { discoverLiveChunks } from './live-assets.mjs';
import { groupsNotCaptured, liveSubjects } from './live-subjects.mjs';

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

test('the live capture walks the Junior Cycle subjects as well as the Leaving Cert ones', () => {
  const senior = [{ id: 'japanese' }], junior = [{ id: 'jc-irish' }];
  assert.deepEqual(liveSubjects({ SUBJECTS: senior, JUNIOR_SUBJECTS: junior }).map(s => s.id), ['japanese', 'jc-irish']);
  assert.throws(() => liveSubjects({ SUBJECTS: senior }), /Junior Cycle subject list not found/);
  const capture = readFileSync(fileURLToPath(new URL('./capture-live.mjs', import.meta.url)), 'utf8');
  assert.match(capture, /for \(const subject of liveSubjects\(deckModule\)\)/);
});

test('Applied decks are captured separately from the established courses also open to LCA students', () => {
  const SUBJECTS = [{ id: 'japanese' }], JUNIOR_SUBJECTS = [{ id: 'jc-irish' }];
  const subjects = liveSubjects({ SUBJECTS, JUNIOR_SUBJECTS, markBankSubjectsForCycle: cycle =>
    cycle === 'lca' ? [...SUBJECTS, { id: 'lca-hair-and-beauty' }] : [] });
  assert.deepEqual(subjects.map(s => s.id), ['japanese', 'jc-irish', 'lca-hair-and-beauty']);
  const decks = subjects.map(({ id }) => ({ subjectId: id }));
  assert.deepEqual(groupsNotCaptured(decks, decks.slice(0, 2)), ['Leaving Certificate Applied']);
  // Only an explicitly captured paper-only course allows its first deck.
  assert.deepEqual(groupsNotCaptured(decks, decks.slice(0, 2), [subjects[2]]), []);
  assert.deepEqual(groupsNotCaptured(decks, decks.slice(0, 2), [{ id: 'lca-french' }]), ['Leaving Certificate Applied']);
  assert.deepEqual(groupsNotCaptured(decks, decks.slice(1)), ['Leaving Cert']);
  assert.deepEqual(groupsNotCaptured(decks, decks), []);
});

test('a comparison that read no live Junior Cycle deck does not pass', () => {
  const folder = mkdtempSync(join(tmpdir(), 'compare-runtime-'));
  const deck = subjectId => ({ subjectId, level: 'higher', cards: [{ id: `${subjectId}-1`, hash: 'a' }],
    fallbackMenu: false, missingFromMenu: [], missingFromStudio: [] });
  const compare = liveIds => {
    const [source, live, out] = ['source', 'live', 'out'].map(name => join(folder, `${name}.json`));
    writeFileSync(source, JSON.stringify({ decks: [deck('japanese'), deck('jc-irish'), deck('jc-new')] }));
    writeFileSync(live, JSON.stringify({ main: 'main', decks: liveIds.map(deck), failures: [] }));
    return spawnSync(process.execPath, [fileURLToPath(new URL('./compare-runtime.mjs', import.meta.url)), source, live, out], { encoding: 'utf8' });
  };
  try {
    const skipped = compare(['japanese']);
    assert.equal(skipped.status, 1);
    assert.match(skipped.stderr, /Junior Cycle: no live deck was read/);
    // One new deck that is not live yet is an ordinary release.
    assert.equal(compare(['japanese', 'jc-irish']).status, 0);
  } finally {
    rmSync(folder, { recursive: true });
  }
});
