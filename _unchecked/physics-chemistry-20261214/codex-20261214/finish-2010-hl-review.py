from pathlib import Path
import sys, pprint
sys.path.insert(0, 'scripts/markbank/authoring')
import pc_paper
p = pc_paper.Paper(2010, 'hl')
def t(*ns): return ' '.join(p.segs[n].text for n in ns)
def pt(n, m, **opts): return ('pt', n, m, opts) if opts else ('pt', n, m)
def group(q, rows, stem=None, **kw): return dict(question=q, rows=rows, stem=stem or [], **kw)
P = 'physics-and-chemistry-'
ctx = [t(374,375,376), t(377,378,379,380), t(381,382)]
D = {
 'Q9(a)': dict(split=[
  group(t(384).split(' (ii)')[0], [pt(0,3),pt(1,3)], roman='i'),
  group(t(384).split('(ii) ')[1], [pt(0,3,unit='Q9(a)(ii)')], ['Define'], roman='ii'),
  group(t(385), [pt(1,3,unit='Q9(a)(ii)')], at='Q9(a)'),
  group(t(386), [pt(2,3,unit='Q9(a)(ii)')], [t(385)], at='Q9(a)')], picture=False, topic=P+'8-2'),
 'Q9(b)': dict(split=[
  group(t(389),[pt(0,3)]),
  group(t(390),[pt(1,3),pt(2,3)])], picture=False, topic=P+'8-2'),
 'Q9(d)': dict(split=[
  group(t(401).split('(d) ')[1],[pt(0,6)]),
  group(t(402),[pt(1,3)],ctx),
  group(t(403),[pt(2,3),pt(3,3,note=0)],ctx)], picture=False, topic=P+'8-2'),
 'Q9(e)(i)': dict(stem=ctx+[t(406),t(412)],rows=[pt(0,3),
  ('region',23,[(55,105,435,138)],3),('region',23,[(55,140,350,170)],3)],picture=False),
 'Q9(e)(ii)': dict(stem=ctx+[t(406),t(412)],picture=False),
 'Q8(b)(iii)': dict(split=[
  group(t(357).split('(iii) ')[1],[pt(0,3)],[t(356)]),
  group(t(358),[pt(1,6,note=0)],at='Q8(b)'),
  group(t(359),[pt(2,3),pt(3,3),pt(4,3)],at='Q8(b)',
        note='The scheme prints a 4×3 heading but only three answer lines, each priced …3. These nine marks make the paper’s total of 24 for Q8(b).')],picture=False),
}
silver = [t(445,446,447)]
charge = [t(455,457)]
F15 = dict(page=8,rect=(375,296,569,480),alt='Figure 15: a silver electrode labelled Ag and an iron key labelled Fe are immersed in AgNO₃ solution; a battery and ammeter complete the circuit.')
D.update({
 'Q10(a)':dict(split=[group(t(417,418),[pt(0,6,note=0)]),group(t(419),[pt(1,3)])],picture=False),
 'Q10(d)':dict(question=t(432,434,435,436,437,438,439,440,441,442)),
 'Q10(e)':dict(split=[
  group(t(448),[pt(0,3),pt(1,3)]),
  group(t(449),[pt(2,3),pt(3,3)]),
  group(t(451,452),[pt(4,3),pt(5,3)],silver,qfigure=F15),
  group(t(460),[pt(6,3,note=0)],silver+charge+[t(458)],roman='i')],picture=False),
 'Q10(e)(ii)':dict(question=t(463),stem=silver+charge+[t(458),t(466)],picture=False),
 'Q12(a)':dict(split=[group(t(502),[pt(0,3),pt(1,3)]),group(t(503),[pt(2,3),pt(3,3)])],picture=False),
 'Q12(a)(ii)':dict(split=[
  group(t(508),[pt(0,3,note=0)],[t(504)]),
  group(t(509),[pt(1,2)],[t(504,506,508)],at='Q12(a)'),
  group(t(510),[pt(2,2)],[t(504,506,508),t(509)],at='Q12(a)')],picture=False),
 'Q12(b)(ii)':dict(split=[
  group(t(513,514),[pt(0,3),pt(1,3),('any',[[2,3]],1,[2],{'sep':','})],roman='i',span='ii'),
  group(t(515),[pt(5,3),pt(6,3)],at='Q12(b)'),
  group(t(516,517),[('any',[[7,8]],1,[2],{'sep':'/'})],at='Q12(b)')],picture=False),
})
path=Path('scripts/markbank/authoring/pc_2010_hl.py')
base=path.read_text().split('\n# Codex final text and formula review')[0]
extra = '''
# Codex final text and formula review — 14 December 2026.
# Every region is a source rectangle, read by the formula-aware PDF reader.
LEDGER['Q2(ii)']['split'][0]['rows'].append(('rp',1,6,{'route':'formula'}))
LEDGER['Q2(ii)']['split'][4]['rows'][-1] = ('region',6,[(55,630,540,665),(55,665,150,680)],3)
LEDGER['Q3(d)']['rows'][-1] = ('region',8,[(55,690,540,720),(55,720,350,738)],3,{'note':'[approximate method …maximum 6]'})
LEDGER['Q3(e)(ii)']['rows'][-1] = ('region',9,[(55,226,240,255)],3)
LEDGER['Q5(i)']['rows'][1] = ('region',12,[(55,355,275,385)],3)
LEDGER['Q5(iii)']['split'][2]['rows'][0] = ('region',13,[(55,272,205,310)],3)
LEDGER['Q8(c)']['split'][3]['rows'] = [('region',21,[(55,76.5,300,92)],3,{'unit':'Q8(c)(ii)'})]
LEDGER['Q4(b)']['split'][3].update(stem=[_FIG6,_Q4DATA,_Q4GRAPH],qfigure=_Q4TABLE)
_alpha = LEDGER['Q6(d)']['split']
_alpha[:1] = [dict(stem=[_PO],question='What is an alpha particle?',rows=[('pt',0,3),('pt',1,3)],note='The scheme prints a heading of 3 but two answer lines priced …3; with the following 3-mark ask these make the paper’s subtotal of 9.'),dict(stem=[_PO],question='How far can alpha particles penetrate air?',rows=[('pt',2,3,{'note':0})])]
for _g in _alpha: _g.pop('by_mark',None)
'''
extra += 'LEDGER.update('+pprint.pformat(D,width=110,sort_dicts=False)+')\n'
extra += "LEDGER['Q8(b)(iii)']['split'][2].update(stem=[_FIG13S],qfigure=_FIG13)\n"
extra += "\n# Final topic read: each ask's subject, not incidental vocabulary.\n"
extra += "for _label,_suffix in {'Q1(h)':'1-3','Q1(i)':'1-3','Q1(m)':'6-17','Q3(c)':'5-0','Q3(e)(ii)':'5-1'}.items():\n    LEDGER.setdefault(_label,{})['topic']='physics-and-chemistry-'+_suffix\n"
extra += "\n# Own-context continuation review: retain the source fragment, not its preceding instruction.\n_w=LEDGER['Q4(a)']['split'][2]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('What are '), ('Q4(a)',2,_w['stem'])\n_w['stem']=[_w['stem'][0][9:]]\n_w=LEDGER['Q9(a)']['split'][3]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('What is '), ('Q9(a)',3,_w['stem'])\n_w['stem']=[_w['stem'][0][8:]]\n_w=LEDGER['Q10(c)']['split'][2]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('What is observed when '), ('Q10(c)',2,_w['stem'])\n_w['stem']=[_w['stem'][0][22:]]\n_w=LEDGER['Q11(ii)']['split'][3]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q11(ii)',3,_w['stem'])\n_w['stem']=[_w['stem'][0][5:]]\n"
path.write_text(base+extra)
