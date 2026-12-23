import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/arabic/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/arabic/ordinary';
import { isPointCard, isRubricCard } from '../types/markBank';

const folder = 'scripts/markbank/serving-audit/release-union/boundaries-20261201/';
const release2016 = JSON.parse(readFileSync('scripts/markbank/serving-audit/arabic-2016-20261214/preservation.json', 'utf8'));
// Keep the earlier release proofs frozen. Every later repair must match its complete
// reviewed after-object before the historical proof is checked against its before-object.
function before2016<T extends { id: string }>(card: T | undefined): T | undefined {
  if (!card || !release2016.changes[card.id]) return card;
  const change = release2016.changes[card.id];
  expect(card, card.id).toEqual(change.after);
  return change.before as T;
}


describe('Arabic printed question boundaries', () => {
  it.each([
    ['ara-2018-hl-q14', 8, [2, 6, 2, 4, 6]],
    ['ara-2018-ol-q14', 7, [4, 8, 3, 3, 2]],
  ] as const)('serves every priced parsing point in the printed word groups for %s', (id, count, marks) => {
    // Scheme PDF pages 13 (Higher) and 9 (Ordinary), inspected 14 Dec 2026:
    // five words, with eight/seven separately marked points, total 20.
    const card = [...HIGHER, ...ORDINARY].find(candidate => candidate.id === id);
    if (!card || !isPointCard(card)) throw new Error(`Missing parsing card ${id}`);
    expect(card.totalMarks).toBe(20);
    expect(card.rows).toHaveLength(count);
    expect(card.taskGroups?.map(group => group.marks)).toEqual(marks);
    expect(card.taskGroups?.flatMap(group => group.rowIds)).toEqual(card.rows.map(row => row.id));
    for (const group of card.taskGroups ?? []) {
      expect(card.rows.filter(row => group.rowIds.includes(row.id)).reduce((sum, row) => sum + (row.marks ?? 0), 0)).toBe(group.marks);
    }
  });

  it('serves the 2020 Higher Q8(a) grid with its printed box and a separate explanation', () => {
    const card = HIGHER.find(candidate => candidate.id === 'ara-2020-hl-q8-a');
    if (!card || !isRubricCard(card) || card.rubric.system !== 'french') throw new Error('Missing 2020 Higher Q8(a)');
    expect(card.totalMarks).toBe(35);
    expect(card.rubric.criteria.map(criterion => criterion.maxMarks)).toEqual([24, 6, 5]);
    expect(card.rubric.taskRequirements?.some(line => line.includes('النا □'))).toBe(true);
    expect(card.rubric.markingGuideNote).toBe('');
    expect(card.rubric.practiceNotes?.some(line => line.includes('The scheme prints a box') && line.includes('page 8'))).toBe(true);
  });

  it.each([[2024, 'ol'], [2024, 'hl'], [2026, 'hl']])('retains the original asks without page furniture or the next section in %s %s', (year, level) => {
    // Frozen original decoded lines: the real walker runs without the ignored
    // PDF corpus. Only PyMuPDF extraction is replaced, not question parsing.
    const result = JSON.parse(execFileSync('python3', ['-c', `
import json, sys, types
sys.modules['pymupdf'] = types.ModuleType('pymupdf')
sys.path.insert(0, 'scripts/markbank/authoring')
from ara_paper import AraPaper
fixture = json.load(open('${folder}arabic-${year}-${level}-original-lines.json'))
p = AraPaper.__new__(AraPaper)
p.year, p.level, p.lines = ${year}, '${level}', fixture['lines']
p.part_pages, p.passage_pages, p.asks, p.odd_heads, p.part_marks, p.question_marks = {}, [], [], [], {}, {}
p._walk()
print(json.dumps({'count': len(p.leaves), 'asks': {str(a.question) + (a.letter or ''): {'text': a.text, 'marks': a.marks} for a in p.asks}}, ensure_ascii=False))
`], { encoding: 'utf8' }));
    expect(result.count).toBe(37);
    for (const ask of Object.values(result.asks) as { text: string }[]) {
      expect(ask.text).not.toContain('Leaving Certificat');
    }
    for (const q of ['7c', '8c']) {
      expect(result.asks[q].text).not.toContain('القسم');
      expect(result.asks[q].text.length).toBeLessThan(250);
      expect(result.asks[q].marks).toBe(35);
    }
    for (const q of ['8a', '9a']) {
      expect(result.asks[q].text.length).toBeGreaterThan(20);
      expect(result.asks[q].marks).toBe(35);
    }
  });

  it('preserves every released Arabic field except the reviewed source repairs', () => {
    const proof = JSON.parse(readFileSync(`${folder}arabic-preservation-proposal.json`, 'utf8'));
    const cards = JSON.parse(readFileSync('scripts/markbank/authored/arabic.json', 'utf8'));
    const byId = new Map(cards.map((card: { id: string }) => [card.id, before2016(card)]));
    // 372 when this proof was made; later releases only add (2023 grid asks, 8 Dec 2026, #547).
    expect(cards.length).toBeGreaterThanOrEqual(372);
    expect(byId.size).toBe(cards.length);
    expect(proof.changes).toHaveLength(71);
    // ara_text seats a vowel the page paints in a run of its own (8 Dec 2026), which these four
    // had lost ("أنّ", "دوراً", "زرتُ"): each still equals its released object once vowel marks
    // are set aside, so nothing else on them changed.
    const RESTORED_VOWELS = new Set(['ara-2024-hl-q7-c', 'ara-2025-hl-q7-c', 'ara-2026-hl-q5', 'ara-2024-hl-q14',
      // ara_text writes a ligature's vowel after the letter of the ligature it stands at (14 Dec
      // 2026: "وبينّ" had the shadda of the printed "وبيّن" on the wrong letter). Each still
      // equals its released object once vowel marks are set aside.
      'ara-2024-hl-q15', 'ara-2024-hl-q7-b', 'ara-2024-hl-q8-a', 'ara-2025-hl-q15', 'ara-2025-hl-q9-a', 'ara-2025-ol-q15', 'ara-2025-ol-q8-c', 'ara-2025-ol-q9-c', 'ara-2026-hl-q15', 'ara-2026-hl-q6', 'ara-2026-hl-q7-a', 'ara-2026-hl-q9-b', 'ara-2026-ol-q15',
    ]);
    const withoutVowels = (value: unknown) => JSON.parse(JSON.stringify(value).replace(/[\u064B-\u0652]/g, ''));
    // The scheme's "إجابة حرة" ("a free answer"), which the grid reader had split at the column edge
    // into "جابة حرة" and "إ" (ara_grid reads a row by the rules that run down it, 14 Dec 2026).
    const JOINED_LINE: Record<string, { before: string[]; after: string[] }> = {
      'ara-2025-ol-q15': { before: ['جابة حرة', 'إ'], after: ['إجابة حرة'] },
    };
    for (const change of proof.changes) {
      const joined = JOINED_LINE[change.id];
      if (joined) {
        const now = byId.get(change.id) as { rubric: { taskRequirements: string[] } };
        expect(change.after.rubric.taskRequirements).toEqual(joined.before);
        expect(now.rubric.taskRequirements).toEqual(joined.after);
        const rest = (card: { rubric: { taskRequirements: string[] } }) => withoutVowels({ ...card, rubric: { ...card.rubric, taskRequirements: [] } });
        expect(rest(now)).toEqual(rest(change.after));
      } else if (RESTORED_VOWELS.has(change.id)) expect(withoutVowels(byId.get(change.id))).toEqual(withoutVowels(change.after));
      else expect(byId.get(change.id)).toEqual(change.after);
      const { sourceMaterial: _oldSource, questionText: _oldText, rubric: _oldRubric, ...before } = change.before;
      const { sourceMaterial: _newSource, questionText: _newText, rubric: _newRubric, ...after } = change.after;
      expect(after).toEqual(before);
      expect(change.after.totalMarks).toBe(change.before.totalMarks);
    }
  });
});
