import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/arabic/ordinary';
import { frenchMarks, frenchScoreId } from '../components/MarkBank/frenchRubric';
import { isRubricCard, type SecRubricCard } from '../types/markBank';

const proof = JSON.parse(readFileSync('scripts/markbank/serving-audit/arabic-completed-20261202/preservation.json', 'utf8'));
const authored = JSON.parse(readFileSync('scripts/markbank/authored/arabic.json', 'utf8'));
const canonical = (value: unknown): unknown => Array.isArray(value) ? value.map(canonical)
  : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0).map(([key, val]) => [key, canonical(val)])) : value;
const additions = CARDS.filter(card => proof.additions.some((expected: { id: string }) => expected.id === card.id));
/* Later Arabic releases ADD cards (2023 Higher and Ordinary grid asks, 8 Dec 2026, #547) and may
 * repair a retained object under the standing ruling of 20 Nov 2026 on wrong live answer text. Each
 * such repair is named here with its evidence; every other retained object must hash exactly. */
const LATER_REVIEWED_REPAIRS: Record<string, string> = {
  'ara-2023-hl-q14': 'rows r-2/r-3 read off the parsing table (ara_grid.parsing_rows): the live reader split ذهبوا\'s parsing at a line end; id, conceptId and marks unchanged (#547)',
  'ara-2022-hl-q10-d': 'its answer row carried U+FFFD ("د�كين"); the rendered scheme (2022-hl.pdf p15) prints "دكاكين": named by a reviewed repair (arabic-glyph-repairs.json, field rows), 8 Dec 2026',
  // ara_text reads a right-to-left glyph by its right edge (8 Dec 2026): a narrow letter kerned into
  // the left end of a wide ligature had come out in front of it, with a space. Each word read again
  // on the rendered page; nothing else on the card changes.
  'ara-2022-hl-q3': 'choice (ج) and its row read "الف نرسية"; the paper prints "الفرنسية"',
  'ara-2022-ol-q4': 'choice (ب) read "لأن عينه ت كرت"; the paper prints "تركت"',
  'ara-2022-ol-q10-c': 'the three choices and the row read "ال تبرقالات"; the paper prints "البرتقالاتِ- البرتقالاتُ- البرتقالاتَ"; restored printed vowel: البرتقالاتِ',
  'ara-2022-ol-q14': 'the sentence and its row read "فط تيرك"; the paper prints "ستأكلُ فطيرتك بعد الدرس."',
  'ara-2025-hl-q10-d': 'its question read "ف نرسا"; the paper prints "إلى فرنسا"',
  // ara_text seats a vowel the page paints in a run of its own on the one letter it stands over
  // (8 Dec 2026): the reader had dropped it. Twelve of the changed lines read against their pages.
  'ara-2021-hl-q10-e': 'restored printed vowel: صباحاً',
  'ara-2021-hl-q11-a': 'restored printed vowel: المدرساتِ',
  'ara-2021-hl-q11-c': 'restored printed vowel: سيئاً',
  'ara-2021-ol-q10-a': 'restored printed vowels: الرجلُ، الرجلِ',
  'ara-2021-ol-q10-b': 'restored printed vowels: الغرفةُ، الغرفةَ، الغرفةِ',
  'ara-2021-ol-q10-c': 'restored printed vowels: ينجحُ، ينجحْ',
  'ara-2021-ol-q10-d': 'restored printed vowels: فنجانِ، فنجانُ، فنجانَ',
  'ara-2021-ol-q10-e': 'restored printed vowels: الطائرةِ، الطائرةَ، بالطائرةِ',
  'ara-2021-ol-q12-a': 'restored printed vowel: تعبانةٌ',
  'ara-2021-ol-q12-c': 'restored printed vowel: الكتابَ',
  'ara-2021-ol-q12-d': 'restored printed vowels: جدّ، وجدَ',
  'ara-2021-ol-q12-e': 'restored printed vowel: يسافرَ',
  'ara-2022-hl-q12-d': 'restored printed vowel: سمعتُ',
  'ara-2022-ol-q10-d': 'restored printed vowel: تعبانةً',
  'ara-2022-ol-q10-e': 'restored printed vowel: نسافرَ',
  'ara-2022-ol-q11-a': 'restored printed vowel: تنجحْ',
  'ara-2022-ol-q12-c': 'restored printed vowel: صبورٌ',
  'ara-2023-ol-q10-b': 'restored printed vowels: المدينةِ، المدينةَ',
  'ara-2023-ol-q10-c': 'restored printed vowel: تنسِ',
  'ara-2023-ol-q10-d': 'restored printed vowels: مريضوهُ، مرضاهُ',
  'ara-2023-ol-q3': 'restored printed vowel: شُغِف',
  'ara-2024-hl-q11-a': 'restored printed vowel: سعيدةً',
  'ara-2024-hl-q12-e': 'restored printed vowel: نزلتُ',
  'ara-2024-hl-q14': 'restored printed vowel: زرتُ',
  'ara-2024-hl-q7-c': 'restored printed vowel: أنّ',
  'ara-2024-ol-q10-a': 'restored printed vowels: أقولْ، أقُلْ، أقلْ',
  'ara-2024-ol-q10-c': 'restored printed vowels: يرجعُ، يرجعْ، يرجعَ',
  'ara-2024-ol-q10-d': 'restored printed vowels: النحلَ، النحلُ',
  'ara-2025-hl-q11-a': 'restored printed vowel: تسافرَ',
  'ara-2025-hl-q7-c': 'restored printed vowel: أنّ',
  'ara-2025-ol-q10-a': 'restored printed vowel: يسقطَ',
  'ara-2025-ol-q10-b': 'restored printed vowel: الطالبُ',
  'ara-2025-ol-q10-c': 'restored printed vowels: كتابٍ، كتابٌ',
  'ara-2025-ol-q10-e': 'restored printed vowels: أغنيةٌ، أغنيةً',
  'ara-2025-ol-q11-a': 'restored printed vowel: لطيفٌ',
  'ara-2026-hl-q5': 'restored printed vowel: دوراً',
  'ara-2026-ol-q14': 'restored printed vowel: نشيطٌ',
};

describe('twelve recovered Arabic2024Ordinary drafts', () => {
  it('retains all360 reviewed authored objects and serves exactly the12 independently reviewed drafts', () => {
    expect(authored.length).toBeGreaterThanOrEqual(372);
    expect(new Set(authored.map((card: { id: string }) => card.id)).size).toBe(authored.length);
    for (const [id, hash] of Object.entries(proof.retainedHashes)) {
      const card = authored.find((c: { id: string }) => c.id === id);
      expect(card, id).toBeDefined();
      if (id in LATER_REVIEWED_REPAIRS) continue;
      expect(createHash('sha256').update(JSON.stringify(canonical(card))).digest('hex'), id).toBe(hash);
    }
    expect(Object.keys(LATER_REVIEWED_REPAIRS).every(id => id in proof.retainedHashes)).toBe(true);
    expect(additions).toHaveLength(12);
    for (const expected of proof.additions) expect(authored.find((c: { id: string }) => c.id === expected.id)).toEqual(expected);
  });

  it('scores every valid grid combination at the published three-criterion total, without awarding example bullets', () => {
    for (const candidate of additions) {
      expect(isRubricCard(candidate)).toBe(true);
      const card = candidate as SecRubricCard;
      if (card.rubric.system !== 'french') throw new Error('Expected the published three-row grid');
      const criteria = card.rubric.criteria;
      expect(criteria.map(c => c.maxMarks)).toEqual(proof.publishedGrids[String(card.totalMarks)]);
      expect(criteria).toHaveLength(3);
      for (const criterion of criteria) {
        expect(criterion.permittedMarks).toEqual(Array.from({ length: criterion.maxMarks + 1 }, (_v, i) => i));
      }
      let maximum = 0;
      for (const a of criteria[0].permittedMarks) for (const b of criteria[1].permittedMarks) for (const c of criteria[2].permittedMarks) {
        const score = frenchMarks(card, { [frenchScoreId(criteria[0].id)]: a, [frenchScoreId(criteria[1].id)]: b, [frenchScoreId(criteria[2].id)]: c });
        if (score !== a + b + c || score > card.totalMarks) throw new Error(`${card.id}: invalid grid award ${a}/${b}/${c}`);
        maximum = Math.max(maximum, score);
      }
      expect(maximum).toBe(card.totalMarks);
    }
  });

  it('keeps composition as one complete six-title choice and the Q9 source qualifications as guidance', () => {
    const composition = additions.find(c => c.id === 'ara-2024-ol-q15');
    expect(composition?.questionText.match(/[١٢٣٤٥٦]\.\s*/gu)).toHaveLength(6);
    expect(composition?.sourceMaterial?.pages).toEqual([12, 13]);
    for (const id of ['ara-2024-ol-q9-a', 'ara-2024-ol-q9-b', 'ara-2024-ol-q9-c']) {
      const card = additions.find(c => c.id === id);
      if (!card || !isRubricCard(card) || card.rubric.system !== 'french') throw new Error(id);
      expect(card.rubric.taskRequirements).toContain('(Accept 4)');
      expect(card.rubric.criteria).toHaveLength(3);
    }
  });
});
