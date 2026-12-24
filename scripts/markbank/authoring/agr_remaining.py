"""Printed tasks with no model answer, no scheme, or a spatial answer."""
import itertools
import re
from pathlib import Path

from agr_paper import _clean
from agr_topics import topic_for

# Runs of priced segments in print order. Keep the two pages of 2011 B(i)
# together. The 2010 composition instead has prices above each word.
def segments(s, rows):
    groups = []
    for dotted, group in itertools.groupby(range(len(rows)),
            lambda i: bool(re.search(r'[.…]{3}', rows[i][1]))):
        if dotted:
            groups.append(list(group))
    if (s.year, s.level) == (2010, 'hl'):
        groups.insert(0, list(range(8, 22)))
    if s.year == 2011:
        groups[6].extend(groups.pop(7))
    if s.year == 2014:
        assert groups.pop() == [205]  # ellipsis in a later answer
    assert len(groups) == (7 if s.level == 'hl' else 5)
    return groups


def region(s, rows, indices):
    result = []
    for pg, group in itertools.groupby(indices, lambda i: rows[i][0]):
        ids = list(group)
        h = s._doc[pg-1].rect.height
        top = s.regions[ids[0]][0]
        bottom = s.regions[ids[-1]][1]
        result.append(dict(p=pg, r=[.045, round((top-1)/h, 6), .96, round((bottom+1)/h, 6)]))
    return result


def guidance_reader(c, s, regions):
    c['additionalSourceMaterials'] = [dict(
        kind='marking-scheme', documentKind='scheme', displayInline=False,
        label='ORIGINAL MARKING GUIDANCE', title=c['questionRef'],
        pages=sorted({r['p'] for r in regions}), regions=regions,
        sourceFileid=Path(s.path).resolve().stem,
        attribution=f"SEC Ancient Greek {s.year} {c['level'].title()} Level marking scheme — © State Examinations Commission.",
        presentationNote='The original allocation and guidance for this question only.')]


def translation(c, a, s, rows, group):
    # The 2019 scans have an OCR layer in Latin letters. Never display it.
    # Fractional prices cannot be represented by the whole-mark unit panel.
    if s.year == 2019 or (a.q == 1 and s.level == 'hl' and
            any(re.search(r'½|\.5$', rows[i][1]) for i in group)):
        guidance_reader(c, s, region(s, rows, group))
        return
    units = []
    for i in group:
        m = re.fullmatch(r'(.+?)\s*(\d+)', rows[i][1])
        assert m, rows[i]
        units.append(dict(id=f'u-{len(units)+1}', text=m[1], marks=int(m[2])))
    # 2015 HL scheme p.4 prints a detached subscript after gamma-rho.
    # Use the spacing ypogegrammeni for this standalone SPIonic bar.
    if c['id'] == 'agr-2015-hl-b-q2-i':
        for unit in units:
            unit['text'] = unit['text'].replace('σοῦ γὰρ ͅ', 'σοῦ γὰρ ͺ')
    assert sum(u['marks'] for u in units) == c['totalMarks'], c['id']
    pages = {rows[i][0] for i in group}
    rule = [rows[group[0]-1][1]]
    if s.level == 'hl' and a.q == 1:
        rule = [t[t.index('Apply'):] for p,t in rows if 'Apply Positive' in t]
    if s.level == 'hl' and a.q == 2 and s.year >= 2022:
        i = next(i for i,(_,t) in enumerate(rows) if 'Each mark allocation' in t)
        end = next(j for j in range(i,len(rows)) if 'wider unit' in rows[j][1])
        rule = re.split(r'\s*-\s*(?=Full marks|Partial marks)', ' '.join(t for _,t in rows[i:end+1]).lstrip('- '))
    c.pop('rows')
    c.pop('tariffModel')
    c['kind'] = 'rubric'
    c['rubric'] = dict(system='translation', units=units, schemePages=sorted(pages),
                       schemeGuidance=rule, sourceLanguage='en' if a.kind.endswith('greek') else 'grc',
                       markingGuideNote='The scheme prints no model translation.')


def complete_sitting(p, s, asks, year, level):
    from agr_all import _no_scheme_card, _Parent, question_ref, _route_text
    if (year,level) == (2022,'ol'):
        return {}  # already released
    result = {}
    if s:
        rows = s._rows()
        groups = iter(segments(s, rows))
    for a in asks:
        trans = a.kind.startswith('translate')
        scan = year in (2010,2011) and level == 'hl' and a.key == ('B',3,'e','ii')
        if s and not (trans or scan or (level == 'ol' and year in (2019,2023))):
            continue
        key = a.key
        if not s and level == 'hl' and a.q == 4 and a.letter:
            result[key] = None
            if a.letter != 'a':
                continue
            kids = [k for k in asks if k.q == 4 and k.roman == a.roman]
            a = _Parent(None,4,a.roman,None,kids,a)
        if a.kind == 'translate-into-greek':
            a.marks = p.question_marks[1]
        if (year,level,key) == (2016,"hl",("A",2,None,"i")):
            a.marks = int(re.search(r"\((90)\)",rows[55][1]).group(1))
        assert a.marks, (year,level,key,a.text[:55])
        cards = []
        _no_scheme_card(p,a,year,level,cards)
        c = cards[0]
        result[key] = c
        c['questionText'] = re.sub(r'\s+OR\s*$', '', a.text)
        if (year, level, key) == (2016, 'hl', ('A', 2, None, 'i')):
            c['questionText'] = c['questionText'].replace('HERODOTUS (90 ', 'HERODOTUS ')
        if (year, level, key) == (2023, 'ol', (None, 3, None, 'viii')):
            c['questionText'], credit = a.text.split(' 1 2 3 1: ')
            assert 'http' in credit
            c['sourceMaterial'] = dict(kind='source-illustration',
                label='1, 2, 3, 4', title=c['questionRef'], pages=[7],
                regions=[dict(p=7,r=[.10,.615,.91,.86])],
                attribution='SEC Ancient Greek 2023 Ordinary Level examination paper — © State Examinations Commission.',
                presentationNote='The four images printed with this question.')
        # Inspected SPIonic overlays. Preserve the spacing subscript after
        # final sigma (2010 p.3), collapse the repeated iota on omega
        # (2016 p.5), and keep the two displaced accents (2016 OL p.2).
        if c['id'] == 'agr-2010-hl-a-q2-ii':
            c['questionText'] = c['questionText'].replace('τιςͅ', 'τιςͺ')
        if c['id'] == 'agr-2016-hl-b-q3-i':
            c['questionText'] = c['questionText'].replace('νῷͅν', 'νῷν')
        if c['id'] == 'agr-2016-ol-a-q1':
            c['questionText'] = c['questionText'].replace('ῶ̀', 'ῶ`').replace('Κρο͂ισε', 'Κρο῀ισε')
        if isinstance(a,_Parent):
            c['questionRef'] = question_ref(year,level,key) + ', (b), (c)'
            c['sourceMaterial']['regions'] = [dict(p=10,r=[.10,.05,.84,.9]),dict(p=11,r=[.08,.05,.94,.52])]
        if trans:
            c.pop('sourceMaterial',None)  # passage and vocabulary are in the question
            c.pop('stem',None)
            if not a.text.lower().startswith('translate'):
                head = next(t for q,t,*_ in p._questions() if q==a.q)
                c['stem'] = _clean(head.split('[')[0])
                assert 'translate' in c['stem'].lower(), c['id']
            if a.q == (3 if level=='hl' else 2):
                c['topicId'] = topic_for(level,a.q,'literature',_route_text(p,a))
        elif a.kind=='comprehension':
            passage = p.stimulus[(a.section,a.q,None,None)]['text']
            c['stem'] = passage
            c.pop('sourceMaterial',None)
        elif a.roman=='ii' and a.letter and a.q==(3 if level=='hl' else 2):
            passage = p.stimulus[(a.section,a.q,None,'i')]['text']
            if re.search(r'passage|above|\bline\b|following.*(?:verbs|words)', a.text,re.I):
                c['stem'] = re.sub(r'^Translate[^:.-]*[:.\-]+\s*','',passage)
            if a.text.startswith('Scan the first line'):
                c['stem'] = next(t for pg,t in p._stream() if pg == a.page and c['stem'].startswith(t) and len(t)>20)
        if not s:
            c['rows'][0].pop('contextNote')
            continue
        c.pop('noScheme')
        c.pop('notes')
        row = dict(id='r-1',kind='criterion',verbatim='The scheme prints no answer for this part.',
                   marks=a.marks,unprinted=True)
        c['rows'] = [row]
        c['tariffModel'] = dict(kind='fixed')
        if trans:
            translation(c,a,s,rows,next(groups))
        elif scan:
            i = next(i for i,(_,t) in enumerate(rows) if '5 feet' in t)
            j = next(i for i,(_,t) in enumerate(rows) if 'Iambic Trimeter' in t)
            guidance_reader(c,s,region(s,rows,[i])+region(s,rows,list(range(j-(1 if year==2010 else 2),j+1))))
            c['tariffModel'] = dict(kind='questionTotal')
            c['rows'] = [dict(id='scan',kind='point',marks=None,verbatim='Iambic Trimeter.',
                              contextNote=rows[i][1])]
        else:
            entry = s.entries()[key]
            assert entry.marks == a.marks, (c['id'],entry,a.marks)
            if entry.note:
                row['contextNote'] = entry.note
    if s:
        assert not list(groups)
    return result
