from pathlib import Path
import json,hashlib,re,datetime
base=Path(__file__).parent
out=base/'concrete-five'
assert not out.exists()
out.mkdir()
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,d:p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
contracts=read(base/'assessment-contracts.json');meta=read(base/'own-crops.json');records={r['name']:r for r in meta['records']}
audit=read(base/'audit-source-assessment-review-20261202.json');serving=read(base.parents[1]/'serving-review/classical-2010-higher-athens-independent-20261202.json')
assert sha(base/'assessment-contracts.json')==audit['contractsSha256']==serving['contractsSha256']
for r in records.values():assert sha(base/r['file'])==r['sha256'] and sha(Path(r['source']))==r['sourceSha256']
def paragraphs(raw):
 raw=raw.replace('\uf0b7','•').strip()
 # PDF line wraps are not paragraphs. Preserve every blank-line boundary and each bullet.
 raw=re.sub(r'•\s*\n\s*','• ',raw)
 pieces=[]
 for para in re.split(r'\n[ \t]*\n+',raw):
  bullets=re.split(r'(?=•)',para)
  pieces.append('\n'.join(' '.join(x.split()) for x in bullets if x.strip()))
 result='\n\n'.join(pieces)
 assert result.split()==raw.split()
 return result
attribution='SEC Leaving Certificate Classical Studies 2010 Higher Level — © State Examinations Commission.'
def material(names,scheme=False):
 selected=[records[n] for n in names]
 s=dict(kind='source-question',label='ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION',title='The original marking guidance for this question' if scheme else 'The printed question and necessary context',pages=list(dict.fromkeys(r['page'] for r in selected)),regions=[dict(p=r['page'],r=r['region']) for r in selected],sourceFileid=Path(selected[0]['source']).stem,attribution=attribution,presentationNote='The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.')
 if scheme:s['documentKind']='scheme'
 return s
cards=[];bindings=[];formatted=[];filings=[]
general=' '.join((base/'general-valid-points.txt').read_text().split())
assert general=='N.B. Answers may contain valid points other than those listed.'
for t in contracts['tasks']:
 ident=t['id']
 if ident=='t1iia':continue
 part=ident[2:];letters=re.fullmatch(r'([ivx]+)([ab]?)',part);roman,letter=letters.groups()
 c=dict(id=t['futureCardId'],subjectId='classical-studies',level='higher',year=2010,section=f'Topic 1({roman})',topicId='classical-studies-legacy-1',conceptId='2010-higher-athens-'+ident,questionRef=f'2010 HL Topic 1({roman})'+(f' Q({letter})' if letter else ''),questionText=t['question'],totalMarks=t['marks'],coversAsks=1,tariffModel={'kind':'fixed' if ident=='t1iib' else 'questionTotal'})
 if ident=='t1iib':c['stem']=' '.join((base/'alcibiades-named-context.txt').read_text().split())
 elif ident in ['t1iiia','t1iiib']:c['stem']=t['namedContext']
 if ident=='t1iv':
  phrase=' In your view,';assert c['questionText'].count(phrase)==1;c['questionText']=c['questionText'].replace(phrase,'\n\nIn your view,')
 assert c['questionText'].split()==t['question'].split()
 guidance=paragraphs(t['completeOwnPrintedGuidance'])
 if ident=='t1iib':
  c['rows']=[dict(id='supported-reasons',kind='anyN',verbatim=guidance,marks=None,openList=True,group={'claimMax':2,'perOptionSteps':[8,7],'options':[],'responseSlotsOnly':True},contextNote=general)]
 else:
  c['answerPresentation']='reference';c['rows']=[dict(id='guidance',kind='point',verbatim=guidance,marks=None),dict(id='other-valid-points',kind='point',verbatim=general,marks=None)]
 c['sourceMaterial']=material(t['questionSourceNames']);c['additionalSourceMaterials']=[material(t['schemeSourceNames'],True)];c['notes']='Source-only concrete draft; independent final-object/runtime/approved-design acceptance pending. All source words and paragraphs retained; no runtime authoring.'
 cards.append(c);formatted.append({'id':c['id'],'wordsExact':True,'blankLineBoundariesPreserved':True,'bulletGlyphMapping':'PDF Symbol private-use U+F0B7 to equivalent displayed bullet U+2022' if '\uf0b7' in t['completeOwnPrintedGuidance'] else None})
 reason={'t1i':'Own evaluation of Athenian democratic government and its conduct of war.','t1iib':'Own reasoned evaluation of the named Athenian statesman and his political/military actions; either stance allowed.','t1iiia':'Own account of the named Battle of Amphipolis and its military events.','t1iiib':'Own political consequences of the named battle for the course of the war.','t1iv':'Explicit official historical-writing/source-analysis dimension of Power and Identity, independently adjudicated after initial blind gap; retains2010legacy1.'}[ident]
 filings.append({'id':c['id'],'heading':'classical-studies-higher-power-and-identity','legacyTopic':'1','reason':reason})
 for s,names in [(c['sourceMaterial'],t['questionSourceNames']),(c['additionalSourceMaterials'][0],t['schemeSourceNames'])]:
  for n in names:
   r=records[n];bindings.append(dict(id=c['id'],label=s['label'],documentKind='markingschemes' if s.get('documentKind')=='scheme' else 'exampapers',sourceFileid=s['sourceFileid'],page=r['page'],region=r['region'],file='../'+r['file'],sha256=r['sha256']))
assert len(cards)==5 and sum(c['totalMarks'] for c in cards)==165 and len(bindings)==19
write(out/'draft-cards.json',cards);write(out/'formatting-proof.json',formatted);write(out/'author-final-filings.json',{'priorFrozenReaderA':'../reader-a-filings.json','historiographyAdjudication':'../../../serving-review/classical-2010-higher-athens-historiography-adjudication-20261202.json','filings':filings})
pdfs={r['source']:r['sourceSha256'] for r in records.values()};write(out/'source-proof.json',{'originalSources':[{'path':p,'sha256':h} for p,h in pdfs.items()],'ownSourceRegionBindings':bindings})
write(out/'independent-review-packet.json',{'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'draftSha256':sha(out/'draft-cards.json'),'sourceProofSha256':sha(out/'source-proof.json'),'acceptedOriginalContractsSha256':sha(base/'assessment-contracts.json'),'cards':5,'printedPracticeMarks':165,'ownReaderBindings':19,'sharedResponseContract':'f3526dc3db913719568dcdb0fabdbbb8b5e11cf4','wholeReferenceIDs':['clas-2010-hl-'+x for x in ['t1i','t1iiia','t1iiib','t1iv']],'responseSlotsCard':'clas-2010-hl-t1iib','allocation':[8,7],'paragraphPresentation':'Whitespace-only linewrap cleanup preserves blank lines and each original bullet; PDF Symbol bullet maps to displayedbullet. Two-page fullguidance stays contiguous. Quote/prompt in t1iv separated at original logical boundary. No word changes.','requiredReview':['All own question/source boundaries and named context; no neighbouring ask.','Every original paragraph, bullet, condition and general instruction; no allocation-only row.','Four whole references0/0 and two neutral supported-response slots8/7 with either stance/evidence, no arbitrary sentence prices.','Per-ask filing follows retained blind decisions and explicit historiography adjudication; no whole-topic inference.'],'heldSeparate':'t1iia35 all-five-events allocation12/12/11 awaits distinct contract; no genericthreepoints or fallback.','runtimeAuthored':False,'visualAccepted':False})
print('Prepared5concrete source drafts/165marks/19ownbindings:',sha(out/'draft-cards.json'))
