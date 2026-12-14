#!/usr/bin/env python3
"""Import exactly four source and shared-control reviewed Athens tasks."""
from pathlib import Path
import argparse,copy,hashlib,json,subprocess
root=Path(__file__).resolve().parents[3]
review=root/'scripts/markbank/authoring/reviews/classical-2011-higher-athens-allocations-20261203'
selection=json.loads((review/'selection.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--write',action='store_true');args=parser.parse_args()
source=root/selection['sourceReview']
for entry in json.loads((source/'source-manifest.json').read_text()):assert sha(source/entry['file'])==entry['sha256']
assert sha(review/'cards.json')==selection['cardsSha256']
assert sha(review/'filings.json')==selection['filingsSha256']
cards=json.loads((review/'cards.json').read_text());filings=json.loads((review/'filings.json').read_text())
assert cards==json.loads((root/'test/fixtures/classicalPublishedAllocations2011.json').read_text())
proposals=json.loads((source/'source/cards-source-proposal.json').read_text())
assert [c['id']for c in cards]==selection['addedCardIds']
assert all(c==next(p for p in proposals if p['id']==c['id'])for c in cards)
for path in ['scripts/markbank/authored/classical-studies.json','scripts/atlas-model/filings/classical-studies.json']:
 before=json.loads(subprocess.check_output(['git','show',selection['base']+':'+path],cwd=root));after=copy.deepcopy(before)
 if 'authored/'in path:
  assert len(before)==733 and not set(selection['addedCardIds'])&{c['id']for c in before};after+=cards
 else:
  assert len(before['asks'])==733
  for f in filings:after['asks'][f['id']]=[f['headings'],'x']
 assert json.loads((root/path).read_text())in[before,after]
 if args.write:(root/path).write_text(json.dumps(after,ensure_ascii=False,**({'indent':2}if'authored/'in path else{'separators':(',',':')}))+'\n')
print('Verified exactfour additions; all733 previous objects/order/filings retained. Runtime/UI/live acceptance is separate.')
