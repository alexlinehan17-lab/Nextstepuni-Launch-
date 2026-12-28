/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Some Irish scheme lines carry both answers at once, others only name
 * the award or show a rejected answer. The ordinary parser cannot infer
 * that distinction from a number. Match the reviewed criterion, preserving
 * both the individual question and its copy in the multi-part card.
 */
import type { IrishAnswerPart, IrishCriterion } from '../../../../types/markBank';

export const printedAwards: Record<string, Record<string, string>> = {
  "irish-2010-hl-listening-a-f1": {"q3a":"reference","q3b":"reference"},
  "irish-2010-hl-listening-a-f2": {"q2a":"reference","q3a":"reference"},
  "irish-2010-hl-listening-a-f3": {"q3a":"reference"},
  "irish-2010-hl-listening-b-c1-second": {"q1":"reference"},
  "irish-2010-hl-listening-b-c3-first": {"q1b":"reference"},
  "irish-2010-hl-listening-c-p2": {"q3b":"reference"},
  "irish-2010-hl-p2-history-4": {"eolas":"history"},
  "irish-2011-hl-p1-reading-a-q2": {"a-eolas":"reference"},
  "irish-2011-hl-p1-reading-a-q2-a": {"a-eolas":"reference"},
  "irish-2011-hl-p1-reading-a-q3": {"a-eolas":"reference"},
  "irish-2011-hl-p1-reading-a-q3-a": {"a-eolas":"reference"},
  "irish-2011-hl-p1-reading-b-q5": {"a-eolas":"reference"},
  "irish-2011-hl-p1-reading-b-q5-a": {"a-eolas":"reference"},
  "irish-2011-hl-p2-history-4": {"eolas":"history"},
  "irish-2012-hl-p1-listening-a-f1": {"q1a":"reference","q2":"reference","q3":"reference"},
  "irish-2012-hl-p1-listening-a-f2": {"q1":"reference","q2a":"reference","q2b":"reference","q4":"reference"},
  "irish-2012-hl-p1-listening-b-c1-first": {"q3":"reference"},
  "irish-2012-hl-p1-listening-b-c1-second": {"q1":"reference","q2":"reference","q3b":"reference"},
  "irish-2012-hl-p1-listening-b-c2-first": {"q1a":"reference","q1b":"reference"},
  "irish-2012-hl-p1-listening-b-c2-second": {"q1":"reference","q2":"reference"},
  "irish-2012-hl-p1-listening-c-p1": {"q1":"reference","q2":"reference"},
  "irish-2012-hl-p1-listening-c-p2": {"q1":"reference","q2":"reference","q3a":"reference"},
  "irish-2012-hl-p2-reading-a-q1": {"a":"reference"},
  "irish-2012-hl-p2-reading-a-q1-a": {"a":"reference"},
  "irish-2012-hl-p2-reading-a-q2": {"a":"reference"},
  "irish-2012-hl-p2-reading-a-q2-a": {"a":"reference"},
  "irish-2013-hl-p1-listening-a-f2": {"q1":"reference","q2a":"reference","q2b":"reference","q3":"reference"},
  "irish-2013-hl-p1-listening-b-c1-first": {"q1":"reference"},
  "irish-2013-hl-p1-listening-b-c2-second": {"q1":"reference","q2":"reference"},
  "irish-2013-hl-p1-listening-c-p1": {"q1":"reference","q3a":"reference"},
  "irish-2013-hl-p1-listening-c-p2": {"q2":"reference"},
  "irish-2013-hl-p2-literature-4-f": {"eolas-i":"scale-r2","eolas-ii":"scale-r1"},
  "irish-2013-hl-p2-poetry-3a": {"eolas-i":"scale-r1"},
  "irish-2013-hl-p2-poetry-3b": {"eolas-i":"scale-r2"},
  "irish-2013-hl-p2-reading-a-q3": {"a":"incomplete"},
  "irish-2013-hl-p2-reading-a-q3-a": {"a":"incomplete"},
  "irish-2013-ol-p2-reading-a-q5": {"a":"kennedy"},
  "irish-2013-ol-p2-reading-a-q5-a": {"a":"kennedy"},
  "irish-2014-hl-p1-listening-a-f2": {"q3":"reference"},
  "irish-2014-hl-p1-listening-b-c1-second": {"q2":"reference"},
  "irish-2014-hl-p1-listening-b-c2-second": {"q2":"reference","q3":"reference"},
  "irish-2014-hl-p1-listening-c-p1": {"q2":"reference"},
  "irish-2014-hl-p1-listening-c-p2": {"q3":"reference"},
  "irish-2014-hl-p2-literature-4-f": {"eolas-i":"scale-r2","eolas-ii":"scale-r1"},
  "irish-2014-hl-p2-poetry-3a": {"eolas-i":"scale-r1"},
  "irish-2014-hl-p2-poetry-3b": {"eolas-i":"scale-r2"},
  "irish-2014-hl-p2-reading-a-q2": {"a":"reference"},
  "irish-2014-hl-p2-reading-a-q2-a": {"a":"reference"},
  "irish-2014-hl-p2-reading-a-q3": {"bii":"reference"},
  "irish-2014-hl-p2-reading-a-q3-bii": {"bii":"reference"},
  "irish-2014-hl-p2-reading-a-q5": {"a":"reference"},
  "irish-2014-hl-p2-reading-a-q5-a": {"a":"reference"},
  "irish-2014-hl-p2-reading-b-q1": {"a":"debs"},
  "irish-2014-hl-p2-reading-b-q1-a": {"a":"debs"},
  "irish-2014-hl-p2-reading-b-q4": {"a":"reference"},
  "irish-2014-hl-p2-reading-b-q4-a": {"a":"reference"},
  "irish-2014-ol-p2-reading-a-q1": {"a":"reference"},
  "irish-2014-ol-p2-reading-a-q1-a": {"a":"reference"},
  "irish-2014-ol-p2-reading-a-q4": {"a":"reference"},
  "irish-2014-ol-p2-reading-a-q4-a": {"a":"reference"},
  "irish-2014-ol-p2-reading-b-q2": {"a":"reference"},
  "irish-2014-ol-p2-reading-b-q2-a": {"a":"reference"},
  "irish-2014-ol-p2-reading-b-q4": {"b":"reference"},
  "irish-2014-ol-p2-reading-b-q4-b": {"b":"reference"},
  "irish-2014-ol-p2-reading-b-q5": {"b":"reference"},
  "irish-2014-ol-p2-reading-b-q5-b": {"b":"reference"},
  "irish-2015-hl-p1-listening-a-f1": {"q1b":"reference"},
  "irish-2015-hl-p1-listening-b-c1-second": {"q1":"reference"},
  "irish-2015-hl-p1-listening-b-c2-first": {"q2":"reference"},
  "irish-2015-hl-p1-listening-c-p1": {"q2":"reference"},
  "irish-2015-hl-p1-listening-c-p2": {"q3":"reference"},
  "irish-2015-hl-p2-literature-4-f": {"eolas-i":"scale-r2","eolas-ii":"scale-r1"},
  "irish-2015-hl-p2-poetry-3a": {"eolas-i":"scale-r1"},
  "irish-2015-hl-p2-poetry-3b": {"eolas-i":"scale-r2"},
  "irish-2015-hl-p2-reading-a-q1": {"a":"bundle"},
  "irish-2015-hl-p2-reading-a-q1-a": {"a":"bundle"},
  "irish-2015-hl-p2-reading-a-q2": {"a":"bundle"},
  "irish-2015-hl-p2-reading-a-q2-a": {"a":"bundle"},
  "irish-2015-hl-p2-reading-a-q5": {"a":"bundle"},
  "irish-2015-hl-p2-reading-a-q5-a": {"a":"bundle"},
  "irish-2015-hl-p2-reading-b-q2": {"bii":"reference"},
  "irish-2015-hl-p2-reading-b-q2-bii": {"bii":"reference"},
  "irish-2015-hl-p2-reading-b-q3": {"bii":"reference"},
  "irish-2015-hl-p2-reading-b-q3-bii": {"bii":"reference"},
  "irish-2015-hl-p2-reading-b-q4": {"bi":"reference"},
  "irish-2015-hl-p2-reading-b-q4-bi": {"bi":"reference"},
  "irish-2015-hl-p2-reading-b-q5": {"bii":"reference"},
  "irish-2015-hl-p2-reading-b-q5-bii": {"bii":"reference"},
  "irish-2016-hl-p2-literature-4-f": {"eolas-i":"scale-r1"},
  "irish-2016-hl-p2-poetry-3a": {"eolas-i":"scale-r2","eolas-iii":"scale-r2"},
  "irish-2016-hl-p2-poetry-3b": {"eolas-i":"scale-r2","eolas-iii":"scale-r2"},
  "irish-2016-ol-p1-listening-a-f1": {"g3":"reference"},
  "irish-2016-ol-p2-reading-a-q1": {"a":"reference"},
  "irish-2016-ol-p2-reading-a-q1-a": {"a":"reference"},
  "irish-2016-ol-p2-reading-a-q3": {"a":"counties","b":"bundle"},
  "irish-2016-ol-p2-reading-a-q3-a": {"a":"counties"},
  "irish-2016-ol-p2-reading-a-q3-b": {"b":"bundle"},
  "irish-2016-ol-p2-reading-b-q1": {"a":"bundle"},
  "irish-2016-ol-p2-reading-b-q1-a": {"a":"bundle"},
  "irish-2017-hl-p2-literature-4-f": {"eolas-i":"scale-r2","eolas-iii":"scale-r1"},
  "irish-2017-hl-p2-poetry-3a": {"eolas-i":"scale-r1"},
  "irish-2017-hl-p2-poetry-3b": {"eolas-i":"scale-r2"},
  "irish-2017-hl-p2-prose-2a": {"eolas":"scale-r1"},
  "irish-2017-hl-p2-prose-2b": {"eolas":"scale-r1"},
  "irish-2017-ol-p2-reading-b-q2": {"a":"bundle"},
  "irish-2017-ol-p2-reading-b-q2-a": {"a":"bundle"},
  "irish-2017-ol-p2-reading-b-q3": {"b":"bundle"},
  "irish-2017-ol-p2-reading-b-q3-b": {"b":"bundle"},
  "irish-2017-ol-p2-reading-b-q4": {"a":"bundle","b":"festivals"},
  "irish-2017-ol-p2-reading-b-q4-a": {"a":"bundle"},
  "irish-2017-ol-p2-reading-b-q4-b": {"b":"festivals"},
  "irish-2017-ol-p2-reading-b-q5": {"b":"bundle"},
  "irish-2017-ol-p2-reading-b-q5-b": {"b":"bundle"},
  "irish-2018-hl-p2-reading-b-q1": {"bii":"reference","a":"definition"},
  "irish-2018-hl-p2-reading-b-q1-a": {"a":"definition"},
  "irish-2018-hl-p2-reading-b-q1-bii": {"bii":"reference"},
  "irish-2019-hl-p2-reading-b-q5": {"a":"bundle"},
  "irish-2019-hl-p2-reading-b-q5-a": {"a":"bundle"},
  "irish-2019-ol-p2-reading-a-q1": {"a":"powers"},
  "irish-2019-ol-p2-reading-a-q1-a": {"a":"powers"},
  "irish-2019-ol-p2-reading-a-q3": {"a":"bundle"},
  "irish-2019-ol-p2-reading-a-q3-a": {"a":"bundle"},
  "irish-2019-ol-p2-reading-a-q4": {"a":"bundle"},
  "irish-2019-ol-p2-reading-a-q4-a": {"a":"bundle"},
  "irish-2019-ol-p2-reading-b-q1": {"b":"bundle"},
  "irish-2019-ol-p2-reading-b-q1-b": {"b":"bundle"},
  "irish-2020-hl-p2-reading-a-q5": {"bii":"bundle"},
  "irish-2020-hl-p2-reading-a-q5-bii": {"bii":"bundle"},
  "irish-2020-hl-p2-reading-b-q5": {"bii":"bundle"},
  "irish-2020-hl-p2-reading-b-q5-bii": {"bii":"bundle"},
  "irish-2020-ol-p2-reading-a-q2": {"b":"bundle"},
  "irish-2020-ol-p2-reading-a-q2-b": {"b":"bundle"},
  "irish-2021-hl-p2-reading-a-q2": {"bii":"twoSingles"},
  "irish-2021-hl-p2-reading-a-q2-bii": {"bii":"twoSingles"},
  "irish-2021-hl-p2-reading-b-q2": {"bi":"bundle"},
  "irish-2021-hl-p2-reading-b-q2-bi": {"bi":"bundle"},
  "irish-2021-hl-p2-reading-b-q3": {"bi":"bundle"},
  "irish-2021-hl-p2-reading-b-q3-bi": {"bi":"bundle"},
  "irish-2021-ol-p2-reading-a-q1": {"a":"bundle"},
  "irish-2021-ol-p2-reading-a-q1-a": {"a":"bundle"},
  "irish-2021-ol-p2-reading-a-q2": {"a":"bundle"},
  "irish-2021-ol-p2-reading-a-q2-a": {"a":"bundle"},
  "irish-2022-hl-deferred-p2-poetry-3a-b": {"eolas-i":"scale-r1"},
  "irish-2022-hl-deferred-p2-reading-a-q2": {"a":"upbringing"},
  "irish-2022-hl-deferred-p2-reading-a-q2-a": {"a":"upbringing"},
  "irish-2022-hl-p2-literature-4-f": {"eolas-ii":"scale-r1"},
  "irish-2022-hl-p2-poetry-3b-a": {"eolas-ii":"scale-r1"},
  "irish-2022-hl-p2-reading-b-q5": {"bi":"twoSingles","bii":"twoSingles"},
  "irish-2022-hl-p2-reading-b-q5-bi": {"bi":"twoSingles"},
  "irish-2022-hl-p2-reading-b-q5-bii": {"bii":"twoSingles"},
  "irish-2022-ol-deferred-p2-reading-a-q5": {"a":"bundle"},
  "irish-2022-ol-deferred-p2-reading-a-q5-a": {"a":"bundle"},
  "irish-2023-ol-deferred-p1-listening-b-c2": {"m2-q1":"term"},
  "irish-2024-hl-deferred-p2-poetry-3a-a": {"eolas-i":"scale-r1"},
  "irish-2024-hl-p2-poetry-3a-b": {"eolas-ii":"scale-r1"},
  "irish-2024-hl-p2-reading-a-q3": {"a":"bundle"},
  "irish-2024-hl-p2-reading-a-q3-a": {"a":"bundle"},
  "irish-2024-hl-p2-reading-b-q4": {"bi":"bundle"},
  "irish-2024-hl-p2-reading-b-q4-bi": {"bi":"bundle"},
  "irish-2024-ol-deferred-p2-reading-b-q3": {"a":"bundle"},
  "irish-2024-ol-deferred-p2-reading-b-q3-a": {"a":"bundle"},
  "irish-2024-ol-p2-reading-a-q1": {"b":"bundle"},
  "irish-2024-ol-p2-reading-a-q1-b": {"b":"bundle"},
  "irish-2024-ol-p2-reading-b-q1": {"b":"fashion"},
  "irish-2024-ol-p2-reading-b-q1-b": {"b":"fashion"},
  "irish-2025-hl-deferred-p2-prose-2a-a": {"eolas":"scale-r1"},
  "irish-2025-hl-deferred-p2-prose-2a-b": {"eolas":"scale-r1"},
  "irish-2025-hl-deferred-p2-reading-a-q3": {"a":"bundle","bi":"bundle"},
  "irish-2025-hl-deferred-p2-reading-a-q3-a": {"a":"bundle"},
  "irish-2025-hl-deferred-p2-reading-a-q3-bi": {"bi":"bundle"},
  "irish-2025-hl-p2-reading-a-q5": {"bi":"bundle"},
  "irish-2025-hl-p2-reading-a-q5-bi": {"bi":"bundle"},
  "irish-2025-hl-p2-reading-b-q2": {"bi":"bundle"},
  "irish-2025-hl-p2-reading-b-q2-bi": {"bi":"bundle"},
  "irish-2025-ol-deferred-p2-reading-a-q1": {"a":"meeting"},
  "irish-2025-ol-deferred-p2-reading-a-q1-a": {"a":"meeting"},
  "irish-2026-hl-p2-reading-b-q2": {"bi":"bundle"},
  "irish-2026-hl-p2-reading-b-q2-bi": {"bi":"bundle"}
};

function wholeAnswers(part: IrishAnswerPart) {
  const ordinary = part.rows.filter(row => row.marks !== part.tariff);
  const ladder = part.ladder!;
  if (ordinary.length < 2) {
    // At most one single answer is printed. The alternatives must not add.
    // Where only combined answers are printed, keep the first step available.
    for (const row of part.rows) {
      if (!ordinary.length) row.steps = [0, ...ladder];
      else if (!row.marks) row.marks = ladder[0];
    }
    part.count = 1;
    delete part.ladder;
    return;
  }
  for (const row of part.rows) if (row.marks === part.tariff) row.award = 'whole';
}

export function withPrintedAwards(cardId: string, criterion: IrishCriterion): IrishCriterion {
  const review = printedAwards[cardId]?.[criterion.id];
  if (!review) return criterion;
  const source = criterion.allocation;
  if (!source || source.parts.length !== 1) throw new Error('Review Irish allocation for ' + cardId);
  const [original] = source.parts;
  const rows = original.rows.map(row => ({ ...row }));
  const part = { ...original, rows };
  const directions = [...source.directions];
  const guidance = criterion.guidance[0];
  const permitted = new Set(criterion.permittedMarks);
  const printed = (start: string, before: string) => {
    const from = guidance.indexOf(start);
    const to = guidance.indexOf(before, from + start.length);
    if (from < 0 || to < 0) throw new Error('Check printed instruction for ' + cardId);
    return guidance.slice(from, to).trim();
  };
  switch (review) {
    case 'reference':
      // A printed zero is information. A zero on a ladder, by contrast,
      // leaves the row to be priced by the number of correct answers.
      if (part.ladder) throw new Error('Check printed zero for ' + cardId);
      for (const row of rows) if (!row.marks) row.award = 'none';
      break;
    case 'bundle':
      wholeAnswers(part);
      break;
    case 'scale-r1':
    case 'scale-r2': {
      const row = rows.find(r => r.id === review.slice(6))!;
      row.steps = Array.from({ length: row.marks + 1 }, (_, i) => i);
      break;
    }
    case 'twoSingles':
      permitted.add(1);
      break;
    case 'history':
      permitted.add(12).add(13);
      break;
    case 'definition':
      // The scheme places (2 mharc) and (1 mharc) inside the definition.
      delete part.ladder;
      permitted.add(1);
      directions.splice(0, 2, printed('An chéad phointe eolais atá ceart', '•'));
      break;
    case 'debs': {
      // The end of the last bullet and the three-mark sentence share a line.
      const last = rows[2];
      const at = last.text.indexOf('Mar dhuine óg');
      if (at < 1) throw new Error('Check Debs sentence for ' + cardId);
      rows.push({ id: 'r4', text: last.text.slice(at), marks: 3, award: 'whole' });
      last.text = last.text.slice(0, at).trimEnd();
      last.marks = 0;
      break;
    }
    case 'incomplete':
      rows[3].award = 'fixed';
      break;
    case 'upbringing':
      // A full and a shortened version of the same fact cannot both count.
      for (const row of rows.slice(2, 6)) {
        row.group = 'upbringing';
        if (row.marks === 1) row.award = 'fixed';
      }
      permitted.add(1);
      break;
    case 'fashion':
      directions.unshift(printed('An chéad phíosa eolais =', '•'));
      rows.splice(0, 2);
      break;
    case 'powers':
      directions.splice(1, 2, printed('An chéad chumhacht atá ceart', '•'), printed('(2 chumhacht anseo)', '•'));
      rows.splice(1, 3);
      wholeAnswers(part);
      break;
    case 'festivals':
    case 'counties':
      // Both names or one name. These are mutually exclusive amounts.
      delete part.ladder;
      part.count = 1;
      break;
    case 'kennedy': {
      // Keep the 3 + 2 split, including the final instruction that the first
      // correct item takes 3 even when it is the second item on the page.
      const at = guidance.indexOf('Dúil mhór sa tsaoirse = 3 mharc');
      if (at < 0) throw new Error('Check Kennedy instruction for ' + cardId);
      directions.splice(0, 1, guidance.slice(at));
      delete part.count;
      part.ladder = [3, 5];
      wholeAnswers(part);
      break;
    }
    case 'meeting':
      rows[0].award = 'whole';
      rows[2].group = rows[3].group = 'westmeath';
      permitted.add(2);
      break;
    case 'term':
      permitted.add(2);
      break;
    default:
      throw new Error('Unknown Irish scheme correction for ' + cardId);
  }
  return {
    ...criterion, permittedMarks: [...permitted].sort((a, b) => a - b),
    allocation: { ...source, parts: [part], directions },
  };
}
