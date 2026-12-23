import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/mandarin-chinese/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/mandarin-chinese/ordinary';
import { answerLanguageClaimId, marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { audioForPaper } from '../components/PaperTrail/paperRecording';
import { questionLabel } from '../components/PaperTrail/topics';
import { addressContext, atlasAddress } from '../scripts/atlas-model/cardAtlasAddress';
import { isPointCard } from '../types/markBank';

const cards = [...HIGHER, ...ORDINARY];
const listening = cards.filter(c => /^L[A-F]$/.test(c.section ?? ''));

describe('Mandarin listening sources and scoring', () => {
  it('routes all 287 cards through the exact booklet and printed section', () => {
    expect(listening).toHaveLength(287);
    const context = addressContext(cards);
    const sections = new Set<string>();
    for (const card of listening) {
      const fileid = `LC566${card.level === 'higher' ? 'A' : 'G'}LPA00EV.pdf`;
      expect(card.paperFileid, card.id).toBe(fileid.slice(0, -4));
      const number = String('ABCDEF'.indexOf(card.section!.slice(1)) + 1);
      expect(atlasAddress(card, 'mandarin-chinese', context), card.id)
        .toMatchObject({ fileid, cands: [number] });
      expect(questionLabel({ subjectId: 'mandarin-chinese', fileid, n: number }))
        .toBe(`Section ${card.section!.slice(1)}`);
      sections.add(`${card.year}/${card.level}/${number}`);
    }
    expect(sections.size).toBe(60);
  });

  it('finds the same official recording for both levels and no written paper', () => {
    for (const year of [2022, 2023, 2024, 2025, 2026]) {
      const higher = audioForPaper({ subjectId: 'mandarin-chinese', year, fileid: 'LC566ALPA00EV.pdf' });
      const ordinary = audioForPaper({ subjectId: 'mandarin-chinese', year, fileid: 'LC566GLPA00EV.pdf' });
      expect(higher).not.toBeNull();
      expect(higher?.canonicalUrl).toContain(`/exampapers/${year}/LC566ZLP017BV.mp3`);
      expect(ordinary).toEqual(higher);
      expect(audioForPaper({ subjectId: 'mandarin-chinese', year, fileid: 'LC566ALP000EV.pdf' })).toBeNull();
    }
    expect(questionLabel({ subjectId: 'mandarin-chinese', fileid: 'LC566ALP000EV.pdf', n: '6' })).toBe('Question 6');
  });

  it('keeps every full-credit answer at its published total', () => {
    for (const card of listening) {
      if (!isPointCard(card)) throw new Error(`Unexpected listening rubric: ${card.id}`);
      const { claims, picks } = selectAllClaims(card);
      expect(marksClaimed(card, claims, picks), card.id).toBe(card.totalMarks);
      expect(marksClaimed(card, {}), card.id).toBe(0);
      expect(card.answerLanguageRule, card.id).toBeDefined();
    }
  });

  it('applies the published wrong-language half credit to one answer only', () => {
    const card = listening.find(c => c.id === 'man-2026-hl-la-1-a');
    if (!card || !isPointCard(card)) throw new Error('Missing 2026 Higher listening answer');
    const { claims, picks } = selectAllClaims(card);
    expect(marksClaimed(card, { ...claims, [answerLanguageClaimId('r-1')]: 1 }, picks))
      .toBe(card.totalMarks / 2);
  });
});
