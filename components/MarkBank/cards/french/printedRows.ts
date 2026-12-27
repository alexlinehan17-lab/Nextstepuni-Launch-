import type { FrenchAnswerRow } from '../../../../types/markBank';

/**
 * These scheme lines join a note to a different award. Identify each break
 * by its printed words, never a row number. "keep" begins the part which
 * still owns the parsed price. Keep the original answerGuide intact.
 */
interface JoinedLine {
  keep?: string;
  minus?: string[];
  deduction?: number;
  zero?: string;
  dir?: string;
}

const joined: Partial<Record<string, JoinedLine>> = {
  'fr-2010-hl-reading-a2-q1-i': {
    keep: 'Full sentence:',
    minus: ['Minus 1 Mark for excess if either of the following included: o “Un soir” o “appela Khady”'],
  },
  'fr-2010-ol-reading-a2-q8': {
    keep: 'She wakes them up at 9 a.m. / early',
    dir: 'N.B. No penalty for “ he”',
  },
  'fr-2011-hl-listening-ld-q1i': {
    zero: 'Incorrect person',
    minus: ['Incorrect limb, etc.'],
    deduction: -2,
  },
  'fr-2011-hl-listening-ld-q1ii': {
    zero: '“Professor”',
    minus: ['If incorrect subject offered'],
  },
  'fr-2011-hl-reading-a1-q3-a': {
    zero: 'Omission of « grande » / « bourgeois »',
    minus: ['Omission of « seulement » / « par mois »'],
  },
  'fr-2011-hl-reading-a2-q3-ii': {
    keep: '« étaient classés »',
    zero: 'If an incorrect verb is offered = 0 Marks. « s’était occupé » = 0 Marks.',
    minus: ['Minus 1 Mark for each extraneous element.', '« était plongée »'],
  },
  'fr-2012-hl-reading-a1-q3-ii': {
    zero: 'If incorrect verb offered with the correct one, award 0 marks. If “dirait” and “portrait” offered, award 0 marks.',
    minus: ['Minus 1 Mark for each extraneous element.'],
  },
  'fr-2013-hl-reading-a1-q2-ii': {
    keep: 'If full sentence offered',
    dir: '“ici” must be manipulated for full marks, e.g. là. If “devoir” offered, it must be in the Passé Composé or the Conditionnel.',
    minus: ['If “presque” omitted'],
  },
  'fr-2013-hl-reading-a1-q3-i': {
    keep: 'If “on part”',
    zero: 'If “on sait” or equivalent omitted where included above, award 0 Marks.',
  },
  'fr-2013-hl-reading-a1-q4-ii': {
    keep: 'If no article or preposition',
    minus: ['If “l’Hexagone” or “la France” included'],
  },
  'fr-2013-hl-reading-a1-q5-i': {
    zero: 'If an incorrect verb is offered with the correct one',
    minus: ['Minus 1 Mark for each extraneous element.'],
  },
  'fr-2013-hl-reading-a2-q1-i': {
    keep: 'If “les bouchons',
    minus: ['If “Le temps était mauvais et” or “et” included'],
  },
  'fr-2013-hl-reading-a2-q3-i': {
    zero: 'If “Jeanne” offered instead of “Mathieu”',
    minus: ['If “hier soir” included', 'If “votre” is not correctly manipulated', 'If “dans son bureau” offered'],
  },
  'fr-2013-hl-reading-a2-q3-ii': {
    keep: 'If full sentence offered',
    dir: 'Quotation marks not essential.',
  },
  'fr-2013-hl-reading-a2-q5-ii': {
    keep: 'If full sentence offered',
    dir: 'Accept le Présent / le Passé Composé / l’Infinitif.',
  },
  'fr-2015-hl-listening-ld-q1': {
    keep: '“Room-mate”',
    dir: 'Accept “bathroom” as a synonym.',
  },
  'fr-2016-hl-reading-a2-q5-i': {
    zero: 'Mia on its own',
    minus: ['Mia included with any of above'],
  },
  'fr-2017-hl-reading-a2-q3-ii': {
    keep: 'Déjà',
    dir: 'Accept present or passé composé tenses.',
  },
  'fr-2018-hl-reading-a1-q2-i': {
    keep: 'Present tense',
    dir: 'Accept any correct use of a past tense',
  },
  'fr-2021-hl-listening-lc-q2b': {
    keep: 'e.g.',
    dir: 'If the candidate offers an answer suggesting that the occupant has a right to do some other activity which does not invalidate the answer, award 1 Mark.',
  },
};

const eachExtra = /minus (?:1|one) mark (?:for )?each extraneous element/i;

/** A zero in a ladder is an unpriced response, not an explicit 0 on the paper. */
export function printedRows(
  id: string, total: number, guide: readonly string[], parsed: FrenchAnswerRow[],
  notes: string[], ladder: boolean,
): { rows: FrenchAnswerRow[]; directions: string[] } {
  const rows: FrenchAnswerRow[] = [];
  const directions: string[] = [];
  const fees: FrenchAnswerRow[] = [];
  const deduct = (text: string, amount: number, max = 1) => {
    fees.push({
      id: 'deduction-' + (fees.length + 1), text, marks: -amount,
      ...(max > 1 ? { steps: Array.from({ length: max }, (_, i) => -(i + 1)) } : {}),
    });
  };
  const zero = (text: string, part?: string) => {
    const quoted = guide.filter(line => line.includes(text))
      .map(line => line.slice(line.indexOf(text)))
      .find(line => /\b0\s*marks?\b/i.test(line));
    const note = /\b0\s*marks?\b/i.test(text) ? text : quoted;
    if (!note) return false;
    directions.push(part ? part + ' ' + note : note);
    return true;
  };

  for (const note of notes) {
    const text = note.replace(/^(?:➢|Note:)\s*/, '');
    const words = /^(.*?) N\.B\. (Deduct 1 mark for each extra word.*?\.) (One correct verb.*)$/.exec(text);
    if (eachExtra.test(text)) {
      deduct(text, 1, total);
    } else if (words) {
      // Ordinary 2011 Q4(4) puts a third verb immediately before the note.
      const [, answer, price, condition] = words;
      if (answer === '- a semblé') rows.push({ id: 'verb', text: 'a semblé', marks: 4 });
      else directions.push(answer);
      deduct(price, 1, /maximum of 3/.test(price) ? 3 : total);
      directions.push(condition);
    } else if (text.includes('maximum penalty minus 2 Marks.')) {
      // Higher 2013 A1(2)(i): two phrases, one combined cap.
      const boundary = text.indexOf('Quotation marks');
      deduct(boundary < 0 ? text : text.slice(0, boundary).trim(), 1, 2);
      if (boundary >= 0) directions.push(text.slice(boundary));
    } else if (text.includes('Penalise incorrect gender to a maximum of -1 mark.')) {
      directions.push(text.split(' Penalise')[0]);
      deduct('Penalise incorrect gender to a maximum of -1 mark.', 1);
    } else if (/^Minus 1 Mark for (?:excess if|one bus)/.test(text)
        || /, minus [12] Marks? (?:for excess\.|\(once only\)\.|in each case\.)$/i.test(text)
        || text === 'Weapon = minus 1.') {
      deduct(text, /minus 2/i.test(text) ? 2 : 1);
    } else {
      directions.push(note);
    }
  }

  const cut = joined[id];
  const anchor = cut?.minus?.[0] ?? cut?.dir ?? cut?.zero;
  const manipulation = 'N.B. Penalise attempt at manipulation by deducting 1 mark.';
  // In these three Ordinary 2011 tasks the last price is the penalty.
  const penalty = /^fr-2011-ol-reading-(?:a3-q6|a4-q[17])$/.test(id) && guide.some(line => line.endsWith(manipulation));
  if (penalty) deduct(manipulation, 1);
  for (const row of parsed) {
    if (penalty) {
      const match = /^(.*?)(?: (\d+) marks)? N\.B\. Penalise attempt at manipulation/.exec(row.text);
      rows.push({ ...row, text: match?.[1] ?? row.text, marks: Number(match?.[2] ?? total) });
    } else if (id === 'fr-2012-ol-reading-a2-q3' && row.text === 'Bike / helmet / shoes 4+') {
      // Two of the three named items, 4+4.
      ['Bike', 'helmet', 'shoes'].forEach((text, i) => rows.push({ id: 'r' + (i + 1), text, marks: 4 }));
    } else if (cut && anchor && row.text.includes(anchor) && (!cut.keep || row.text.includes(cut.keep))) {
      if (cut.dir) directions.push(cut.dir);
      if (cut.zero) zero(cut.zero, row.part);
      for (const item of cut.minus ?? []) deduct(item, -(cut.deduction ?? -1), eachExtra.test(item) ? total : 1);
      if (cut.keep) {
        const pos = row.text.indexOf(cut.keep);
        rows.push({ ...row, text: pos === 0 ? cut.keep : row.text.slice(pos) });
      }
    } else if (ladder || row.marks !== 0 || !zero(row.text, row.part)) {
      rows.push(row);
    }
  }
  return { rows: [...rows, ...fees], directions };
}
