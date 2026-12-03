// A reviewed complete account may have a printed three-way allocation without
// prices for the events in its guidance. These are explicit self-assessments,
// not three chosen points, event awards, or source-published descriptor bands.
const integerRange = (values, maximum) => Array.isArray(values)
  && values.length === maximum + 1 && values.every((value, index) => value === index);

/** @param {import('../types/markBank').MarkRow} row */
export function isPublishedAllocationRow(row) {
  const parts = row.parts;
  return row.publishedAllocations === true && row.kind === 'criterion'
    && !row.group && !row.openList && !row.exactTermRequired && !row.route
    && !row.ask && !row.unprinted && !row.accepts?.length
    && Number.isInteger(row.marks) && row.marks > 0
    && integerRange(row.permittedMarks, row.marks)
    && Array.isArray(parts) && parts.length === 3
    && new Set(parts.map(part => part.id)).size === parts.length
    && parts.every(part => part.id && Number.isInteger(part.marks) && part.marks > 0
      && part.verbatim === String(part.marks) && integerRange(part.permittedMarks, part.marks))
    && parts.reduce((sum, part) => sum + part.marks, 0) === row.marks
    && row.verbatim.replace(/\s/g, '').includes(`(${parts.map(part => part.marks).join(',')})`);
}

/** App labels, deliberately distinct from the original guidance above them. */
export const publishedAllocationLabel = index => ['First', 'Second', 'Third'][index] + ' published allocation';
