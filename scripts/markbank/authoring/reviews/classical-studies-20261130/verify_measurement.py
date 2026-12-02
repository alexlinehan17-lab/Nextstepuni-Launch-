"""Check saved first-reader evidence integrity, never infer asks or coverage.

Run through the plans folder's tools/heavy.sh. This does not establish that a
human count is right or replace an independent second source reading.
"""
from pathlib import Path
import datetime
import hashlib
import json
import fitz

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[4]


def read(path):
    return json.loads(path.read_text())


def main():
    readings = sorted(ROOT.glob("????-??/reading.json"), reverse=True)
    progress_path = ROOT / "measurement-progress.json"
    previous = read(progress_path) if progress_path.exists() else {}
    entries = []
    hashes = 0
    for path in readings:
        directory = path.parent
        ledger = read(path)
        rows = read(directory / "existing-reader.json")
        comparison = read(directory / "reader-comparison.json")
        asks = ledger["asks"]
        assert ledger["asksCounted"] == len(asks)
        assert len({ask["address"] for ask in asks}) == len(asks)
        assert comparison["readerRows"] == len(rows)
        assert comparison["independentAsks"] == len(asks)
        assert len(rows) + sum(c["delta"] for c in comparison["changes"]) == len(asks)
        unique = len({tuple(row["key"]) for row in rows})
        # The first (2026 HL) record predates this diagnostic field. Always
        # compute from preserved rows; check the recorded value when supplied.
        if "readerUniqueKeys" in comparison:
            assert comparison["readerUniqueKeys"] == unique
        sources = read(directory / "sources.json")
        for source in sources:
            data = (REPO / source["path"]).read_bytes()
            assert hashlib.sha256(data).hexdigest() == source["sha256"]
            with fitz.open(stream=data, filetype="pdf") as pdf:
                assert len(pdf) == source["pdfPages"]
            pages = read(directory / f'{source["role"]}-pages.json')
            assert [p["pdfPage"] for p in pages] == list(range(1, source["pdfPages"] + 1))
            hashes += 1
        if "markTotalChecks" in ledger:
            # Older papers use topic/question addresses, not the new course's
            # Section A. Check each source-recorded question total separately.
            shared_groups = {g["id"]: g for g in ledger.get("sharedMarkingGroups", [])}
            assert len(shared_groups) == len(ledger.get("sharedMarkingGroups", []))
            for group_id, shared in shared_groups.items():
                members = [a for a in asks if a.get("sharedMarkingGroup") == group_id]
                assert len(members) >= 2
                assert {a["address"] for a in members} == set(shared["addresses"])
                assert any(a["marks"] is None for a in members)
                assert all((a["topic"], a["question"]) == (shared["topic"], shared["question"]) for a in members)
                allocated = sum(a["marks"] for a in members if a["marks"] is not None)
                assert allocated <= shared["totalMarks"]
                if "unassignedPointMarks" in shared:
                    assert allocated + sum(shared["unassignedPointMarks"]) == shared["totalMarks"]
            assert all(a.get("sharedMarkingGroup") in shared_groups for a in asks if a["marks"] is None)
            assert all(a["sharedMarkingGroup"] in shared_groups for a in asks if "sharedMarkingGroup" in a)
            checked = set()
            for check in ledger["markTotalChecks"]:
                group = (check["topic"], check["question"])
                assert group not in checked
                checked.add(group)
                group_asks = [ask for ask in asks if (ask["topic"], ask["question"]) == group]
                assert group_asks
                # A source block can give marks for some requests and none for
                # another. Count its printed total once, never invent zero or
                # per-request marks for the unallocated response.
                assigned = sum(a["marks"] for a in group_asks if "sharedMarkingGroup" not in a)
                shared_ids = {a["sharedMarkingGroup"] for a in group_asks if "sharedMarkingGroup" in a}
                shared_total = sum(shared_groups[group_id]["totalMarks"] for group_id in shared_ids)
                assert assigned + shared_total == check["expectedMarks"]
            assert checked == {(ask["topic"], ask["question"]) for ask in asks}
        else:
            assert int(ledger["sitting"][:4]) >= 2023
            section_a = sum(ask["marks"] for ask in asks if ask["question"] <= 10)
            assert section_a == (200 if ledger["sitting"].endswith("hl") else 300)
        entries.append(dict(sitting=ledger["sitting"], asks=len(asks), readerRows=len(rows), readerUniqueKeys=unique))
    progress = dict(
        at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        sittings=entries,
        asksCounted=sum(e["asks"] for e in entries),
        readerRows=sum(e["readerRows"] for e in entries),
        readerUniqueKeys=sum(e["readerUniqueKeys"] for e in entries),
        sourcePdfHashesVerified=hashes,
        newCardsAuthored=0,
        availablePapersUnread=33-len(entries),
        scope="Sum and integrity of independent first-reader ledgers, not proof of application coverage or completed independent second review.",
    )
    if "reportingCorrection" in previous:
        progress["reportingCorrection"] = previous["reportingCorrection"]
    progress_path.write_text(json.dumps(progress, indent=2) + "\n")
    print(json.dumps(progress, indent=2))


if __name__ == "__main__":
    main()
