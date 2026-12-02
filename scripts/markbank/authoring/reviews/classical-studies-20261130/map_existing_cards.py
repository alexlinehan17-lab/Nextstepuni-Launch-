#!/usr/bin/env python3
"""Locate existing cards beside frozen readings; never infer completed coverage.

This review-only report reads no paper parser and changes no application data.
Run through the plans folder's tools/heavy.sh, like other reconciliation work.
"""
import collections
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
BASE = "cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d"
LEVEL = {"higher": "hl", "ordinary": "ol"}
REF = re.compile(
    r"(?P<year>\d{4}) (?P<level>HL|OL) "
    r"(?:Topic (?P<topic>\d+)\((?P<roman>i|ii|iii|iv)\)(?: Q)?|Q(?P<q>\d+))"
    r"(?P<parts>(?:\([a-z]+\))*)"
)


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reference_key(ref):
    match = REF.fullmatch(ref)
    assert match, f"Unclassified existing reference: {ref}"
    d = match.groupdict()
    question = f"T{d['topic']}({d['roman']})" if d['topic'] else f"Q{d['q']}"
    return (f"{d['year']}-{d['level'].lower()}", question,
            tuple(re.findall(r"\(([a-z]+)\)", d['parts'])))


def reading_key(sitting, ask):
    if "topic" in ask:
        question = f"T{ask['topic']}({ask['questionLabel']})"
        part = ask.get("sourcePart", ask.get("part", "").split("-")[0])
        assert part in ("", "whole", "a", "b", "c", "d", "e"), part
        parts = () if part in ("", "whole") else (part,)
    else:
        question = f"Q{ask['question']}"
        part = ask["part"]
        # A labelled roman subpart stays a subpart. Semantic labels such as
        # a-speaker identify distinct tasks at the same printed address.
        if re.fullmatch(r"[a-z]-(?:i|ii|iii|iv|v)", part):
            parts = tuple(part.split("-"))
        else:
            parts = (part.split("-")[0],) if part else ()
    return sitting, question, parts


def overlaps(left, right):
    if left[:2] != right[:2]:
        return False
    a, b = left[2], right[2]
    return a[:len(b)] == b or b[:len(a)] == a


def relation(card_key, ask_key):
    if card_key[2] == ask_key[2]:
        return "same-printed-address"
    if len(card_key[2]) < len(ask_key[2]):
        return "card-cites-parent"
    return "card-cites-child-of-retained-task"


def main():
    inputs = [
        "scripts/markbank/authored/classical-studies.json",
        "scripts/markbank/authoring/exclusions/classical-studies.json",
        "components/MarkBank/cards/classical-studies/higher.ts",
        "components/MarkBank/cards/classical-studies/ordinary.ts",
        "data/atlasModel/classical-studies.json",
        "scripts/atlas-model/filings/classical-studies.json",
    ]
    for path in inputs:
        assert (ROOT/path).read_bytes() == subprocess.check_output(
            ["git", "show", f"{BASE}:{path}"], cwd=ROOT), path
    cards = read(ROOT/inputs[0])
    exclusions = read(ROOT/inputs[1])
    atlas = read(ROOT/inputs[4])
    filings = read(ROOT/inputs[5])["asks"]
    by_id = {c["id"]: c for c in cards}
    assert len(cards) == len(by_id) == 516

    # Cross-check authored metadata with every literal runtime card, not
    # with a source parser's census or its broad parent-reference coverage.
    runtime = {}
    for name in inputs[2:4]:
        for chunk in re.split(r"^\s*\.\.\.base,", (ROOT/name).read_text(), flags=re.M)[1:]:
            values = {}
            for key in ("id", "conceptId", "questionRef", "questionText"):
                m = re.search(r"\b" + key + r': ("(?:[^"\\]|\\.)*")', chunk)
                assert m, (name, key)
                values[key] = json.loads(m.group(1))
            m = re.search(r"\btotalMarks: (\d+)", chunk)
            assert m
            values["totalMarks"] = int(m.group(1))
            assert values["id"] not in runtime
            runtime[values["id"]] = values
    assert set(runtime) == set(by_id)
    for cid, values in runtime.items():
        assert all(by_id[cid][k] == v for k, v in values.items()), cid

    tasks = []
    ledger_inputs = []
    for path in sorted(HERE.glob("*/reading.json")):
        data = read(path)
        assert len(data["asks"]) == data["asksCounted"]
        ledger_inputs.append({"path": str(path.relative_to(ROOT)), "sha256": digest(path)})
        for ask in data["asks"]:
            tasks.append({
                "id": f"{data['sitting']}:{ask['address']}",
                "sitting": data["sitting"], "address": ask["address"],
                "key": reading_key(data["sitting"], ask),
                "paperPage": ask["paperPage"], "schemePage": ask["schemePage"],
                "marks": ask.get("marks"),
                "sharedMarkingGroup": ask.get("sharedMarkingGroup"),
                "candidateCardIds": [], "legacyExclusionRefs": [],
            })
    assert len(ledger_inputs) == 32 and len(tasks) == 2750
    assert len({t["id"] for t in tasks}) == len(tasks)
    assert not (HERE/"2011-ol/reading.json").exists()

    card_rows = []
    for card in cards:
        key = reference_key(card["questionRef"])
        matches = [t for t in tasks if overlaps(key, t["key"])]
        for task in matches:
            task["candidateCardIds"].append(card["id"])
        flags = []
        if not matches:
            flags.append("no-read-task-at-reference")
        if len(matches) > 1:
            flags.append("reference-overlaps-multiple-first-reader-tasks")
        if any(relation(key, t["key"]) != "same-printed-address" for t in matches):
            flags.append("parent-child-reference-needs-source-review")
        if (len(matches) == 1 and isinstance(matches[0]["marks"], int)
                and matches[0]["marks"] != card["totalMarks"]):
            flags.append("single-task-total-differs")
        # This is only an arithmetic diagnostic for fully priced candidates.
        # Shared/unassigned marks are deliberately not coerced into zero.
        combined = (sum(t["marks"] for t in matches) if matches and all(
            isinstance(t["marks"], int) and t["sharedMarkingGroup"] is None
            for t in matches) else None)
        if len(matches) > 1 and combined is not None and combined != card["totalMarks"]:
            flags.append("multiple-task-reference-total-differs")
        card_rows.append({
            "id": card["id"], "conceptId": card["conceptId"],
            "questionRef": card["questionRef"], "totalMarks": card["totalMarks"],
            "key": key, "reviewFlags": flags,
            "combinedCandidateMarksWhenFullyAllocated": combined,
            "candidateTasks": [{"id": t["id"], "relation": relation(key, t["key"])} for t in matches],
        })
    exclusion_rows = []
    for item in exclusions:
        key = reference_key(item["ref"])
        matches = [t for t in tasks if overlaps(key, t["key"])]
        for task in matches:
            task["legacyExclusionRefs"].append(item["ref"])
        exclusion_rows.append({"ref": item["ref"], "candidateTaskIds": [t["id"] for t in matches]})

    # This checks the existing generated model only. It is not a browser
    # navigation check or an independent judgement of each task's topic.
    atlas_rows = []
    for q in atlas["questions"]:
        subject, year, level, fileid, group, entries = q
        assert subject == "classical-studies"
        for cid, indices in entries:
            expected = filings[cid][0] if cid in filings else None
            actual = [atlas["topics"][i]["id"] for i in indices]
            c = by_id.get(cid)
            key = reference_key(c["questionRef"]) if c else None
            expected_group = (re.match(r"T(\d+)\(", key[1]).group(1)
                              if key and key[1].startswith("T") else key[1][1:] if key else None)
            expected_file = f"LC008{'A' if level == 'higher' else 'G'}LP000EV.pdf"
            atlas_rows.append({"id": cid, "year": year, "level": level,
                "paperFileid": fileid, "questionGroup": group, "headingIds": actual,
                "hasCard": c is not None, "filingMatches": actual == expected,
                "sourceIdentityMatches": bool(c and year == c["year"] and level == c["level"]
                    and group == expected_group and fileid == expected_file)})
    atlas_ids = collections.Counter(row["id"] for row in atlas_rows)
    by_sitting = []
    for sitting in sorted({t["sitting"] for t in tasks}, reverse=True):
        rows = [t for t in tasks if t["sitting"] == sitting]
        existing = [c for c in card_rows if c["key"][0] == sitting]
        by_sitting.append({"sitting": sitting, "firstReaderTasks": len(rows),
            "existingCards": len(existing),
            "tasksWithCandidateReference": sum(bool(t["candidateCardIds"]) for t in rows),
            "tasksWithoutCandidateReference": sum(not t["candidateCardIds"] for t in rows),
            "cardsOverlappingMultipleTasks": sum(len(c["candidateTasks"]) > 1 for c in existing),
            "tasksWithLegacyExclusionReference": sum(bool(t["legacyExclusionRefs"]) for t in rows)})
    summary = {
        "completedReadings": len(ledger_inputs), "firstReaderTasks": len(tasks),
        "existingCards": len(cards),
        "tasksWithCandidateReference": sum(bool(t["candidateCardIds"]) for t in tasks),
        "tasksWithoutCandidateReference": sum(not t["candidateCardIds"] for t in tasks),
        "tasksWithMultipleCandidateCards": sum(len(t["candidateCardIds"]) > 1 for t in tasks),
        "cardsOverlappingMultipleTasks": sum(len(c["candidateTasks"]) > 1 for c in card_rows),
        "cardsWithNoReadTaskAtReference": sum(not c["candidateTasks"] for c in card_rows),
        "singleTaskTotalDifferences": sum("single-task-total-differs" in c["reviewFlags"] for c in card_rows),
        "multipleTaskReferenceTotalDifferences": sum("multiple-task-reference-total-differs" in c["reviewFlags"] for c in card_rows),
        "legacyExclusionRecords": len(exclusion_rows),
        "legacyExclusionsWithoutReadTaskAtReference": sum(not x["candidateTaskIds"] for x in exclusion_rows),
        "existingAtlasQuestionGroups": len(atlas["questions"]),
        "existingAtlasCardEntries": len(atlas_rows),
        "cardsMissingFromExistingAtlas": sorted(set(by_id)-set(atlas_ids)),
        "atlasIdsWithoutExistingCard": sorted(set(atlas_ids)-set(by_id)),
        "duplicateAtlasCardEntries": {cid: n for cid, n in atlas_ids.items() if n != 1},
        "atlasFilingOrSourceIdentityMismatches": [row for row in atlas_rows if not
            (row["filingMatches"] and row["sourceIdentityMatches"])],
        "filingIdsWithoutExistingCard": sorted(set(filings)-set(by_id)),
    }
    report = {"subject": "classical-studies", "applicationBase": BASE,
        "purpose": "Source-address triage before authoring; candidate reference matches are not verified coverage.",
        "limitations": ["2011 Ordinary lacks its actual scheme and is not included.",
            "Current official checks for 2020 Ordinary and deferred availability remain open.",
            "First-reader boundaries need independent review; source conflicts remain explicit.",
            "A matching reference proves no answer, score, figure, choice or topic correctness.",
            "The existing generated Atlas model is checked, not live navigation or full source coverage."],
        "inputFiles": [{"path": p, "sha256": digest(ROOT/p)} for p in inputs],
        "ledgerInputs": ledger_inputs, "summary": summary, "bySitting": by_sitting,
        "tasks": tasks, "cards": card_rows, "legacyExclusions": exclusion_rows,
        "existingAtlasEntries": atlas_rows}
    (HERE/"existing-card-source-map.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
