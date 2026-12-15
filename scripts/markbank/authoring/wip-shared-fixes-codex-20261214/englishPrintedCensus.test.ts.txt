/** @license SPDX-License-Identifier: Apache-2.0 */
import { describe, expect, it } from 'vitest';
import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { CARDS as HIGHER } from '../components/MarkBank/cards/english/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/english/ordinary';
import inventory from '../scripts/markbank/authored/english-paper-inventory.json';
import printedJson from '../scripts/markbank/authored/english-printed-census.json';
import duplicatesJson from '../scripts/markbank/authored/english-printed-duplicates.json';
import reviewsJson from '../scripts/markbank/authored/english-visual-review.json';

interface PrintedPaper {
  id: string;
  file: string;
  sha256: string;
  parts: Array<[string, string, number]>;
}
const printed = printedJson as unknown as { paperCount: number; partCount: number; papers: PrintedPaper[] };
const duplicates: Record<string, { canonical: string }> = duplicatesJson.duplicates;
const cards = new Map([...HIGHER, ...ORDINARY].map(card => [card.id, card]));
const parts = new Map(printed.papers.flatMap(paper => paper.parts.map(part => [part[0], part] as const)));
const reviews = reviewsJson.papers as Array<{
  paperId: string; paperSha256: string; visualSweepComplete: boolean;
  allTaskBoundariesSchemeChecked: boolean; independentPaperTally: { baseTasks: number };
}>;
const hasPyMuPDF = (() => {
  try {
    execFileSync('python3', ['-c', 'import fitz'], { stdio: 'ignore' });
    return true;
  } catch {
    return false;
  }
})();
const hasCorpus = inventory.papers.every(paper => existsSync(paper.questionPaper.path));
const python = (source: string) => execFileSync('python3', ['-c', source], { encoding: 'utf8' });

describe('English coverage counted from the printed papers', () => {
  it('records all 80 source papers and agrees with each independent paper review', () => {
    expect(printed.paperCount).toBe(80);
    expect(printed.papers.map(paper => paper.id)).toEqual(inventory.papers.map(paper => paper.id));
    for (const paper of printed.papers) {
      const source = inventory.papers.find(row => row.id === paper.id)!;
      const review = reviews.find(row => row.paperId === paper.id)!;
      expect([paper.file, paper.sha256], paper.id).toEqual([source.questionPaper.path, source.questionPaper.sha256]);
      expect(review.paperSha256, paper.id).toBe(paper.sha256);
      expect(review.visualSweepComplete && review.allTaskBoundariesSchemeChecked, paper.id).toBe(true);
      expect(paper.parts, paper.id).toHaveLength(review.independentPaperTally.baseTasks);
    }
    expect(printed.partCount).toBe(3160);
    expect(printed.papers.reduce((sum, paper) => sum + paper.parts.length, 0)).toBe(printed.partCount);
    expect(parts.size).toBe(printed.partCount);
  });

  it('has a live card or a declared identical printing for every printed part, with no orphan card', () => {
    expect(cards.size).toBe(3105);
    expect(Object.keys(duplicates)).toHaveLength(55);
    for (const [id, ref, marks] of parts.values()) {
      const card = cards.get(id);
      if (card) expect(card.questionRef, id).toBe(ref);
      else expect(cards.has(duplicates[id]?.canonical), id).toBe(true);
      expect(marks, id).toBeGreaterThan(0);
    }
    expect([...cards.keys()].filter(id => !parts.has(id))).toEqual([]);
    for (const [id, duplicate] of Object.entries(duplicates)) {
      expect(parts.has(id), id).toBe(true);
      expect(cards.has(id), id).toBe(false);
      expect(cards.has(duplicate.canonical), id).toBe(true);
    }
  });

  it.skipIf(!hasPyMuPDF || !hasCorpus)('re-reads every PDF and checks the committed record', () => {
    execFileSync('python3', ['scripts/markbank/authoring/english_printed.py', '--check'], {
      encoding: 'utf8', timeout: 120_000,
    });
  }, 130_000);

  it.skipIf(!hasPyMuPDF)('reports missing, changed and unreadable source files without writing a smaller record', () => {
    python(`
import contextlib, io, json, pathlib, sys, tempfile
sys.path.insert(0, 'scripts/markbank/authoring')
import english_printed as ep
with tempfile.TemporaryDirectory() as folder:
    root = pathlib.Path(folder)
    ep.ROOT = folder
    inventory = root.joinpath(*ep.INVENTORY)
    inventory.parent.mkdir(parents=True)
    source = {'path': 'paper.pdf', 'sha256': '0' * 64}
    row = {'id': 'english-2026-hl-p1', 'year': 2026, 'level': 'higher', 'paper': 1, 'questionPaper': source}
    def save():
        inventory.write_text(json.dumps({'papers': [row]}))
    def unread():
        paper, = ep.printed_papers()
        assert paper.get('error') and not paper['parts'], paper
        with contextlib.redirect_stdout(io.StringIO()):
            assert ep.main(['--write']) != 0
        assert not root.joinpath(*ep.RECORD).exists()
        return paper['error']
    save()
    assert 'not found' in unread()
    root.joinpath('paper.pdf').write_bytes(b'not a PDF')
    assert 'sha256 differs' in unread()
    source['sha256'] = ep.sha256_of(root / 'paper.pdf')
    save()
    assert 'did not read' in unread()
`);
  });

  it.skipIf(!hasPyMuPDF)('counts an identical printing only while its canonical card is live', () => {
    python(`
import sys
from unittest.mock import patch
sys.path.insert(0, 'scripts/markbank/authoring')
import reconcile as r
canonical = 'english-2017-ol-p1-t1-a-iii-b'
duplicate = 'english-2017-ol-p1-t2-a-iii-b'
ref = '2017 OL Paper 1 Text 1 QA(iii)(b)'
paper = {'year': 2017, 'level': 'ol', 'paper': 'Paper 1', 'leaves': [
    {'key': [canonical], 'label': ref},
    {'key': [duplicate], 'label': '2017 OL Paper 1 Text 2 QA(iii)(b)'}]}
census = {'mode': 'english', 'papers': [paper]}
with patch.object(r, 'shipped_cards', return_value=[(canonical, ref)]):
    result = r.reconcile_manifest('english', census)
    assert (result['covered'], result['open'], result['orphans']) == (2, 0, [])
with patch.object(r, 'shipped_cards', return_value=[]):
    result = r.reconcile_manifest('english', census)
    assert (result['covered'], result['open']) == (0, 2)
`);
  });

  it.skipIf(!hasPyMuPDF)('fails the command and refuses a baseline write while an English paper is unread', () => {
    python(`
import contextlib, io, sys
from unittest.mock import patch
sys.path.insert(0, 'scripts/markbank/authoring')
import reconcile as r
census = {'mode': 'english', 'papers': [
    {'year': 2026, 'level': 'hl', 'paper': 'Paper 1', 'leaves': [], 'error': 'paper not found'}]}
with patch.object(r, 'shipped_cards', return_value=[]):
    result = r.reconcile_manifest('english', census)
assert len(result['unreadPapers']) == 1
for options in ([], ['--baseline', 'write', '--accept-regression']):
    with (patch.object(sys, 'argv', ['reconcile.py', 'english', *options]),
          patch.object(r, 'reconcile_subject', return_value=result),
          patch.object(r, 'baseline_write') as write,
          contextlib.redirect_stdout(io.StringIO())):
        try:
            r.main()
        except SystemExit as error:
            assert error.code != 0
        else:
            raise AssertionError('unread paper passed the command')
        write.assert_not_called()
`);
  });
});
