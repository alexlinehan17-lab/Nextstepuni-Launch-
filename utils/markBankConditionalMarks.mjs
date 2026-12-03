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
  if (card.rows.some(row => typeof row.id === 'string' && row.id.startsWith('__assessment_requirement__:'))) return 'conditional requirement IDs must not collide with marking rows';
  return null;
}

/** @param {import('../types/markBank').SecPointCard} card
 * @param {Record<string, string | number>} claims */
export const conditionalRequirementsMet = (card, claims) => !card.conditionalMarks
  || card.conditionalMarks.requirements.every(item => claims[conditionalRequirementId(item.id)] === 'yes');

/** @param {import('../types/markBank').SecPointCard} card
 * @param {import('../types/markBank').MarkRow} row
 * @param {Record<string, string | number>} claims */
export function conditionalPermittedMarks(card, row, claims) {
  const limit = !conditionalRequirementsMet(card, claims)
    ? card.conditionalMarks?.rows.find(item => item.rowId === row.id) : undefined;
  return limit ? row.permittedMarks?.filter(mark => mark <= limit.maximumWithoutAll) : row.permittedMarks;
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
  return next;
}
