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
  'papers/2017-ol-000-paper.pdf', 'schemes/2015-hl.pdf', 'schemes/2015-ol.pdf',
  'schemes/2014-ol.pdf', 'schemes/2013-hl.pdf',
  'papers/2010-hl-004-paper.pdf', 'schemes/2011-hl.pdf',
].every(path => existsSync(`examiner-reports/classical-studies/${path}`));

describe('Classical Studies ten-topic reader', () => {
  it.skipIf(!hasPyMuPDF || !['2010-ol', '2013-hl'].every(
    sitting => existsSync(`examiner-reports/classical-studies/schemes/${sitting}.pdf`),
  ))('reads distinct named source totals without counting one component twice', () => {
    const result = execFileSync('python3', ['-c', String.raw`
import sys
sys.path.insert(0, 'scripts/markbank/authoring')
from clt_all import Sitting, join_atoms
for year,level,topic,part in [(2010,'ol','Topic 3(iv)',None),(2013,'hl','Topic 1(iv)','a')]:
    s = Sitting(year,level)
    ask = next(a for a in s.P.asks() if a.key == (topic,None,part,None))
    unit = s.S.units[ask.key]
    components = ([{'source': text, 'marks':20} for kind,text in unit.blocks if kind == 'para']
                  if year == 2013 else [{'source':text, 'marks':marks} for text,marks in
                    [('As a lover: 25 marks',25),('as a friend: 15 marks',15),('as a brother: 10 marks.',10)]])
    label = topic + (' (a)' if part else '')
    s.ledger.setdefault('units',{})[label] = {'schemeTotalComponents':components, 'reference':True,
        'why':'Distinct printed named totals sum to the paper award.'}
    draft = s._draft(ask,[ask])
    assert not s.flags and draft['schemeTotal'] == ask.marks
    assert draft['total'] == (40 if year == 2013 else 50)
    assert draft['shape'] == 'reference', 'a named discussion total is not a factual checkbox'
    if year == 2013:
        assert join_atoms(draft['atoms']).count('Two points (10+10)') == 2
    s.flags = []
    s.ledger['units'][label]['schemeTotalComponents'] = [components[0],components[0]]
    s._draft(ask,[ask])
    assert any(flag[0] == 'ledger-total' for flag in s.flags), 'a duplicated component must never supply a whole-question total'
print('named source totals passed')
`], { encoding: 'utf8' });
    expect(result.trim()).toBe('named source totals passed');
  });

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

  it('lets students claim the printed material points and the factual definition', () => {
    const materials = HIGHER.find(c => c.id === 'clas-2020-hl-t8iic');
    const hermae = HIGHER.find(c => c.id === 'clas-2019-hl-t1iiia');
    if (!materials || !hermae || !isPointCard(materials) || !isPointCard(hermae)) throw new Error('Missing factual cards');
    expect(materials.tariffModel.kind).toBe('fixed');
    expect(materials.rows[0].group).toMatchObject({ claimMax: 2, perOption: 5 });
    expect(materials.rows[0].group?.options).toHaveLength(5);
    expect(hermae.tariffModel.kind).toBe('fixed');
    expect(hermae.rows.map(row => row.marks)).toEqual([10]);
    expect(hermae.rows[0].verbatim).toContain('columns with a bust of the god Hermes');
  });

  it('assesses the complete response using its printed allocations without pricing examples', () => {
    const comparison = HIGHER.find(c => c.id === 'clas-2020-hl-t1iii');
    const account = ORDINARY.find(c => c.id === 'clas-2019-ol-t1iia');
    if (!comparison || !account || !isPointCard(comparison) || !isPointCard(account)) throw new Error('Missing allocation cards');
    expect(comparison.tariffModel.kind).toBe('fixed');
    expect(comparison.rows).toHaveLength(1);
    expect(comparison.rows[0].publishedAllocations).toBe(true);
    expect(comparison.rows[0].parts?.map(part => part.marks)).toEqual([10, 10, 10, 10, 10]);
    expect(comparison.rows[0].verbatim).toMatch(/A range of similarities and\/or differences\. \(10, 10, 10, 10, 10\.\) \(50\)$/);
    expect(account.rows[0].parts?.map(part => part.marks)).toEqual([12, 12, 11]);
    expect(account.rows[0].permittedMarks).toEqual(Array.from({ length: 36 }, (_, i) => i));
  });

  it('keeps printed scoring contradictions visible and unscored', () => {
    for (const id of ['clas-2020-hl-t3iiia', 'clas-2019-hl-t9iib', 'clas-2019-hl-t9iiia', 'clas-2019-ol-t4iva', 'clas-2019-ol-t8iid']) {
      const card = [...HIGHER, ...ORDINARY].find(c => c.id === id);
      if (!card || !isPointCard(card)) throw new Error(`Missing source-conflict card ${id}`);
      expect(card.tariffModel.kind).toBe('questionTotal');
      expect(card.rows[0].contextNote).toMatch(/^Unscored practice:/);
      expect(card.rows.every(row => row.marks === null && !row.publishedAllocations)).toBe(true);
    }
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
scheme15 = CltScheme(2015, 'hl')
assert not any('‟' in str(u.blocks) for u in scheme15.units.values())
assert any('Cleon’s' in str(u.blocks) for u in scheme15.units.values())
assert scheme15.units['Topic 3(i)',None,'a',None].guide_text == '(Impression ex. 20 marks)'
assert CltScheme(2015,'ol').units['Topic 8(iii)',None,'c',None].paragraphs == ['Phidias']
assert CltScheme(2013,'hl').units['Topic 3(ii)',None,None,None].guide_text.startswith('(17+ 17+16)')
last14 = CltScheme(2014,'ol').units['Topic 10(iv)',None,'b',None]
assert last14.pages == [22] and '%ODQN' not in str(last14.blocks)
assert CltScheme(2011,'hl').units['Topic 8(ii)',None,'c',None].marks == 20
question = next(a for a in ClPaper(2017,'hl').asks() if a.key[0] == 'Topic 9(iv)')
assert clean_question(question.text).endswith('character and philosophy?')
question = next(a for a in ClPaper(2017,'ol').asks() if a.key[0] == 'Topic 9(iv)' and a.key[2] == 'b')
assert clean_question(question.text).endswith('Give reasons for your answer.')
doc = pymupdf.open(booklet(2017,'hl'))
cuts = photographs(2017,'hl')
for letter in ['I','J','B','H']:
    number, box = cuts[letter]
    page = doc[number-1]
    rect = pymupdf.Rect([v*(page.rect.width if i%2 == 0 else page.rect.height) for i,v in enumerate(box)])
    assert re.sub(r'\s+', '', page.get_text(clip=rect)) == letter+'.', letter
    if letter == 'J':
        assert rect.height > 300, 'the neighbouring portrait must not clip J to its label'
doc10 = pymupdf.open(booklet(2010,'hl'))
number, box = photographs(2010,'hl')['E']
assert number == 3 and box[3] > 0.94, 'bold map keys must not clip the plan'
page = doc10[number-1]
rect = pymupdf.Rect([v*(page.rect.width if i%2 == 0 else page.rect.height) for i,v in enumerate(box)])
for info in page.get_image_info():
    image = pymupdf.Rect(info['bbox'])
    if image.y0 > 450:
        assert rect.contains(image), 'both placed strips of the plan must be included'
print('source regressions passed')
`], { encoding: 'utf8' });
    expect(result.trim()).toBe('source regressions passed');
  });

  it.skipIf(!hasPyMuPDF || !['2012-ol', '2012-hl', '2016-ol'].every(
    sitting => existsSync(`examiner-reports/classical-studies/schemes/${sitting}.pdf`),
  ))('preserves explicit partial credit and a total shared across printed parts', () => {
    const result = execFileSync('python3', ['-c', String.raw`
import sys
sys.path.insert(0, 'scripts/markbank/authoring')
from clt_all import Sitting
from clt_scheme import CltScheme
s = Sitting(2012, 'ol')
s.ledger.setdefault('units', {})['Topic 8(ii) (b)'] = {
    'anyN': {'claimMax': 1, 'perOption': 10, 'options': ['Early Archaic.', 'Archaic.'],
             'optionMarks': [10, 7], 'optionOf': [None, 0]},
    'why': 'The scheme explicitly awards Early Archaic10 and Archaic7.'}
card = next(c for c in s.cards() if c['id'] == 'clas-2012-ol-t8iib')
assert card['totalMarks'] == 10
assert card['rows'][0]['group']['optionMarks'] == [10, 7]
assert card['rows'][0]['group']['optionOf'] == [None, 0]
assert not [f for f in s.flags if f[1] == 'Topic 8(ii) (b)']
s = Sitting(2016, 'ol')
s.ledger['opens'] = {'Topic 3(iii) (b)': 'Friend:', 'Topic 3(iii) (c)': 'Brother:'}
s.S = CltScheme(2016, 'ol', opens=s.ledger['opens'])
s.ledger['paperTotalAllocations'] = {'Topic 3(iii)': {
    'total': 50, 'parts': {'a': 17, 'b': 17, 'c': 16},
    'schemeMarkLines': {'a': 'One developed point. (17 marks)',
                        'b': 'One developed point. (17 marks)',
                        'c': 'One developed point. (16 marks)'},
    'why': 'Paper p3 gives50 together; scheme p9 prices17/17/16.'}}
cards = [c for c in s.cards() if c['section'] == 'Topic 3(iii)']
assert [c['totalMarks'] for c in cards] == [17, 17, 16]
assert all('50 marks across parts' in c['rows'][0]['contextNote'] for c in cards)
assert not [f for f in s.flags if f[1].startswith('Topic 3(iii)')]
print('printed allocation regressions passed')
`], { encoding: 'utf8' });
    expect(result.trim()).toBe('printed allocation regressions passed');
  });
});
