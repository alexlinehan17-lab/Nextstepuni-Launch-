/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Keep the original paper-by-paper ledgers intact. Apply the subsequent
 * scheme-page review when building the cards. Each group in the adjacent
 * file is one printed allocation, with its source, page(s), member IDs and
 * the old standalone amounts for detecting a stale correction.
 */
import { readFileSync } from 'node:fs';
import { sharedMarks } from '../../utils/markBankSharedAllocation.mjs';

export function biologyAllocations(rawIds, corrections) {
  const { groups, schemes } = JSON.parse(readFileSync(new URL('./biology-allocations.json', import.meta.url), 'utf8'));
  const byId = new Map();
  for (const group of groups) {
    const { ids, previous, sitting, total, mode, notation, pages } = group;
    if (!schemes[sitting] || !pages.length || pages.some(p => !Number.isInteger(p) || p < 1)
      || ids.length !== previous.length || !ids.length || !notation.trim()
      || (mode === 'shared' && (ids.length < 2 || sharedMarks(notation) !== total))
      || (mode === 'part' && (ids.length !== 1 || sharedMarks(notation) !== total))
      || (mode === 'best' && (ids.length !== 6 || total !== 20 || previous.some(n => n !== 4)))
      || (['whole', 'partial'].includes(mode) && (ids.length !== 1 || previous[0] !== total))) {
      throw new Error('Invalid Biology allocation for ' + ids[0]);
    }
    ids.forEach((id, i) => {
      if (!rawIds.has(id) || corrections[id] || byId.has(id)) throw new Error('Stale or repeated Biology allocation for ' + id);
      byId.set(id, { group, before: previous[i] });
    });
  }
  return c => {
    if (c.id === 'bio-2025-hl-deferred-q12-c-i') {
      const row = c.rows[0];
      if (row.verbatim !== 'AUGUCCUGU' || row.marks !== 6 || row.contextNote !== 'One error = 3; two errors = 0') {
        throw new Error('Check the RNA error allowance against the new transcription');
      }
      row.kind = 'criterion';
      row.permittedMarks = [0, 3, 6];
    }
    if (['bio-2015-ol-q15-c-i', 'bio-2020-hl-q11-a-ii'].includes(c.id)) {
      const row = c.rows[0];
      if (!row.contextNote || row.printedAnswer) throw new Error('Check the answer beside ' + c.id);
      row.printedAnswer = row.contextNote;
      delete row.contextNote;
    }
    const match = byId.get(c.id);
    if (!match) return;
    const { scope, total, notation, mode } = match.group;
    const old = c.tariffModel;
    if (c.totalMarks !== match.before || c.unpricedSection || c.practiceNotes
      || (old.kind === 'orderedSplit' && old.notation.replace(/\s/g, '') !== notation.replace(/\s/g, ''))) {
      throw new Error('Review changed Biology tariff for ' + c.id);
    }
    if (mode === 'shared' || mode === 'part') {
      for (const rows of [c.rows, ...(c.answerVariants ?? []).map(v => v.rows)]) {
        for (const row of rows) {
          row.marks = null;
          if (row.group) row.group.perOption = 0;
        }
      }
      if (mode === 'shared') {
        c.tariffModel = { kind: 'questionTotal' };
        c.totalMarks = 0;
        c.unpricedSection = { label: scope, totalMarks: total, allocationSource: 'scheme', notation };
      } else {
        c.tariffModel = { kind: 'orderedSplit', notation };
        c.totalMarks = total;
      }
    } else if (mode === 'best') {
      c.practiceNotes = [`Only five of the six answers count towards the ${total} marks for ${scope}. The scheme says “${notation}”.`];
    } else if (mode === 'whole') {
      c.practiceNotes = [`The scheme divides the ${total} marks for ${scope} as ${notation}.`];
    } else if (mode === 'partial') {
      // Only the drawing and its labels share this line, not all of Q9(b) or Q14(a).
      const [drawing, labels] = notation.split(' / ');
      const [first, second] = c.rows;
      if (!first.verbatim.startsWith('Drawing') || !second.verbatim.startsWith('Labels')
        || first.contextNote || second.contextNote || !labels) throw new Error('Check drawing labels on ' + c.id);
      first.contextNote = drawing;
      second.contextNote = labels;
    } else throw new Error('Unknown Biology allocation ' + mode);
  };
}
