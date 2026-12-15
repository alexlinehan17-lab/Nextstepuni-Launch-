"""Run the actual app scorer on the canonical proposal, using one existing-project test worker."""
from pathlib import Path
import hashlib,json,subprocess
J=Path(__file__).parent
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
receipt=json.loads((J/'canonical-trial.json').read_text())
assert receipt['status'].startswith('Canonical proposal passed')
assert sha(J/'authored.json')==receipt['authoredSha256']
source=J/'linkedIndicatorPreflight.test.ts';dest=R/'test/__pcDeferredLinkedIndicatorPreflight.test.ts'
assert not dest.exists(),'Never overwrite an existing project test'
text=source.read_text();dest.write_text(text)
try:
    result=subprocess.run(['node','node_modules/vitest/vitest.mjs','run',str(dest.relative_to(R)),'--maxWorkers=1'],cwd=R,capture_output=True,text=True)
    (J/'scorer-preflight.log').write_text(result.stdout+'\n'+result.stderr)
    print(result.stdout[-5000:]+result.stderr[-2000:])
    assert result.returncode==0,'Actual-scorer assertions failed; inspect retained log'
    (J/'scorer-preflight.json').write_text(json.dumps({'status':'Three actual-scorer tests passed; compiled-deck/UI/release checks still owed','canonicalReceiptSha256':sha(J/'canonical-trial.json'),'cardSha256':sha(J/'linked-card.json'),'testSha256':sha(source),'logSha256':sha(J/'scorer-preflight.log')},indent=2)+'\n')
finally:
    assert dest.read_text()==text,'Temporary test changed; preserve it for review'
    dest.unlink()
