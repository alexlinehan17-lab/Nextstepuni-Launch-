// Does a card's wording point at something printed on the exam paper, and can the student see it on the card?
//
// Used by test/markBankPicturesOnCard.test.ts (the automatic check) and by measure.mjs (the bank-wide count).
// It reads only what the student reads before answering: the stem and the question.

// Things that are pictures whenever a paper names them.
const PICTURE = String.raw`(?:photographs?|photos?|pictures?|images?|maps?|graphs?|charts?|diagrams?|figure|illustrations?|cartoons?|drawings?|sketch(?:es)?|posters?|infographics?|cross[- ]sections?|micrographs?|climographs?|hydrographs?|screenshots?|paintings?|floor plans?|flowcharts?|flow charts?|storyboards?|satellite images?|pie charts?|bar charts?|histograms?|pictograms?|logos?)`;
// Things that are pictures only when the paper says where they are ("the circuit shown", "the apparatus below").
const PICTURE_BY_PLACE = String.raw`(?:${PICTURE}|circuits?|apparatus|pyramids?|profiles?|specimens?|timelines?|plans?|elevations?|symbols?|signs?|labels?|structures?|shapes?|patterns?|models?|arrangements?|set-?ups?|scores?|staves?|stave|bars?|excerpts? of music|advertisements?|adverts?)`;
const TABLE = String.raw`(?:tables?|grids?|spreadsheets?)`;
const READING = String.raw`(?:passages?|extracts?|texts?|articles?|documents?|sources?|poems?|letters?|reports?|case stud(?:y|ies)|stor(?:y|ies)|excerpts?|sentences?|paragraphs?|quotations?|statements?|lists?|box(?:es)?|information|data|statistics|figures|scenarios?|headlines?|speech(?:es)?|emails?|blogs?|interviews?|advertisements?|adverts?|accounts?|details|results|readings|measurements|values)`;
const WHERE = String.raw`(?:above|below|opposite|overleaf|alongside|on (?:the )?(?:next|previous|opposite|following|facing|right|left) (?:page|side)|on the (?:right|left)|on page \d+|on pages? \d+)`;
const PLACE = String.raw`(?:${WHERE}|shown|provided|supplied|attached|accompanying|printed)`;
const DET = String.raw`(?:the|this|these|each|both|following|accompanying|same|that|those)`;
// Up to four words between, never across the end of a sentence ("based on the audio. Name four images").
const UPTO3 = String.raw`(?:[\w’'/:,-]+(?:\.[\w’'/:,-]+)*\s+){0,4}?`;

// The student makes it: "Draw a labelled diagram", "with the aid of a sketch", "on your graph". Not a pointer.
const MAKES = new RegExp(String.raw`\b(?:draw(?:ing|n)?|sketch(?:ing)?|construct(?:ing)?|make|create|design|plot|produce|prepare|provide|include|add|using|use|uses?d?|with(?: the (?:aid|help|use) of)?|by means of|in the form of|aid of|help of|means of|illustrate(?:d)? (?:your answer )?(?:with|by|using)|supported? by|accompanied by|refer(?:ring)? to|reference to|such as|e\.g\.|and|or|label(?:led)?)\s+(?:(?:a|an|your|your own|suitable|appropriate|relevant|one|two|three|any|neat|simple|clear|labelled|labeled|annotated|well[- ]labelled|fully[- ]labelled|rough|freehand|large|or|and)\s+){1,5}(?:[\w-]+\s+){0,2}?(${PICTURE_BY_PLACE}|${TABLE})`, 'gi');
const YOURS = new RegExp(String.raw`\b(?:your|my|own)\s+(?:[\w-]+\s+){0,2}?(?:${PICTURE_BY_PLACE}|${TABLE})|\b(?:${PICTURE})\s+(?:is|are|may be|will be|should be|must be)\s+(?:not\s+)?(?:required|needed|necessary|expected|acceptable|essential)`, 'gi');
// Printed elsewhere than the paper, or not a printed thing at all.
const NOT_THE_PAPER = /\b(?:(?:electrical )?circuit symbols on pages? \d+(?: to \d+)? of the (?:booklet of )?formulae and tables(?: booklet)?|periodic table|formulae and tables(?: booklet)?|(?:log|mathematical|mathematics) tables|table of contents|water table|league tables?|times tables?|round table|mental (?:image|picture)s?|body image|self[- ]image|public image|brand image|mirror image|big picture|food pyramid|mind map|concept map|star charts?|imagery|national grid|graph paper|images? of god|picture of dorian gray|spreadsheet (?:software|packages?|programs?|applications?))\b/gi;
// "Suggest an image to put on the poster": the student's own idea, not a printed picture.
const SUGGESTS = /\bsuggest\s+(?:an?|one|two|three)\s+(?:[\w-]+\s+){0,2}?(?:image|picture|photograph|illustration|design|logo)s?\b[^.?!\n]*/gi;

const rule = (name, kind, source, check) => ({ name, kind, re: new RegExp(source, 'i'), check });
// Case matters for a label: "the feature marked A" points at a picture, "label a diagram" does not.
const upperLabel = m => /(?:^|[\s(])(?:[A-Z]|\d)(?:[\s,.;:?)]|$)/.test(m[0].replace(/^[A-Za-z]/, c => c.toLowerCase()));
const after = m => m.input.slice(m.index + m[0].length);
// "the structures named at part (i) above", "the two images described in part (b)": another part's answer, not a
// figure. "the structures in society listed below": a list, which the words go on to give.
const notAnotherPart = m => !/\b(?:named|mentioned|identified|chosen|selected|described|stated|given|outlined)\b[^.]*\bparts?\b/i.test(m[0]) && !/\blisted\b/i.test(m[0]);
// "In the space provided, sketch ...": the last word is what the student is told to do. "made a table": not "the table".
const notAVerb = m => !/,\s*(?:sketch|draw|label|plot|map|chart|graph|figure|picture|image)\w*$/i.test(m[0]) && !/\b(?:a|an)\s+[\w-]+$/i.test(m[0]);
// "Regions\nA region is ...": the letter is the word "A".
// "usually shown on a design drawing": any drawing, not one printed here.
const notAnyOne = m => !/\b(?:a|an)\s+(?:[\w-]+\s+){0,2}[\w-]+$/i.test(m[0]);
const notTheWordA = m => !(/\bA$/.test(m[0]) && /^\s+[a-z]/.test(after(m)));
const RULES = [
  // "the photographs above", "the diagram shown below", "the circuit shown", "this graph ... on page 4"
  rule('thing by place', 'picture', String.raw`\b${DET}\s+${UPTO3}${PICTURE_BY_PLACE}\b[^.?!\n]{0,40}?\b${PLACE}\b`, notAnotherPart),
  // "shown in the diagram", "labelled on the map", "marked on the photograph"
  rule('shown in thing', 'picture', String.raw`\b(?:shown|illustrated|pictured|printed|labelled|labeled|marked|indicated|represented|depicted|displayed|seen|visible|located|highlighted|shaded|numbered|lettered)\s+(?:in|on|by|at|from)\s+(?:${DET}\s+)?${UPTO3}${PICTURE}\b`, notAnyOne),
  // "Examine the photograph", "Study the map", "From the graph", "In the diagram", "Using the Ordnance Survey map"
  rule('examine the thing', 'picture', String.raw`\b(?:examine|study|look(?:ing)? at|refer(?:ring)? to|consult|observe|using|use|from|in|on|according to|based on|with reference to|interpret|read)\s+(?:${DET}|each of the|both of the|one of the|any of the|either of the)\s+${UPTO3}${PICTURE}\b`, notAVerb),
  // "Figure 1", "Diagram A", "Photograph B", "Map 2", "IMAGE 3"
  rule('named thing', 'picture', String.raw`\b(?:photograph|photo|picture|image|map|graph|chart|diagram|figure|fig\.|illustration|cartoon|drawing|sketch|poster|advertisement|circuit|specimen)s?\s+(?:[A-Z]|\d{1,2})\b(?!\s*(?:marks?|%|[a-z]))`, upperLabel),
  // "the feature marked A", "the part labelled X"
  rule('labelled letter', 'picture', String.raw`\b(?:labelled|labeled|marked|lettered)\s+(?:as\s+|with\s+(?:the\s+letters?\s+)?)?(?:[A-Z]|\d)\b(?![a-z'’])`, upperLabel),
  rule('thing at a letter', 'picture', String.raw`\b(?:features?|structures?|landforms?|organs?|bones?|arrows?|regions?|layers?|vessels?|chambers?|glands?|zones?)\s+(?:at\s+|labelled\s+|marked\s+)?[A-Z](?:\s*(?:,|and|or|to|&|-|–)\s*[A-Z])*\b(?![a-z'’])`, m => upperLabel(m) && notTheWordA(m)),
  rule('shown above or below', 'picture', String.raw`\b(?:shown|illustrated|pictured|drawn|depicted|displayed|reproduced)\s+${WHERE}\b|\b(?:shown|pictured|illustrated)\s+here\b`),
  rule('accompanying thing', 'picture', String.raw`\b(?:accompanying|attached|enclosed|supplied)\s+${UPTO3}${PICTURE}\b|\bfollowing\s+(?:[\w-]+\s+)?${PICTURE}\b`),
  // An Irish paper names its pictures in Irish: "Féach ar na pictiúir thíos." (Look at the pictures below), "Féach ar
  // an bpictiúr thíos", "na grianghraif thuas". The Foundation writing questions are set to pictures (irish-2026-fl-w-4b,
  // Codex Serving, 10 December 2026). An image of a poem ("íomhá") is imagery, not a printed picture.
  rule('Irish picture by place', 'picture', String.raw`\b(?:b?pictiúi?r|phictiúi?r|n?grianghrai?f|ghrianghrai?f)\b[^.?!\n]{0,20}?\b(?:thíos|thuas)\b`),
  // Tables printed on the paper
  rule('table by place', 'table', String.raw`\b${DET}\s+${UPTO3}${TABLE}\b[^.?!\n]{0,40}?\b${PLACE}\b`),
  rule('examine the table', 'table', String.raw`\b(?:examine|study|look(?:ing)? at|refer(?:ring)? to|consult|using|use|from|in|according to|based on|with reference to|complete|copy)\s+(?:${DET})\s+${UPTO3}${TABLE}\b`, notAVerb),
  rule('named table', 'table', String.raw`\bTable\s+(?:[A-Z]|\d{1,2})\b(?![a-z])`, upperLabel),
  rule('shown in table', 'table', String.raw`\b(?:shown|given|listed|presented|set out|outlined|contained|provided)\s+(?:in|on)\s+(?:${DET}\s+)?${UPTO3}${TABLE}\b`),
  // Printed words or numbers the question points at by place
  rule('reading by place', 'reading', String.raw`\b${DET}\s+${UPTO3}${READING}\b[^.?!\n]{0,30}?\b${WHERE}\b`),
  rule('given above or below', 'reading', String.raw`\b(?:given|provided|outlined|set out|listed|quoted|printed|shown)\s+${WHERE}\b|\bunderlined\b`),
];

/** The words the student reads before answering. */
export function readWords(card) {
  return [card.stem, card.questionText, ...(card.questionChoices ?? [])].filter(Boolean).join('\n');
}

/** What the wording points at: [{ kind: 'picture' | 'table' | 'reading', rule, match }], strongest kind first. */
export function pointsAt(card) {
  let text = readWords(card).replace(NOT_THE_PAPER, ' … ').replace(SUGGESTS, ' … ');
  // What the student is told to make ("Draw a labelled diagram of ...") is theirs for the rest of the question:
  // "Put X on the diagram where meiosis occurs" then points at their own drawing, not at the paper.
  const made = new Set();
  text = text.replace(MAKES, (whole, noun) => { made.add(stemOf(noun)); return ' … '; }).replace(YOURS, ' … ');
  const found = [];
  for (const r of RULES) {
    const m = r.re.exec(text);
    if (!m) continue;
    if (r.check && !r.check(m)) continue;
    if (r.name === 'examine the thing' || r.name === 'shown in thing') {
      const noun = /([\w-]+)\W*$/.exec(m[0])?.[1] ?? '';
      if (made.has(stemOf(noun))) continue;
    }
    if (r.kind !== 'picture') {
      // A table or a list the question itself goes on to give is carried in the words.
      const rest = text.slice(m.index + m[0].length);
      if (rest.split('\n').length > 3 || (rest.match(/\|/g) ?? []).length >= 2) continue;
      if (/\b(?:below|following)\b/i.test(m[0]) && rest.trim().length >= 40 && r.kind === 'reading') continue;
    }
    found.push({ kind: r.kind, rule: r.name, match: m[0] });
  }
  const order = { picture: 0, table: 1, reading: 2 };
  return found.sort((a, b) => order[a.kind] - order[b.kind]);
}

const stemOf = noun => noun.toLowerCase().replace(/(?:es|s)$/, '');

/**
 * A picture document: a map, a legend, an aerial photograph, an illustration sheet. Several subjects file a plain
 * question page under the same kind ("Official question page"); that is a page of the paper, not a picture document.
 */
export const isPictureDocument = source => source.kind === 'source-illustration'
  && !/question page|\b(?:english|irish) question\b|original question/i.test(`${source.label} ${source.title}`)
  && !isLegend(source);

/** A map's key is looked up, not looked at: it keeps its button beside the map on the card (Alex's options page, 4 Dec 2026). */
export const isLegend = source => /\blegend\b|\bkey to symbols\b/i.test(`${source.label} ${source.title}`);

/**
 * The card's own figure is already this picture document: the figure names the same picture ("Image A: the complete
 * printed Temple of Vesta illustration" for the document "Image A"), so drawing the document on the card as well
 * shows the picture twice (clas-2026-hl-q1a, Codex Serving, 10 December 2026). The document keeps its button.
 */
export const shownAsFigure = (card, source) => {
  const label = String(source.label ?? '').trim();
  if (!label) return false;
  const named = new RegExp(`^${label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![\\p{L}\\p{N}])`, 'iu');
  return [card.questionFigure, card.figure && !card.figure.solution ? card.figure : undefined]
    .some(figure => Boolean(figure) && named.test(String(figure.alt ?? '').trim()));
};

const isScheme = source => source.documentKind === 'scheme' || source.kind === 'marking-scheme' || source.kind === 'source-scheme';

/** What the card puts in front of the student before the reveal. */
export function showsBeforeAnswer(card) {
  const sources = [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])].filter(Boolean).filter(s => !isScheme(s));
  const printedQuestion = Boolean(card.questionFigure && card.questionFigure.includesPrompt !== false)
    || Boolean(card.sourceMaterial && card.sourceMaterial.kind === 'source-question' && card.sourceMaterial.displayInline && !card.sourceMaterial.onCardCut && !isScheme(card.sourceMaterial)
      && (!card.questionFigure || card.questionFigure.includesPrompt === false));
  return {
    printedQuestion,
    picture: Boolean(card.questionFigure) || Boolean(card.figure && !card.figure.solution) || Boolean(card.kind === 'diagram'),
    onCard: sources.filter(s => s.displayInline),
    behindButton: sources.filter(s => !s.displayInline),
    recording: Boolean(card.audioMaterial || card.videoMaterial),
  };
}

/**
 * The fault this card has, if any:
 *   'nothing'  its words point at a printed picture or table and the card carries nothing that could hold it
 *   'button'   the printed page is attached, but only behind a button
 *   null       the card shows what it points at (or points at nothing)
 * `kind` says what the words point at.
 */
export function pictureFault(card) {
  const shows = showsBeforeAnswer(card);
  if (shows.printedQuestion) return null;
  const points = pointsAt(card);
  // An attached picture document (a map, an illustration sheet, an aerial photograph) is always something to look at,
  // unless the card's own figure is that picture.
  const pictureDocs = shows.behindButton.filter(source => isPictureDocument(source) && !shownAsFigure(card, source));
  if (!points.length && !pictureDocs.length) return null;
  const kind = points[0]?.kind ?? 'picture';
  if (kind === 'reading') return null;                       // counted apart: readingBehindButton()
  if (shows.picture || shows.onCard.length) {
    // Something is on the card. A picture document still behind a button is a fault of its own.
    return pictureDocs.length ? { fault: 'button', kind, why: 'picture document behind a button', points } : null;
  }
  if (shows.behindButton.length) return { fault: 'button', kind, why: points[0]?.rule ?? 'picture document behind a button', points };
  if (shows.recording) return null;
  return { fault: 'nothing', kind, why: points[0].rule, points };
}

/** Reading material the words point at by place that sits behind a button (measured, listed apart from pictures). */
export function readingBehindButton(card) {
  const shows = showsBeforeAnswer(card);
  if (shows.printedQuestion || shows.onCard.length) return false;
  const points = pointsAt(card);
  return points.length > 0 && points[0].kind === 'reading' && shows.behindButton.length > 0;
}
