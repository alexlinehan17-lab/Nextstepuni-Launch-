"""Verify the preserved earlier reading evidence against an app checkout."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

packet = Path(__file__).resolve().parent
root = Path(sys.argv[1]).resolve()
report = json.loads((packet / 'evidence.json').read_text())
raw = (packet / 'historical-audit-snapshot.json').read_bytes()
assert hashlib.sha256(raw).hexdigest() == report['historicalFileSha256']
audit = json.loads(raw)
main_raw = subprocess.check_output(
    ['git', 'show', report['mainPin'] + ':' + report['historicalFile']], cwd=root)
assert hashlib.sha256(main_raw).hexdigest() == report['mainAuditSha256']
main_rows = {(r['year'], r['level']): r for r in json.loads(main_raw)['sittings']}
assert len(report['sittings']) == 16
assert sum(r['asksCountedFromPapers'] for r in report['sittings']) == 742
pdfs = 0
for sitting in report['sittings']:
    level = {'hl': 'higher', 'ol': 'ordinary'}[sitting['level']]
    row = next(r for r in audit['sittings']
               if (r['year'], r['level']) == (sitting['year'], level))
    assert row == sitting['historicalReadingRecord']
    assert row.get('independentSourceAsks', row.get('independentPracticeTasks')) == sitting['asksCountedFromPapers']
    assert ((sitting['year'], level) in main_rows) == sitting['mainAuditContainsSitting']
    for source in sitting['sources']:
        actual = hashlib.sha256((root / source['localPath']).read_bytes()).hexdigest()
        assert actual == source['sha256']
        assert row[source['recordedPageField']] == list(range(1, source['pages'] + 1))
        matches = [r for r in audit['archiveInventory']['files']
                   if r['year'] == sitting['year']
                   and r['archive'] == source['archiveView']
                   and r['fileid'] == source['archiveFileid']]
        assert len(matches) == 1 and matches[0]['sha256'] == actual
        assert matches[0]['pages'] == source['pages']
        pdfs += 1
assert pdfs == report['pdfHashesVerified'] == 48
print('Verified 16 existing reading records, 742 counted asks and 48 source PDF hashes; no new reading or completion claim.')
