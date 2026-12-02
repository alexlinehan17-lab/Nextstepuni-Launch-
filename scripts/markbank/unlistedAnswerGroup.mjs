// A scheme may price N responses without supplying example answers. Such a
// group uses the session's existing bounded other-answer slots. An incomplete
// named list, exact-term task or differently priced option list is not this case.
export function isUnlistedOnlyGroup(row) {
  const group = row.group;
  return row.kind === 'anyN' && row.openList === true && !row.exactTermRequired
    && group?.unlistedAnswersOnly === true && group.options.length === 0 && !group.optionMarks && !group.optionOf
    && Number.isInteger(group.claimMax) && group.claimMax > 0;
}

// With no examples, the row's complete printed requirement must still trace
// to the marking scheme. An empty options array must not bypass provenance.
export function groupSourceClaims(row) {
  return isUnlistedOnlyGroup(row) ? [row.verbatim] : row.group.options;
}
