import { createHash } from 'node:crypto';
import evidence from './authoring/reviews/classical-scoring-contracts-20261214/source-evidence.json' with { type: 'json' };
import { claimMatches } from './schemeText.mjs';

const hash = text => typeof text === 'string'
  ? createHash('sha256').update(text).digest('hex') : null;
const equal = (left, right) => JSON.stringify(left) === JSON.stringify(right);
const keysAre = (value, keys) => value && equal(Object.keys(value).sort(), [...keys].sort());

// The appendix columns interleave in the Markdown extraction. These exact
// descriptor cells were separately lifted from the original PDF rectangles,
// hash-bound and visually checked. Do not loosen whole-scheme text matching to
// accept arbitrary reordered words, or treat examples as priced answers.
export function classicalScoringContractFault(card, scheme) {
  const named = evidence.named.find(item => item.id === card.id);
  const choice = evidence.choices.find(item => item.id === card.id);
  const source = named ?? choice;
  if (!source || card.subjectId !== 'classical-studies' || card.year !== source.year
      || card.level !== (named ? 'higher' : 'ordinary')) return 'unreviewed Classical scoring contract';
  if (card.kind !== 'rubric' || card.rows || card.tariffModel || card.answerPresentation
      || card.answerLanguageRule || card.extraneousMaterialRule || card.mathematicsScale
      || card.questionBonus || card.conditionalMarks || card.noScheme
      || card.totalMarks !== (named?.totalMarks ?? 50)
      || hash(card.questionText) !== source.questionSha256) return 'Classical question or scoring contract changed';
  const rubric = card.rubric;
  if (!Array.isArray(rubric?.taskRequirements)
      || rubric.markingGuideNote !== source.markingGuideNote) return 'missing complete-response guidance';
  if (named) {
    if (!keysAre(rubric, ['system', 'taskRequirements', 'criteria', 'markingGuideNote'])
        || rubric.system !== 'language-writing' || rubric.taskRequirements.length !== 1
        || hash(rubric.taskRequirements[0]) !== named.guidanceSha256
        || !equal(rubric.criteria, named.criteria)) return 'unreviewed named criteria or guidance';
  } else {
    if (!keysAre(rubric, ['system', 'taskRequirements', 'groups', 'count', 'markingGuideNote'])
        || rubric.system !== 'language-points' || rubric.count !== 2
        || !equal(rubric.groups, choice.groups)
        || !equal(rubric.taskRequirements.map(hash), choice.guidanceSha256)) {
      return 'requires the three complete 9+8+8 responses, selecting two';
    }
  }
  // The full question-specific answer and its printed allocation must still
  // trace to the original sitting. The reviewed cells are not a source bypass.
  if (rubric.taskRequirements.some(text => !claimMatches(scheme, text))) {
    return 'complete guidance absent from the original scheme';
  }
  return null;
}
