#!/usr/bin/env python3
"""Prepare original-based discovery filings and all25 source categories; no product import."""
import json,pathlib,hashlib,datetime,subprocess,re
r=pathlib.Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
contracts=json.loads((r/'ordinary-art-philosophy-source-contracts.json').read_text())['contracts']
prior=json.loads((r/'ordinary-literature-filings-and25-source-categories.json').read_text())
co='/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203';main='8797df1ec5a756900dc3c99cc8d57a3b93d790d4'
read=lambda p:subprocess.check_output(['git','--no-lazy-fetch','show',main+':'+p],cwd=co)
b=read('data/atlasModel/headings.json');assert hashlib.sha256(b).hexdigest()==prior['catalogSha256']
subjects=json.loads(b)['subjects'];subject,=[s for s in subjects if s['subjectId']=='classical-studies'];allowed={t['id'] for t in subject['topics'] if t['level']=='ordinary'}
registry=read('curriculumRegistry.ts');assert hashlib.sha256(registry).hexdigest()==prior['registrySha256']
reasons={
't8ia':('temples','Architectural order of the Temple of Hera at Paestum.'),
't8ib':('temples','Architectural comparison dating the Temple of Hera before the Parthenon.'),
't8ic':('temples','Identification of pediment, triglyph and architrave on the temple.'),
't8iia':('art-and-material-culture','Identification of the kouros sculptural type.'),
't8iib':('art-and-material-culture','Period attribution of the kouros from its sculptural features.'),
't8iic':('art-and-material-culture','Stylistic features of the kouros period.'),
't8iiia':('mythology','Identification of Hermes and Dionysos as the two gods depicted.'),
't8iiib':('art-and-material-culture','Attribution of the sculpture to its sculptor.'),
't8iiic':('art-and-material-culture','Period of the sculpture.'),
't8iiid':('art-and-material-culture','Sculptural style, facial expression and drapery.'),
't8iva':('art-and-material-culture','Identification of the narrative subject of the Gaul sculpture, not a mythological story.'),
't8ivb':('art-and-material-culture','Hellenistic style, emotional treatment, movement and realism.'),
't8ivc':('art-and-material-culture','An informed aesthetic response to the sculpture.'),
't9ia':('philosophy','The Magnificent Myth as justification for the ideal state’s class division.'),
't9ib':('philosophy','The roles of the ideal state’s three classes.'),
't9ic':('philosophy','A reasoned choice of class within Plato’s ideal state.'),
't9iia':('philosophy','Socrates’ rules for the Guardians’ food, housing and property.'),
't9iib':('philosophy','The rationale for the Guardians’ rules.'),
't9iiia':('philosophy','Plato’s Simile of the Cave.'),
't9iiib':('philosophy','Interpretation of the Cave simile.'),
't9iva':('philosophy','Socrates’ explanation of the origin of society.'),
't9ivb':('philosophy','The philosophical account of primitive society’s development into a civilized society.'),
't10ia':('art-and-material-culture','Identification of the Pont du Gard aqueduct.'),
't10ib':('art-and-material-culture','Construction, levels, dimensions and maintenance features of the aqueduct.'),
't10ic':('art-and-material-culture','Practical/aesthetic judgement of the aqueduct’s functional good taste.'),
't10iia':('art-and-material-culture','Identification of Trajan’s Column as the pictured monument.'),
't10iib':('art-and-material-culture','The campaign commemorated by this specific monument, within its subject and iconography.'),
't10iic':('art-and-material-culture','The monument’s structure and continuous narrative relief technique.'),
't10iiia':('mythology','Identity of the mythological figures Achilles and Diomedes/Odysseus.'),
't10iiib':('mythology','The mythic episode of Achilles disguised as a girl and discovered by the Greek heroes.'),
't10iiic':('art-and-material-culture','The painter’s use of colour, expression, lines and objects for dramatic tension.'),
't10iva':('roman-spectacle','Overall design and enclosed performance/audience space of the Roman theatre.'),
't10ivb':('roman-spectacle','The theatre’s scaenae frons as the architectural back scene.'),
't10ivc':('roman-spectacle','Weather protection for spectators in a Roman theatre.'),
}
assert len(reasons)==34
filings=[]
for c in contracts:
 key=c['sourceKey'];heading,reason=reasons[key];heading='classical-studies-ordinary-'+heading;assert heading in allowed
 topic=f"classical-studies-legacy-{c['topic']}";assert topic.encode() in registry
 filings.append({'sourceKey':key,'canonicalTopicId':topic,'year':2012,'level':'ordinary','canonicalReason':'Printed ten-topic syllabus; preserve stable legacy topic IDs.','headings':[heading],'reason':reason,'status':'OWNER_PROPOSAL_PENDING_INDEPENDENT_COMPARISON'})
dispositions={
'S1':'All three original Ordinary2012 paper/scheme/PaperX PDF identities and hashes verified. No recordings/video. Hosted source links remain a later concrete-card check.',
'S2':'123 source references across34tasks:63question/context,34scheme,25picture references and1general. All89 final unique images actually inspected, including the re-rendered one-crop boundary correction. Current app reader remains unaccepted.',
'S3':'Complete original asks, totals, labels and8figures retained; actual native-size crops inspected. No current phone/laptop app acceptance implied.',
'S4':'Shared stems retained for the named photographs and Plato’s classes. Seven tasks need extra neutral context. Every25illustratedtask carries its complete required image. No sibling ask or answer is introduced as context.',
'S5':'34independently marked tasks; no finite printed choice pools. Named labels/identities/roles remain named, open illustrative features are not compulsory lists, whole-response tasks remain whole.',
'S6':'Not applicable: no gap-fill questions in this source batch.',
'S7':'FigureA’s a/b/c labels and arrows stay attached to the temple. Three class roles are preserved as named requirements, with no invented substantive answers or table.',
'S8':'EarlyArchaic10 OR Archaic7 is exclusive, maximum10. Achilles5 AND (Diomedes OR Odysseus)5 remains two components. Open stylistic evidence is not a finite answer bank.',
'S9':'Full general Ordinary guidance applies. T10ivb explicitly credits relevant overlap with(a). No answer-pool duplication or independent scoring of alternative names.',
'S10':'Published conditions and all original words are retained. Authoring/ownership/status metadata is review-only and must not enter the student flow.',
'S11':'Published totals/allocations, 4thCentury, conduit2mby1m and original wording are preserved. Three named5s total15; exclusive10or7never17; Achilles plus alternative totals10.',
'S12':'No scheme drawings in these34tasks. All8required illustrations are in PaperX and accompany the relevant questions; no invented diagram.',
'S13':'T9ib and several philosophy asks publish only tariffs/brief generic guidance, which is not presented as a substantive model answer. Preserve honest guidance and published totals; no invented narrative or automatic full credit.',
'S14':'Whole descriptions and narratives remain complete, including the aqueduct, continuous relief narrative and Achilles discovery. Do not divide impression guidance into invented priced steps.',
'S15':'Every source block matches the exact task. T10iic retains both continuous-style cap and complete narrative; T10ivb retains the overlap permission;8fullimagesretainoriginalcomponents.',
'S16':'Long guidance remains complete and ordered. Source reader fit/enlargement, scrolling and current-frame readability remain later app acceptance work.',
'MATHS':'Not applicable: Classical art/philosophy sources, no mathematics task.',
'O1':'FigureA’s vector a/b/c letters and arrows remain in the PDF render. Fourth-century superscript preserved visually; names/quoted punctuation preserved. D/G split source bitmap components and E original dark seam remain complete.',
'O2':'Not applicable: no Accounting apostrophe transcription in this source batch.',
'O3':'All own source guidance and seven general paragraph separators preserved; no new paragraph inferred at a physical-page crossing. Current revealed-answer layout remains unaccepted.',
'O4':'No question underlining introduced. Original printed emphasis remains visible in source crops; later card emphasis must follow the approved shared design.',
'T1':'Whole impressions remain whole; published response allocations retain the Ordinary cumulative-credit rule for additional less-developed points. Named identities/roles are not anonymous allocations. No finite-pool fanout.',
'T2':'Informed personal choices and reasons remain within their published whole totals. Practical OR aesthetic treatment is allowed for functional good taste; do not make both mandatory.',
'T3':'No inferred equal division of whole40/35/30/25/15/10 totals. Preserve only printed allocations and named components. T10iic has one required area and a20cap, not a fabricated two-condition structure.',
'T4':'Prospective numeric states must respect10or7exclusive alternatives, alternative identity sharing5, single30→20cap, whole totals, named maxima and cumulative credit. Blank/explicitzero/partial/full/cap/callback checks remain unexecuted for2012.',
}
assert set(dispositions)=={x['id'] for x in prior['categories']}
result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ORIGINAL_BASED_OWNER_FILINGS_AND25_SOURCE_CATEGORY_REVIEW_NOT_INDEPENDENT_ACCEPTANCE','sourceContractSha256':sha(r/'ordinary-art-philosophy-source-contracts.json'),'sourceCropReviewSha256':sha(r/'ordinary-art-philosophy-actual-crop-review.json'),'generalGuidanceSha256':sha(r/'ordinary-general-guidance.json'),'catalogSha256':prior['catalogSha256'],'registrySha256':prior['registrySha256'],'catalogMain':main,'current2012OrdinaryArtFilingsReadBeforeThisDecision':False,'priorExposure':'Accepted Higher art/philosophy filing precedents reviewed after freezing Ordinary originals; source-specific Ordinary reasons recorded individually.','filings':filings,'categories':[dict(c,sourceDisposition=dispositions[c['id']],releaseAccepted=False) for c in prior['categories']],'headingGaps':[],'limits':'Owner source-only filings/categories. Independent source/crop/filing review, faithful shared controls, current app QA and release remain required. No product import.'}
p=r/'ordinary-art-philosophy-filings-and25-source-categories.json';assert not p.exists();p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'sha256':sha(p),'filings':len(filings),'categories':len(result['categories'])}))
