/** @license SPDX-License-Identifier: Apache-2.0 */
import type { CardSourceMaterial, PoliticsRubric, SecRubricCard } from '../../../../types/markBank';
import reviewed from './ownQuestions.json';

type PoliticsCard = SecRubricCard & { rubric: PoliticsRubric };
interface OwnQuestionRepair {
  before: { questionText: string; stem: string; schemeGuidance: string[]; totalMarks: number };
  questionText: string;
  stem: string;
  sourceMaterial: CardSourceMaterial;
  additionalSourceMaterials: CardSourceMaterial[];
  schemeSource: CardSourceMaterial;
  schemeGuidance?: string[];
  markingGuideNote?: string;
  answerFromPaper?: PoliticsRubric['answerFromPaper'];
}

// JSON imports widen the inspected four-coordinate tuples to number[].
// The source-boundary regression verifies every tuple against the pinned PDF crop.
export const OWN_QUESTION_REPAIRS = reviewed as unknown as Record<string, OwnQuestionRepair>;

/** Apply source-reviewed boundaries before the unchanged allocation parser.
 * Scoring criteria, identities and all other cards retain their original data. */
export function withOwnQuestionSources<T extends PoliticsCard>(card: T): T {
  const repair = OWN_QUESTION_REPAIRS[card.id];
  if (!repair) return card;
  const before = repair.before;
  if (card.questionText !== before.questionText || card.stem !== before.stem
    || card.totalMarks !== before.totalMarks
    || JSON.stringify(card.rubric.schemeGuidance) !== JSON.stringify(before.schemeGuidance)) {
    throw new Error(`Politics card ${card.id}: own-question source preimage changed; review its originals again`);
  }
  return {
    ...card,
    questionText: repair.questionText,
    stem: repair.stem,
    sourceMaterial: repair.sourceMaterial,
    additionalSourceMaterials: repair.additionalSourceMaterials,
    rubric: {
      ...card.rubric,
      schemeSource: repair.schemeSource,
      schemePages: repair.schemeSource.pages,
      ...(repair.schemeGuidance ? { schemeGuidance: repair.schemeGuidance } : {}),
      ...(repair.markingGuideNote ? { markingGuideNote: repair.markingGuideNote } : {}),
      ...(repair.answerFromPaper ? { answerFromPaper: repair.answerFromPaper } : {}),
    },
  };
}
