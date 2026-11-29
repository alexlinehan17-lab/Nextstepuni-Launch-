/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The line above a Coursework Studio Save button while something is missing (Alex, 29 Nov 2026: the nine
 * lines on the before-building page, "Yes"). One phrase per empty box, in the box's own words, in the order
 * the boxes sit, joined "a, b and c" with a shared verb said once ("Add a useful name and what you found,
 * did or noticed."); a new verb is said again in lower case ("Choose a subject and add a project name.");
 * more than three empty: the first two and "and N more".
 */
import type { RefObject } from 'react';

export interface Need {
  /** The verb that opens the phrase: "Add", "Choose", "Give". */
  verb: string;
  /** The rest of the phrase, as it reads after the verb: "a useful name". */
  object: string;
  /** The whole sentence when this is the only thing missing, where it says more than the joined phrase
   *  ("Add the minutes to set aside, from 5 to 240."). */
  alone?: string;
  /** The box to take the student to. */
  ref?: RefObject<HTMLElement | null>;
}

/** The sentence for these needs (only the ones that are missing, in the order the boxes sit), or null. */
export function missingLine(needs: Need[]): string | null {
  if (!needs.length) return null;
  if (needs.length === 1) return needs[0].alone ?? `${needs[0].verb} ${needs[0].object}.`;
  const shown = needs.length > 3 ? needs.slice(0, 2) : needs;
  const parts = shown.map((need, index) =>
    index === 0 ? `${need.verb} ${need.object}`
      : need.verb === shown[index - 1].verb ? need.object
        : `${need.verb.toLowerCase()} ${need.object}`);
  if (needs.length > 3) return `${parts.join(', ')} and ${needs.length - 2} more.`;
  return `${parts.slice(0, -1).join(', ')} and ${parts[parts.length - 1]}.`;
}

/** The Button's `missing` for these needs: the sentence, and the first missing box to go to. */
export function missingStep(needs: Need[]) {
  const sentence = missingLine(needs);
  const ref = needs.find(need => need.ref)?.ref;
  return sentence && ref ? { sentence, goTo: ref } : undefined;
}
