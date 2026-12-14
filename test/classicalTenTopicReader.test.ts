import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/classical-studies/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/classical-studies/ordinary';
import { isPointCard } from '../types/markBank';

const hasPyMuPDF = (() => {
  try {
    execFileSync('python3', ['-c', 'import pymupdf'], { stdio: 'ignore' });
    return true;
  } catch { return false; }
})();
const hasSources = hasPyMuPDF && [
  'schemes/2018-hl.pdf', 'schemes/2018-ol.pdf', 'schemes/2017-hl.pdf',
  'papers/2017-hl-000-paper.pdf', 'papers/2017-hl-004-paper.pdf',
  'papers/2017-ol-000-paper.pdf',
].every(path => existsSync(`examiner-reports/classical-studies/${path}`));

describe('Classical Studies ten-topic reader', () => {
  it('keeps needed context without appending unrelated earlier questions', () => {
    const relief = ORDINARY.find(c => c.id === 'clas-2019-ol-t8iid');
    const shrine = HIGHER.find(c => c.id === 'clas-2020-hl-t2iib');
    const arch = HIGHER.find(c => c.id === 'clas-2020-hl-t10ivb');
    if (!relief || !shrine || !arch) throw new Error('Missing context-reviewed cards');
    expect(relief.stem).toBe('Photograph C on Paper X shows a votive relief.');
    expect(shrine.stem).toContain('shrine of Zeus Ammon at Siwah in Egypt');
    expect(arch.stem).toContain('Photograph K');
    expect(arch.stem).not.toContain('Photograph J');
    expect(arch.stem).not.toContain('(a)');
  });

  it('keeps printed answer marks and the unequal relief split claimable', () => {
    const key = HIGHER.find(c => c.id === 'clas-2019-hl-t10ia');
    const relief = ORDINARY.find(c => c.id === 'clas-2019-ol-t10ib');
    if (!key || !relief || !isPointCard(key) || !isPointCard(relief)) throw new Error('Missing reviewed cards');
    expect(key.tariffModel.kind).toBe('fixed');
    expect(key.rows.map(row => row.marks)).toEqual([3, 3, 3, 3, 3]);
    expect(relief.tariffModel).toEqual({ kind: 'orderedSplit', notation: '8 + 7' });
    expect(relief.rows.map(row => row.marks)).toEqual([null, null]);
  });

  it.skipIf(!hasSources)('keeps source boundaries and the punctuation actually printed in the PDFs', () => {
    const result = execFileSync('python3', ['-c', String.raw`
import re, sys, pymupdf
sys.path.insert(0, 'scripts/markbank/authoring')
from clt_scheme import CltScheme
from clt_all import clean_question
from cl_paper import ClPaper
from clt_photos import photographs, booklet
schemes = {(y,l): CltScheme(y,l) for y,l in [(2018,'hl'),(2018,'ol'),(2017,'hl')]}
for y,l,t,p,expected in [
    (2018,'hl','Topic 2(ii)','a','pro-Persian'),
    (2018,'hl','Topic 8(i)','c','explained.'),
    (2018,'hl','Topic 8(ii)','b','b, parodoi'),
    (2018,'ol','Topic 5(i)','b','great things.'),
    (2017,'hl','Topic 10(i)','a','aa, is the decumanus;')]:
    unit = schemes[y,l].units[t,None,p,None]
    assert expected in ' '.join(text for _,text in unit.blocks), (y,l,t,p)
assert 'Philemon , Myself' in str([u.blocks for u in schemes[2018,'hl'].units.values()])
last = schemes[2017,'hl'].units['Topic 10(iv)',None,'d',None]
assert last.pages == [33] and 'Appendix' not in str(last.blocks)
question = next(a for a in ClPaper(2017,'hl').asks() if a.key[0] == 'Topic 9(iv)')
assert clean_question(question.text).endswith('character and philosophy?')
question = next(a for a in ClPaper(2017,'ol').asks() if a.key[0] == 'Topic 9(iv)' and a.key[2] == 'b')
assert clean_question(question.text).endswith('Give reasons for your answer.')
doc = pymupdf.open(booklet(2017,'hl'))
cuts = photographs(2017,'hl')
for letter in ['I','B','H']:
    number, box = cuts[letter]
    page = doc[number-1]
    rect = pymupdf.Rect([v*(page.rect.width if i%2 == 0 else page.rect.height) for i,v in enumerate(box)])
    assert re.sub(r'\s+', '', page.get_text(clip=rect)) == letter+'.', letter
print('source regressions passed')
`], { encoding: 'utf8' });
    expect(result.trim()).toBe('source regressions passed');
  });
});
