from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent
manifest=r/'source-manifest.json';checkpoint=json.loads((r/'checkpoint.json').read_text())
assert hashlib.sha256(manifest.read_bytes()).hexdigest()==checkpoint['sourceManifestSha256']
for x in json.loads(manifest.read_text()):
 p=r/x['file'];assert p.is_file()and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],x['file']
for x in checkpoint['packets']:
 p=r/x['topic'];cards=json.loads((p/'cards-source-proposal.json').read_text())
 assert len(cards)==x['tasks']and hashlib.sha256((p/'cards-source-proposal.json').read_bytes()).hexdigest()==x['sourceProposalSha256']
 assert len(json.loads((p/'audit-25-source-checks.json').read_text())['categories'])==25
print(f"Verified {len(checkpoint['packets'])} source packets, {checkpoint['proposedTasks']} proposals, {checkpoint['sourceArtifacts']} artifacts; no runtime/UI/live acceptance.")
