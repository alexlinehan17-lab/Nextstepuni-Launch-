"""Refresh only future draft own-context stems; never write a production deck or crop."""
import copy,json,os,shutil,subprocess,sys
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');O=Path(__file__).parent
os.chdir(R);assert shutil.disk_usage(R).free>=8*1024**3
p=O/'pr7-cuts/authored.json';pack=json.loads(p.read_text());old={c['id']:c for c in pack[0]['cards']}
assert len(old)==604
backup=O/'pr7-cuts/authored-before-context-review.json'
assert not backup.exists();backup.write_bytes(p.read_bytes())
for name in ['finish-2011-hl-review.py','finish-2011-ol-review.py','finish-2010-hl-review.py','finish-2010-ol.py']:
    subprocess.run([sys.executable,str(O/name)],check=True)
sys.path.insert(0,str(R/'scripts/markbank/authoring'));import pc_all,pc_topics
def cached_figure(self,card,spec,which):
    prev=old[card['id']];key='figureKey' if which=='solution' else 'questionFigureKey'
    assert key in prev,(card['id'],which)
    card[key]=prev[key]
    if which!='solution':
        card['questionFigureIncludesPrompt']=bool(spec[which].get('prompt'))
        if spec[which].get('labels'):
            card['labelKey']=[{'letter':a,'meaning':b,'askedInThisQuestion':c} for a,b,c in spec[which]['labels']]
pc_all.Sitting._figure=cached_figure
new={};checks=[]
for year in [2011,2010]:
    for level in ['hl','ol']:
        s=pc_all.Sitting(year,level);leaves,missing,bad=s.check_census()
        assert not s.problems and not missing and not bad,(year,level,s.problems,missing,bad)
        checks.append({'year':year,'level':level,'cards':len(s.cards),'covered':len(leaves)})
        new.update({c['id']:c for c in s.cards})
assert set(new)==set(old)
metadata={'questionFigure','figure','paperFileid','kind'};changes={}
plan=json.loads((O/'pr7-context-plan.json').read_text());expected={x[2] for group in plan.values() for x in group}
for cid,c in new.items():
    prev={k:v for k,v in old[cid].items() if k not in metadata}
    differences=[k for k in set(c)|set(prev) if c.get(k)!=prev.get(k)]
    assert not set(differences)-{'stem'},(cid,differences)
    assert c['topicId'].removeprefix(pc_topics.P) in pc_topics.VOCAB,(cid,c['topicId'])
    if differences:
        assert cid in expected,(cid,differences)
        changes[cid]={'before':prev['stem'],'after':c['stem']}
        old[cid]['stem']=c['stem']
assert set(changes)==expected,(set(changes),expected)
pack[0]['cards']=[old[c['id']] for c in pack[0]['cards']]
p.write_text(json.dumps(pack,ensure_ascii=False))
(O/'pr7-context-repairs.json').write_text(json.dumps({'changes':changes,'checks':checks,'otherFields':'exact','cropBytes':'not rewritten'},indent=2)+'\n')
print('Future draft own-context stems refined',len(changes),'all other fields exact; 604 cards, four censuses clean')
