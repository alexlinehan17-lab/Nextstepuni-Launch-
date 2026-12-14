"""Prepare draft cut review outside the release tree; compare with real runtime after generation."""
import sys,os,json,subprocess
from pathlib import Path
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
OUT=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214/pr7-cuts')
OUT.mkdir(exist_ok=True)
os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'scripts/markbank/authoring'))
import pc_all
cards=[]
for year in [2011,2010]:
    for level in ['hl','ol']:
        s=pc_all.Sitting(year,level)
        assert not s.problems,s.problems
        for c in s.cards:
            if c.get('questionFigureKey'):
                c['questionFigure']={**s.figures[c['questionFigureKey']],'includesPrompt':c.get('questionFigureIncludesPrompt',True)}
            if c.get('figureKey'):
                c['figure']=s.figures[c['figureKey']]
        cards.extend(s.cards)
runtime=OUT/'authored.json'
runtime.write_text(json.dumps([{'subjectId':'physics-and-chemistry','level':'mixed','cards':cards}],ensure_ascii=False))
subprocess.run(['node','--input-type=module','-e', '''
import fs from 'node:fs';
import {resolvePaperFileid} from './scripts/markbank/paperIndex.mjs';
const path=process.argv[1]; const decks=JSON.parse(fs.readFileSync(path,'utf8'));
for(const d of decks) for(const c of d.cards) {
  c.paperFileid=resolvePaperFileid(d.subjectId,c.year,c.level,c.section);
  if(!c.paperFileid) throw new Error(c.id+': no indexed paper');
  c.kind=c.labelKey?.length && c.figureKey ? 'diagram':'question';
}
fs.writeFileSync(path,JSON.stringify(decks));
''',str(runtime)],check=True)
cards=json.loads(runtime.read_text())[0]['cards']
faultfile=OUT/'faults.json'
subprocess.run(['node','scripts/markbank/pictures/measure.mjs',str(runtime),'--out',str(faultfile)],check=True)
sys.path.insert(0,str(ROOT/'scripts/markbank/pictures'))
import build
build.OUT=str(OUT)
build.PREVIEWS=str(OUT/'previews')
measure=json.loads(faultfile.read_text())
subject,report=build.build_subject(('physics-and-chemistry',cards,{r['id']:r for r in measure['rows']},set(measure['shown']),False))
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False))
print('draft cards',len(cards),'cuts on cards',report['cards'],'left',len(report['left']))
