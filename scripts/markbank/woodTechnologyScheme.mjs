/**
 * How a Junior Cycle Wood Technology tick answer is traced to its marking scheme. The deck builder (build-deck.mjs)
 * and the bank's own check (test/markBankDeck.test.ts) read this same rule. It is for this one subject; every other
 * subject's rows read as they always did.
 *
 * The 2022 to 2026 schemes print most of their tick tables and ticked boxes as pictures, so a ticked answer is in no
 * text the scheme prints (2022 Q2(a)(iii), the true-or-false table). The cards script (jc_wood_technology_cards.py)
 * reads each tick from the scheme picture's own pixels, tamper-tested. Here a row naming that answer traces when the
 * answer is one of the options the paper prints for that row, exactly as printed, and the card carries the scheme's
 * ticked picture as its answer, held back until the reveal, whose description gives the same tick.
 */
const SUBJECT = 'jc-wood-technology';

/** Each row of a printed tick table: its own words, then its options (components/MarkBank/partChoices.ts rowStarts,
 *  the same rule). Null where a row's options are not found in order. */
function tableRows(lines, parts) {
  const rows = [];
  let from = 0;
  for (const { options } of parts) {
    const at = lines.findIndex((_, i) => i >= from && options.length > 0 && options.every((o, k) => lines[i + k] === o));
    if (at < 0) return null;
    rows.push({ words: lines.slice(from, at).join('\n'), options });
    from = at + options.length;
  }
  return rows;
}

/** The scheme's own picture, shown only after the reveal. */
const schemePicture = figure => Boolean(figure && !figure.error && figure.solution
  && /\bmarking scheme\b/.test(String(figure.attribution ?? '')));

/** A Wood Technology row whose answer the scheme ticks only in its picture. */
export function woodTechnologyTickRowTraces(subjectId, card, row, claim, figure) {
  if (subjectId !== SUBJECT || !schemePicture(figure)) return false;
  const said = String(claim);
  const alt = String(figure.alt ?? '');
  const lines = String(card.questionText ?? '').split('\n');
  // The row's place on its card: the card's own row, or a row carrying its id (a check may hand in a copy).
  const at = card.rows.findIndex(own => own === row || (row.id !== undefined && own.id === row.id));
  if (card.partChoices?.length) {
    // A table row reads "its words — the ticked column", in the table's order. The column is one of that row's own
    // printed options, and the picture's description gives the same tick ("Manufactured boards grow naturally: False.").
    const own = tableRows(lines, card.partChoices)?.[at];
    return Boolean(own) && own.options.includes(said) && row.verbatim === `${own.words} — ${said}`
      && alt.includes(`. ${own.words}: ${said}.`);
  }
  // A ticked box, one tick among the printed lines that end the question: the card's first row is the ticked line,
  // and the picture's description names it ("The scheme ticks Rotary cut.").
  const options = card.questionChoices ?? [];
  return at === 0 && options.includes(said) && row.verbatim === said
    && lines.slice(-options.length).join('\n') === options.join('\n') && alt.includes(`ticks ${said}.`);
}
