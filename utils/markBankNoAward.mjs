/** Explicit SEC no-award instructions are individually source-reviewed.
 * This is not a fallback for missing, contradictory or unpriced marks.
 * Arabic 2012 Higher Q12(d), original scheme physical page 8, SHA256
 * e6c3d826112d3cfada6b66fdec8d56a9e77b674121ce1e9ef1c7c46530387e20.
 */
const REVIEWED_NO_AWARD = {
  'ara-2012-hl-q12-d': {
    subjectId: 'arabic', year: 2012, level: 'higher', page: 8,
    sourceText: 'Error on paper; no marks to be awarded',
    answer: 'ما دامت عالية تؤدي واجبها بإخلاص.',
    question: "هات جملة واحدة مفيدة لكل مما يلي:\n(د) جملة فعلية جاءت في محل رفع خبر ل \" ما دام \".",
  },
};

/** Shared by the runtime tariff gate and the deck builder. */
export function noAwardFault(card) {
  const rule = card.noAward;
  const reviewed = REVIEWED_NO_AWARD[card.id];
  if (!reviewed || card.subjectId !== reviewed.subjectId || card.year !== reviewed.year
    || card.level !== reviewed.level || card.questionText !== reviewed.question) return 'no reviewed explicit no-award source for this question';
  if (!rule || typeof rule !== 'object' || Array.isArray(rule)
    || Object.keys(rule).some(key => !['sourceText', 'schemePages'].includes(key))
    || rule.sourceText !== reviewed.sourceText || !Array.isArray(rule.schemePages)
    || rule.schemePages.length !== 1 || rule.schemePages[0] !== reviewed.page) {
    return 'noAward must preserve the reviewed instruction and its original scheme page';
  }
  if (card.totalMarks !== 0 || card.tariffModel?.kind !== 'questionTotal'
    || card.answerPresentation !== 'reference' || card.noScheme !== undefined
    || card.unpricedSection !== undefined || (card.kind !== undefined && card.kind !== 'question')) {
    return 'an explicit no-award question is a zero-total reference with its published scheme';
  }
  if (!Array.isArray(card.rows) || card.rows.length !== 1
    || card.rows[0].kind !== 'point' || card.rows[0].marks !== null
    || card.rows[0].verbatim !== reviewed.answer
    || ['group', 'permittedMarks', 'parts', 'publishedAllocations', 'route', 'unprinted', 'ask', 'accepts', 'contextNote']
      .some(key => card.rows[0][key] !== undefined)) {
    return 'an explicit no-award question preserves its published answer without claimable rows';
  }
  if (['answerVariants', 'questionBonus', 'mathematicsScale', 'taskGroups', 'conditionalMarks',
    'extraneousMaterialRule', 'answerLanguageRule', 'rubric'].some(key => card[key] !== undefined)) {
    return 'an explicit no-award question carries no additional scoring';
  }
  return null;
}
