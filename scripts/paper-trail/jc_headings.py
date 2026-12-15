#!/usr/bin/env python3
# Copyright 2026 Nextstepuni
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""
Paper Trail — Junior Cycle answer maps built from the printed question headings
of the paper and of the scheme, for papers the generic engine drops or gets
wrong (answers lane, batch 2, 15 Dec 2026). Every paper here is listed in SPEC
with what was decided by eye: how many questions the paper prints, which
heading pattern each document uses, and where the last question's answers end.

A question's paper anchor is the first line opening with its heading ("Question
N", "Ceist N", or the glyph-shifted "Question N" of the 2022-25 Music papers),
taken in page order. Its answers run from the scheme's heading for N to the
scheme's heading for N + 1, and the last question to the end named in SPEC.
Each crop then stops before a section heading that sits between its answers and
the next question ("Section B", "Roinn B", ...), and drops a trailing strip that
holds only the running page header.

Safety: the paper and the scheme must each give N headings in page order and
every crop must be non-empty; anything else writes nothing. Every map this
writes is checked by eye before it ships.

Usage: python3 jc_headings.py <year> <paperFileid> [--out DIR]
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CORPUS = os.path.join(REPO, "paper-trail-corpus")
COPYRIGHT = "© State Examinations Commission"

QUESTION = r"(?:Question|QUESTION|Ceist|CEIST)\s*(\d{1,2})(?!\d)"
# Lettered scheme heads of the language papers: "Q1", "C1", "Q.1", "C.1", "Question 16", "Qustion 18".
LETTERED = r"(?:Qu?e?stion|Ceist|[QC]\.?)\s*(\d{1,2})(?!\d)"
# A section heading is a short line; "Part A" is left out (Applied Technology names machine parts so).
SECTION = re.compile(r"^\s*(?:(?:Section|SECTION|Roinn|ROINN|Cuid|CUID)\s+(?:[A-F1-4]|One|Two|Three)\b"
                     r"|(?:Section\s+[A-F]\s+)?The Assessment Task).{0,40}$")

# Per paper: n = questions printed (counted on the rendered pages), end = (page, y)
# where the last question's answers stop, scheme = scheme fileid when not the
# paper's own, paper/scheme = heading pattern (group 1 = question number).
SPEC = {
    # Music: the English-version papers print their headings in a glyph-shifted
    # font; the scheme starts every question on a new page; the last question
    # ends before the practical-examination pages (2022: a divider page; 2024:
    # the performing criteria) or the audio acknowledgments (2025). The Irish
    # versions are page for page the same.
    (2022, "JC046CLP000EV.pdf"): {"n": 6, "end": (30, 1.0)},
    (2024, "JC046CLP000EV.pdf"): {"n": 6, "end": (23, 1.0)},
    (2025, "JC046CLP000EV.pdf"): {"n": 6, "end": (25, 1.0)},
    (2022, "JC046CLP000IV.pdf"): {"n": 6, "end": (30, 1.0)},
    (2024, "JC046CLP000IV.pdf"): {"n": 6, "end": (23, 1.0)},
    (2025, "JC046CLP000IV.pdf"): {"n": 6, "end": (25, 1.0)},
    # Applied Technology: the scheme reprints the paper with its answers, so a
    # question runs as many pages as it has on the paper; the last one ends
    # before "Additional writing space" (2022, 2024, 2025) or the coursework
    # briefs (2023).
    (2022, "JC125CLP000EV.pdf"): {"n": 3, "end": (19, 1.0)},
    (2022, "JC125CLP000IV.pdf"): {"n": 3, "end": (19, 1.0)},
    (2023, "JC125CLP000EV.pdf"): {"n": 3, "end": (17, 1.0)},
    (2023, "JC125CLP000IV.pdf"): {"n": 3, "end": (17, 1.0)},
    (2024, "JC125CLP000EV.pdf"): {"n": 4, "end": (20, 1.0)},
    (2024, "JC125CLP000IV.pdf"): {"n": 4, "end": (20, 1.0)},
    (2025, "JC125CLP000EV.pdf"): {"n": 3, "end": (20, 1.0)},
    (2025, "JC125CLP000IV.pdf"): {"n": 3, "end": (20, 1.0)},
    # Last questions that ran past their answers, or stopped short of them (built
    # here only to give the corrected crop; the other chips of these maps are kept
    # as they were): Business Irish versions 2022 and 2023 stopped two pages into
    # Question 18 and now run to the page before "Marcanna Breise"; Business 2024
    # stops above the annotation key part-way down its last page,
    # Engineering 2022 before the project brief, Wood Technology 2022 before the
    # coursework scheme.
    (2022, "JC042CLP000IV.pdf"): {"n": 18, "end": (23, 1.0)},  # Q18 ran 2 of its 4 pages
    (2023, "JC042CLP000IV.pdf"): {"n": 18, "end": (23, 1.0)},  # Q18 ran 2 of its 5 pages
    (2024, "JC042CLP000EV.pdf"): {"n": 18, "end": (26, 0.528)},
    (2024, "JC042CLP000IV.pdf"): {"n": 18, "end": (27, 0.543)},
    (2022, "JC027CLP000EV.pdf"): {"n": 4, "end": (19, 1.0), "scheme_from": 4},  # p4 lists the questions
    (2022, "JC027CLP000IV.pdf"): {"n": 4, "end": (19, 1.0), "scheme_from": 4},  # p4 lists the questions
    (2022, "JC126CLP000EV.pdf"): {"n": 4, "end": (10, 1.0)},
    (2022, "JC126CLP000IV.pdf"): {"n": 4, "end": (10, 1.0)},
    # French and Italian: the scheme heads each answer "Q1"/"C1", "Q.1"/"C.1" or
    # "Question 16"/"Ceist 16" (the 2025 Italian scheme misprints "Qustion 18");
    # the listening transcript repeats "Question 1".. later and loses to first
    # occurrence; the last question ends before Appendix 1 / Aguisín 1 (the
    # modified marking scheme), never in the appendices or transcript.
    (2022, "JC010CLP000EV.pdf"): {"n": 16, "end": (13, 1.0), "scheme_re": LETTERED},
    (2022, "JC010CLP000IV.pdf"): {"n": 16, "end": (13, 1.0), "scheme_re": LETTERED},
    (2023, "JC010CLP000EV.pdf"): {"n": 18, "end": (17, 1.0), "scheme_re": LETTERED},
    (2023, "JC010CLP000IV.pdf"): {"n": 18, "end": (17, 1.0), "scheme_re": LETTERED},
    (2024, "JC010CLP000EV.pdf"): {"n": 17, "end": (16, 1.0), "scheme_re": LETTERED},
    (2024, "JC010CLP000IV.pdf"): {"n": 17, "end": (16, 1.0), "scheme_re": LETTERED},
    (2025, "JC010CLP000EV.pdf"): {"n": 17, "end": (17, 1.0), "scheme_re": LETTERED},
    (2025, "JC010CLP000IV.pdf"): {"n": 17, "end": (17, 1.0), "scheme_re": LETTERED},
    (2022, "JC013CLP000EV.pdf"): {"n": 18, "end": (13, 1.0), "scheme_re": LETTERED},
    (2022, "JC013CLP000EIV.pdf"): {"n": 18, "end": (13, 1.0), "scheme_re": LETTERED, "scheme": "JC013CLP000IV.pdf"},
    (2023, "JC013CLP000EV.pdf"): {"n": 18, "end": (17, 1.0), "scheme_re": LETTERED},
    (2023, "JC013CLP000IV.pdf"): {"n": 18, "end": (17, 1.0), "scheme_re": LETTERED},
    (2024, "JC013CLP000EV.pdf"): {"n": 18, "end": (16, 1.0), "scheme_re": LETTERED},
    (2024, "JC013CLP000IV.pdf"): {"n": 18, "end": (16, 1.0), "scheme_re": LETTERED},
    (2025, "JC013CLP000EV.pdf"): {"n": 18, "end": (18, 1.0), "scheme_re": LETTERED},
    (2025, "JC013CLP000IV.pdf"): {"n": 18, "end": (18, 1.0), "scheme_re": LETTERED},
    # Business Studies: Question 17 opens a landscape page (its heading sits off
    # the portrait text box), so its answers start at the top of that page; the
    # last question ends before the Assessment Task scheme (2019) or the
    # annotation key (2025).
    (2019, "JC042CLP000EV.pdf"): {"n": 18, "end": (20, 1.0), "scheme_at": {17: (13, 0.0)}},
    (2019, "JC042CLP000IV.pdf"): {"n": 18, "end": (20, 1.0), "scheme_at": {17: (13, 0.0)}},
    (2025, "JC042CLP000EV.pdf"): {"n": 18, "end": (21, 1.0), "scheme_at": {17: (13, 0.0)}},
    (2025, "JC042CLP000IV.pdf"): {"n": 18, "end": (21, 1.0), "scheme_at": {17: (13, 0.0)}},
}


def deglyph(text):
    """The 2022-25 Music papers print 'Question N' as 'YƵĞƐƟŽŶ' + digits U+03EC.. ."""
    if text.startswith("YƵĞƐƟŽŶ"):
        digits = "".join(str(ord(c) - 0x3EC) for c in text[7:] if 0x3EC <= ord(c) <= 0x3F5)
        return f"Question {digits}"
    return text.replace("Ɵ", "ti").replace("ƞ", "tt")


def lines(page):
    H = page.rect.height
    out = []
    for blk in page.get_text("dict")["blocks"]:
        for ln in blk.get("lines", []):
            t = deglyph("".join(s["text"] for s in ln["spans"]).strip())
            if t:
                out.append((ln["bbox"][1] / H, ln["bbox"][3] / H, t))
    return sorted(out)


def headings(doc, pattern, n, first_page=0):
    """[(page0, y)] for questions 1..n: the first heading of each, in page order."""
    rx = re.compile(r"^\s*" + pattern)
    found, want, pos = [], 1, (first_page, -1.0)
    for pi in range(first_page, len(doc)):
        for y0, _y1, t in lines(doc[pi]):
            m = rx.match(t)
            if m and int(m.group(1)) == want and (pi, y0) > pos:
                found.append((pi, round(y0, 4)))
                pos, want = (pi, y0), want + 1
                if want > n:
                    return found
    return found


def running_texts(doc):
    cnt = Counter()
    for pi in range(len(doc)):
        for y0, y1, t in lines(doc[pi]):
            if (y1 < 0.09 or y0 > 0.92) and not re.match(r"^\s*" + QUESTION, t):
                cnt[re.sub(r"\d+", "#", t)] += 1
    return {k for k, v in cnt.items() if v >= 3}


def tidy(region, doc, running):
    """Stop before a section heading inside the crop; drop header-only trailing strips."""
    def body(seg):
        return [(y0, t) for y0, y1, t in lines(doc[seg["p"] - 1])
                if y0 >= seg["r"][1] - 0.002 and y1 <= seg["r"][3] + 0.004
                and re.sub(r"\d+", "#", t) not in running and not re.fullmatch(r"\d{1,3}", t)]
    content = [(k, y0, t) for k, seg in enumerate(region) for y0, t in body(seg)]
    for k, y0, t in content[1:]:
        if SECTION.match(re.sub(r"\s+", " ", t)):
            seg = region[k]
            cut = max(seg["r"][1], round(y0 - 0.006, 4))
            region = region[:k] + ([{"p": seg["p"], "r": [0.0, seg["r"][1], 1.0, cut]}]
                                   if cut - seg["r"][1] > 0.01 else [])
            break
    while len(region) > 1 and not body(region[-1]) and not pictured(doc, region[-1]):
        region = region[:-1]
    return region


def pictured(doc, seg):
    """True when an image or a drawing (not a header or footer rule) lies inside the segment:
    some scheme pages are a picture with no text (Music 2024's chord-bank grid)."""
    page = doc[seg["p"] - 1]
    H = page.rect.height
    y0, y1 = seg["r"][1], seg["r"][3]
    for info in page.get_image_info():
        top, bottom = info["bbox"][1] / H, info["bbox"][3] / H
        inside = min(bottom, y1) - max(top, y0)
        if inside > 0.02 and inside >= 0.5 * (bottom - top):
            return True
    if y1 - y0 <= 0.12:
        return False  # a top strip of rules and table headers only
    marks = [d["rect"] for d in page.get_drawings()
             if d["rect"].y0 / H >= max(y0, 0.09) - 0.002 and d["rect"].y1 / H <= min(y1, 0.92) + 0.002]
    return len(marks) > 3


def build(year, paper_id, spec):
    scheme_id = spec.get("scheme", paper_id)
    paper = fitz.open(os.path.join(CORPUS, "exampapers", str(year), paper_id))
    scheme = fitz.open(os.path.join(CORPUS, "markingschemes", str(year), scheme_id))
    n = spec["n"]
    ph = headings(paper, spec.get("paper", QUESTION), n)
    sh = headings(scheme, spec.get("scheme_re", QUESTION), n, spec.get("scheme_from", 0))
    if len(ph) != n or len(sh) != n:
        return None, f"paper headings {len(ph)}, scheme headings {len(sh)}, printed {n}"
    for k, (p, y) in spec.get("scheme_at", {}).items():
        sh[k - 1] = (p - 1, y)
    if sh != sorted(sh):
        return None, "scheme headings out of page order"
    running = running_texts(scheme)
    end_p, end_y = spec["end"]
    q = []
    for i in range(n):
        sp, sy = sh[i]
        ep, ey = (sh[i + 1] if i + 1 < n else (end_p - 1, end_y))
        if ep == sp:
            region = [{"p": sp + 1, "r": [0.0, sy, 1.0, ey]}]
        else:
            region = [{"p": sp + 1, "r": [0.0, sy, 1.0, 1.0]}]
            region += [{"p": p + 1, "r": [0.0, 0.0, 1.0, 1.0]} for p in range(sp + 1, ep)]
            if ey > 0.0:
                region.append({"p": ep + 1, "r": [0.0, 0.0, 1.0, round(ey, 4)]})
        region = tidy(region, scheme, running)
        if not region or region[0]["r"][3] <= region[0]["r"][1]:
            return None, f"Q{i + 1}: empty crop"
        pp, py = ph[i]
        nxt = min([y for p, y in ph if p == pp and y > py + 1e-6], default=1.0)
        q.append({"conf": 1.0, "mode": "crop", "n": str(i + 1), "pP": pp + 1,
                  "pY": [py, round(nxt, 4)], "region": region})
        if spec.get("labels"):
            q[-1]["label"] = spec["labels"][i]
    pages = [r["p"] for x in q for r in x["region"]]
    return {"band": [min(pages), max(pages) + 1], "component": "", "copyright": COPYRIGHT,
            "paperFileid": paper_id, "q": q, "schemeFileid": scheme_id, "v": 1}, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("year", type=int)
    ap.add_argument("paper")
    ap.add_argument("--out", default=os.path.join(HERE, "answers"))
    a = ap.parse_args()
    spec = SPEC.get((a.year, a.paper))
    if spec is None:
        print(f"no SPEC entry for {a.year} {a.paper}")
        return 1
    sidecar, why = build(a.year, a.paper, spec)
    if sidecar is None:
        print(f"DROP {a.year} {a.paper}: {why}")
        return 1
    os.makedirs(os.path.join(a.out, str(a.year)), exist_ok=True)
    with open(os.path.join(a.out, str(a.year), f"{a.paper}.json"), "w", encoding="utf-8") as fh:
        json.dump(sidecar, fh, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    print(f"MAP {a.year} {a.paper} (scheme {sidecar['schemeFileid']}): {len(sidecar['q'])} chips")
    return 0


if __name__ == "__main__":
    sys.exit(main())
