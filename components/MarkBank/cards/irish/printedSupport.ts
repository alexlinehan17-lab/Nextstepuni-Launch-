/** @license SPDX-License-Identifier: Apache-2.0 */
import type { IrishAllocation, IrishCriterion } from '../../../../types/markBank';
import printed from './printedSupport.json';

// The allocation replaces prose in the reveal. Keep the unpriced examples,
// ceilings and support notes from the printed page with their own question.
// Offsets are [start, end) in the criterion's guidance joined by one space.
// Several spans can skip a page heading or the other column of a table.
type Fragment = string | [number, number];
type Extract = Fragment | Fragment[];
interface Support {
  part: string;
  prompt?: Extract;
  rows?: Extract[];
  samples?: Extract[];
  directions?: Extract[];
}

const byCard = printed as unknown as Record<string, Record<string, Support>>;

export const withPrintedSupport = (
  cardId: string,
  criterion: Pick<IrishCriterion, 'id' | 'guidance'>,
  allocation: IrishAllocation,
): IrishAllocation => {
  const support = byCard[cardId]?.[criterion.id];
  if (!support) return allocation;
  const source = criterion.guidance.join(' ');
  const fragment = (value: Fragment) => typeof value === 'string' ? value : source.slice(...value);
  const read = (value: Extract): string => {
    if (typeof value === 'string') return value;
    if (typeof value[0] === 'number') return fragment(value as [number, number]);
    return (value as Fragment[]).map(fragment).join('');
  };
  return {
    directions: support.directions?.map(read) ?? allocation.directions,
    parts: allocation.parts.map(part => {
      if (part.id !== support.part) return part;
      const updated = { ...part };
      if (support.prompt) updated.prompt = read(support.prompt);
      if (support.samples?.length) updated.samples = support.samples.map(read);
      else if (support.samples) delete updated.samples;
      if (support.rows) {
        const labels = support.rows.map(read);
        updated.rows = part.rows.map((row, i) => ({ ...row, text: labels[i] }));
      }
      return updated;
    }),
  };
};
