import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

const folder = 'scripts/markbank/serving-audit/release-union/boundaries-20261201/';

describe('Arabic printed question boundaries', () => {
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
    const byId = new Map(cards.map((card: { id: string }) => [card.id, card]));
    // 372 when this proof was made; later releases only add (2023 grid asks, 8 Dec 2026, #547).
    expect(cards.length).toBeGreaterThanOrEqual(372);
    expect(byId.size).toBe(cards.length);
    expect(proof.changes).toHaveLength(71);
    // ara_text seats a vowel the page paints in a run of its own (8 Dec 2026), which these four
    // had lost ("أنّ", "دوراً", "زرتُ"): each still equals its released object once vowel marks
    // are set aside, so nothing else on them changed.
    const RESTORED_VOWELS = new Set(['ara-2024-hl-q7-c', 'ara-2025-hl-q7-c', 'ara-2026-hl-q5', 'ara-2024-hl-q14']);
    const withoutVowels = (value: unknown) => JSON.parse(JSON.stringify(value).replace(/[\u064B-\u0652]/g, ''));
    for (const change of proof.changes) {
      if (RESTORED_VOWELS.has(change.id)) expect(withoutVowels(byId.get(change.id))).toEqual(withoutVowels(change.after));
      else expect(byId.get(change.id)).toEqual(change.after);
      const { sourceMaterial: _oldSource, questionText: _oldText, rubric: _oldRubric, ...before } = change.before;
      const { sourceMaterial: _newSource, questionText: _newText, rubric: _newRubric, ...after } = change.after;
      expect(after).toEqual(before);
      expect(change.after.totalMarks).toBe(change.before.totalMarks);
    }
  });
});
