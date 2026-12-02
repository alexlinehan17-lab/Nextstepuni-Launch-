#!/usr/bin/env python3
"""Append six complete 2025 Higher responses at their published mark boundaries."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
from hist_topics import concept_for
ROOT=Path(__file__).resolve().parents[3]
BASE='94ea53ef56cf249eb9820f37bcdd32599b030be6'
REVIEW=ROOT/'scripts/markbank/authoring/reviews/classical-2025-higher-guidance-20261202'
SOURCE=REVIEW.parent/'classical-studies-20261130/2025-hl'
MANIFEST='scripts/markbank/authored/classical-studies.json'
FILINGS='scripts/atlas-model/filings/classical-studies.json'
FIGURES='components/MarkBank/figures-classical-studies.json'
def old(path):return subprocess.check_output(['git','show',f'{BASE}:{path}'],cwd=ROOT,text=True)
def norm(text):return ' '.join(text.split())
def part(text,label):
    found=re.search(r'(?m)^\s*\('+label+r'\)\s+',text);assert found,(label,text)
    tail=text[found.end():];return re.split(r'(?m)^\s*\([a-z]\)\s+',tail,maxsplit=1)[0].strip()
def paper_body(text):return text.split('Leaving Certificate Examination',1)[0].split('(20 marks)',1)[-1].strip()
def scheme_question(text,num):
    found=re.search(r'(?m)^\s*'+str(num)+r'\.\s*',text);assert found
    return re.split(r'(?m)^\s*\d+\.\s+',text[found.end():],maxsplit=1)[0].strip()
def build():
    sources=json.loads((SOURCE/'sources.json').read_text())
    for s in sources:assert hashlib.sha256((ROOT/s['path']).read_bytes()).hexdigest()==s['sha256']
    paper=json.loads((SOURCE/'paper-pages.json').read_text());scheme=json.loads((SOURCE/'scheme-pages.json').read_text())
    zero=norm(scheme[5]['text'].split('General Information:',1)[1].split('Section A',1)[0]);assert zero=='0 marks given if an answer is not attempted or not valid according to marking scheme.'
    regions={x['key']:x for x in json.loads((REVIEW/'regions.json').read_text())}
    for r in regions.values():
        assert r['visuallyChecked'] is True,r['key']
        assert hashlib.sha256((ROOT/r['sourcePath']).read_bytes()).hexdigest()==r['sourceSha256']
        assert hashlib.sha256((ROOT/r['reviewPath']).read_bytes()).hexdigest()==r['imageSha256']
    figures=json.loads(old(FIGURES))
    for key in ['image-b','images-c-d','image-g']:
        r=regions[key];web=ROOT/'public'/r['src'].lstrip('/');assert hashlib.sha256(web.read_bytes()).hexdigest()==r['imageSha256']
        figures['classical-studies-2025-hl-guidance-'+key]={k:r[k] for k in ['src','alt','attribution']};figures['classical-studies-2025-hl-guidance-'+key]['md5']=hashlib.md5(web.read_bytes()).hexdigest()
    bodies={n:paper_body(paper[p-1]['text']) for n,p in [(2,4),(3,5),(5,7),(8,11),(9,12)]}
    stems={n:norm(re.split(r'(?m)^\s*\(a\)\s+',bodies[n],maxsplit=1)[0]) for n in [2,3,5,9]}
    technique_list=re.search(r'1\. epithet\s+2\. simile\s+3\. ecphrasis\s+4\. in medias res',bodies[2]).group()
    stems[2]+='\n\nBelow are other storytelling techniques used in epic poetry.\n'+norm(technique_list)
    preface,quote=stems[3].split('Since this trouble',1);stems[3]=preface.strip()+'\n\nSince this trouble'+quote
    passages=re.split(r'(?m)^\s*\(a\)\s+',paper_body(paper[9]['text']),maxsplit=1)[0]
    aheading='Extract A: Arrian, Alexander the Great';bheading='Extract B: Plutarch, Julius Caesar'
    instruction,a=passages.split(aheading,1);a,b=a.split(bheading,1)
    stems[8]='\n\n'.join([norm(instruction),aheading+' ☐',norm(a),bheading+' ☐',norm(b)])
    assert stems[8].endswith('got most of them into his power.') and 'the way to undo the knot.' in stems[8]
    assert stems[3].endswith('empire with Ocean…')
    specs=[('q2c',2,'c',14,list(range(15)),6,'0-3','world-of-heroes','image-b'),('q3b',3,'b',6,[0,2,4,6],6,'0-4','world-of-heroes',None),('q5a',5,'a',10,list(range(11)),7,'1-3','roman-spectacle','images-c-d'),('q5b',5,'b',10,[0,4,8,10],7,'1-3','roman-spectacle','images-c-d'),('q8b',8,'b',10,[0,4,8,10],9,'2-4','power-and-identity',None),('q9b',9,'b',10,[0,4,8,10],9,'3-2','funerary-practices','image-g')]
    cards=[];records=[];filings=json.loads(old(FILINGS))
    for key,num,label,marks,allowed,sp,topic,atlas,figure in specs:
        question=norm(part(bodies[num],label))
        entry=part(scheme_question(scheme[sp-1]['text'],num),label)
        # Scheme footers are page furniture, never an award or a descriptor.
        entry=re.sub(r'\n\s*\d+\s*$', '',entry).strip()
        groups=[]
        for line in entry.splitlines():
            line=line.strip()
            if not line:continue
            if not groups or re.match(r'^\d+(?:\s*-\s*\d+)? marks?\s*[–:]',line):groups.append(line)
            else:groups[-1]+=' '+line
        assert groups[0].endswith(f'({marks} marks)'),(key,groups)
        descriptor=groups[0][:-len(f'({marks} marks)')].rstrip()
        assert len(groups)==(5 if key=='q2c' else 4),(key,groups)
        row={'id':'response','kind':'criterion','verbatim':descriptor,'marks':marks,'permittedMarks':allowed,'contextNote':'\n'.join([*groups[1:],zero])}
        card={'id':f'clas-2025-hl-{key}','subjectId':'classical-studies','level':'higher','year':2025,'section':'A','topicId':f'classical-studies-{topic}','conceptId':concept_for(question),'questionRef':f'2025 HL Q{num}({label})','questionText':question,'stem':stems[num],'tariffModel':{'kind':'fixed'},'totalMarks':marks,'rows':[row],'coversAsks':1}
        sourcekeys=[figure] if figure else (['q8-passages','q8b-question'] if key=='q8b' else ['q3b-question'])
        rs=[regions[k] for k in sourcekeys]
        if figure:card.update(questionFigureKey='classical-studies-2025-hl-guidance-'+figure,questionFigureIncludesPrompt=False)
        card['sourceMaterial']={'kind':'source-illustration' if figure else 'source-question','label':{'image-b':'Image B','images-c-d':'Images C and D','image-g':'Image G'}.get(figure,'PRINTED QUESTION'),'title':{'image-b':'Image B','images-c-d':'Images C and D','image-g':'Image G'}.get(figure,'The printed question and source' if key=='q8b' else 'The printed question'),'pages':[r['pdfPage'] for r in rs],'regions':[r['region'] for r in rs],'sourceFileid':'LC008ALP004BV' if figure else 'LC008ALP000EV','attribution':'SEC Leaving Certificate Classical Studies 2025 Higher Level'+(', Paper X' if figure else '')+' — © State Examinations Commission.','presentationNote':'The original printed source required for this question.'}
        cards.append(card);filings['asks'][card['id']]=[[f'classical-studies-higher-{atlas}'],'x']
        records.append({'id':card['id'],'questionText':question,'completeStem':stems[num],'paperPdfPage':regions[key+'-question']['pdfPage'],'schemePdfPage':sp,'completePublishedEntry':entry,'generalZeroRule':zero,'permittedMarks':allowed,'questionRegion':regions[key+'-question'],'schemeRegion':regions[key+'-scheme'],'readerRegionKeys':sourcekeys,'selectionAnalysis':'One complete response at its own printed mark boundary; examples or alternative supporting works remain within it. No finite combination expansion.','boundary':'Only the own question in typed text/printed question region; necessary shared passages/images retained without adjacent asks. Q2c retains the neutral four-technique list and diagram, excluding the part(b) matching task.','guidance':'Complete source guidance once; whole-response marks, with no invented per-sentence or fixed per-point allocation.'})
    assert len(cards)==6 and sum(c['totalMarks'] for c in cards)==60
    return cards,figures,filings,{'base':BASE,'sources':sources,'cards':records}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');args=p.parse_args()
    cards,figures,filings,record=build();original=old(MANIFEST);before=json.loads(original)
    assert len(before)==542 and not ({c['id'] for c in before}&{c['id'] for c in cards})
    if args.write:
        for path,after in [(MANIFEST,before+cards),(FIGURES,figures),(FILINGS,filings)]:assert json.loads((ROOT/path).read_text()) in [json.loads(old(path)),after],path
        suffix=json.dumps(cards,ensure_ascii=False,indent=2)[1:-1].strip('\n');(ROOT/MANIFEST).write_text(original.rstrip()[:-1].rstrip()+',\n'+suffix+'\n]\n')
        (ROOT/FIGURES).write_text(json.dumps(figures,ensure_ascii=False,indent=2)+'\n');(ROOT/FILINGS).write_text(json.dumps(filings,ensure_ascii=False,separators=(',',':'))+'\n')
        (REVIEW/'cards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n');(REVIEW/'source-records.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    assert json.loads((ROOT/MANIFEST).read_text())==before+cards
    assert json.loads((ROOT/FIGURES).read_text())==figures
    assert json.loads((ROOT/FILINGS).read_text())==filings
    print('Six 2025 Higher responses /60 published marks; all542 prior full authored objects and joins unchanged.')
if __name__=='__main__':main()
