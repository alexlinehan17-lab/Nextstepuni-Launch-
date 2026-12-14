// Which of a part's printed lines the build's provenance check will find in the scheme's text, and how far a run
// of them can be joined into one row and still be found. Read by clt_all.py; it applies the build's own rule
// (schemeText.mjs claimMatches on the last " - " piece, as build-deck.mjs does), so a row it passes is a row the
// build keeps.
//
//   stdin:  [{ year, level, units: [[atom, ...], ...] }]      an atom is one printed line of a part
//   stdout: [[ [[start, end], ...], ... ]]                     for each unit, the runs of atoms that trace joined
//                                                              (a single atom that does not trace is [i, i + 1, false])
import { readFileSync, existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { comparableScheme, claimMatches } from '../schemeText.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..', '..');
const subject = process.argv[2] ?? 'classical-studies';
const gateClaim = (text) => String(text).split(/\s[—-]\s/).pop();
const traces = (scheme, text) => claimMatches(scheme, text) && claimMatches(scheme, gateClaim(text));

const sittings = JSON.parse(readFileSync(0, 'utf8'));
const out = sittings.map(({ year, level, units }) => {
  const file = resolve(ROOT, 'examiner-reports', subject, 'schemes', `${year}-${level}.md`);
  const scheme = comparableScheme(existsSync(file) ? readFileSync(file, 'utf8') : '');
  return units.map((atoms) => {
    const runs = [];
    let start = 0;
    while (start < atoms.length) {
      if (!traces(scheme, atoms[start])) { runs.push([start, start + 1, false]); start += 1; continue; }
      let end = start + 1;
      while (end < atoms.length && traces(scheme, atoms.slice(start, end + 1).join(' '))) end += 1;
      runs.push([start, end]);
      start = end;
    }
    return runs;
  });
});
process.stdout.write(JSON.stringify(out));
