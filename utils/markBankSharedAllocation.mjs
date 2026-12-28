/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Biology's scheme sometimes prices several printed asks together. An
 * expression such as 6(3) + 2 sets the total, without promising any one
 * question three marks. Keep the arithmetic check in both build and runtime.
 */
export function sharedMarks(notation) {
  if (typeof notation !== 'string' || notation.trim() !== notation) return null;
  let text = notation.replace(/\s+/g, '');
  // The brackets group additions. The one parenthesised final term is (2).
  if (/[\[\]]/.test(text)) {
    if (!/^\d+\(\d+\)\+\[\d+\+\d+\(\d+\)\]\+\d+$/.test(text)) return null;
    text = text.replace(/[\[\]]/g, '');
  }
  let sum = 0;
  for (const term of text.replace(/\+\(2\)$/, '+2').split('+')) {
    const match = /^([1-9]\d*)(?:\(([1-9]\d*)\))?$/.exec(term);
    if (!match) return null;
    sum += Number(match[1]) * Number(match[2] ?? 1);
  }
  return Number.isSafeInteger(sum) ? sum : null;
}

/** The usual paper-level self-check is narrower. A scheme with an explicit
 * shared split can also print alternatives, menus and mutually exclusive
 * answers. Preserve all those choices but reject any individual price. */
export function sharedAllocationFault(card, noScheme, unprinted) {
  const section = card.unpricedSection;
  if (section?.allocationSource !== 'scheme' || sharedMarks(section.notation) !== section.totalMarks
    || !Number.isInteger(section.totalMarks) || section.totalMarks <= 0
    || typeof section.label !== 'string' || !section.label || section.label !== section.label.trim()
    || Object.keys(section).some(key => !['label', 'allocationSource', 'totalMarks', 'notation'].includes(key))) {
    return 'the printed shared allocation must add up to the named question total';
  }
  if (card.totalMarks !== 0 || card.tariffModel?.kind !== 'questionTotal' || card.noScheme || card.noAward
    || card.questionBonus || card.taskGroups || card.mathematicsScale || card.extraneousMaterialRule
    || card.answerLanguageRule || card.conditionalMarks) return 'a shared allocation has no separate award';
  const variants = card.answerVariants ?? [];
  if (!Array.isArray(variants) || variants.length === 1 || new Set(variants.map(v => v?.id)).size !== variants.length
    || variants.some(v => !v?.id?.trim() || !v?.label?.trim())) return 'invalid shared answer routes';
  for (const rows of [card.rows, ...variants.map(v => v.rows)]) {
    if (!Array.isArray(rows) || !rows.length || new Set(rows.map(r => r?.id)).size !== rows.length) return 'missing or repeated shared rows';
    for (const r of rows) {
      if (!r?.id || !['point', 'alt', 'anyN', 'criterion', 'gate', 'allOf'].includes(r.kind)
        || r.marks !== null || r.parts || r.permittedMarks || r.route || r.alone
        || typeof r.verbatim !== 'string' || !r.verbatim.trim() || r.verbatim === noScheme
        || (r.kind === 'gate' && !r.exactTermRequired)) return 'invalid or separately priced shared row';
      if (r.unprinted || r.verbatim === unprinted) {
        if (r.unprinted !== true || r.verbatim !== unprinted || r.kind !== 'criterion' || rows.length !== 1
          || variants.length) return 'invalid unprinted shared answer';
      }
      const g = r.group;
      if (r.kind !== 'anyN') {
        if (g) return 'only a menu can group shared answers';
      } else if (g?.perOption !== 0 || !Number.isInteger(g.claimMax) || g.claimMax < 1
        || !Array.isArray(g.options) || g.options.length < g.claimMax
        || g.options.some(option => typeof option !== 'string' || !option.trim())
        || Object.keys(g).some(k => !['claimMax', 'perOption', 'options'].includes(k))) {
        return 'a shared menu states its choice without pricing individual options';
      }
    }
  }
  return null;
}
