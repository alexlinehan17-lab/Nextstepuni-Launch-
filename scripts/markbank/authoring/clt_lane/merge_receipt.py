"""Keep the committed pictures receipt for every subject whose cut file is unchanged, and take this run's entries
for classical-studies (the only cut file this lane changes). The local paper store lacks sheets the committed
receipt was made with, so a whole-file rewrite would record 'missing'/'unreadable' entries that are artefacts of
this Mac, not of the cards. (After physics-chemistry/merge_receipt.py.)"""
import json, subprocess, sys
S = 'classical-studies'
new = json.load(open('scripts/markbank/pictures/verify-receipt.json'))
old = json.loads(subprocess.run(['git', 'show', 'origin/main:scripts/markbank/pictures/verify-receipt.json'],
                                capture_output=True, text=True, check=True).stdout)
out = dict(old)
out['files'] = dict(old['files'])
out['files'][S] = new['files'][S]
for key in ('neighbours', 'unreadable', 'furniture', 'lead_ins'):
    mine = {k: v for k, v in new.get(key, {}).items() if k.startswith('clas-')}
    old_mine = {k: v for k, v in old.get(key, {}).items() if k.startswith('clas-')}
    if mine != old_mine:
        sys.exit(f'{key} for {S} changed: {dict(list(mine.items())[:6])}')
mine_missing = {k: v for k, v in new.get('attached', {}).get('missing', {}).items() if k.startswith('clas-')}
old_missing = {k: v for k, v in old.get('attached', {}).get('missing', {}).items() if k.startswith('clas-')}
if mine_missing != old_missing:
    sys.exit(f'attached missing for {S} changed: {mine_missing}')
for f, h in new['files'].items():
    if f != S and old['files'].get(f) != h:
        print(f'note: cut file {f} differs locally from main (kept main\'s entry): {h} vs {old["files"].get(f)}')
json.dump(out, open('scripts/markbank/pictures/verify-receipt.json', 'w'), indent=1, ensure_ascii=False)
open('scripts/markbank/pictures/verify-receipt.json', 'a').write('\n')
print('receipt merged')
