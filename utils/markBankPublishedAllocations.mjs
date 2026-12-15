// A reviewed complete response may have printed allocations without
// prices for the examples in its guidance. These are explicit self-assessments,
// not chosen points, example awards, or source-published descriptor bands.
const integerRange = (values, maximum) => Array.isArray(values)
  && values.length === maximum + 1 && values.every((value, index) => value === index);

const matchesPublishedSource = (row, parts) => {
  const allocations = parts.map(part => part.marks).join('\\s*,\\s*');
  const lines = row.verbatim.trimEnd().split('\n').map(line => line.trim());
  // The reviewed 2010/2011 forms put the total and up to four allocations first.
  const opening = new RegExp(`^${row.marks}\\s+marks?\\.?\\s*(?:\\(${allocations}\\)|${allocations})\\.?$`, 'i');
  // Later schemes close the answer with a direction, the exact split (including
  // its printed full stop), and a parenthesised total. Keep that source order.
  // A number sequence in the body, or a split without its matching total, is
  // insufficient. This does not assign allocations to individual examples.
  const closing = new RegExp(`^[^\\d()]+\\(${allocations}\\.?\\)\\.?\\s*\\(${row.marks}(?:\\s+marks?)?\\)\\.?$`, 'i');
  // 2019 Higher Topic 10(ii)(c) prints three groups (3 + 3 + 2)
  // inside the same closing allocation. Preserve every group and its order;
  // this does not accept a generic six-to-eight-item comma list.
  const groups = parts.length === 8
    ? [parts.slice(0, 3), parts.slice(3, 6), parts.slice(6)]
      .map(group => group.map(part => part.marks).join('\\s*,\\s*') + '\\.?')
      .join('\\s+and\\s+') : null;
  const groupedClosing = groups && new RegExp(`^[^\\d()]+\\(${groups}\\)\\.?\\s*\\(${row.marks}\\s+marks?\\)\\.?$`, 'i');
  return (parts.length <= 4 && opening.test(lines[0] ?? ''))
    || (parts.length <= 5 && closing.test(lines.at(-1) ?? ''))
    || Boolean(groupedClosing && groupedClosing.test(lines.at(-1) ?? ''));
};

/** @param {import('../types/markBank').MarkRow} row */
export function isPublishedAllocationRow(row) {
  const parts = row.parts;
  return row.publishedAllocations === true && row.kind === 'criterion'
    && !row.group && !row.openList && !row.exactTermRequired && !row.route
    && !row.ask && !row.unprinted && !row.accepts?.length
    && Number.isInteger(row.marks) && row.marks > 0
    && integerRange(row.permittedMarks, row.marks)
    && Array.isArray(parts) && parts.length >= 2 && parts.length <= 8
    && new Set(parts.map(part => part.id)).size === parts.length
    && parts.every(part => part.id && Number.isInteger(part.marks) && part.marks > 0
      && part.verbatim === String(part.marks) && integerRange(part.permittedMarks, part.marks))
    && parts.reduce((sum, part) => sum + part.marks, 0) === row.marks
    && typeof row.verbatim === 'string'
    && matchesPublishedSource(row, parts);
}

/** App labels, deliberately distinct from the original guidance above them. */
export const publishedAllocationLabel = index => ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth'][index] + ' published allocation';

/** Preserve the reviewed 2010 explanation only where its own guidance says so. */
export function publishedAllocationInstruction(row) {
  const marks = row.parts.map(part => part.marks).join(' + ');
  const guidance = row.verbatim.replace(/\s+/g, ' ');
  if (guidance.includes('Candidates should cover all of these')
    && guidance.includes('the second, third and fourth items flow one from the other.')) {
    return `Assess the complete account against the guidance above. The scheme prints ${marks}; it does not assign those marks to individual events. Cover all required events and follow the guidance on combined treatment.`;
  }
  return `Assess your complete response against the guidance above. The scheme prints ${marks}. Place a mark for each published allocation; these are not prices for individual examples in the guidance.`;
}
