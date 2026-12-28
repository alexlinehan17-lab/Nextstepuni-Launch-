/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * These SEC tables lose cell boundaries and column order in their text layer.
 * Restore the published readings after parsing the individual guidance lines.
 * Only the new runtime card is changed. Keep the source ledger intact.
 */
import { UNPRINTED_ANSWER, type SecRubricCard } from '../../../../types/markBank';

// One task can have several printed routes. Page 2 is the general note.
const totalOnlyPage: Record<string, number> = {
  'geography-2024-hl-deferred-p2-q10c': 35,
  'geography-2024-hl-deferred-p2-q12b': 40,
  'geography-2024-hl-deferred-p2-q12c': 41,
  'geography-2024-hl-deferred-p2-q13': 43,
  'geography-2024-hl-deferred-p2-q14': 43,
  'geography-2024-hl-deferred-p2-q15': 43,
  'geography-2024-hl-deferred-p2-q18': 44,
  'geography-2024-hl-deferred-p2-q20': 45,
  'geography-2024-hl-deferred-p2-q21': 45,
  'geography-2024-hl-deferred-p2-q22': 46,
  'geography-2024-hl-deferred-p2-q23': 46,
  'geography-2024-hl-deferred-p2-q24': 46,
  'geography-2025-hl-deferred-p2-q7a': 26,
  'geography-2025-hl-deferred-p2-q7b': 27,
  'geography-2025-hl-deferred-p2-q7c': 28,
};

const continuation: Record<string, number> = {
  'geography-2024-hl-deferred-p1-q12': 4,
  'geography-2024-hl-p2-q12a': 42,
  'geography-2025-ol-p2-q7b-ii': 24,
};

// Include the full key, even where an initial letter or a number looks like a part label.
const answers: Record<string, string[]> = {
  'geography-2011-hl-p1-q3-iii': ['Q 446 007'],
  'geography-2018-ol-p1-q2-ii': ['Richter Scale/Mercalli or any valid scale'],
  'geography-2024-hl-deferred-p1-q9': ['B Left background · C Right middleground · D Right foreground · E Centre middleground'],
  'geography-2024-ol-p1-q9': ['A Tertiary', 'B Primary', 'C Secondary', 'D Tertiary'],
  'geography-2024-ol-p2-q3a-ii': ['A Lava cooling', 'C Folding', 'B Faulting.'],
  'geography-2025-hl-p1-q4': ['Sand · Sandstone · Quartzite', 'Molten Rock · Basalt · Schist'],
};

const references: Record<string, string> = {
  'geography-2024-hl-deferred-p1-q4-iii': 'Paper (iii) · Scheme (ii)',
  'geography-2025-hl-deferred-p1-q10-iii-b': 'Paper (iii)(b) · Scheme (iv)',
  'geography-2025-hl-deferred-p2-q5a-iv': 'Paper (iv) · Scheme (v)',
  'geography-2025-hl-deferred-p2-q5a-v': 'Paper (v) · Scheme (vi)',
};

const twoAwards: Record<string, string> = {
  'geography-2026-ol-p2-q12a-iv': 'State two reasons @ 3m each',
  'geography-2026-ol-p2-q3a-iv': 'Two effects listed @ 3m each',
  'geography-2026-ol-p2-q6a-iv': 'Two advantages stated @ 3m each',
};

export function applySchemeLayout(card: SecRubricCard): SecRubricCard {
  const { id, rubric } = card;
  if (rubric.system !== 'geography') return card;
  const [first] = rubric.criteria;
  if (first.label === UNPRINTED_ANSWER) {
    const page = totalOnlyPage[id.split('-').slice(0, 6).join('-')];
    if (!page || rubric.criteria.length !== 1 || first.maxMarks !== card.totalMarks) {
      throw new Error(`${id}: verify the deferred scheme before offering marks`);
    }
    // A clipped general note was parsed as a series of single-mark SRPs.
    // Retain the total and its provenance, without manufacturing any awards.
    delete first.allocation;
    delete rubric.srpMarks;
    first.permittedMarks = [0, card.totalMarks];
    const citation = `SEC deferred marking scheme, p.2, “${first.guidance.join(' ')}”`;
    rubric.unprintedAnswer = { citation };
    rubric.markingGuideNote = UNPRINTED_ANSWER;
    card.schemeCitation = card.schemeCitation.replace('p.2,', `p.2 and p.${page},`);
    return card;
  }
  if (continuation[id]) {
    card.schemeCitation = card.schemeCitation.replace(/p\.\d+/, page => `${page}–${continuation[id]}`);
  }
  // 2019 OL 10C. Two points at 2m and two at 3m, with no global rate.
  if (id === 'geography-2019-ol-p2-q10c') delete rubric.srpMarks;
  if (id === 'geography-2010-ol-p1-q4') {
    const boxes = ['Middle left', 'Top left', 'Bottom left', 'Bottom right', 'Middle right'];
    rubric.criteria.forEach((criterion, i) => { criterion.label = boxes[i]; });
  }
  if (answers[id]) {
    rubric.criteria.forEach(({ allocation }, i) => {
      const group = allocation?.groups[0];
      if (!group || group.rows.length !== 1 || !answers[id][i]) throw new Error(`${id}: verify scheme columns`);
      const [row] = group.rows;
      row.text = answers[id][i];
      delete row.tariffOnly;
      if (id === 'geography-2025-hl-p1-q4') {
        group.prompt = 'Source Material · Igneous/Sedimentary Rock · Metamorphic Rock';
      } else {
        delete group.prompt;
      }
    });
  }
  const group = first.allocation?.groups[0];
  if (group && references[id]) group.part = references[id];
  if (group && id === 'geography-2015-hl-p1-q6') {
    // The part-wide price heading also covers Q1 and Q2.
    first.guidance = first.guidance.slice(1);
    delete group.prompt;
  }
  if (group && twoAwards[id]) {
    // The '+' separates 3m and 3m. Offer the two increments on the printed brief.
    group.rows = [{ id: 'r1', text: twoAwards[id], marks: 6, steps: [3, 6], tariffOnly: true }];
  }
  return card;
}
