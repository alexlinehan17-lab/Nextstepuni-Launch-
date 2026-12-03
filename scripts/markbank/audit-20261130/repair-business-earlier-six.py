#!/usr/bin/env python3
"""Replay the five earlier-card source-boundary decisions without changing unrelated cards.

Run from the repository root with --apply, or without it to verify the result.
The original PDF corpus is required; this never downloads or rewrites evidence.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()
root = Path.cwd()
manifest_path = Path(__file__).with_name("business-earlier-six-repairs-20261203.json")
manifest = json.loads(manifest_path.read_text())
assert len(manifest["repairs"]) == len(set(manifest["scope"])) == 5
assert set(manifest["scope"]) == {r["id"] for r in manifest["repairs"]}

sources = {}
images = {r["artifact"]: r for r in manifest["sourceCrops"]}
for crop in manifest["sourceCrops"]:
    assert crop["review"].startswith("PASS"), crop["artifact"]
    if not crop["actuallyViewed"]:
        inspected = images[crop["identicalToArtifact"]]
        assert inspected["actuallyViewed"]
        assert inspected["review"].startswith("PASS")
        assert inspected["imageSha256"] == crop["imageSha256"]
    source = crop["source"]
    if source not in sources:
        sources[source] = hashlib.sha256((root / source).read_bytes()).hexdigest()
    assert sources[source] == crop["pdfSha256"], source
    left, top, right, bottom = crop["region"]["r"]
    assert 0 <= left < right <= 1 and 0 <= top < bottom <= 1
    assert crop["region"]["p"] == crop["page"]

prepared = []
for file in sorted({r["file"] for r in manifest["repairs"]}):
    path = root / file
    text = path.read_text()
    data = json.loads(text)
    indentation = 2 if path.name == "deferred-authored.json" else 1
    assert json.dumps(data, ensure_ascii=False, indent=indentation) + "\n" == text
    original = copy.deepcopy(data)
    scoped = {r["id"]: r for r in manifest["repairs"] if r["file"] == file}
    found = set()
    for index, card in enumerate(data["cards"]):
        repair = scoped.get(card["id"])
        if not repair:
            continue
        found.add(card["id"])
        before, after = repair["before"], repair["after"]
        assert before["id"] == after["id"] == card["id"]
        for field in ["year", "level", "section", "totalMarks", "topicId", "conceptId", "paperFileid"]:
            assert before[field] == after[field], (card["id"], field)
        assert before["rubric"]["responses"] == after["rubric"]["responses"]
        assert card == after or (args.apply and card == before), card["id"]
        data["cards"][index] = copy.deepcopy(after)
    assert found == set(scoped), file
    assert [c["id"] for c in original["cards"]] == [c["id"] for c in data["cards"]]
    for before, after in zip(original["cards"], data["cards"]):
        if before["id"] not in scoped:
            assert before == after, before["id"]
    assert {k: v for k, v in original.items() if k != "cards"} == {
        k: v for k, v in data.items() if k != "cards"
    }
    prepared.append((path, json.dumps(data, ensure_ascii=False, indent=indentation) + "\n"))

# Validate both inputs and every original PDF before writing either authored file.
if args.apply:
    for path, text in prepared:
        path.write_text(text)
print(json.dumps({"status": "PASS", "mode": "apply" if args.apply else "verify",
                  "cards": 5, "pdfs": len(sources), "regions": len(images),
                  "publishedAllocationsAndIdsPreserved": True,
                  "unrelatedAuthoredObjectsPreserved": True}))
