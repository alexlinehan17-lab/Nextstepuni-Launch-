/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Open the Mark Bank on exactly the cards a Topic Atlas question names ("Practise these parts in the Mark Bank",
 * atlasModel.markBankLinkForCards). Reads the link once, like vaultDeepLink: the URL the app was opened with, or the
 * link opened in place (utils/inPlaceLink), once per link; never touches history.
 * Only a subject in the single model is honoured, and MarkBank.tsx keeps only cards its own deck holds.
 */
import { getLinkParam, linkGeneration } from '../../utils/inPlaceLink';
import { isModelSubject } from '../PaperTrail/atlasModel';

/** The link generation already read (utils/inPlaceLink): each link is read once. */
let consumedGeneration = -1;

/** A Topic Atlas question's practice link: the deck to open and the ids of the parts to practise. */
export interface PracticeLink { subjectId: string; level: string; ids: string[] }

export function consumeInitialPracticeLink(): PracticeLink | null {
  if (consumedGeneration === linkGeneration()) return null;
  consumedGeneration = linkGeneration();
  if (getLinkParam('tool') !== 'mark-bank') return null;
  const subjectId = getLinkParam('mbsubject') ?? '';
  const level = getLinkParam('mblevel') ?? '';
  const ids = (getLinkParam('cards') ?? '').split(',').map(id => id.trim()).filter(Boolean).slice(0, 60);
  // Only a subject in the single model, at a real level; MarkBank.tsx then keeps only cards its deck holds.
  if (!isModelSubject(subjectId) || !['higher', 'ordinary', 'foundation', 'common'].includes(level) || !ids.length) return null;
  return { subjectId, level, ids };
}

/** Reset the once-guard: test-only. */
export function __resetMarkBankDeepLinkForTest(): void { consumedGeneration = -1; }
