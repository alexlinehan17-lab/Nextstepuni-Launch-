"""Build the exact reviewed answer overlay; never infer tariffs from a parser."""
from pathlib import Path
import copy,json,subprocess
ROOT=Path(__file__).parent
BASE='a35fae4f4e05c6d58790833fef37286d6f1a0c3e'
cards=json.loads(subprocess.check_output(['git','show',BASE+':scripts/markbank/authored/classical-studies.json'],text=True))
records=[]
def point(id,text,marks,note=None,**kw):
 r=dict(id=id,kind='point',verbatim=text,marks=marks,**kw)
 if note:r['contextNote']=note
 return r
def criterion(id,text,marks,note,steps=None,parts=None):
 r=dict(id=id,kind='criterion',verbatim=text,marks=marks,permittedMarks=steps if steps is not None else list(range(marks+1)),contextNote=note)
 if parts:r['parts']=parts
 return r
def part(id,text,marks,steps=None):return dict(id=id,verbatim=text,marks=marks,permittedMarks=steps if steps is not None else list(range(marks+1)))
def add(id,rows,source,reason,total=None,note=None):
 before=next(c for c in cards if c['id']=='clas-'+id);after=copy.deepcopy(before)
 after['rows']=rows;after['tariffModel']={'kind':'fixed'}
 if total is not None:after['totalMarks']=total
 if note is not None:after['notes']=note
 assert all(before[k]==after[k] for k in before if k not in ['rows','tariffModel','totalMarks','notes'])
 records.append(dict(id=before['id'],before=before,after=after,schemePages=source,reason=reason,totalChanged=before['totalMarks']!=after['totalMarks']))
add('2021-ol-t8iib',[point('pediment','The sculpture is on the pediment of the temple.',10,'(Sketch can be used here.)')],['2021-ol-scheme-23'],'One published 10-mark identification; optional sketch guidance is not an additional answer.')
add('2021-ol-t8iic',[point('r-1','This belongs to the Early Archaic period. C.660-580 BC.',10)],['2021-ol-scheme-23'],'Restore complete published identification including its date; unchanged award.')
add('2023-hl-q9a',[point('speaker','Speaker: Creusa',2),point('addressee','Addressee: Aeneas',2)],['2023-hl-scheme-10'],'Two independent printed 2-mark names; no confidence-only whole-answer conversion.')
add('2023-hl-q10a',[point('r-1','An invocation to the muse:',2,'* in medias res also accepted for full marks',accepts=['in medias res'])],['2023-hl-scheme-10'],'Restore the expressly accepted alternative without doubling the award.')
add('2023-hl-q10c',[criterion('epic-explanation','A coherent explanation referencing one text:',12,
'''11-12: Full explanation. At least two developed points relating to later events in the chosen epic associated with opening lines. Coherent links made; a full, accurate explanation of ideas.

8-10: At least two points relating to later events in the chosen epic associated with opening lines. Reference to text provided to support opinion presented. Links made, and partial explanation given.

5-7: A reference to a relevant event from later in the epic, connection with text provided and explained to some extent.

1-4: Mention of event(s), not engaging with accuracy of opening lines. No reference to text A or B.''')],['2023-hl-scheme-11'],'One 12-mark banded explanation; restore every band and exclude the following section heading.')
add('2023-ol-q9a',[
 point('emotion','for expression of valid emotion',4,'(e.g. fear, sadness, despair, overwhelmed, guilt, wants to die, etc.)',openList=True),
 criterion('phrases','phrase from each text conveying the emotion.',6,'3 + 3 marks for phrase from each text conveying the emotion.',steps=[0,3,6],parts=[part('text-a','Text A',3,[0,3]),part('text-b','Text B',3,[0,3])])],['2023-ol-scheme-09'],'The old total omitted both required phrases. Published total is 10=4+3+3, subject to specific live-total confirmation.',total=10,note='The scheme prints 10 marks for Q9(a): 4 for the emotion and 3 for each of the two text phrases. The paper prints Q9 as a 30-mark whole; Alex-specific live-total confirmation remains required.')
add('2023-ol-q9c',[
 point('opinion','Opinion given',1),criterion('explanation','clear explanation about one hero (may include both), supported by evidence.',12,'12 marks for explanation, banded.\n\nFull: 11-12\nPartial: 7-10\nVery Basic: 1-6')],['2023-ol-scheme-10'],'Retain one card, with the printed opinion 1 and banded explanation 12.')
add('2024-ol-q7a',[criterion('relationship','big change in tone from beginning to end; from love to hate.',12,'12 marks, banded:\n\n1-6: very basic; 7-10: basic/incomplete; 11-12: partial/full (quality of analysis/ use of evidence from Text A and Text B).')],['2024-ol-scheme-08'],'Indicative material is guidance for a 12-mark banded response, not an all-or-nothing tick.')
add('2024-ol-q7b',[criterion('responsibility','Duty to Rome, stayed in Carthage making Dido think he would stay, Dido’s role as Queen before Aeneas arrived, role of gods/fate.',8,'8 marks, banded:\n\n1-4: very basic/basic (general); 5-8: partial/full (specific details, link to wider context of Aeneid).\n\nBlame can be one sided, must be supported by reference not simply personal response.')],['2024-ol-scheme-08'],'Restore complete band guidance and remove orphan Aeneid fragment as a separate answer.')
add('2025-hl-q3a',[point('speaker','Jupiter',1),point('addressee','Venus',1)],['2025-hl-scheme-06'],'The scheme prices each name separately at 1 mark.')
add('2025-hl-q3c',[criterion('augustan-significance','One other example explained with specific significance to Augustan policy.',12,'''11- 12 marks: full, valid example, very good explanation, clear understanding of significance.

8 - 10 marks: partial, valid example, good explanation, significance addressed .

5-7 marks: incomplete, valid example, some explanation, significance not addressed.

1- 4 marks: valid example of propaganda''')],['2025-hl-scheme-06'],'Restore all four published bands of one 12-mark response.')
add('2025-hl-q4a',[criterion('plot-analysis','Analysis of language in any line or phrase, linked to plot development.',12,'''11- 12 marks: full - phrase/sentence, very good explanation, clear understanding of importance in wider context of plot development, good analysis.

8 - 10 marks: partial - phrase/sentence, good explanation, addresses importance in context of plot development, some analysis.

5-7 marks: incomplete - phrase/sentence, at least one good point, importance lacks specificity to plot development, some analysis.

1- 4 marks: basic – phrase/sentence with at least one point made''')],['2025-hl-scheme-07'],'Restore complete 12-mark plot-analysis band guidance.')
add('2025-hl-q4b',[criterion('character-insight','One insight with specific reference to the extract.',8,'8 marks – full, detailed answer.\n\n6 marks – partial, lacking detail.\n\n4 marks – very basic / generic, no detail, link to extract is lacking.',steps=[0,4,6,8])],['2025-hl-scheme-07'],'Use only the printed 4/6/8 awards plus unawarded zero.')
add('2025-hl-q6a',[criterion('political-discussion','Must refer to specific points from the extract and other studied evidence for top band.',12,'''11- 12 marks: full - very good discussion, high-level of development, supported by extract and other studied evidence

8 - 10 marks: partial - good discussion, good development, supported by extract and other studied evidence

5-7 marks: incomplete - good discussion, supported by extract or other studied evidence
Or attempt at discussion, some development, supported by both

1- 4 marks: basic – at least one valid point, supported by extract or other studied evidence''')],['2025-hl-scheme-08'],'Restore the full top-band condition and every lower band, retaining the alternative incomplete route.')
add('2025-hl-q6b',[criterion('modern-political-importance','One developed point for full marks.',8,'''May agree or disagree and can refer to any form of modern, public entertainment.

8 marks – full, good point, some development, reference to political importance

6 marks – partial, more general point(s), attempt at development

4 marks – very basic, one valid point

1 mark – only a yes or no answer, no other valid point made.''',steps=[0,1,4,6,8])],['2025-hl-scheme-08'],'The old row incorrectly gave the full 8 for a yes/no-only answer. Restore published 1/4/6/8 steps.')
add('2025-hl-q8a',[criterion('characteristics','Any two characteristics of Alexander or Caesar with analysis of the extract.',10,'''1-5 marks for each characteristic, based on quality of analysis.

5 marks: full, valid characteristic, very good analysis of extract

3 marks: partial, valid characteristic, good analysis of extract

1 marks: basic, valid characteristic''',parts=[part('characteristic-1','Characteristic 1',5),part('characteristic-2','Characteristic 2',5)])],['2025-hl-scheme-09'],'Two published 5-mark units with the express 1–5 range; 1/3/5 are quality anchors.')
add('2025-hl-q11ai',[criterion('horace-descriptors','11 ai Descriptors',25,'''22-25 Excellent/ Comprehensive
Demonstrates a thorough and very detailed knowledge of the material.
Selects excellent examples or evidence to support ideas /opinions.
Addresses the question asked in a sustained and coherent manner.
All ideas and/or points are purposeful and relevant.
Two valid phrases/ sentences identified, excellent analysis

19-21 Very Good / Full
Demonstrates very good knowledge of the material.
Selects very good examples or evidence.
Addresses the question asked, but not always in a coherent manner.
Most ideas/ points are purposeful and relevant.
Two valid phrases/ sentences identified, very good analysis

13-18 Good / Partial
Demonstrates a good knowledge of the material, but some is not relevant.
Selects good sources or evidence, but often not supportive of opinions /ideas.
Some aspects of the question are not addressed in a coherent manner.
Some ideas/ points are purposeful and relevant.
Two valid phrases/ sentences identified, good analysis

7-12 Basic
Demonstrates some knowledge or understanding of the material.
Selects few or no examples or evidence to support points/ opinions.
Most or all aspects of the question are not addressed, and there is no structure.
Many ideas/ points lack purpose and relevance.
Two valid phrases/ sentences identified, very limited analysis

1-6 Very Basic
Lack of understanding of the material; irrelevant or no details.
No examples or evidence to support points.
Most or all ideas/ points lack purpose and relevance.
One valid phrase/ sentence identified, no analysis''')],['2025-hl-scheme-10'],'One holistic 25-mark response; preserve every descriptor and phrase-count condition, not tickable grade fragments.',note='The scheme prints 25 for Q11(a)(i) and 15 for Q11(a)(ii), together the paper’s 40 for Q11(a). Retain the existing 25-mark card total.')
add('2025-hl-q11aii',[criterion('horace-personal-response','Personal response, with reference to Horace’s poetry.',15,'''May agree or disagree.

15 marks – full; opinion given and explanation fully developed.

10 marks – partial; opinion given, explanation includes specific points

5 marks – basic; opinion give, limited explanation, mostly generic points

1 mark – only answers yes or no, no other valid point made.''',steps=[0,1,5,10,15])],['2025-hl-scheme-10'],'Restore the actual personal-response steps; yes/no-only is 1, not a second answer requirement.',note='The scheme prints 15 for Q11(a)(ii) and 25 for Q11(a)(i), together the paper’s 40 for Q11(a). Retain the existing 15-mark personal-response total and its published 1/5/10/15 awards.')
add('2025-ol-q10d',[criterion('sympathy-response','based on development of opinion or amount of knowledge, at least one clear example',10,'''10 marks: partial/full

5 marks: very basic

Indicative Material: How chosen character is treated by others, relationship with the Chorus, why did they act as they did.''',steps=[0,5,10])],['2025-ol-scheme-11'],'Restore the printed 5/10 banded assessment and full opinion/example guidance.')
assert len(records)==19
review=dict(base=BASE,scope='19 answer follow-ups within the existing 28 repair IDs; no new card or shared renderer change.',sourcePages=json.loads((ROOT/'sources.json').read_text()),records=records,unchangedScoringRechecks={'clas-2023-hl-q9b':'2+2+3 explicitly printed on scheme PDF10; retain existing independent units.','clas-2025-ol-q10c':'2–5 explicitly printed for importance on scheme PDF11; [0,2,3,4,5] retained.','clas-2023-hl-q10b':'Two 1–3 units and complete qualification preserved.'},marksApprovalPending=['clas-2023-ol-q9a','clas-2025-ol-q10a'])
(ROOT/'corrections.json').write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n')
print('Prepared',len(records),'full before/after records; manifest not changed')
