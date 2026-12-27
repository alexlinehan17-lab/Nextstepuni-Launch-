#!/usr/bin/env python3
"""Accounting Mark Bank rows: every figure the scheme prices, lifted from the scheme PDF's own geometry.

    python3 scripts/markbank/authoring/acc_rows.py [--write]

The Accounting marking scheme prints its solution as the account itself, each figure followed by its marks
in brackets — "Purchases W2 1,126,000 [9]" — with section totals in drawn squares and theory parts as a
block of points under one "[6]". Until October 2026 the card showed the page as a crop and offered a
half-mark stepper to the task total. Alex's rule (2026-10-23): what the scheme prices is a row the student
claims with its marks on it.

For each authored task (authored.json: the scheme pages a vision audit bound to it) the pages are read as
word lines with PyMuPDF; the 2022 schemes, whose subset fonts carry no ToUnicode map, are read glyph by
glyph through glyphmap-accounting-2022.json (derived by acc_glyphs_2022.py from word evidence, never
hand-typed). A row is a bracketed mark with the figure printed before it and the words that label the
line ("Purchases W2 1,126,000", 9 marks); a mark printed on its own line takes the figure above or below it
at the same x and that line's words, or the column heading over it; a mark with no figure is a theory part
and takes the unpriced lines that follow it; a boxed section total that no mark follows prices a block of
points. Section totals (drawn squares, the question title's bracketed total, a lone bracketed sum of two or
more parts) are not rows.

A task's rows are its heading span ("(a)" … next letter, "(i)" … next roman) when those rows add up to its
total; otherwise the question's rows in reading order are shared out to its tasks in paper order, each
taking rows until its total is met. A part the scheme prices only through its section total (its span
prints no mark) takes a single flagged block row, before the greedy share can take another part's rows.
A part heading's bracketed total prices nothing when priced lines (a mark with a figure) follow it and is a
theory part's one priced line when none do; a heading glued to its title ("(b)Trading") is split; the page
number at the page's edge is not a boxed total; a part's total alone at the right margin under its block
(or on the line above its heading) prices the block; an "Alternative" solution prices nothing until the
next part; a page printed sideways is read in its own frame; the 2022 schemes' marks are "(3)" or a bare
digit beside the figure. A task whose rows cannot be made to add up, or whose figures sit in a grid the
geometry cannot label, is left as it was (the crop and the stepper) and listed in
accounting-rows-residue.json with its reason. The dated visual-review sidecar supplements the parser
with source-checked transcriptions and full explanatory blocks for previously unresolved tasks.
Its PDF hashes must match before those rows can be published; it cannot overwrite existing rows.
"""

import fitz, re, json, collections, sys, os, unicodedata, hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE, '..', '..', '..'))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'scripts/paper-trail')); import accounting_era as era
cards=json.load(open('components/MarkBank/cards/accounting/authored.json'))['cards']
# A task its deferred scheme sets out no solution for (build.py schemeOmitsTask) has nothing to lift: its card says so
# (factory.ts unprintedAnswer), so it is neither a row source nor residue.
cards=[c for c in cards if not c.get('schemeOmitsTask')]
# The scheme's text layer draws "ti", "tt", "fi" as single ligature glyphs and its bullets from the Symbol font;
# the shared repair map (glyphmap.json, ligature test) and NFKC make them the printed letters.
GLYPHMAP=json.load(open(os.path.join(HERE, 'glyphmap.json')))
BULLETS={'\uf0b7': '•', '\uf0a7': '•', '\uf0d8': '•', '\uf076': '•', '\uf0fc': '✓'}
# June 2022's Calibri names these glyphs wrongly; each was read off a picture of the printed page (25 December 2026).
# None of the characters is used in its own right in an Accounting scheme.
PRINTED_2022={'\u039b':'@','\u043d':'+','\u0376':'—','\u034d':'?','\u0396':"'",'\u0356':';','\u038e':'*','\x03':''}
def repaired(text):
    text=''.join(PRINTED_2022.get(ch, GLYPHMAP.get(ch, BULLETS.get(ch, ch))) for ch in text)
    return re.sub(r'  +', ' ', unicodedata.normalize('NFKC', text)).strip()
MARK=re.compile(r'^\[(\d+)\]$')
MARK_IN=re.compile(r'\[(\d+)\]|[>\[](\d+)[@\]]')
FIG=re.compile(r'^(?:\(€?\d[\d,.]*\)|€?\d[\d,.]*)$')
HEAD=re.compile(r'^\(([a-z]{1,4})\)$')
ROMAN={'i','ii','iii','iv','v','vi','vii','viii','ix','x'}
INTRO=re.compile(r'INTRODUCTION|Marks allocated to each line', re.I)
docs={}; page_cache={}
def scheme_path(year,fid):
    # A deferred sitting's edition ("LC032ALP000EV-deferred.pdf", accounting/build.py) reads the deferred scheme,
    # filed under June's id.
    if fid.endswith('-deferred.pdf'):
        return f"paper-trail-corpus/deferredmarkingschemes/{year}/{fid.replace('-deferred.pdf', '.pdf')}"
    return f'paper-trail-corpus/markingschemes/{year}/{fid}'
def june_2022(year,fid):
    # June 2022's schemes set subset fonts with no ToUnicode map and price "(3)"; the 2022 deferred scheme reads as
    # text and prices "[3]", as the other years do.
    return year==2022 and not fid.endswith('-deferred.pdf')
def doc_for(year,fid):
    key=(year,fid)
    if key not in docs: docs[key]=fitz.open(scheme_path(year,fid))
    return docs[key]
def tokens(word, x0, x1):
    """Split a word on bracketed marks: '[3](150,700)' -> '[3]', '(150,700)'; '180,000[1]' -> '180,000', '[1]'."""
    g=re.fullmatch(r'(\(?€?\d[\d,.]*\)?)\((\d{1,2})\)', word)
    if g: word=f'{g.group(1)} ({g.group(2)})'; parts=word.split(' '); n=len(parts); w=(x1-x0)/n; return [(x0+i*w, x0+(i+1)*w, t) for i,t in enumerate(parts)]
    out=[]; pos=0
    for m in MARK_IN.finditer(word):
        if m.start()>pos: out.append(word[pos:m.start()])
        out.append(f'[{m.group(1) or m.group(2)}]'); pos=m.end()
    if pos<len(word): out.append(word[pos:])
    n=len(out) or 1; w=(x1-x0)/n
    return [(x0+i*w, x0+(i+1)*w, t) for i,t in enumerate(out) if t]
def boxes(page):
    """The small drawn squares the scheme prints its section totals in."""
    out=[]
    for d in page.get_drawings():
        r=d.get('rect')
        # a section-total square is at least 20 × 20; the cell drawn around each "[3]" is about 15 × 15
        if r is not None and 20<=r.width<90 and 20<=r.height<45: out.append(r)
    return out
GLYPHS=json.load(open(os.path.join(HERE, 'glyphmap-accounting-2022.json')))
GMAP={fam:{int(k[2:],16):v for k,v in m.items()} for fam,m in GLYPHS['map_by_family'].items()}
def words_2022(page):
    """Words with bboxes for a 2022 page: glyph ids read from rawdict and repaired per font family."""
    out=[]
    for block in page.get_text('rawdict')['blocks']:
        for line in block.get('lines', []):
            for span in line.get('spans', []):
                fam=span['font'].split('+')[-1].split(',')[0]; m=GMAP.get(fam)
                cur=[]; 
                def flush():
                    if cur:
                        t=''.join(c for _,c in cur); x0=min(b[0] for b,_ in cur); x1=max(b[2] for b,_ in cur); y0=min(b[1] for b,_ in cur); y1=max(b[3] for b,_ in cur)
                        out.append((x0,y0,x1,y1,t))
                    cur.clear()
                prev_x1=None
                for ch in span['chars']:
                    c=ch['c']; cp=ord(c) if len(c)==1 else -1
                    if m is not None and cp in m: c=m[cp]
                    elif m is not None and 0<=cp<0x20: c=' '
                    if c==' ' or c=='\xa0': flush(); prev_x1=None; continue
                    if prev_x1 is not None and ch['bbox'][0]-prev_x1>2.5: flush()
                    cur.append((ch['bbox'], c)); prev_x1=ch['bbox'][2]
                flush()
    return out
def page_lines(year,fid,p):
    key=(year,fid,p)
    if key in page_cache: return page_cache[key]
    page=doc_for(year,fid)[p-1]; W,H=page.rect.width,page.rect.height; bx=boxes(page)
    words=list(words_2022(page) if june_2022(year,fid) else page.get_text('words'))
    if june_2022(year,fid): words=[(*w[:4], 'X') if w[4]=='y' else w for w in words]   # its printed multiplication sign, a lone X, is named "y"
    if june_2022(year,fid): words=[(*w[:4], re.sub(r'(?<=[A-Z])z(?=[A-Z])','Y',w[4]), *w[5:]) for w in words]   # and the Y of a PAYE is named "z"
    dirs=collections.Counter(tuple(round(v) for v in l['dir']) for b in page.get_text('dict')['blocks'] for l in b.get('lines',[]))
    if dirs and dirs.most_common(1)[0][0]==(0,-1):
        # the page is printed sideways, text running up the page: read it in its own frame (x along the text, y across it)
        words=[(H-w[3], w[0], H-w[1], w[2], w[4]) for w in words]
        bx=[fitz.Rect(H-r.y1, r.x0, H-r.y0, r.x1) for r in bx]
        W,H=H,W
    rows=collections.defaultdict(list)
    for w in words:
        boxed=any(r.x0-3<=w[0] and w[2]<=r.x1+3 and r.y0-3<=w[1] and w[3]<=r.y1+3 for r in bx)
        for x0,x1,t in tokens(w[4],w[0],w[2]):
            if boxed and (MARK.match(t) or re.fullmatch(r'\d{1,3}', t)): t=f'<box {MARK.match(t).group(1) if MARK.match(t) else t}>'
            g=re.match(r'^\(([A-Za-z]{1,4})\)(?=[A-Za-z])', t)
            if g:   # "(b)Trading Profit and Loss Account": the heading glued to its title
                cut=(x1-x0)*len(g.group(0))/len(t); rows[round(w[1]/3)].append((x0,w[1],x0+cut,f'({g.group(1).lower()})')); t=t[len(g.group(0)):]; x0=x0+cut
            if re.fullmatch(r'\([A-Z]{1,4}\)', t): t=t.lower()   # the 2022 schemes head their parts "(A)", "(B)"
            rows[round(w[1]/3)].append((x0,w[1],x1,t))
    out=[]
    for k in sorted(rows):
        ws=sorted(rows[k], key=lambda w:w[0])
        if len(ws)>=2 and re.fullmatch(r'\([a-z]{1,4}', ws[0][3]) and ws[1][3]==')': ws=[(ws[0][0],ws[0][1],ws[1][2],ws[0][3]+')')]+ws[2:]   # "(e )"
        # the 2024+ schemes price a line as "(10)" at its end: a mark, not a bracketed figure
        if len(ws)>=2 and re.fullmatch(r'\(\d{1,2}\)', ws[-1][3]) and int(ws[-1][3][1:-1])<=50 and ws[-1][0]/W>=0.4:
            x0,y0,x1,t=ws[-1]; ws[-1]=(x0,y0,x1,f'[{t[1:-1]}]')
        if len(ws)==1 and re.fullmatch(r'\d{1,3}', ws[0][3]) and ws[0][0]/W>=0.88 and int(ws[0][3])==p: continue   # the page number, at the page's edge
        if len(ws)==1 and re.fullmatch(r'\d{1,3}', ws[0][3]) and ws[0][0]/W>=0.75:
            ws=[(ws[0][0],ws[0][1],ws[0][2],f'<box {ws[0][3]}>')]
        # the 2022 schemes price a figure with the mark beside it: "(3)" or a bare digit right after the figure, in a marks column or mid-line
        if june_2022(year,fid):
            for k in range(1,len(ws)):
                x0,y0,x1,t=ws[k]
                if FIG.match(ws[k-1][3]) and x0/W>=0.4 and (re.fullmatch(r'\((\d{1,2})\)', t) or (re.fullmatch(r'\d{1,2}', t) and int(t)<=12)):
                    ws[k]=(x0,y0,x1,f"[{t.strip('()')}]")
        out.append({'p':p,'y':ws[0][1],'yf':ws[0][1]/H,'xf':ws[0][0]/W,'ws':ws,'W':W})
    # a mark printed a hair above or below its own line ("Liquidity" at 451, "[7]" at 453) belongs on that line
    joined=[]
    for l in out:
        alone=lambda m: all(MARK.match(t) for *_,t in m['ws'])
        words=lambda m: any(LETTERS.search(t) for *_,t in m['ws']) and not any(MARK.match(t) or BOX.match(t) or FIG.match(t) for *_,t in m['ws'])
        beside=lambda m,t: len(m['ws'])==1 and alone(m) and int(MARK.match(m['ws'][0][3]).group(1))<10 and words(t) and 0<=m['ws'][0][0]-max(w[2] for w in t['ws'])<=0.04*W   # not a section total out at the margin
        if joined and l['y']-joined[-1]['y']<=4 and (beside(l,joined[-1]) or beside(joined[-1],l)):
            a=joined[-1]; ws=sorted(a['ws']+l['ws'], key=lambda w:w[0]); base=l if words(l) else a
            if MARK.match(ws[0][3]): ws=ws[1:]+ws[:1]
            joined[-1]={**base,'xf':ws[0][0]/W,'ws':ws}
        else: joined.append(l)
    out=joined
    if any(INTRO.search(' '.join(t for *_,t in l['ws'])) for l in out[:14]): out=[]
    page_cache[key]=out; return out
BOX=re.compile(r'^<box (\d+)>$')
TITLE=re.compile(r'^(?:\d{1,2}\.|QUESTION|Question|Q\.?\d)', re.I)
TITLE_PHRASE=re.compile(r'\b(?:Account|Balance Sheet|Statement|for the year|as at|Budget|Cash Flow|Schedule)\b', re.I)
def header_of(lines):
    """A grid's column headings: the run of word-only lines (to four) just above its first figures or marks line,
    their words clustered by x into columns ("Fixed Assets" over "Equip" is one column)."""
    first=next((i for i,l in enumerate(lines) if any(MARK.match(t) or FIG.match(t) for *_,t in l['ws'])), None)
    if first is None: return None
    head=[]
    for j in range(first-1, max(-1, first-5), -1):
        l=lines[j]
        if not any(LETTERS.search(t) for *_,t in l['ws']) or TITLE.match(l['ws'][0][3]) or BOX.match(l['ws'][0][3]): break
        head.insert(0, l)
    toks=sorted([(x0,l['y'],x1,t) for l in head for x0,_,x1,t in l['ws'] if LETTERS.search(t)], key=lambda w:w[0])
    cols=[]; cur=[]
    for x0,y,x1,t in toks:
        if cur and x0-max(c[2] for c in cur)>0.02*lines[0]['W']: cols.append(cur); cur=[]
        cur.append((x0,y,x1,t))
    if cur: cols.append(cur)
    cols=[c for c in cols if len(c)>=1]
    if len(cols)<3: return None
    return [((min(c[0] for c in col)+max(c[2] for c in col))/2, ' '.join(t for _,_,_,t in sorted(col, key=lambda w:(round(w[1]),w[0])))) for col in cols]
def row_label(lines, i):
    """A grid row's own label: the leftmost word on the figures line, or on the line beside it ("December")."""
    for j in (i, i+1, i-1, i+2, i-2):
        if 0<=j<len(lines):
            left=[t for x0,_,_,t in lines[j]['ws'] if x0/lines[j]['W']<0.25 and (LETTERS.search(t) or (re.fullmatch(r'\d{1,2}', t) and x0/lines[j]['W']<0.12)) and not MARK.match(t)]
            if any(LETTERS.search(t) for t in left): return ' '.join(left[:3])
    return ''
LETTERS=re.compile(r'[A-Za-z]{3}')
def figure_near(lines, i, x, span=4):
    """The figure under or over a mark: of the lines up to four away with a figure within 45pt of x, the nearest by y."""
    best=None
    for j in range(max(0,i-span), min(len(lines),i+span+1)):
        if j==i: continue
        cand=[(abs(px0-x),t) for px0,py0,px1,t in lines[j]['ws'] if FIG.match(t) and abs(px0-x)<45]
        if cand:
            score=(abs(lines[j]['y']-lines[i]['y']), min(cand)[0])
            if best is None or score<best[0]: best=(score, min(cand)[1], j)
    return (best[1], best[2]) if best else (None, None)
def column_heading(lines, i, x):
    """The nearest earlier line with a word near x that is not a figure or mark: a grid's column heading."""
    for j in range(i-1, max(-1, i-14), -1):
        words=[t for px0,py0,px1,t in lines[j]['ws'] if abs(px0-x)<60 and LETTERS.search(t) and not MARK.match(t) and not BOX.match(t)]
        if words: return ' '.join(words)
    return ''
FOLIO=re.compile(r'^(?:<box )?\d{1,3}>?$|^Page \d+ of \d+$')
WORKINGS=re.compile(r'^(?:Question \d+\s*[-–—]\s*)?(?:workings\b|working\s*:)', re.I)
# the headings an "assess the company" answer is divided by: printed alone above the next priced point, never the end of this one
SECTION=re.compile(r'^(?:Performance|Prospects|State of Affairs|Conclusion|Notes to the Accounts|OR)$')
def answer_lines(ls):
    """A theory part's own lines. The page number at the foot is not text; the answer ends where the scheme sets out the
    question's workings (a "Workings" heading, or a new page that is mostly figures) or its closing key to the
    examiners' symbols ("Annotation / Use")."""
    out=[]
    for n,l in enumerate(ls):
        ts=[t for *_,t in l['ws']]; text=' '.join(ts)
        if l['yf']>0.86 and FOLIO.match(text): continue
        if out and WORKINGS.match(text): break
        if out and text in ('Annotation','Use','Annotation Use') and 'Correct element' in ' '.join(t for m in ls[n:n+4] for *_,t in m['ws']): break
        if out and l['p']!=out[-1]['p']:
            page=[t for m in ls[n:] if m['p']==l['p'] for *_,t in m['ws']]
            if sum(1 for t in page if re.search(r'\d', t))>0.3*len(page): break
        out.append(l)
    while len(out)>1 and SECTION.match(' '.join(t for *_,t in out[-1]['ws'])): out.pop()
    return out
def closing_marks(lines):
    """Theory answers priced at their END: "(ii) Trade Creditors: Goods are bought on credit from creditors and / paid
    for at a later date. [10]". For each such marks line, the first line of the answer it closes: the lines above it in
    the same paragraph (no wider gap, no mark, no ledger figures), back to the part's own "(ii)"."""
    words=lambda l: sum(1 for *_,t in l['ws'] if LETTERS.search(t))
    text=lambda l: ' '.join(t for *_,t in l['ws'])
    def prose(l, n): return words(l)>=n and not any(MARK.match(t) or BOX.match(t) for *_,t in l['ws']) and words(l)>2*sum(1 for *_,t in l['ws'] if FIG.match(t))
    near=lambda a,b: a['p']==b['p'] and b['yf']-a['yf']<=0.022
    out={}
    for i,l in enumerate(lines):
        ts=[t for *_,t in l['ws']]
        if i==0 or sum(1 for t in ts if MARK.match(t))!=1 or any(BOX.match(t) for t in ts): continue
        above=lines[i-1]
        if not near(above,l): continue
        if any(t in ('+','x','X','×','÷') for *_,t in above['ws']+l['ws']): continue   # a ratio set out as a sum, not a sentence
        if len(ts)>1 and MARK.match(ts[-1]):
            own=ts[:-1]; asks=text(above)
            if HEAD.match(own[0]): continue
            if FIG.match(own[-1]) and not re.match(r'[a-z]',own[0]) and sum(1 for t in own if LETTERS.search(t))<=4: continue   # "9% Debentures 80,000" under its heading
            if FIG.match(above['ws'][-1][3]) and not re.match(r'[a-z]',own[0]): continue
            low=re.match(r'[a-z]',own[0]) and prose({**l,'ws':l['ws'][:-1]},1) and prose(above,4)
            runs=prose(above,8) and not re.search(r'[.:;?!]$',asks) and len(own)>=2
            part=prose(above,8) and HEAD.match(above['ws'][0][3]) and prose({**l,'ws':l['ws'][:-1]},3)
            if not (low or runs or part): continue
        elif len(ts)==1:
            if not prose(above,5): continue
        else: continue
        j=i-1
        while j>0 and not HEAD.match(lines[j]['ws'][0][3]) and not re.match(r'^(?:\d{1,2}[.)]|[•‣-])', text(lines[j])) and near(lines[j-1],lines[j]) and prose(lines[j-1],3): j-=1
        out[i]=j
    return out
def rows_of(lines, totals, grid_mode=False):
    """Rows from lines: each [N] with the figure before it and its label; a mark with no figure (a theory part)
    takes the unpriced lines after it as its text; a boxed total with no marks after it prices a block."""
    rows=[]; qtotal=sum(totals)
    sums={sum(totals[i:j]) for i in range(len(totals)) for j in range(i+2,len(totals)+1)}
    pending_box=None
    grids={}
    if grid_mode:
        for p in {l['p'] for l in lines}: grids[p]=header_of([l for l in lines if l['p']==p])
    def flush_box():
        nonlocal pending_box
        if pending_box and pending_box[2]:
            n,p,ls,y=pending_box; texts=[' '.join(t for *_,t in l['ws']) for l in answer_lines(ls)]
            body=[t for t in texts if not re.fullmatch(r'(?:\(?[a-z]{1,4}\)\s*)+', t.strip())]
            if sum(ch.isalpha() for ch in ' '.join(body))>=10:   # a block of points, not a bare heading under a section total
                rows.append({'text':' '.join(texts),'figure':None,'marks':n,'p':p,'y':y,'block':True})
        pending_box=None
    alternative=False; closes=closing_marks(lines); claimed={j for i,a in closes.items() for j in range(a,i)}
    for i,line in enumerate(lines):
        ws=line['ws']; texts=[t for *_,t in ws]
        if line['xf']<0.3 and re.fullmatch(r'Alternative(?:ly)?(?: (?:solution|method|presentation|approach))?:?', ' '.join(texts), re.I): alternative=True; continue
        if alternative and ((HEAD.match(texts[0]) and HEAD.match(texts[0]).group(1) not in ROMAN and line['xf']<0.3) or TITLE.match(texts[0])): alternative=False
        if alternative: continue
        boxed=[int(BOX.match(t).group(1)) for t in texts if BOX.match(t)]
        marks=[(k,int(MARK.match(t).group(1))) for k,t in enumerate(texts) if MARK.match(t)]
        grid=grids.get(line['p']) if grid_mode else None
        if TITLE.match(texts[0]) and line['xf']<0.2 and marks and all(n>=10 for _,n in marks):
            marks=[]   # the question title carries its total in brackets ("1. Final Accounts … [80]")
        if len(marks)==1 and marks[0][1] in totals and HEAD.match(texts[0]) and line['xf']<0.3 and not any(FIG.match(t) and not re.fullmatch(r'(?:19|20)\d{2}', t) for t in texts):
            # a part heading carrying the part's total: "(b) Balance Sheet of … [40]", "(a) Sales Budget [16]", "(b) [8]" — nothing itself
            # when priced lines follow; a theory part's heading ("(d) (i) Return on Capital Employed is 9.3% [10]") is its one priced line
            priced_after=False
            for j in range(i+1, min(len(lines), i+40)):
                nt=[t for *_,t in lines[j]['ws']]
                if (HEAD.match(nt[0]) and HEAD.match(nt[0]).group(1) not in ROMAN and lines[j]['xf']<0.3) or TITLE.match(nt[0]): break
                if any(MARK.match(t) for t in nt) and any(FIG.match(t) and not re.fullmatch(r'(?:19|20)\d{2}', t) for t in nt): priced_after=True; break
            if priced_after: marks=[]
        if boxed and not marks:
            flush_box(); pending_box=(boxed[0], line['p'], [], round(line['y']))
            rest=[t for t in texts if not BOX.match(t)]
            if rest: pending_box[2].append({**line,'ws':[w for w in ws if not BOX.match(w[3])]})
            continue
        if not marks:
            if pending_box: pending_box[2].append(line)
            continue
        pending_box=None
        # a marks line: every token a mark, or a grid's marks row that also carries the row's total figure
        only_marks=all(MARK.match(t) or BOX.match(t) for t in texts) or (len(marks)>=2 and (MARK.match(texts[0]) or BOX.match(texts[0])) and len(marks)>=0.6*len(texts))
        if len(marks)==1:
            n=marks[0][1]; others=[t for t in texts if not MARK.match(t)]
            # a section total: the sum of two or more parts, printed alone or on a part heading
            if n in sums and (only_marks or (len(others)==1 and HEAD.match(others[0]))): continue
            if only_marks and n>=10 and n==qtotal: continue
            if only_marks and (n>=10 or ws[0][0]/line['W']>=0.75) and (n in totals or n in sums or n==qtotal):
                # a section total at the right margin with no square drawn (Ordinary): priced lines follow it;
                # a theory part's own mark at the right has only unpriced lines after it
                priced_after=False; headings=0
                for j in range(i+1, min(len(lines), i+16)):
                    nt=[t for *_,t in lines[j]['ws']]
                    if (HEAD.match(nt[0]) and HEAD.match(nt[0]).group(1) not in ROMAN and lines[j]['xf']<0.3) or TITLE.match(nt[0]):
                        headings+=1
                        if headings>1 or j>i+2: break   # the section's own heading may follow its total; the next section ends the look
                        continue
                    if BOX.match(nt[0]): break
                    if any(MARK.match(t) for t in nt) and any(FIG.match(t) and not re.fullmatch(r'(?:19|20)\d{2}', t) for t in nt): priced_after=True; break
                if priced_after: continue
        if i in closes:
            own=[l for l in lines[closes[i]:i+1]]; after=[]; j=i+1
            text=' '.join(t for l in own for *_,t in l['ws'] if not MARK.match(t))
            # the sentence, or points under it, may go on below its mark, as far as the next answer
            while j<len(lines) and j not in claimed:
                nt=[t for *_,t in lines[j]['ws']]
                if any(MARK.match(t) or BOX.match(t) for t in nt) or (HEAD.match(nt[0]) and lines[j]['xf']<0.3): break
                if sum(1 for t in nt if FIG.match(t))>=2 and sum(1 for t in nt if LETTERS.search(t))<6: break
                after.append(lines[j]); j+=1
            more=[' '.join(t for *_,t in l['ws']) for l in answer_lines([line]+after)[1:]]
            rows.append({'text':' '.join([text]+[t for t in more if LETTERS.search(t)]).strip(),'figure':None,'marks':n,'p':line['p'],'y':round(line['y'])}); continue
        label=[]
        for k,(x0,y0,x1,t) in enumerate(ws):
            if MARK.match(t) or BOX.match(t): break
            if FIG.match(t) and k>0: break
            label.append(t)
        for mi,(k,n) in enumerate(marks):
            fig=None; lab=label; theory=False
            if not only_marks:
                for j in range(k-1,-1,-1):
                    if FIG.match(texts[j]): fig=texts[j]; break
                    if MARK.match(texts[j]): break
                if fig is not None and grid_mode and abs(ws[k][0]-ws[texts.index(fig)][0])>45:
                    fig=None   # in a grid a figure further left belongs to another column: look above and below instead
                if fig is None and grid_mode:
                    near,j=figure_near(lines,i,ws[k][0])
                    if near is not None:
                        col=min(grid, key=lambda h: abs(h[0]-ws[k][0]))[1] if grid else ''
                        lab=[w for w in (row_label(lines, j), col) if w]; fig=near
                elif fig is None and k==0 and any(FIG.match(t) for t in texts):
                    fig=' '.join(t for t in texts if FIG.match(t)); lab=[]   # the balancing totals' mark at the far left
                if fig is not None and fig in texts[:k]:
                    # a ledger line prices both sides: a mark's label is the words between the figure before its own and its figure
                    f=max(j for j in range(k) if texts[j]==fig); seg=[]
                    for j in range(f-1, -1, -1):
                        if FIG.match(texts[j]) or MARK.match(texts[j]) or BOX.match(texts[j]): break
                        seg.insert(0, texts[j])
                    if seg: lab=seg
                if fig is None and len(marks)==1: theory=True
            else:
                x=ws[k][0]; fig,j=figure_near(lines,i,x)
                lab=[]
                if grid_mode and (fig is not None or grid):
                    # a tabular statement: the row's label and the column's heading name the figure
                    col=min(grid, key=lambda h: abs(h[0]-x))[1] if grid else ''
                    lab=[w for w in (row_label(lines, j if fig is not None else i), col) if w]
                elif fig is not None:
                    lab=[t for px0,py0,px1,t in lines[j]['ws'] if not FIG.match(t) and not MARK.match(t) and not BOX.match(t) and LETTERS.search(t)]
                    if not lab:
                        head=column_heading(lines, i, x)
                        lab=[head] if head else []
                elif len(marks)==1:
                    # the account title's own mark, printed under the title: "Provision for Depreciation Account" then "[1]"
                    for j in range(i-1, max(-1,i-3), -1):
                        words=[t for *_,t in lines[j]['ws'] if LETTERS.search(t) and not MARK.match(t) and not BOX.match(t)]
                        if words and not any(FIG.match(t) for *_,t in lines[j]['ws']): lab=words; break
            if fig is not None and not any(LETTERS.search(t) for t in lab):
                head=column_heading(lines, i, ws[k][0])
                if head: lab=[head]
            text=' '.join(lab+([fig] if fig else [])).strip()
            if theory:
                after=[]; j=i+1
                while j<len(lines):
                    nt=[t for *_,t in lines[j]['ws']]
                    if j in claimed or any(MARK.match(t) or BOX.match(t) for t in nt) or (HEAD.match(nt[0]) and lines[j]['xf']<0.3 and j>i+1): break
                    # figures inside a sentence ("bought for €300,000 are now worth €310,000") are not a ledger line
                    if sum(1 for t in nt if FIG.match(t))>=2 and sum(1 for t in nt if LETTERS.search(t))<6: break
                    after.append(lines[j]); j+=1
                after=[' '.join(t for *_,t in l['ws']) for l in answer_lines([line]+after)[1:]]
                after=[t for t in after if LETTERS.search(t)]
                block=False
                if not after and only_marks and ws[0][0]/line['W']>=0.75:
                    # the part's total at the right margin under its block: the unpriced lines above it, back to the heading, are the part
                    before=[]; j=i-1
                    while j>=0:
                        nt=[t for *_,t in lines[j]['ws']]
                        if any(MARK.match(t) or BOX.match(t) for t in nt): break
                        if HEAD.match(nt[0]) and lines[j]['xf']<0.3: before.insert(0, ' '.join(nt)); break
                        if LETTERS.search(' '.join(nt)) or any(FIG.match(t) for t in nt): before.insert(0, ' '.join(nt))
                        j-=1
                    if sum(ch.isalpha() for ch in ' '.join(before))>=4 or any(FIG.match(t) for b in before for t in b.split()): after=before; block=True
                text=(' '.join([text]+after)).strip()
                if block:
                    rows.append({'text':text,'figure':None,'marks':n,'p':line['p'],'y':round(line['y']),'block':True}); continue
            rows.append({'text':text or '(unlabelled)','figure':fig,'marks':n,'p':line['p'],'y':round(line['y'])})
    flush_box()
    return rows
def task_parts(taskkey):
    m=re.match(r'^(\d+)([A-Z]?)(?:\(([a-z]+)\))?(?:\(([ivx]+)\))?(?:\(([a-z])\))?(?:-(.+))?$', taskkey)
    return None if not m else {'q':int(m.group(1)),'sub':m.group(2),'letter':m.group(3),'roman':m.group(4),'sub2':m.group(5),'split':m.group(6)}
def heading_span(lines, tp):
    if not tp['letter']: return None
    heads=[]
    for i,l in enumerate(lines):
        if HEAD.match(l['ws'][0][3]) and l['xf']<0.3:
            heads.append((i,HEAD.match(l['ws'][0][3]).group(1)))
            if len(l['ws'])>1 and HEAD.match(l['ws'][1][3]) and HEAD.match(l['ws'][1][3]).group(1) in ROMAN: heads.append((i,HEAD.match(l['ws'][1][3]).group(1)))
    letters=[(i,h) for i,h in heads if h not in ROMAN]; romans=[(i,h) for i,h in heads if h in ROMAN]
    start=next((i for i,h in letters if h==tp['letter']), None)
    if start is None: return None
    end=next((i for i,h in letters if i>start), len(lines)); seg=(start,end)
    if tp['roman']:
        rs=[(i,h) for i,h in romans if start<=i<end]
        s=next((i for i,h in rs if h==tp['roman']), None)
        if s is None: return None
        e=next((i for i,h in rs if i>s), end); seg=(s,e)
    return seg
# group cards by question
groups=collections.OrderedDict()
# a page every card of a sitting cites is the annotation key or introduction, not a solution page
common=collections.defaultdict(lambda:None)
for c in cards:
    k=(c['year'],c['level']); ps={r['p'] for r in c['schemeRegions']}
    common[k]=ps if common[k] is None else common[k]&ps
for c in cards:
    tp=task_parts(c['taskKey'])
    if tp: groups.setdefault((c['year'],c['level'],c['paperFileid'],f"{tp['q']}{tp['sub']}"), []).append((c,tp))
# pages owned per question, to cut shared pages at heads
owners=collections.defaultdict(set)
for key,cs in groups.items():
    for c,tp in cs:
        for r in c['schemeRegions']: owners[(key[0],key[2],r['p'])].add(key[3])
qnum=lambda k: int(re.match(r'\d+',k).group(0))
stats=collections.Counter(); per=collections.defaultdict(lambda:[0,0]); out={}; bad=[]; heads_cache={}; scales=collections.Counter(); gridcards=[]
def solve(cs, lines, totals, scale, grid_mode=False):
    """Resolve every card of a question; grid_mode names a tabular statement's figures by row label and column heading."""
    allrows=rows_of(lines, [t*scale for t in totals], grid_mode); resolved={}; used=set(); how={}
    for c,tp in cs:
        seg=heading_span(lines, tp)
        if not seg: continue
        rows=rows_of(lines[seg[0]:seg[1]], [t*scale for t in totals], grid_mode)
        if rows and sum(r['marks'] for r in rows)==c['totalMarks']*scale and not tp['split'] and not any(r['text']=='(unlabelled)' for r in rows):
            resolved[c['id']]=rows; how[c['id']]='heading'; used.update((r['p'],r['y'],r['marks'],r['text']) for r in rows)
    # split cards ("2(a)-cash-flow", "2(a)-net-debt"): the parent's heading span shared out in the cards' order
    parents=collections.defaultdict(list)
    for c,tp in cs:
        if tp['split'] and c['id'] not in resolved: parents[(tp['letter'],tp['roman'])].append((c,tp))
    for pk,kids in parents.items():
        seg=heading_span(lines, kids[0][1])
        if not seg: continue
        prow=rows_of(lines[seg[0]:seg[1]], [t*scale for t in totals]); q=0; take_all={}
        for c,tp in kids:
            need=c['totalMarks']*scale; got=0; take=[]
            while q<len(prow) and got<need: take.append(prow[q]); got+=prow[q]['marks']; q+=1
            if got!=need: take_all=None; break
            take_all[c['id']]=take
        if take_all and q==len(prow):
            for cid,take in take_all.items():
                resolved[cid]=take; how[cid]='heading'; used.update((r['p'],r['y'],r['marks'],r['text']) for r in take)
    pool=[r for r in allrows if (r['p'],r['y'],r['marks'],r['text']) not in used]
    pos=0; ok=True
    for c,tp in cs:
        if c['id'] in resolved: continue
        need=c['totalMarks']*scale; got=0; take=[]
        seg=heading_span(lines, tp)
        if seg and seg[1]-seg[0]>=2 and not rows_of(lines[seg[0]:seg[1]], totals):
            span=lines[seg[0]:seg[1]]; text=' '.join(t for l in answer_lines(span) for *_,t in l['ws'] if not BOX.match(t))
            if sum(ch.isalpha() for ch in text)>=20:
                resolved[c['id']]=[{'text':text,'figure':None,'marks':need,'p':span[0]['p'],'y':round(span[0]['y']),'block':True,'inferred':True}]; how[c['id']]='inferred'
                continue
        while pos<len(pool) and got<need: take.append(pool[pos]); got+=pool[pos]['marks']; pos+=1
        if got!=need:
            seg=heading_span(lines, tp)
            if got==0 and seg and not rows_of(lines[seg[0]:seg[1]], totals):
                span=lines[seg[0]:seg[1]]; text=' '.join(t for l in answer_lines(span) for *_,t in l['ws'] if not BOX.match(t))
                resolved[c['id']]=[{'text':text,'figure':None,'marks':need,'p':span[0]['p'],'y':round(span[0]['y']),'block':True,'inferred':True}]; how[c['id']]='inferred'
                continue
            ok=False; pos-=len(take); break
        resolved[c['id']]=take; how[c['id']]='partition'
    leftover=len(pool)-pos if ok else None
    return ok, resolved, how, leftover, allrows
for key,cs in groups.items():
    year,level,fid,q=key; qn=qnum(q)
    if (year,fid) not in heads_cache: heads_cache[(year,fid)]=era.scheme_heads(doc_for(year,fid))[0]
    have=heads_cache[(year,fid)]
    pages=sorted({r['p'] for c,tp in cs for r in c['schemeRegions']}-(common[(year,level)] or set()))
    lines=[]
    for p in pages:
        ls=page_lines(year,fid,p)
        lo=have.get(qn); hi=have.get(qn+1)
        if len(owners[(year,fid,p)])<=1: lo=hi=None   # a page only this question cites is never cut
        nmarks=lambda L: sum(1 for l in L for *_,t in l['ws'] if MARK.match(t))
        if lo and lo[0]==p:
            cut=[l for l in ls if l['yf']>=lo[1]-0.002]
            if nmarks(cut)>0 or nmarks(ls)==0: ls=cut   # a head placed below the content is not trusted
        if hi and hi[0]==p:
            cut=[l for l in ls if l['yf']<hi[1]-0.002]
            if nmarks(cut)>0 or nmarks(ls)==0: ls=cut
        lines.extend(ls)
    totals=[c['totalMarks'] for c,tp in cs]
    for c,tp in cs: per[f"{year}-{level}"][1]+=1
    result=None
    for scale in (1,):
        ok,resolved,how,leftover,allrows=solve(cs,lines,totals,scale)
        unlabelled=any(r['text']=='(unlabelled)' or not re.search(r'[A-Za-z0-9]', r['text']) for rws in resolved.values() for r in rws)
        if not ok or unlabelled:
            ok2,resolved2,how2,leftover2,allrows2=solve(cs,lines,totals,scale,grid_mode=True)
            bad2=any(r['text']=='(unlabelled)' or not re.search(r'[A-Za-z0-9]', r['text']) for rws in resolved2.values() for r in rws)
            if (ok2 and not bad2) or (len(resolved2)>len(resolved) and not bad2) or (unlabelled and not bad2 and len(resolved2)>=len(resolved)):
                ok,resolved,how,leftover,allrows=ok2,resolved2,{k:'grid' for k in how2},leftover2,allrows2
        if ok: result=(scale,resolved,how,leftover); break
        if result is None or len(resolved)>len(result[1]): result=(scale,resolved,how,leftover) if not ok else result
    scale,resolved,how,leftover=result
    full=all(c['id'] in resolved for c,tp in cs)
    for c,tp in cs:
        if c['id'] in resolved:
            rws=resolved[c['id']]
            if any(r['text']=='(unlabelled)' or not re.search(r'[A-Za-z0-9]', r['text']) for r in rws):
                del resolved[c['id']]; stats['grid']+=1; gridcards.append(c['id']); continue
            per[f"{year}-{level}"][0]+=1; out[c['id']]={'scale':scale,'how':how[c['id']],'rows':rws}
    scales[(level,scale)]+=sum(1 for c,tp in cs if c['id'] in resolved)
    if full: stats['ok' if not leftover else 'ok+spill']+=1
    else:
        stats['partial' if resolved else 'fails']+=1
        total=sum(r['marks'] for r in allrows)
        bad.append((str(key), f'marks {total} vs totals {sum(totals)}', totals, [r['marks'] for r in allrows][:60], f'resolved {len(resolved)}/{len(cs)} scale {scale}'))
print(stats, 'questions', len(groups), file=sys.stderr)
tot=[0,0]
for k in sorted(per): tot[0]+=per[k][0]; tot[1]+=per[k][1]
print(f'{tot[0]} of {tot[1]} tasks carry rows', file=sys.stderr)
# Tasks the sharing-out handed another part's lines: where the scheme prints their own answer (page, top, bottom as
# fractions of the page), read off the page on 24 December 2026. The words and marks still come from the page itself;
# where the printed marks do not add up to the task's total the answer is one block at that total.
SPANS=json.load(open(os.path.join(HERE, 'acc_spans.json')))
for c in cards:
    if c['id'] not in SPANS: continue
    p,y0,y1,*block=SPANS[c['id']]   # a fourth value, true: one block, whatever marks are printed inside it
    ls=[l for l in page_lines(c['year'],c['paperFileid'],p) if y0<=l['yf']<=y1]
    got=rows_of(ls,[c['totalMarks']]) if ls else []
    if block or sum(r['marks'] for r in got)!=c['totalMarks']:
        got=[{'text':' '.join(t for l in answer_lines(ls) for *_,t in l['ws'] if not BOX.match(t) and not MARK.match(t)),'figure':None,'marks':c['totalMarks'],'p':p,'y':round(ls[0]['y']),'block':True}]
    out[c['id']]={'scale':1,'how':'span','rows':got}
# Rows whose words the reader took from the wrong line, cut short or left out: where the scheme prints each one, read
# off the page on 25 December 2026. A stretch is [page, top, bottom] as fractions of the page, with left and right added
# where two columns stand side by side; a row takes as many stretches as it runs over. The words come from the page.
# Under a row's id they replace that row's words and it keeps its mark; under "rows" the whole answer is set out as
# [printed mark, stretch, …], for a card whose rows were another part's.
def lifted(c, stretches):
    ws=[]
    for p,y0,y1,*x in stretches:
        x0,x1=x or (0,1); near=[]; ready=len(ws)
        take=lambda: ws.extend(sorted((w for m in near for w in m['ws'] if x0<=w[0]/m['W']<=x1), key=lambda w:w[0]))
        for l in page_lines(c['year'],c['paperFileid'],p):
            if not y0-0.002<=l['yf']<=y1+0.002: continue
            if near and l['yf']-near[0]['yf']<=0.005: near.append(l)
            else: take(); near=[l]
        take()
        if len(ws)==ready: raise ValueError(f"{c['id']}: nothing printed at {p} {y0}-{y1}")
    # One mark is misprinted "[1[" and set against its figure.
    return ' '.join(re.sub(r'\[\d\[$','',t) for *_,t in ws if not MARK.match(t) and not BOX.match(t))
ROW_SPANS=json.load(open(os.path.join(HERE, 'acc_row_spans.json')))
dropped={}
for cid,spans in ROW_SPANS.items():
    c=next(c for c in cards if c['id']==cid)
    if 'drop' in spans:
        out.pop(cid,None); dropped[cid]=spans['drop']; continue
    if 'rows' in spans:
        out[cid]={'scale':1,'how':'span','rows':[{'text':lifted(c, st),'figure':None,'marks':m,'p':st[0][0],'y':0} for m,*st in spans['rows']]}
        if sum(r['marks'] for r in out[cid]['rows'])!=c['totalMarks']: raise ValueError(f"{cid}: the set-out marks do not make {c['totalMarks']}")
        continue
    for rid,stretches in spans.items():
        r=out[cid]['rows'][int(rid[1:])-1]; r['text']=lifted(c, stretches); r['figure']=None
def row_id(i, r): return f"r{i+1}"
sidecar={}
for cid in sorted(out):
    v=out[cid]
    rows=[]
    for i,r in enumerate(v['rows']):
        row={'id':row_id(i,r),'text':repaired(r['text']),'marks':r['marks'],'page':r['p']}
        if r.get('figure'): row['figure']=repaired(r['figure'])
        if r.get('block'): row['block']=True
        if r.get('inferred'): row['inferred']=True
        rows.append(row)
    sidecar[cid]={'how':v['how'],'rows':rows}
reasons={}
for b in bad:
    key=eval(b[0]); year,level,fid,q=key
    for c,tp in groups[key]:
        if c['id'] not in out and c['id'] not in gridcards: reasons[c['id']]=b[1]+' over the question; '+b[4]
for cid in gridcards: reasons[cid]='figures sit in a grid the geometry cannot label'
for c in cards:
    if c['id'] not in out and c['id'] not in reasons: reasons[c['id']]='task key or heading not read'
reasons.update(dropped)
review=json.load(open('scripts/markbank/authored/accounting-answer-review-20261028.json'))
by_id={c['id']:c for c in cards}
review_ids=set()
checked_sources={}
for item in review['tasks']:
    cid=item['id']
    if cid in review_ids or cid not in by_id:
        raise ValueError(f'{cid}: duplicate or unknown reviewed task')
    review_ids.add(cid)
    c=by_id[cid]; source=item['source']
    expected=scheme_path(c['year'], c['paperFileid'])
    if source['path'] != expected:
        raise ValueError(f'{cid}: wrong reviewed source')
    if expected not in checked_sources:
        with open(expected,'rb') as pdf:
            checked_sources[expected]=hashlib.sha256(pdf.read()).hexdigest()
    if checked_sources[expected] != source['sha256']:
        raise ValueError(f'{cid}: source changed; repeat the visual review')
    if item['status']=='resolved':
        if cid in sidecar:
            print(f'{cid}: the reader now finds rows too; the reviewed rows stand', file=sys.stderr)
        rows=item['rows']
        if not rows or sum(r['marks'] for r in rows) != c['totalMarks']:
            raise ValueError(f'{cid}: reviewed marks do not sum to the published task total')
        if len({r['id'] for r in rows}) != len(rows) or any(
            not r['text'].strip() or r['marks']<=0 or r['page'] not in source['pages'] or r.get('inferred')
            for r in rows
        ):
            raise ValueError(f'{cid}: invalid reviewed row')
        sidecar[cid]={'how':'visual-review-20261028','rows':rows}
        reasons.pop(cid,None)
    elif item['status']=='retained-source':
        if cid in reasons:
            reasons[cid]=item['observation']+' '+item['nextAction']
    else:
        raise ValueError(f'{cid}: unknown review status')
# Row geometry can flatten fractions or interleave adjacent methods. Keep the
# original claim ids and marks. Recheck the page if either source has changed.
workings=json.load(open('scripts/markbank/authored/accounting-printed-workings.json'))
for cid, spec in workings.items():
    c=by_id[cid]
    path=scheme_path(c['year'], c['paperFileid'])
    if path not in checked_sources:
        with open(path,'rb') as pdf:
            checked_sources[path]=hashlib.sha256(pdf.read()).hexdigest()
    if spec['source'] != path or spec['sha256'] != checked_sources[path]:
        raise ValueError(f'{cid}: recheck the original scheme')
    entry=sidecar[cid]
    rows=entry['rows']
    digest=hashlib.sha256(json.dumps(rows,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    if digest != spec['rowsSha256'] or len(rows) != len(spec['text']):
        raise ValueError(f'{cid}: reviewed calculation inputs changed')
    for row,text in zip(rows,spec['text']):
        if not text.strip() or row.get('figure','') not in text or row['page'] not in spec['pages']:
            raise ValueError(f'{cid}: missing figure or wrong page')
        row['text']=text
    if 'result' in spec:
        entry['result']=spec['result']
    if 'alternative' in spec:
        other=spec['alternative']
        if (sum(r['marks'] for r in other) != c['totalMarks']
            or any(r['marks'] <= 0 or not r['text'].strip() or r['page'] not in spec['pages'] for r in other)
            or len({r['id'] for r in rows+other}) != len(rows)+len(other)):
            raise ValueError(f'{cid}: invalid alternative calculation')
        entry['alternativeRows']=other

sidecar=dict(sorted(sidecar.items()))
residue=[{'id':cid,'reason':reasons[cid]} for cid in sorted(reasons)]
if '--write' in sys.argv:
    json.dump({'note':'GENERATED by scripts/markbank/authoring/acc_rows.py from the scheme PDFs; do not edit by hand.','cards':sidecar}, open('components/MarkBank/cards/accounting/rows.json','w'), ensure_ascii=False, indent=1)
    json.dump({'note':'GENERATED by scripts/markbank/authoring/acc_rows.py: tasks whose scheme rows could not be lifted, with the reason.','tasks':residue}, open('scripts/markbank/authored/accounting-rows-residue.json','w'), ensure_ascii=False, indent=1)
    print(f'wrote rows for {len(sidecar)} tasks, {len(residue)} in the residue', file=sys.stderr)
