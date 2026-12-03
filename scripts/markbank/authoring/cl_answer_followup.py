"""Apply the inspected 19-card answer overlay; reject unexpected full-card drift."""
import copy,json
from pathlib import Path
REVIEW=Path(__file__).parent/'reviews/classical-corrections-20261130/answer-followup-20261202/corrections.json'
def restore_reviewed_answers(cards):
 result=copy.deepcopy(cards);records=json.loads(REVIEW.read_text())['records']
 if len({r['id'] for r in records})!=len(records):raise ValueError('Duplicate reviewed answer identity')
 for record in records:
  matches=[c for c in result if c['id']==record['id']]
  if len(matches)!=1:raise ValueError('Expected exactly one '+record['id'])
  card=matches[0];reviewed={k:v for k,v in card.items() if k!='coversAsks'}
  if reviewed not in [record['before'],record['after']]:raise ValueError(record['id']+': unreviewed full-card drift')
  covers={'coversAsks':card['coversAsks']} if 'coversAsks' in card else {}
  card.clear();card.update(copy.deepcopy(record['after']));card.update(covers)
 return result
if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('manifest',type=Path);args=ap.parse_args()
 before=json.loads(args.manifest.read_text());after=restore_reviewed_answers(before)
 if before!=after:args.manifest.write_text(json.dumps(after,ensure_ascii=False,indent=1)+'\n')
