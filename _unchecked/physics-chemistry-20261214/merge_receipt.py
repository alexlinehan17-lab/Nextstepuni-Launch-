"""Keep the committed pictures receipt for every subject whose cut file is unchanged, and take this run's
entries for physics-and-chemistry (the only cut file this branch changes). The local paper store lacks the
Art 2015 sheets and other extras the committed receipt was made with, so a whole-file rewrite would record
'missing'/'unreadable' entries that are artefacts of this Mac, not of the cards."""
import json, subprocess, sys
new = json.load(open('scripts/markbank/pictures/verify-receipt.json'))
# Other lanes may fetch or merge while this linked worktree is still on its
# reviewed base. Preserve the receipt for the files actually checked out here.
old = json.loads(subprocess.run(['git', 'show', 'HEAD:scripts/markbank/pictures/verify-receipt.json'],
                                capture_output=True, text=True, check=True).stdout)
out = dict(old)
out['files'] = dict(old['files'])
out['files']['physics-and-chemistry'] = new['files']['physics-and-chemistry']
for key in ('neighbours', 'missing', 'unreadable'):
    pc = {k: v for k, v in new.get(key, {}).items() if k.startswith('pc-')}
    if pc:
        sys.exit(f'{key} for physics-and-chemistry: {pc}')
for f, h in new['files'].items():
    if f != 'physics-and-chemistry' and old['files'].get(f) != h:
        sys.exit(f'cut file {f} differs from the checked-out base: {h} vs {old["files"].get(f)}')
json.dump(out, open('scripts/markbank/pictures/verify-receipt.json', 'w'), indent=1, ensure_ascii=False)
open('scripts/markbank/pictures/verify-receipt.json', 'a').write('\n')
print('receipt merged')
