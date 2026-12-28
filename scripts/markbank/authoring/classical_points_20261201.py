#!/usr/bin/env python3
"""Lift seven priced 2026 Ordinary tasks. Never regenerate the preserved deck.

Run with --write once, then --check. The source review is in PR #460. These
additions remain draft pending independent/visual review and open-list support.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = "9f08a750dc947116a6d0a4c41f6c1be54138e0d8"
SOURCE = ROOT / "scripts/markbank/authoring/reviews/classical-studies-20261130/2026-ol"
REVIEW = ROOT / "scripts/markbank/authoring/reviews/classical-points-20261201"
AUTHORED = "scripts/markbank/authored/classical-studies.json"
FILING = "scripts/atlas-model/filings/classical-studies.json"
FIGURES = ROOT / 'components/MarkBank/figures-classical-studies.json'
GRID_KEY = 'classical-studies-2026-ol-q4b-true-false'


def grid_figure(write=False):
    boundary = next(r for r in json.loads((REVIEW / 'boundaries.json').read_text())
                    if r['cardId'] == 'clas-2026-ol-q4b')
    assert boundary['visuallyChecked'] and boundary['neighbouringLabelsExcluded']
    source = ROOT / boundary['sourcePath']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == boundary['sourceSha256']
    data = (REVIEW / boundary['image']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == boundary['imageSha256']
    src = f'/exam-figures/classical-studies/{GRID_KEY}.png'
    record = {
        'src': src, 'md5': hashlib.md5(data).hexdigest(),
        'alt': 'Question 4(b). Answer these true or false questions by ticking (✓) the correct box for each one. '
               'True and False columns, with six blank answer boxes. '
               '(i) A stele is a carved piece of stone used to identify a grave. '
               '(ii) Male relatives were responsible for preparing the corpse for burial. '
               '(iii) A lekythos is a type of vase used in funerary rites.',
        'attribution': 'SEC Leaving Certificate Classical Studies 2026 Ordinary Level — © State Examinations Commission.',
    }
    manifest = json.loads(FIGURES.read_text()) if FIGURES.exists() else {}
    assert GRID_KEY not in manifest or manifest[GRID_KEY] == record
    target = ROOT / 'public' / src.lstrip('/')
    if write:
        assert not target.exists() or target.read_bytes() == data
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        manifest[GRID_KEY] = record
        FIGURES.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    assert target.read_bytes() == data and manifest[GRID_KEY] == record

# CARD-STANDARD section 11 (Alex, 1 Dec): every attachment is bounded to
# this task. Coordinates are left/top/right/bottom fractions of the PDF.
BOUNDARIES = {
    'Q1(a)': ([0.09, 0.40, 0.91, 0.82], 'Image A', 'The complete Image A and its label; no cover furniture.'),
    'Q1(b)': ([0.09, 0.40, 0.91, 0.82], 'Image A', 'The same Image A is required to identify the god whose symbols are asked for.'),
    'Q3(b)': ([0.12, 0.11, 0.71, 0.515], 'Image D', 'Only temple D is asked for; Image E and the shared D/E lead-in are unnecessary.'),
    'Q4(b)': ([0.09, 0.415, 0.91, 0.53], 'Question 4(b)', 'All three true/false statements and both headings; neither neighbouring part nor its answer lines.'),
    'Q6(a)': ([0.09, 0.485, 0.92, 0.90], 'Image I', 'The complete theatre image I; exclude Question 5 and its Crito cartoon on the same page.'),
    'Q7(a)': ([0.115, 0.115, 0.87, 0.512], 'Image J', 'Only the Colosseum image and its exact lead-in sentence; Image K is for the comparison task.'),
    'Q7(b)': ([0.115, 0.115, 0.87, 0.905], 'Images J and K', 'Both complete buildings are required for this comparison; retain both labels and the shared stem.'),
}


def norm(text):
    return " ".join(text.split())


def original(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT, text=True)


def build():
    sources = json.loads((SOURCE / "sources.json").read_text())
    for source in sources:
        assert hashlib.sha256((ROOT / source["path"]).read_bytes()).hexdigest() == source["sha256"]
    pages = {
        role: {p["pdfPage"]: p["text"] for p in json.loads((SOURCE / f"{role}-pages.json").read_text())}
        for role in ("paper", "scheme", "illustrations")
    }
    glyphs = json.loads((ROOT / "scripts/markbank/authoring/glyphmap.json").read_text())
    assert glyphs["\uf0fc"] == "✓"
    ledger = {a["address"]: a for a in json.loads((SOURCE / "reading.json").read_text())["asks"]}
    # Page/price/topic decisions after full-page visual review; text below is
    # sliced from those pages, not retyped. Four menus are deliberately open; the theatre uses its published count ladder.
    specs = [
        (1, "a", 3, 7, 4, "3-0", "mythology", 1, None),
        (1, "b", 3, 7, 8, "3-0", "mythology", 1, [4, 4]),
        (3, "b", 5, 8, 9, "3-1", "temples", 3, [3, 3, 3]),
        (4, "b", 6, 8, 12, "3-2", "funerary-practices", None, None),
        (6, "a", 8, 9, 10, "1-1", "greek-drama", 5, [4, 3, 3]),
        (7, "a", 9, 9, 4, "1-3", "roman-spectacle", 6, [4]),
        (7, "b", 9, 9, 8, "1-3", "roman-spectacle", 6, [4, 4]),
    ]
    cards, records, filings = [], [], {}
    for q, part, pp, sp, marks, topic, heading, image_page, steps in specs:
        address = f"Q{q}({part})"
        ask = ledger[address]
        assert (ask["paperPage"], ask["schemePage"], ask["marks"]) == (pp, sp, marks)
        paper = pages["paper"][pp]
        qblock = re.split(rf"Question\s+{q}\s+\(30 marks\)", paper, maxsplit=1)[1]
        raw_question = re.split(rf"\({part}\)\s+", qblock, maxsplit=1)[1]
        next_part = chr(ord(part) + 1)
        raw_question = re.split(rf"\n\s*\({next_part}\)\s+|Leaving Certificate Examination", raw_question, maxsplit=1)[0]
        # Empty numbered answer boxes are layout, not additional questions.
        raw_question = re.sub(r"(?m)^\s*[1-3]\.\s*$", "", raw_question).strip()
        question = norm(raw_question).replace("\uf0fc", glyphs["\uf0fc"])
        if q == 4:
            for label in ("(i)", "(ii)", "(iii)"):
                assert label in question
                question = question.replace(" " + label, "\n" + label)
        scheme = re.split(rf"Question\s+{q}\.\s+30 marks", pages["scheme"][sp], maxsplit=1)[1]
        scheme = re.split(r"\n\s*Question\s+\d+\.", scheme, maxsplit=1)[0]
        entry = norm(re.split(rf"\({part}\)\s+", scheme, maxsplit=1)[1].split(f"({chr(ord(part)+1)})", 1)[0])
        assert re.match(rf"{marks} marks\b", entry), entry
        if q == 1 and part == "a":
            answer = entry.split(":", 1)[1].strip()
            rows = [{"id": "r-1", "kind": "alt", "verbatim": answer, "marks": marks}]
        elif q == 4:
            pairs = re.findall(r"\((i{1,3})\)\s*(True|False)", entry)
            assert pairs == [("i", "True"), ("ii", "False"), ("iii", "True")]
            rows = [{"id": f"r-{label}", "kind": "point", "verbatim": f"({label}) {answer}", "marks": 4}
                    for label, answer in pairs]
        else:
            assert steps and sum(steps) == marks
            example_text = entry[entry.index("e.g.:"):]
            options = [v.strip() for v in example_text.split("e.g.:", 1)[1].rstrip(".").split(",")]
            options = [v for v in options if v != "etc"]
            assert len(options) >= len(steps)
            group = {"claimMax": len(steps), "perOption": steps[0], "options": options}
            if len(set(steps)) > 1:
                group["perOptionSteps"] = steps
            rows = [{"id": "r-1", "kind": "anyN", "verbatim": example_text.split("e.g.:", 1)[1].strip(),
                     "marks": None, "openList": True, "group": group}]
        if q == 6:
            # The illustrative terms may overlap (tiered seats/theatron). Score
            # the number of distinct correct features, never individual example
            # ticks. The printed4+3+3 in any order gives the exact cumulative
            # ladder0,4,7,10; no other partial award is inferred.
            assert steps == [4, 3, 3]
            label = 'marks for each feature identified'
            allocation, examples = entry.split(label, 1)[1].strip().split(', e.g.: ', 1)
            assert examples and allocation == '(4+3+3 marks, in any order)'
            rows = [{"id": "distinct-features", "kind": "criterion",
                     "verbatim": "e.g.: " + examples, "marks": marks,
                     "permittedMarks": [0, 4, 7, 10],
                     "contextNote": allocation}]
        elif steps:
            # Examples already appear individually. Keep the published award
            # rule once, without printing that same answer list below them.
            rows[0]["contextNote"] = entry.split('e.g.:', 1)[0].rstrip(' ,')
        # Single identifications and true/false verdicts already carry their
        # exact answers and individual marks; the repeated scheme line adds none.
        card_id = f"clas-2026-ol-q{q}{part}"
        card = {"id": card_id, "subjectId": "classical-studies", "level": "ordinary", "year": 2026,
                "section": "A", "topicId": f"classical-studies-{topic}", "conceptId": concept_for(question),
                "questionRef": f"2026 OL {address}", "questionText": question,
                "tariffModel": {"kind": "fixed"}, "totalMarks": marks, "rows": rows, "coversAsks": 1}
        if image_page:
            card["stem"] = norm(qblock.split("(a)", 1)[0])
            if address == 'Q3(b)':
                del card['stem']
            elif address == 'Q7(a)':
                full_stem = card['stem']
                first, separator, unused = full_stem.partition(' Image K')
                assert separator and unused and first.endswith('Rome.')
                card['stem'] = first
            card["sourceMaterial"] = {
                "kind": "source-illustration", "label": f"PAPER X — Question {q}",
                "title": "Paper X — the printed images", "pages": [image_page],
                "sourceFileid": sources[1]["officialFileid"].removesuffix(".pdf"),
                "attribution": "SEC Classical Studies 2026 Ordinary Level Paper X — © State Examinations Commission.",
                "presentationNote": "The accompanying illustration booklet, exactly as it was printed for the examination."
            }
        else:
            card["sourceMaterial"] = {
                "kind": "source-question", "label": f"Question {q}", "title": "The printed question",
                "pages": [pp], "sourceFileid": sources[0]["officialFileid"].removesuffix(".pdf"),
                "attribution": "SEC Classical Studies 2026 Ordinary Level — © State Examinations Commission.",
                "presentationNote": "The question page, exactly as it was printed for the examination."
            }
        region, source_label, boundary_reason = BOUNDARIES[address]
        card['sourceMaterial']['regions'] = [region]
        card['sourceMaterial']['label'] = source_label
        card['sourceMaterial']['title'] = source_label
        card['sourceMaterial']['presentationNote'] = 'The original printed material required for this question.'
        if address == 'Q4(b)':
            card['questionFigureKey'] = GRID_KEY
            card['questionFigureIncludesPrompt'] = True
        # The part's own topic has one level-specific crosswalk heading ('x').
        filings[card_id] = [[f"classical-studies-ordinary-{heading}"], "x"]
        records.append({"id": card_id, "candidate": ask, "rawQuestionSlice": raw_question,
                        "schemeEntry": entry, "paperPage": pp, "schemePdfPage": sp,
                        "illustrationPage": image_page, "filing": filings[card_id],
                        "questionBoundary": {"region": region, "reason": boundary_reason,
                                             "rule": "CARD-STANDARD section 11, 1 December 2026"},
                        "openExampleMenuNeedsSharedUiReview": steps is not None and q != 6})
        cards.append(card)
    assert len(cards) == 7 and sum(c["totalMarks"] for c in cards) == 55
    return cards, filings, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    grid_figure(write=args.write)
    cards, additions, records = build()
    before_raw = original(AUTHORED)
    before = json.loads(before_raw)
    assert len(before) == 516 and not ({c["id"] for c in before} & {c["id"] for c in cards})
    before_filing = json.loads(original(FILING))
    filing = json.loads(json.dumps(before_filing))
    filing["asks"].update(additions)
    if args.write:
        actual = json.loads((ROOT / AUTHORED).read_text())
        prior_draft = json.loads((REVIEW / "cards.json").read_text()) if (REVIEW / "cards.json").exists() else cards
        assert actual in (before, before + cards, before + prior_draft), "Existing cards drifted; refuse overwrite"
        actual_filing = json.loads((ROOT / FILING).read_text())
        assert actual_filing in (before_filing, filing), "Existing filings drifted; refuse overwrite"
        # Keep every existing authored byte; append only the seven new objects.
        prefix = before_raw.rstrip()
        assert prefix.endswith("]")
        suffix = json.dumps(cards, indent=2, ensure_ascii=False)[1:-1].strip("\n")
        (ROOT / AUTHORED).write_text(prefix[:-1].rstrip() + ",\n" + suffix + "\n]\n")
        (ROOT / FILING).write_text(json.dumps(filing, ensure_ascii=False, separators=(",", ":")) + "\n")
        REVIEW.mkdir(exist_ok=True)
        (REVIEW / "cards.json").write_text(json.dumps(cards, indent=2, ensure_ascii=False) + "\n")
        (REVIEW / "source-records.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n")
    assert json.loads((ROOT / AUTHORED).read_text()) == before + cards
    assert json.loads((ROOT / FILING).read_text()) == filing
    print(json.dumps({"newDraftCards": 7, "sourceMarks": 55, "unchangedExistingCards": 516,
                      "unchangedExistingFilings": len(before_filing["asks"]),
                      "sourceReviewBase": BASE, "independentReviewComplete": False,
                      "visualReviewComplete": False, "openExampleMenusPendingSharedUi": 4}))


if __name__ == "__main__":
    main()
