/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Open the Mark Bank on exactly the cards a Topic Atlas question names ("Practise these parts in the Mark Bank",
 * atlasModel.markBankLinkForCards). Reads the boot-time URL snapshot once, like vaultDeepLink; never touches history.
 * Only a subject in the single model is honoured, and MarkBank.tsx keeps only cards its own deck holds.
 */
import { getBootParam } from '../../utils/bootParams';
import { isModelSubject } from '../PaperTrail/atlasModel';

let consumed = false;

/** A Topic Atlas question's practice link: the deck to open and the ids of the parts to practise. */
export interface PracticeLink { subjectId: string; level: string; ids: string[] }

/** Pure during render: React may abandon that render and try again. */
export function readInitialPracticeLink(): PracticeLink | null {
  if (consumed) return null;
  if (getBootParam('tool') !== 'mark-bank') return null;
  const subjectId = getBootParam('mbsubject') ?? '';
  const level = getBootParam('mblevel') ?? '';
  const ids = (getBootParam('cards') ?? '').split(',').map(id => id.trim()).filter(Boolean).slice(0, 60);
  // Only a subject in the single model, at a real level; MarkBank.tsx then keeps only cards its deck holds.
  if (!isModelSubject(subjectId) || !['higher', 'ordinary', 'foundation', 'common'].includes(level) || !ids.length) return null;
  return { subjectId, level, ids };
}

/** Consume only after the requested session can actually open. */
export function consumeInitialPracticeLink(): PracticeLink | null {
  const link = readInitialPracticeLink();
  consumed = true;
  return link;
}

/** Reset the once-guard: test-only. */
export function __resetMarkBankDeepLinkForTest(): void { consumed = false; }
