"""Correct spacing in the explanatory copy, preserving the first approved proofs."""
from pathlib import Path
import copy
import hashlib
import json
import shutil
import subprocess
import sys

J = Path(__file__).parent
O = J.parent.parent
N = O / 'independent-filings/deferred-linked'
archive = J / 'before-note-spacing'
packet_archive = N.with_name('deferred-linked-before-note-spacing')
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert not archive.exists() and not packet_archive.exists(), 'This copy amendment must run only once'
assert not (N / 'deferred-second-reading.json').exists(), 'Do not replace an independent reading already supplied'
assert read(J / 'scorer-preflight.json')['status'].startswith('Three actual-scorer tests passed')
before = read(J / 'authored.json')
packet_sha = sha(N / 'deferred-second-reading-input.json')
archive.mkdir()
for path in list(J.iterdir()):
    if path.is_file():
        shutil.copy2(path, archive / path.name)
method = J / 'reader-method.py.txt'
old = 'The pair earns3marks in all when the two indicators are reversed; this is not added to the correct-indicator route.'
new = 'The pair earns 3 marks in all when the two indicators are reversed; this is not added to the correct-indicator route.'
source = method.read_text()
assert source.count(old) == 1
method.write_text(source.replace(old, new))
subprocess.run([sys.executable, str(J / 'trial-linked-indicator.py')], check=True)
expected = copy.deepcopy(before)
card = next(c for c in expected if c['id'] == 'pc-2022-hl-deferred-q10-b-i-ii')
row = card['rows'][2]
assert row['contextNote'].count(old) == 1
row['contextNote'] = row['contextNote'].replace(old, new)
assert read(J / 'authored.json') == expected, 'Only the explanatory note spacing may change'
subprocess.run([sys.executable, str(J / 'run-scorer-preflight.py')], check=True)
# The old packet is explicitly retained before publishing the replacement.
assert not (N / 'deferred-second-reading.json').exists()
N.rename(packet_archive)
subprocess.run([sys.executable, str(J / 'prepare-linked-filings.py')], check=True)
subprocess.run([sys.executable, str(J / 'prepare-linked-capture-plan.py')], check=True)
receipt = {'status': 'Explanatory spacing corrected and revalidated; published words, scoring and all other card fields unchanged',
           'changedCard': card['id'], 'field': 'rows[2].contextNote',
           'oldPhrase': old, 'newPhrase': new,
           'priorCandidatePath': str(archive), 'priorPacketPath': str(packet_archive),
           'priorInputSha256': packet_sha, 'newInputSha256': sha(N / 'deferred-second-reading-input.json'),
           'authoredSha256': sha(J / 'authored.json'), 'scorerReceiptSha256': sha(J / 'scorer-preflight.json'),
           'independentReadingsStillRequired': 143}
(J / 'note-spacing-amendment.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(receipt))
