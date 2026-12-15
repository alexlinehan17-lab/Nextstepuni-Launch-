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
Paper Trail — Junior Cycle papers whose marking scheme heads every PART on its
own page ("Question 1(a)", "Question 1b", "Question 2a" ...), first seen in the
2026 Religious Education scheme (JC223), and the 2026 Italian scheme (JC013),
whose heads mix "Q.1", "Q 11" and "Question 16". The generic engine dropped
both (5 of 15 and 14 of 18 questions found).

A question's answers are the run from its FIRST part heading to the next
question's first part heading; the last question runs to the page before the
scheme's tail (anchor-map.py's tail phrases, a blank page, or the band end).
Paper anchors come from anchor-map.py's own paper-header detection.

Safety: the scheme's first-part headings must read 1..N in page order, N must
equal the paper's question count, and every run must be non-empty; anything
else writes nothing. Every map this writes is checked by eye before it ships.

Usage: python3 jc_lettered.py <year> <paperFileid> [<schemeFileid>]
       (the scheme defaults to the paper's own fileid; the Irish-version RE
        paper of 2026 has no Irish scheme and is paired with the English one)
"""
import importlib.util
import json
import os
import re
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CORPUS = os.path.join(REPO, "paper-trail-corpus")
_spec = importlib.util.spec_from_file_location("anchor_map", os.path.join(HERE, "anchor-map.py"))
am = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(am)

# A part heading opens its line: "Question 1(a)", "Question 1b", "Question 14" (marks may follow).
# Italian 2026 mixes "Q.1", "Q 11" and "Question 16" heads (Irish version "C.1", "C 11", "Ceist 16"); its "MMS Question 16" and listening-script
# "Question 1" lines come later and lose to first occurrence.
PART_HEAD = re.compile(r"^(?:Question|Ceist|[QC]\.?)\s*(\d{1,2})\s*(?:\(?[a-z]\)?)?(?:\s|$)")


def scheme_starts(scheme):
    """First part heading per question number, in page order: {n: (page0, yFrac)}."""
    first = {}
    for pi, page in enumerate(scheme):
        H = page.rect.height
        for blk in page.get_text("dict")["blocks"]:
            for line in blk.get("lines", []):
                t = "".join(s["text"] for s in line["spans"]).strip()
                m = PART_HEAD.match(t)
                if m and int(m.group(1)) not in first:
                    first[int(m.group(1))] = (pi, line["bbox"][1] / H)
    return first


def build(year, paper_id, scheme_id):
    paper = fitz.open(os.path.join(CORPUS, "exampapers", str(year), paper_id))
    scheme = fitz.open(os.path.join(CORPUS, "markingschemes", str(year), scheme_id))
    det = am.detect_paper_headers(paper)
    if not det:
        return None, "no paper question sequence"
    headers = sorted(det[1], key=lambda h: h[0])  # (n, page0, x0, yFrac)
    starts = scheme_starts(scheme)
    ns = [h[0] for h in headers]
    if sorted(starts) != ns:
        return None, f"scheme parts {sorted(starts)} != paper {ns}"
    order = [starts[n] for n in ns]
    if order != sorted(order):
        return None, "scheme part headings out of page order"
    # Tail: last page of the last question = page before the first tail/blank page.
    last_p = len(scheme) - 1
    for pi in range(order[-1][0] + 1, len(scheme)):
        if am.is_blank(scheme[pi]) or am.is_tail_boundary(scheme[pi]) or scheme[pi].rotation:
            last_p = pi - 1
            break
    q = []
    by_page = {}
    for n, pi, _x, y in headers:
        by_page.setdefault(pi, []).append(y)
    for i, (n, ppi, _x, py) in enumerate(headers):
        sp, sy = order[i]
        ep, ey = (order[i + 1] if i + 1 < len(order) else (last_p, 1.0))
        region = []
        if ep == sp:
            region.append({"p": sp + 1, "r": [0.0, round(sy, 4), 1.0, round(ey, 4)]})
        else:
            region.append({"p": sp + 1, "r": [0.0, round(sy, 4), 1.0, 1.0]})
            region += [{"p": p + 1, "r": [0.0, 0.0, 1.0, 1.0]} for p in range(sp + 1, ep)]
            if ey > 0.0 and not am.is_blank(scheme[ep]):
                region.append({"p": ep + 1, "r": [0.0, 0.0, 1.0, round(ey, 4)]})
        if not region or len(region) > am.MAX_REGION_PAGES + 2:
            return None, f"Q{n}: region of {len(region)} pages"
        nxt = min([y for y in by_page[ppi] if y > py + 1e-6], default=1.0)
        q.append({"conf": 1.0, "mode": "crop", "n": str(n), "pP": ppi + 1,
                  "pY": [round(py, 4), round(nxt, 4)], "region": region})
    return {"band": [order[0][0] + 1, last_p + 2], "component": "",
            "copyright": am.COPYRIGHT, "paperFileid": paper_id,
            "q": q, "schemeFileid": scheme_id, "v": 1}, None


def main():
    year, paper_id = int(sys.argv[1]), sys.argv[2]
    scheme_id = sys.argv[3] if len(sys.argv) > 3 else paper_id
    sidecar, why = build(year, paper_id, scheme_id)
    if sidecar is None:
        print(f"DROP {year} {paper_id}: {why}")
        return 1
    out = os.path.join(HERE, "answers", str(year), f"{paper_id}.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(sidecar, fh, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    print(f"MAP {year} {paper_id} (scheme {scheme_id}): {len(sidecar['q'])} chips")
    return 0


if __name__ == "__main__":
    sys.exit(main())
