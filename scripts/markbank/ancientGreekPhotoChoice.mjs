import { claimMatches } from './schemeText.mjs';

export const ANCIENT_GREEK_PHOTO_CHOICE_ID = 'agr-2023-hl-q4-viii';

// Original 2023 Higher scheme, physical p5: (a), (b), (c) each
// 5 + (5 + 5). The paper asks for any TWO, not all three. The prose
// on p8 is indicative guidance, not a separately priced answer list.
export function ancientGreekPhotoChoiceFault(card, scheme) {
  if (card.id !== ANCIENT_GREEK_PHOTO_CHOICE_ID || card.subjectId !== 'ancient-greek'
      || card.year !== 2023 || card.level !== 'higher') return 'unreviewed photograph task';
  if (card.kind !== 'rubric' || card.rows || card.tariffModel || card.totalMarks !== 30
      || card.stem !== 'Look at Photographs A, B and C below and answer any two of the following questions:') return 'photograph task or total changed';
  const rubric = card.rubric;
  if (rubric?.system !== 'language-points' || rubric.count !== 2 || rubric.groups?.length !== 3
      || rubric.criteria || rubric.allocationCap || rubric.alternativeSets) return 'requires exactly two of three photograph responses';
  if (!claimMatches(scheme, '(a) 5 + (5 + 5)') || !claimMatches(scheme, '(b) 5 + (5 + 5)')
      || !claimMatches(scheme, '(c) 5 + (5 + 5)')) return 'published allocation absent from scheme';
  for (const [index, group] of rubric.groups.entries()) {
    const id = ['a', 'b', 'c'][index];
    if (group.id !== id || group.label !== `Photograph ${id.toUpperCase()}` || group.rows?.length !== 0
        || group.answerCount || group.alternativeSet || group.criteria?.length !== 2) return 'unreviewed photograph group';
    for (const [part, criterion] of group.criteria.entries()) {
      const expected = part === 0 ? [0, 5] : [0, 5, 10];
      if (criterion.id !== `${id}-${part === 0 ? 'identification' : 'response'}`
          || criterion.maxMarks !== expected.at(-1)
          || JSON.stringify(criterion.permittedMarks) !== JSON.stringify(expected)
          || criterion.kind || criterion.limits || criterion.bands || criterion.automaticAward
          || criterion.deductFrom || !criterion.guidance?.length) return 'unpublished component price or condition';
      if (criterion.guidance.some(text => !claimMatches(scheme, text))) return 'guidance not present in the original scheme';
    }
  }
  return null;
}
