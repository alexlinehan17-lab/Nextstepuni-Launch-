"""Save checked sitting evidence before its separate commit and push."""
from pathlib import Path
import datetime
import hashlib
import json
import re
import shutil
import subprocess
import sys

year, short = int(sys.argv[1]), sys.argv[2]
level = {"hl": "higher", "ol": "ordinary"}[short]
root = Path.cwd()
review = root / "scripts/markbank/authoring/reviews/russian-resume-20261129"
out = root / f"tmp/russian-release/{year}-{short}"
validation = json.loads((out / "validation.json").read_text())
base = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
assert validation["base"] == base
assert validation["sitting"] == f"Russian {year} {level.title()}"
reading = json.loads((review / f"{year}-{short}-reading.json").read_text())
assert reading["totalAsks"] == validation["asksCarded"]
runtime = "components/MarkBank/cards/russian/reviewed.json"
before = {c["id"]: c for c in json.loads(subprocess.check_output(["git", "show", f"{base}:{runtime}"]))}
after = {c["id"]: c for c in json.loads((root / runtime).read_text())}
body = lambda c: {k: v for k, v in c.items() if k != "qa"}
changes = []
approved_total_changes = []
approval = json.loads((review.parent / 'russian-after-release-20261119/approval.json').read_text())
proposal_path = review / 'approved-proposal-20261119.json'
assert hashlib.sha256(proposal_path.read_bytes()).hexdigest() == approval['proposalSha256']
approved = {c['id']: c for c in json.loads(proposal_path.read_text())['changes']}
for cid, card in after.items():
    if card["year"] != year or card["level"] != level:
        continue
    if cid not in before:
        changes.append({"id": cid, "newCard": True, "schemeCitation": card["schemeCitation"], "after": card})
    elif body(before[cid]) != body(card):
        for field in ("id", "conceptId"):
            assert before[cid].get(field) == card.get(field), (cid, field)
        if before[cid].get('totalMarks') != card.get('totalMarks'):
            # Only Alex's exact already-approved split is allowed, never a new
            # marks decision inferred from a source or a blanket exception.
            allowed = approved[cid]
            assert body(card) == body(allowed['proposed']), ('Not the approved card', cid)
            assert before[cid]['totalMarks'] == allowed['before']['totalMarks'], cid
            assert before[cid]['conceptId'] == allowed['before']['conceptId'], cid
            approved_total_changes.append({'id': cid, 'before': before[cid]['totalMarks'],
                'after': card['totalMarks'], 'reason': allowed['reason'],
                'proposalReviewStatus': allowed['approval'], 'approvedAt': approval['approvedAt'],
                'proposalSha256': approval['proposalSha256']})
        changes.append({"id": cid, "questionRef": card["questionRef"], "schemeCitation": card["schemeCitation"],
                        "schemePage": card["schemeRegion"]["p"], "before": before[cid], "after": card})
assert len(changes) == validation["changedExistingCards"] + validation["newCards"]
def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
write(review / f"{year}-{short}-live-card-changes.json", {
    "approval": "../russian-after-release-20261119/approval.json",
    "base": base, "allExistingIdsAndConceptIdsUnchanged": True,
    "allExistingTotalsUnchanged": not approved_total_changes,
    "previouslyApprovedTotalChanges": approved_total_changes, "cards": changes})
logs = review / f"{year}-{short}-checks"
logs.mkdir(exist_ok=True)
for name in ["source", "source-passages", "cardlint", "required", "changed-lint"]:
    if (out / f"{name}.log").exists():
        shutil.copy2(out / f"{name}.log", logs / f"{name}.log")
shutil.copy2(out / "validation.json", logs / "validation.json")
shutil.copy2(out / "ledger.json", logs / "ledger.json")
test_log = (out / "required.log").read_text()
passed = re.search(r"Tests\s+(\d+) passed", test_log)
assert passed, test_log[-1000:]
resume = json.loads((review / "resume.json").read_text())
assert any(x["year"] == year and x["level"] == short for x in resume["remainingSittings"])
resume["remainingSittings"] = [x for x in resume["remainingSittings"] if (x["year"], x["level"]) != (year, short)]
resume["completedSittings"].append({"year": year, "level": short, "asksCarded": validation["asksCarded"],
    "asksCountedFromPapers": reading["totalAsks"], "changedCards": validation["changedExistingCards"],
    "newCards": validation["newCards"], "checksPassed": int(passed[1])})
next_sitting = resume["remainingSittings"][0] if resume["remainingSittings"] else None
resume["currentSitting"] = f"{next_sitting['year']} {next_sitting['level']} next" if next_sitting else "Both Atlas directions next"
resume["next"] = "Re-check the next sitting, commit and push it; open a PR after every four sittings. Check shared STATUS.md for MERGES LANDED before taking main once and regenerating. Then resolve both Atlas directions."
resume["updatedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
write(review / "resume.json", resume)
if Path(__file__).resolve() != (review / Path(__file__).name).resolve():
    shutil.copy2(Path(__file__), review / Path(__file__).name)
print(json.dumps({"sitting": validation["sitting"], "asks": reading["totalAsks"], "changes": len(changes),
                  "testsPassed": int(passed[1]), "remainingSittings": len(resume["remainingSittings"])}, indent=2))
