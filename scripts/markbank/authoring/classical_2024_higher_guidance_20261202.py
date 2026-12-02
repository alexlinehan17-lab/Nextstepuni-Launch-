#!/usr/bin/env python3
"""Add three source-checked 2024 Higher tasks without inventing model answers."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
from hist_topics import concept_for
ROOT=Path(__file__).resolve().parents[3]
BASE='6379618bbbbb8660db2d5fa808049b752242d125'
REVIEW=ROOT/'scripts/markbank/authoring/reviews/classical-2024-higher-guidance-20261202'
SOURCE=REVIEW.parent/'classical-studies-20261130/2024-hl'
MANIFEST='scripts/markbank/authored/classical-studies.json'
FILINGS='scripts/atlas-model/filings/classical-studies.json'
FIGURES='components/MarkBank/figures-classical-studies.json'
EXCLUSIONS='scripts/markbank/authoring/exclusions/classical-studies.json'
def old(path):return subprocess.check_output(['git','show',f'{BASE}:{path}'],cwd=ROOT,text=True)
def norm(text):return ' '.join(text.split())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def part(text,label):
    m=re.search(r'(?m)^\s*\('+label+r'\)\s+',text);assert m,(label,text)
    return re.split(r'(?m)^\s*\([a-z]\)\s+',text[m.end():],maxsplit=1)[0].strip()
def build():
    sources=json.loads((SOURCE/'sources.json').read_text())
    for s in sources:assert sha(ROOT/s['path'])==s['sha256']
    pages=json.loads((SOURCE/'paper-pages.json').read_text());schemes=json.loads((SOURCE/'scheme-pages.json').read_text())
    full=json.loads((REVIEW/'full-pages.json').read_text());regions=json.loads((REVIEW/'regions.json').read_text())
    for item in full+regions:
        assert item['visuallyChecked'] is True,item
        assert sha(ROOT/item['sourcePath'])==item['sourceSha256']
        assert sha(ROOT/item['reviewPath'])==item['imageSha256']
    assert len(full)==9 and len(regions)==13
    rs={x['key']:x for x in regions}
    bodies={n:pages[p-1]['text'].split('(20 marks)',1)[1].split('Leaving Certificate Examination',1)[0].strip() for n,p in [(1,3),(7,9),(9,11)]}
    questions={n:norm(part(bodies[n],'a' if n==7 else 'b')) for n in bodies}
    # The table is represented by its original blank print, not OCR row fragments.
    questions[7]=questions[7].split('Greek name of god / goddess',1)[0].strip()
    expected={1:'Briefly explain how one term from part (a) contributed to the success of its army.',7:'Complete the table below with the ancient Greek names and identifying features of three deities shown in Image I.',9:'Evaluate the effect of the language used in this extract, referring to two examples.'}
    assert questions==expected,questions
    macedonian=['sarissa','phalanx','wedge','companion cavalry','skirmishers'];roman=['legion','standard','gladius','palisade','auxiliary']
    for terms in [macedonian,roman]:
        for letter,term in zip('abcde',terms):assert re.search(r'(?m)^\s*'+letter+r'\. '+term+r'\s',bodies[1])
    intros={n:norm(re.split(r'(?m)^\s*\(a\)\s+',bodies[n],maxsplit=1)[0]) for n in [1,7]}
    stem1=intros[1]+'\n\nTerms from part (a):\nMacedonian Army: '+', '.join(macedonian)+'.\nRoman Army: '+', '.join(roman)+'.'
    passage=re.split(r'(?m)^\s*\(a\)\s+',bodies[9],maxsplit=1)[0];intro,quote=passage.split('Here all the crowd',1)
    stem9=norm(intro)+'\n\nHere all the crowd '+norm(quote)
    assert stem9.endswith('stretching out their hands in longing for the far shore.')
    s1=part(schemes[5]['text'].split('2.',1)[0],'b');s1=re.sub(r'^10\s+','',s1).strip()
    s7=part(re.split(r'(?m)^\s*7\.',schemes[8]['text'],maxsplit=1)[1],'a');s7=re.sub(r'\s+6\s*$','',s7).strip()
    q9scheme=re.split(r'(?m)^\s*9\.',schemes[9]['text'],maxsplit=1)[1]
    # PDF extraction places the right-hand tariff before the printed (b) label.
    q9scheme,n=re.subn(r'(?m)^\s*12\s+(?=\(b\)\s+12 marks, banded)', '\n', q9scheme);assert n==1
    s9=part(q9scheme,'b')
    entries={1:[norm(l) for l in s1.splitlines() if l.strip()],7:[norm(s7)],9:[norm(l) for l in s9.splitlines() if l.strip()]}
    assert entries[1]==['A brief explanation of one term’s contribution.','10 marks – full; clear explanation of contribution and fully accurate','7 marks – partial; some explanation of contribution, mostly accurate','4 marks – basic; only describes term, lacking engagement with contribution'],entries[1]
    assert entries[7]==['6 marks, 1 mark for Greek name of each goddess, 1 mark for each valid detail'],entries[7]
    assert entries[9]==['12 marks, banded','A clear evaluation, with analysis of two examples from extract','11-12: full – very good evaluation, using analysis of two examples','8-10: partial - good knowledge of text, using analysis of two examples.','5-7: incomplete - good knowledge, refers to at least one example, lacking analysis','1-4: basic - at least one accurate point'],entries[9]
    assert 'Zero marks awarded' in schemes[2]['text']
    figures=json.loads(old(FIGURES))
    for key in ['images-a-b','q7a-question-grid']:
        r=rs[key];web=ROOT/'public'/r['src'].lstrip('/');assert sha(web)==r['imageSha256']
        figures['classical-studies-2024-hl-'+key]={k:r[k] for k in ['src','alt','attribution']};figures['classical-studies-2024-hl-'+key]['md5']=hashlib.md5(web.read_bytes()).hexdigest()
    rows={1:[{'id':'response','kind':'criterion','verbatim':entries[1][0],'marks':10,'permittedMarks':[0,4,7,10],'contextNote':'\n'.join(entries[1][1:])}],9:[{'id':'response','kind':'criterion','verbatim':entries[9][1],'marks':12,'permittedMarks':list(range(13)),'contextNote':'\n'.join(entries[9][2:])}]}
    parts=[]
    for n in range(1,4):
        parts.extend([{'id':f'name-{n}','verbatim':f'Greek name of god / goddess — row {n}','marks':1,'permittedMarks':[0,1]},{'id':f'feature-{n}','verbatim':f'Identifying Feature — row {n}','marks':1,'permittedMarks':[0,1]}])
    rows[7]=[{'id':'grid','kind':'criterion','verbatim':entries[7][0].removeprefix('6 marks, '),'marks':6,'permittedMarks':list(range(7)),'parts':parts}]
    filings=json.loads(old(FILINGS));cards=[];records=[]
    for num,partlabel,marks,stem,topic,atlas,figure,readerkeys in [(1,'b',10,stem1,'2-1','power-and-identity','images-a-b',['images-a-b']),(7,'a',6,intros[7],'3-0','mythology','q7a-question-grid',['image-i']),(9,'b',12,stem9,'0-4','world-of-heroes',None,['q9-passage','q9b-question'])]:
        key=f'q{num}{partlabel}';card={'id':f'clas-2024-hl-{key}','subjectId':'classical-studies','level':'higher','year':2024,'section':'A','topicId':f'classical-studies-{topic}','conceptId':concept_for(questions[num]),'questionRef':f'2024 HL Q{num}({partlabel})','questionText':questions[num],'stem':stem,'tariffModel':{'kind':'fixed'},'totalMarks':marks,'coversAsks':1,'rows':rows[num]}
        bound=[rs[k] for k in readerkeys];illustration=num in [1,7]
        card['sourceMaterial']={'kind':'source-illustration' if illustration else 'source-question','label':{1:'Images A and B',7:'Image I',9:'PRINTED QUESTION'}[num],'title':{1:'Images A and B',7:'Image I',9:'The printed question and source'}[num],'pages':sorted({r['pdfPage'] for r in bound}),'regions':([{'p':r['pdfPage'],'r':r['region']} for r in bound] if len(bound)>1 else [bound[0]['region']]),'sourceFileid':'LC008ALP004BV' if illustration else 'LC008ALP000EV','attribution':'SEC Leaving Certificate Classical Studies 2024 Higher Level'+(', Paper X' if illustration else '')+' — © State Examinations Commission.','presentationNote':'The original printed source required for this question.'}
        if figure:card.update(questionFigureKey='classical-studies-2024-hl-'+figure,questionFigureIncludesPrompt=num==7)
        cards.append(card);filings['asks'][card['id']]=[[f'classical-studies-higher-{atlas}'],'x']
        records.append({'id':card['id'],'questionText':card['questionText'],'completeStem':stem,'schemePdfPage':{1:6,7:9,9:10}[num],'completePublishedEntry':'\n'.join(entries[num]),'questionRegionKeys':{1:['q1b-question'],7:['q7a-question-grid'],9:['q9b-question']}[num],'contextRegionKeys':{1:['q1-intro','q1-macedonian-terms','q1-roman-terms','images-a-b'],7:['q7-intro','image-i'],9:['q9-passage']}[num],'readerRegionKeys':readerkeys,'selectionAnalysis':{1:'One open term choice from the full ten-term prior list, one whole ten-mark explanation; no combination fan-out.',7:'One three-row table; six independent one-mark cells explicitly supported by the scheme. No named model answer or inferred dependency between cells.',9:'One twelve-mark evaluation using two examples. The examples are requirements of one response, not separately priced six-mark slots.'}[num],'boundary':'Own prompt only, complete required shared context; no preceding/following assessment instruction or scheme row.','zeroEvidence':'Scheme PDF3 explicitly defines Zero as Zero marks awarded. No general zero sentence is borrowed from another year.','sourceTerminology':('Paper says deities / god or goddess; scheme says goddess. Both exact wordings are retained. The app supplies no additional accepted name and does not resolve or expand the published scheme.' if num==7 else 'Original own wording retained.')})
    excluded=json.loads(old(EXCLUSIONS));removed={c['questionRef'] for c in cards};afterExclusions=[x for x in excluded if x['ref'] not in removed];assert len(excluded)-len(afterExclusions)==3
    assert len(cards)==3 and sum(c['totalMarks'] for c in cards)==28
    return cards,figures,filings,afterExclusions,{'base':BASE,'sources':sources,'cards':records}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');args=p.parse_args()
    cards,figures,filings,excluded,record=build();original=old(MANIFEST);before=json.loads(original)
    assert len(before)==599 and not ({c['id'] for c in cards}&{c['id'] for c in before})
    outputs=[(MANIFEST,before+cards),(FIGURES,figures),(FILINGS,filings),(EXCLUSIONS,excluded)]
    if args.write:
        for path,after in outputs:assert json.loads((ROOT/path).read_text()) in [json.loads(old(path)),after],path
        suffix=json.dumps(cards,ensure_ascii=False,indent=2)[1:-1].strip('\n');(ROOT/MANIFEST).write_text(original.rstrip()[:-1].rstrip()+',\n'+suffix+'\n]\n')
        for path,after in outputs[1:]:(ROOT/path).write_text(json.dumps(after,ensure_ascii=False,indent=None if path==FILINGS else (1 if path==EXCLUSIONS else 2),separators=(',',':') if path==FILINGS else None)+'\n')
        (REVIEW/'cards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n');(REVIEW/'source-records.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    for path,after in outputs:assert json.loads((ROOT/path).read_text())==after,path
    print('Three 2024 Higher tasks /28 marks; all599 prior full objects and filing joins preserved.')
if __name__=='__main__':main()
