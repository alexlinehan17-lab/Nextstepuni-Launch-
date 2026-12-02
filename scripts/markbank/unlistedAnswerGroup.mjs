// A scheme may price N responses without supplying example answers. Such a
// group uses the session's existing bounded other-answer slots. An incomplete
// named list, exact-term task or differently priced option list is not this case.
function hasOpenResponseSlots(row) {
  const group = row.group;
  return row.kind === 'anyN' && row.openList === true && !row.exactTermRequired
    && group?.options.length === 0 && !group.optionMarks && !group.optionOf
    && Number.isInteger(group.claimMax) && group.claimMax > 0;
}

export function isUnlistedOnlyGroup(row) {
  return hasOpenResponseSlots(row) && row.group.unlistedAnswersOnly === true && !row.group.responseSlotsOnly;
}

// Some schemes give conditional prose and a response allocation without
// pricing the prose's individual clauses. Count supported student responses,
// while retaining the whole guidance; do not turn punctuation into mark units.
export function isResponseSlotsOnlyGroup(row) {
  return hasOpenResponseSlots(row) && row.group.responseSlotsOnly === true && !row.group.unlistedAnswersOnly;
}

// With no examples, the row's complete printed requirement must still trace
// to the marking scheme. An empty options array must not bypass provenance.
export function groupSourceClaims(row) {
  return isUnlistedOnlyGroup(row) || isResponseSlotsOnlyGroup(row) ? [row.verbatim] : row.group.options;
}
