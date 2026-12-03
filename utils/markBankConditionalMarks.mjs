/** Source-reviewed limits on scalar numeric criteria; no priced checkboxes. */
/** @param {string} id */
export const conditionalRequirementId = id => `__assessment_requirement__:${id}`;

/** @param {import('../types/markBank').SecPointCard} card */
export function conditionalMarksFault(card) {
  const rule = card.conditionalMarks;
  if (rule === undefined) return null;
  if (!rule || typeof rule !== 'object') return 'conditional marks require a condition object';
  if (card.tariffModel?.kind !== 'fixed' || card.answerPresentation || card.mathematicsScale
    || card.answerVariants?.length || card.questionBonus || card.taskGroups
    || card.rows.some(row => row.route || row.parts || row.group || row.dependsOn)) return 'conditional marks require one fixed scalar assessment';
  if (!Array.isArray(rule.requirements) || rule.requirements.length < 2
    || new Set(rule.requirements.map(item => item?.id)).size !== rule.requirements.length
    || rule.requirements.some(item => !item || typeof item.id !== 'string' || !/^[a-z][a-z0-9-]*$/.test(item.id) || typeof item.label !== 'string' || !item.label.trim())) return 'conditional marks require distinct named question requirements';
  if (typeof rule.sourceText !== 'string' || !rule.sourceText.trim()) return 'conditional marks require the complete published condition';
  if (!Array.isArray(rule.rows) || !rule.rows.length
    || new Set(rule.rows.map(item => item?.rowId)).size !== rule.rows.length) return 'conditional marks require distinct affected criteria';
  for (const limit of rule.rows) {
    if (!limit || typeof limit !== 'object') return 'conditional marks require named limits';
    const row = card.rows.find(item => item.id === limit.rowId);
    if (!row || row.kind !== 'criterion' || row.parts || row.group || row.route || row.dependsOn
      || row.ask || row.unprinted || !Array.isArray(row.permittedMarks)
      || !Number.isInteger(limit.maximumWithoutAll) || limit.maximumWithoutAll < 0
      || typeof row.marks !== 'number' || limit.maximumWithoutAll >= row.marks || !row.permittedMarks.includes(limit.maximumWithoutAll)
      || typeof limit.guidanceWithoutAll !== 'string' || !limit.guidanceWithoutAll.trim()) return 'conditional limit must name a scalar criterion and a lower published award with guidance';
  }
  if (rule.unitGroups !== undefined) {
    if (!Array.isArray(rule.unitGroups) || !rule.unitGroups.length) return 'conditional unit limits require named groups';
    const affected = new Set(rule.rows.map(limit => limit.rowId));
    for (const group of rule.unitGroups) {
      if (!group || !Array.isArray(group.rowIds) || group.rowIds.length < 2
        || !Number.isInteger(group.maximumPositiveWithoutAll) || group.maximumPositiveWithoutAll < 1
        || group.maximumPositiveWithoutAll >= group.rowIds.length
        || typeof group.guidanceWithoutAll !== 'string' || !group.guidanceWithoutAll.trim()) return 'conditional unit limits require a lower positive unit count and guidance';
      for (const id of group.rowIds) {
        const row = card.rows.find(item => item.id === id);
        if (typeof id !== 'string' || !id || affected.has(id) || !row || row.kind !== 'criterion'
          || row.parts || row.group || row.route || row.dependsOn || row.ask || row.unprinted
          || typeof row.marks !== 'number' || row.marks <= 0
          || !Array.isArray(row.permittedMarks) || !row.permittedMarks.includes(0)
          || !row.permittedMarks.includes(row.marks)) return 'conditional units must name distinct scalar criteria with explicit zero and full awards';
        affected.add(id);
      }
    }
  }
  if (card.rows.some(row => typeof row.id === 'string' && row.id.startsWith('__assessment_requirement__:'))) return 'conditional requirement IDs must not collide with marking rows';
  return null;
}

/** @param {import('../types/markBank').SecPointCard} card
 * @param {Record<string, string | number>} claims */
export const conditionalRequirementsMet = (card, claims) => !card.conditionalMarks
  || card.conditionalMarks.requirements.every(item => claims[conditionalRequirementId(item.id)] === 'yes');

/** The other credited units use the available slots. A stale overfilled group
 * invalidates every positive unit; never choose a best three on the user's behalf.
 * @param {import('../types/markBank').SecPointCard} card
 * @param {import('../types/markBank').MarkRow} row
 * @param {Record<string, string | number>} claims */
export function conditionalUnitLimit(card, row, claims) {
  if (conditionalRequirementsMet(card, claims)) return undefined;
  return card.conditionalMarks?.unitGroups?.find(group => group.rowIds.includes(row.id ?? '')
    && group.rowIds.filter(id => id !== row.id
      && (claims[id] === 'yes' || (typeof claims[id] === 'number' && claims[id] > 0))).length >= group.maximumPositiveWithoutAll);
}

/** @param {import('../types/markBank').SecPointCard} card
 * @param {import('../types/markBank').MarkRow} row
 * @param {Record<string, string | number>} claims */
export function conditionalPermittedMarks(card, row, claims) {
  const limit = !conditionalRequirementsMet(card, claims)
    ? card.conditionalMarks?.rows.find(item => item.rowId === row.id) : undefined;
  const permitted = limit ? row.permittedMarks?.filter(mark => mark <= limit.maximumWithoutAll) : row.permittedMarks;
  return conditionalUnitLimit(card, row, claims) ? permitted?.filter(mark => mark === 0) : permitted;
}

/** @param {import('../types/markBank').SecPointCard} card
 * @param {Record<string, 'no' | 'yes' | 'synonym' | number>} claims
 * @param {string} id
 * @param {boolean} checked */
export function changeConditionalRequirement(card, claims, id, checked) {
  if (!card.conditionalMarks?.requirements.some(item => item.id === id)) return claims;
  const key = conditionalRequirementId(id), value = checked ? 'yes' : 'no';
  if (claims[key] === value) return claims;
  /** @type {Record<string, 'no' | 'yes' | 'synonym' | number>} */
  const next = { ...claims, [key]: value };
  for (const row of card.conditionalMarks.rows) delete next[row.rowId];
  for (const group of card.conditionalMarks.unitGroups ?? []) {
    for (const rowId of group.rowIds) delete next[rowId];
  }
  return next;
}
