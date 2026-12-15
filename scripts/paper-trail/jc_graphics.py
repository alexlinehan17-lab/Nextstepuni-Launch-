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
Paper Trail — Junior Cycle Graphics (JC137): one chip per question that opens
the scheme's annotated drawings for that question (Alex, 15 Dec 2026: "the chip
shows the drawings the scheme prints for that question").

The 2026 scheme reprints each paper page with its marks and heads it
"Page N – Question Q" ("Leathanach N – Ceist Q" in the Irish version), so the
pages of each question are named by the scheme itself. A question's crop starts
at the heading of its first scheme page and runs to the foot of its last one;
the last page stops above the paper's "Total 280" line. On the paper, printed
page N is PDF page N + 1 (cover first), checked against the printed page number
on that page; the question's anchor is the top of its first page, since every
Graphics question begins on a new page.

The 2022 scheme has no "Page N" in its headings, only "Question Q" and
"Question Q continued" ("Ceist Q", "Ceist Q ar lean"); there the question's
first paper page is the page that opens with the paper's own "Q." number
(batch 2, 15 Dec 2026). The page number is read from the page's text lines,
not only from a block of its own (2023 and 2025 print it inside a block); a
page whose number is not in its text passes if it opens with the "Q." number.

Safety: questions must read 1..N with ascending pages; every printed page the
scheme names must carry its page number on the paper; otherwise nothing is
written. Every map is checked by eye against the rendered pages before it ships.

Usage: python3 jc_graphics.py <year> <paperFileid>
"""
import json
import os
import re
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CORPUS = os.path.join(REPO, "paper-trail-corpus")
COPYRIGHT = "© State Examinations Commission"
HEAD = re.compile(r"^(?:Page|Leathanach)\s*(\d{1,2})\s*[–-]\s*(?:Question|Ceist)\s*(\d{1,2})\s*$")
TOTAL = re.compile(r"^(?:Total|Iomlán)\s*\d+\s*$")
# 2022: "Question 3", "Question 3 continued", "Ceist 1.", "Ceist 3 ar lean".
HEAD_2022 = re.compile(r"^(?:Question|Ceist)\s*(\d{1,2})\.?(?:\s+(?:continued|ar lean))?\s*$")


def paper_lines(page):
    return [t.strip() for t in page.get_text().splitlines() if t.strip()]


def opening_page(paper, q):
    """PDF page index (0-based) of the first paper page that prints the question number "q."."""
    for pi in range(2, len(paper)):
        if any(re.match(rf"^{q}\.(?:\s|$)", t) for t in paper_lines(paper[pi])):
            return pi
    return None


def lines(page):
    H = page.rect.height
    for blk in page.get_text("dict")["blocks"]:
        for line in blk.get("lines", []):
            yield "".join(s["text"] for s in line["spans"]).strip(), line["bbox"][1] / H


def build(year, paper_id):
    paper = fitz.open(os.path.join(CORPUS, "exampapers", str(year), paper_id))
    scheme = fitz.open(os.path.join(CORPUS, "markingschemes", str(year), paper_id))
    pages = {}  # q -> [(scheme page0, head y, printed page)]
    total_cut = {}
    for pi, page in enumerate(scheme):
        for text, y in lines(page):
            m = HEAD.match(text)
            m22 = None if m else HEAD_2022.match(text)
            if m:
                pages.setdefault(int(m.group(2)), []).append((pi, y, int(m.group(1))))
            elif m22:
                q = int(m22.group(1))
                if not pages.get(q):
                    first = opening_page(paper, q)
                    if first is None:
                        return None, f"Q{q}: no paper page prints '{q}.'"
                    printed = first  # printed page N is PDF page N + 1
                else:
                    printed = pages[q][-1][2] + 1
                pages.setdefault(q, []).append((pi, y, printed))
            elif TOTAL.match(text):
                total_cut[pi] = y
    qs = sorted(pages)
    if qs != list(range(1, len(qs) + 1)):
        return None, f"scheme questions {qs}"
    order = [min(pages[q]) for q in qs]
    if order != sorted(order):
        return None, "scheme questions out of page order"
    out = []
    for q in qs:
        runs = sorted(pages[q])
        sp = [r[0] for r in runs]
        if sp != list(range(sp[0], sp[-1] + 1)):
            return None, f"Q{q}: scheme pages {sp} not contiguous"
        printed = min(r[2] for r in runs)
        ppage = paper[printed]  # printed page N is PDF page N + 1 (0-based index N)
        # The 2023 Irish-version paper drops some page numbers from its text; its
        # question still opens that page with its own "Q." number.
        if str(printed) not in paper_lines(ppage) and not any(
                re.match(rf"^{q}\.(?:\s|$)", t) for t in paper_lines(ppage)):
            return None, f"Q{q}: paper PDF page {printed + 1} does not carry page number {printed}"
        region = []
        for k, (pi, y, _n) in enumerate(runs):
            top = round(y, 4) if k == 0 else 0.0
            bottom = round(total_cut[pi], 4) if pi in total_cut and q == qs[-1] else 1.0
            region.append({"p": pi + 1, "r": [0.0, top, 1.0, bottom]})
        out.append({"conf": 1.0, "mode": "crop", "n": str(q), "pP": printed + 1,
                    "pY": [0.0, 1.0], "region": region})
    band = [order[0][0] + 1, max(r[0] for q in qs for r in pages[q]) + 2]
    return {"band": band, "component": "", "copyright": COPYRIGHT, "paperFileid": paper_id,
            "q": out, "schemeFileid": paper_id, "v": 1}, None


def main():
    year, paper_id = int(sys.argv[1]), sys.argv[2]
    sidecar, why = build(year, paper_id)
    if sidecar is None:
        print(f"DROP {year} {paper_id}: {why}")
        return 1
    with open(os.path.join(HERE, "answers", str(year), f"{paper_id}.json"), "w", encoding="utf-8") as fh:
        json.dump(sidecar, fh, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    print(f"MAP {year} {paper_id}: {len(sidecar['q'])} chips")
    return 0


if __name__ == "__main__":
    sys.exit(main())
