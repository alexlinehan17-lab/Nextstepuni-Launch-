#!/usr/bin/env python3
"""
Paper Trail — Stage 3: build the typed index from the harvest outputs.

Consumes:
  scripts/paper-trail/out/manifest.jsonl   (Stage 1 — enumerate.py)
  scripts/paper-trail/out/downloads.jsonl  (Stage 2 — download.py; optional/partial)
  scripts/paper-trail/out/subjects.json    (Stage 1 — per year x exam subject lists)
  curriculum.ts                            (CURRICULUM — for curriculumId linking)

Produces:
  paperTrailData.ts                        (repo root — typed registry + index + gaps)
  scripts/paper-trail/out/index-report.md  (human-readable build report)

Deterministic (sorted keys/arrays, no timestamps), stdlib only, idempotent.
Safe to run mid-crawl: it indexes whatever rows exist and the report flags the
partial coverage; re-run on the full data for the final artefacts.
"""

import html
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from reviewed_answer_flags import load_reviewed, reviewed_answer

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(HERE, "out")
MANIFEST = os.path.join(OUT_DIR, "manifest.jsonl")
DOWNLOADS = os.path.join(OUT_DIR, "downloads.jsonl")
SUBJECTS_JSON = os.path.join(OUT_DIR, "subjects.json")
CURRICULUM_TS = os.path.join(REPO, "curriculum.ts")
TYPES_TS = os.path.join(REPO, "types", "paperTrail.ts")  # generator<->UI contract
DATA_TS = os.path.join(REPO, "paperTrailData.ts")
REPORT_MD = os.path.join(OUT_DIR, "index-report.md")
REVIEWED_ANSWER_FLAGS = load_reviewed()

# ─── Scope / decode constants ────────────────────────────────────────────────

CYCLE_OF_EXAM = {"lc": "lc", "jc": "jc", "lb": "lca"}
CYCLE_RANK = {"lc": 0, "jc": 1, "lca": 2}
CYCLE_PREFIX = {"lc": "", "jc": "jc-", "lca": "lca-"}

LC_YEAR_MIN, LC_YEAR_MAX = 1995, 2026  # also LCA (the archive's year list starts in 1995)

# Archive views → (document kind, sitting). The deferred sitting (2022+) is the
# SEC's separate set of papers for candidates who could not sit in June; it
# reuses the June fileids, so its docs get a distinct index/Storage name.
VIEW_KIND = {
    "exampapers": ("paper", "main"),
    "markingschemes": ("scheme", "main"),
    "deferredexams": ("paper", "deferred"),
    "deferredmarkingschemes": ("scheme", "deferred"),
}
SITTING_RANK = {"main": 0, "deferred": 1, "sample": 2}
SITTING_LABEL_PREFIX = {"deferred": "Deferred · "}
SAMPLE_ENTRY_NOTE = ("Official SEC sample papers for the new specification, first examined "
                     "in {year}. No marking schemes were published with them.")


def sitting_doc_id(fileid, sitting):
    """Index + Storage name of a doc. The SEC reuses the June fileid for the
    deferred paper of the same year (LC032ALP000EV.pdf is both), and every
    year+fileid-keyed identity in the app (Storage path, recents, pins, deep
    links, answer sidecars, hosted anchors, topic tags) would otherwise resolve
    a deferred paper to the June one. The corpus keeps the SEC name under its
    own archive directory (paper-trail-corpus/deferredexams/<year>/)."""
    if sitting != "deferred":
        return fileid
    stem, ext = fileid.rsplit(".", 1)
    return f"{stem}-deferred.{ext}"


# Official SEC sample papers for new specifications (not in the archive):
# curated in sample-papers.json, fetched by download_samples.py.
SAMPLES_JSON = os.path.join(HERE, "sample-papers.json")
SAMPLE_DOWNLOADS = os.path.join(OUT_DIR, "sample-downloads.jsonl")
JC_YEAR_MAX = 2026
JC_CANCELLED_YEARS = (2020, 2021)
JC_CANCELLED_REASON = "Junior Cycle exams were cancelled in 2020 and 2021"
LCA_CANCELLED_REASON = ("No 2020 LCA written examinations — COVID-19 calculated grades "
                        "replaced them; nothing in the SEC archive")

# Subjects taken out of the app (Alex, 18 November and 14 December 2026): no student can sit either.
# Agricultural Economics was discontinued by Circular 0083/2018 (last paper 2019); Design and
# Communication Graphics replaced Technical Drawing from the 2009 exams. Their rows stay in the
# harvest and their PDFs stay in Storage; the index simply never lists them (no subject row, no
# entries, no gap rows), so nothing downstream (Past Papers, the Topic Atlas, the landing list) can.
REMOVED_SUBJECT_IDS = {"agricultural-economics", "technical-drawing"}

# SEC renamed subjects mid-archive; merge so one subject spans its full run.
NAME_MERGES = {
    ("lb", "Intro. to Information & Comm. Technology"): "Information & Communication Tech.",
    # 2008: the LCA Mathematical Applications paper (cover: "Leaving Certificate
    # Applied 2008 Mathematical Applications") is listed under "Mathematics".
    ("lb", "Mathematics"): "Mathematical Applications",
}

# SEC misfiled these exam papers/answer books in the markingschemes view —
# never offer them as scheme candidates (content-audited 2026-06-11).
MISFILED_SCHEMES = {
    (2011, "LC003ALP100IV.pdf"),  # maths 2011 HL IV P1: exam paper, not scheme
    (2011, "LC001ALP200IV.pdf"),  # irish 2011 HL IV P2: exam paper
    (2011, "LC067ALP008IV.pdf"),  # music 2011 HL IV listening: answer booklet
    (2011, "LC014ALP013EV.pdf"),  # art 2011 HL EV H&A: question paper
    (2011, "LC014ALP013IV.pdf"),  # art 2011 HL IV H&A: question paper
    (2011, "LB847CLP000EV.pdf"),  # LCA office admin 2011: written answer book
}

# Audited pairing corrections: (exam, year, paper fileid) -> scheme fileid.
PAIR_OVERRIDES = {
    ("lc", 2011, "LC003ALP100IV.pdf"): "LC003ALP000IV.pdf",
    ("lc", 2011, "LC001ALP200IV.pdf"): "LC001ALP000IV.pdf",
    ("lc", 2011, "LC067ALP008IV.pdf"): "LC067ALP000IV.pdf",
    ("lc", 2011, "LC014ALP013EV.pdf"): "LC014ALP000EV.pdf",
    ("lc", 2011, "LC014ALP013IV.pdf"): "LC014ALP000IV.pdf",
    ("lb", 2010, "LB847CLP000EV.pdf"): "LB847CLP016EV.pdf",  # WRITTEN scheme, not TASKS
    ("lb", 2011, "LB847CLP000EV.pdf"): "LB847CLP016EV.pdf",
    # From 2014 the SEC stopped using the 030 filename/label for the Project
    # Maths scheme, although the corresponding papers retained 130/230 codes.
    # Each 000 scheme contains both Paper 1 and Paper 2 for its level.
    ("lc", 2014, "LC003ALP130EV.pdf"): "LC003ALP000EV.pdf",
    ("lc", 2014, "LC003ALP230EV.pdf"): "LC003ALP000EV.pdf",
    ("lc", 2014, "LC003GLP130EV.pdf"): "LC003GLP000EV.pdf",
    ("lc", 2014, "LC003GLP230EV.pdf"): "LC003GLP000EV.pdf",
    ("lc", 2014, "LC003BLP130EV.pdf"): "LC003BLP000EV.pdf",
    ("lc", 2014, "LC003BLP230EV.pdf"): "LC003BLP000EV.pdf",
    # Autumn 2026: the SEC re-listed the English OL and Irish HL/OL 2026 schemes
    # under a second, 000 fileid (byte-identical to the 100 file). Keep Paper
    # Two on the scheme it already ships with — the live answer maps and the
    # uploaded Storage object both point at the 100 file.
    ("lc", 2026, "LC002GLP200EV.pdf"): "LC002GLP100EV.pdf",
    ("lc", 2026, "LC001ALP200IV.pdf"): "LC001ALP100IV.pdf",
    ("lc", 2026, "LC001GLP200IV.pdf"): "LC001GLP100IV.pdf",
}

# Hand-curated index decisions first made by editing paperTrailData.ts directly
# (PRs #232 and #239). Encoded here so a rebuild reproduces them instead of
# silently reverting them.
#  - A reviewed answer map served from Hosting (public/paper-answers/ or
#    public/paper-anchors/, see vaultResolve.ts HOSTED_ANSWER_OVERRIDES) with
#    no committed scripts/paper-trail/answers/ sidecar: flag answers:1.
HOSTED_ANSWER_FLAGS = {
    (2026, "LC020GLP000EV.pdf"),  # Applied Maths 2026 OL EV (PR #232)
    (2011, "LC020GLP000IV.pdf"),  # Applied Maths 2011 OL IV (PR #232)
    (2019, "LC010GLP000BV.pdf"),  # French 2019 OL BV (PR #239)
}
#  - No Irish-medium scheme in the archive: pair the Irish paper with the
#    English scheme and say so on the entry. (exam, year, paper) -> (scheme, note)
CROSS_LANG_SCHEMES = {
    ("lc", 2011, "LC020GLP000IV.pdf"): ("LC020GLP000EV.pdf",
                                        "Irish paper with the matching English marking scheme."),
    # Junior Cycle Religious Education 2026: the SEC published no Irish scheme
    # (Alex, 15 Dec 2026: answer it from the English scheme).
    ("jc", 2026, "JC223CLP000IV.pdf"): ("JC223CLP000EV.pdf",
                                        "Irish paper with the matching English marking scheme."),
    # Junior Cycle Jewish Studies 2023: no Irish scheme either (same ruling).
    ("jc", 2023, "JC565CLP000IV.pdf"): ("JC565CLP000EV.pdf",
                                        "Irish paper with the matching English marking scheme."),
}

# Per-row corrections for archive rows whose label, level or fileid is wrong,
# each verified against the document's own cover page (archive-row-fixes.json:
# view, year, fileid, the replacement label/fileid or a skip reason, and the
# cover evidence). Mostly pre-2010, where the archive derives labels from a
# subject-blind component table (Technical Drawing's Paper II(A) is listed as
# "Aural Paper: Sight Test Vocal") and some HL/OL documents are swapped.
# (view, year, raw fileid) -> replacement fields.
ROW_FIXES_JSON = os.path.join(HERE, "archive-row-fixes.json")
ROW_FIXES = {
    (f["view"], str(f["year"]), f["fileid"]): f
    for f in (json.load(open(ROW_FIXES_JSON, encoding="utf-8")) if os.path.exists(ROW_FIXES_JSON) else [])
}
# A verified row fix may also name the scheme its paper pairs with.
PAIR_OVERRIDES.update({
    ("lb" if f["fileid"].startswith("LB") else "lc", int(f["year"]), f.get("fixedFileid", f["fileid"])): f["pairScheme"]
    for f in ROW_FIXES.values() if f.get("pairScheme")
})
MALFORMED_LANG_RE = re.compile(r"\s*\((?:V ?|HJ|00)\)\s*$")
# Fallback for fileids outside FILEID_RE (one-digit components, odd case):
# level letter after the subject code, an optional paper digit, language
# before the extension ('LC032ALP1EV.pdf', 'LB462CLp2ev.pdf', 'LC462CL2ev.pdf').
LOOSE_FILEID_RE = re.compile(r"^(?:LC|JC|LB)\d{3,4}([A-Z])L?P?([0-9]?)[A-Z0-9]*?(EV|IV|BV)\.(?:pdf|jpg)$", re.I)
# Pre-2010 archive rows filed under the wrong examination: the 2004 LCVP Link
# Modules papers sit in the LCA listing (fileids LB462…) while their schemes
# sit, correctly, under the Leaving Certificate.
EXAM_REHOME = {
    ("lb", "Link Modules"): "lc",
}

# Known archive typos, normalised before decoding (verified by adversarial audit).
FILEID_FIXES = {
    "LC462CCLP000EV.pdf": "LC462CLP000EV.pdf",  # 2010 LCVP EV scheme: doubled 'C'
}
# The SEC labels these Irish schemes EV in both filename and archive menu,
# but the downloaded PDFs are Irish and cover the corresponding IV papers.
# Covers/content verified 2026-10-07; retain the exact SEC filename for URLs.
SCHEME_LANGUAGE_OVERRIDES = {
    ("lc", 2010, "LC001ALP000EV.pdf"): "iv",
    ("lc", 2010, "LC001GLP000EV.pdf"): "iv",
    ("lc", 2011, "LC001BLP000EV.pdf"): "iv",
}
# Archive artifacts that are deliberate skips, not decode failures.
ARTIFACT_RE = re.compile(r"\s(\(2\)|hold)\.pdf$", re.I)

# JC new-spec windows (approved scope), keyed by slug of the SEC subject name.
JC_WINDOW_START = {"english": 2017, "science": 2019, "business-studies": 2019}
JC_DEFAULT_START = 2022

# fileid grammar: {LC|JC|LB}{SSS}{LVL}LP{CCC}{LANG}.pdf
# ("L?P" — at least one archive file, LC038AP000EV.pdf, drops the L)
# .jpg: image supplements (Geography-family map/photo sheets) index as docs
# too — the decode loop normalises every image extension to lowercase .jpg
# first, and the corpus stores TIFF sources converted to JPEG under that name.
FILEID_RE = re.compile(r"^(LC|JC|LB)(\d{3})([A-Z])L?P([A-Z0-9]{3})(EV|IV|BV)\.(?:pdf|jpg)$", re.I)
# Pre-2010 archive fileids mostly follow the same grammar; the exceptions (a
# one-digit component such as LC032ALP1EV.pdf, a stray space before ".pdf")
# decode from the archive label instead (fileid_fallback in the report).
LEVEL_BY_CODE = {"A": "higher", "G": "ordinary", "B": "foundation", "C": "common"}
# Z = aural/other (no level) — only ever seen on non-PDF assets so far.

LEVEL_LABEL_RE = re.compile(r"^(Higher|Ordinary|Foundation|Common)\s+Level$", re.I)
LANG_LABEL_RE = re.compile(r"\s*\((EV|IV|BV)\)\s*$", re.I)
MODIFIED_RE = re.compile(r"\s*[-–—:(]?\s*\bModified\b\s*[)]?", re.I)

# Course names as printed in the LCA module descriptors. Keep archive ids stable.
LCA_TITLES = {
    "lca-active-leisure-studies": "Active Leisure Studies",
    "lca-agriculture-horticulture": "Agriculture, Horticulture",
    "lca-an-cursa-gaeilge-agus-chumarsaideach": "An Ghaeilge agus An Chumarsáid",
    "lca-childcare-community-care": "Childcare/Community Care",
    "lca-crafts-and-design": "Craft and Design",
    "lca-engineering": "Engineering",
    "lca-english-and-communications": "English and Communications",
    "lca-french": "French",
    "lca-gaeilge-chumarsaideach": "Gaeilge Chumarsáideach",
    "lca-german": "German",
    "lca-graphics-and-construction-studies": "Graphics & Construction Studies",
    "lca-hair-and-beauty": "Hair and Beauty",
    "lca-hotel-catering-and-tourism": "Hotel Catering & Tourism",
    "lca-information-and-communication-tech": "Information and Communication Technology - Specialism",
    "lca-italian": "Italian",
    "lca-mathematical-applications": "Mathematical Applications",
    "lca-office-admin-and-customer": "Office Administration and Customer Care",
    "lca-sign-language": "Sign Language",
    "lca-social-education": "Social Education",
    "lca-spanish": "Spanish",
    "lca-technology": "Technology"
}

LEVEL_RANK = {"higher": 0, "ordinary": 1, "foundation": 2, "common": 3}
LANG_RANK = {"ev": 0, "iv": 1}

# Within-entry paper ordering by fileid component code (label is tie-break).
COMPONENT_ORDER = {
    "000": 0,                                  # single/whole paper
    "100": 10, "130": 11, "117": 15,           # Paper One (+ Project Maths / sound)
    "200": 20, "230": 21, "217": 25,           # Paper Two (+ Project Maths / sound)
    "A00": 40,                                 # Aural Paper
    "C00": 45,                                 # Source / Case paper
    "U00": 50,                                 # Unprepared Tests
}

# Per-entry notes for COVID-era LC sittings (exact strings per approved scope).
ENTRY_NOTES = {
    # Not the deferred sitting (2022+): the June 2020 exams were replaced by
    # calculated grades and the written papers were sat in November.
    ("lc", 2020): "Sat in November 2020 — the June exams were replaced by calculated grades",
    ("lc", 2021): "adjusted format — COVID years",
}

# Answer-map (Stage 2.5 / anchor-map.py) QA gate. A (subjectId, level, lang)
# profile appears here ONLY after its contact-sheet human review passes (Phase 5).
# Empty = the answer machinery is wired but no `answers` flags ship yet, so the
# viewer toggle stays absent everywhere. Phase 5 adds e.g. ("mathematics","higher","ev").
# Wave-1 (2026-06-13): 16 subjects verified by per-subject adversarial agents +
# region-rect spot-checks against the real PDFs. Sciences/structured + EU
# languages with clean question↔scheme alignment. Essays (English, History),
# accounting-style workings, and passage-numbered languages (Croatian, Hungarian,
# Spanish…) are DEFERRED — they fail semantic alignment and need dedicated grammar.
QA_PASSED_ANSWER_PROFILES = {
    # Wave 10 (2026-07-02): SECTION-ANCHORED essay subjects via wave10_sections.py
    # (bespoke grammar the generic engine drops). Politics & Society LC568 and
    # Classical Studies LC008, HL+OL EV, new-spec years. Section A/B carry their
    # own per-question scheme blocks; the discursive-essay menu maps to the ONE
    # common marking-criteria block, framed honestly via `label` ("common marking
    # criteria" / "common essay marking scheme"). Render + text QA verified per
    # question (20 sidecars, every band opens on its own header). Old-spec CS
    # (pre-2023) + P&S HL "choose N of M" years drop cleanly (non-1..N sequence).
    ('politics-and-society', 'higher', 'ev'),
    ('politics-and-society', 'ordinary', 'ev'),
    ('classical-studies', 'higher', 'ev'),
    ('classical-studies', 'ordinary', 'ev'),
    # P2C wave (2026-07-07, shipped 2026-07-22): minor-language reading tails —
    # per-question crop-text QA done in the P2C session (see COVERAGE.md).
    ('estonian', 'higher', 'ev'),
    ('ukrainian', 'higher', 'ev'),
    ('arabic', 'higher', 'ev'),
    ('arabic', 'ordinary', 'ev'),
    ('mandarin-chinese', 'higher', 'ev'),
    ('mandarin-chinese', 'ordinary', 'ev'),
    ('lca-spanish', 'common', 'ev'),
    ('jc-french', 'common', 'ev'),
    ('jc-italian', 'common', 'ev'),
    # Coverage wave (2026-06-14): JC + LCA + LC Common/extra-year structured
    # subjects, render-verified per-paper (125-agent workflow + adversarial
    # refute, 235 ship / 257 drop). Languages/Art/essays/older-Maths dropped.
    # Foundation Maths: post-2012 Project-Maths schemes (clean 'Question N' /
    # 'Model Solution' headers) verify clean; pre-2012 P1/P2-split papers drop
    # (instruction-preamble collision + cross-band) — 9 ship of 27.
    ('mathematics', 'foundation', 'ev'),
    ('mathematics', 'foundation', 'iv'),
    # Off-limits audit (2026-06-14): Art HISTORY & APPRECIATION is a WRITTEN
    # paper (component 013) with a real per-question 'Q.N marks & notes' grid —
    # wrongly dropped earlier as "visual". EV maps clean (IV not indexed).
    ('art', 'higher', 'ev'),
    ('art', 'ordinary', 'ev'),
    # Language READING wave (2026-06-14): reading-comprehension-only maps for the
    # mainstream languages (lang_reading.py — agent-anchored, aural + composition
    # sections skipped, section labels for restarting numbers). EV 2016-18 first
    # batch, render-verified. Aural sections + composition stay unmapped.
    ('french', 'higher', 'ev'),
    ('french', 'ordinary', 'ev'),
    ('german', 'higher', 'ev'),
    ('german', 'ordinary', 'ev'),
    ('spanish', 'higher', 'ev'),
    ('italian', 'ordinary', 'ev'),
    ('japanese', 'higher', 'ev'),
    ('japanese', 'ordinary', 'ev'),
    ('russian', 'higher', 'ev'),
    ('russian', 'ordinary', 'ev'),
    # IV (Irish-medium) reading: same reading-only approach on the Irish-medium
    # schemes (recovers the language IV papers the original IV audit dropped as
    # aural-locked). Lower yield — IV papers are more aural-weighted.
    ('german', 'higher', 'iv'),
    ('german', 'ordinary', 'iv'),
    ('japanese', 'higher', 'iv'),
    ('japanese', 'ordinary', 'iv'),
    ('russian', 'higher', 'iv'),
    ('russian', 'ordinary', 'iv'),
    ('spanish', 'higher', 'iv'),
    ('french', 'higher', 'iv'),
    ('french', 'ordinary', 'iv'),
    # Minor EU languages reading wave (2026-06-14): same reading-only approach.
    ('lithuanian', 'higher', 'iv'),
    ('lithuanian', 'ordinary', 'ev'),
    ('lithuanian', 'ordinary', 'iv'),
    ('polish', 'higher', 'ev'),
    ('polish', 'ordinary', 'iv'),
    # Aural wave (2026-09-02, aural_papers.py): the two OL EV profiles the
    # reading waves never needed — every other language/level/lang pairing the
    # aural sidecars use was already QA-passed above.
    ('polish', 'ordinary', 'ev'),
    ('portuguese', 'ordinary', 'ev'),
    ('biology', 'ordinary', 'iv'),
    ('business', 'ordinary', 'ev'),
    ('english', 'ordinary', 'ev'),
    # Bilingual-era languages (the SEC merged EV/IV into BV papers ~2019+):
    # dormant reading maps render-verified — German BV Text II Q4 opens its
    # matching answer key, French BV Text II Q6 its indicative points.
    ('french', 'higher', 'bv'),
    ('french', 'ordinary', 'bv'),
    ('german', 'higher', 'bv'),
    ('german', 'ordinary', 'bv'),
    ('french', 'ordinary', 'ev'),
    ('french', 'ordinary', 'iv'),
    ('italian', 'higher', 'ev'),
    ('italian', 'ordinary', 'ev'),
    ('jc-applied-technology', 'common', 'ev'),
    ('jc-applied-technology', 'common', 'iv'),
    ('jc-business-studies', 'common', 'iv'),
    ('jc-classics', 'common', 'ev'),
    ('jc-classics', 'common', 'iv'),
    ('jc-engineering', 'common', 'ev'),
    ('jc-engineering', 'common', 'iv'),
    ('jc-geography', 'common', 'iv'),
    ('jc-german', 'common', 'ev'),
    ('jc-german', 'common', 'iv'),
    ('jc-home-economics', 'common', 'iv'),
    ('jc-irish-t1', 'higher', 'iv'),
    ('jc-irish-t1', 'ordinary', 'iv'),
    ('jc-music', 'common', 'iv'),
    ('jc-religious-education', 'common', 'iv'),
    ('jc-spanish', 'common', 'ev'),
    ('jc-spanish', 'common', 'iv'),
    ('jc-wood-technology', 'common', 'iv'),
    ('lca-active-leisure-studies', 'common', 'ev'),
    ('lca-graphics-and-construction-studies', 'common', 'ev'),
    ('lca-mathematical-applications', 'common', 'ev'),
    ('lca-social-education', 'common', 'ev'),
    ('lca-technology', 'common', 'ev'),
    ('music', 'higher', 'ev'),
    ('spanish', 'ordinary', 'ev'),
    ('accounting', 'ordinary', 'iv'),
    ('agricultural-economics', 'higher', 'iv'),
    ('agricultural-economics', 'ordinary', 'iv'),
    ('agricultural-science', 'ordinary', 'iv'),
    ('applied-mathematics', 'higher', 'iv'),
    ('applied-mathematics', 'ordinary', 'iv'),
    ('biology', 'higher', 'iv'),
    ('business', 'higher', 'iv'),
    ('business', 'ordinary', 'iv'),
    # Dormant bespoke waves lit at last (render-verified now): JC History
    # (jc_history.py, 2022-25 — Q5's Home Rule sources open their leader
    # answers) and History Early Modern (hem_history.py, 2021-22 HL — the
    # Magrath DBQ opens its Criticism indicative points).
    # Religious Education via re_sections.py (lettered SECTION blocks; the
    # scheme restates each section's questions with marking criteria — the
    # Section F render shows the greening-of-religion questions verbatim).
    ('irish', 'foundation', 'iv'),
    ('accounting', 'higher', 'iv'),
    ('portuguese', 'higher', 'iv'),
    ('portuguese', 'ordinary', 'iv'),
    ('mandarin-chinese', 'higher', 'iv'),
    ('mandarin-chinese', 'ordinary', 'iv'),
    ('history-early-modern', 'higher', 'iv'),
    # hist_dbq.py EM-half wave: OL both languages + the 2022 HL IV whose
    # Criticeas chip the twin borrow got wrong (render-verified correct now)
    ('history-early-modern', 'ordinary', 'ev'),
    ('history-early-modern', 'ordinary', 'iv'),
    ('link-modules', 'common', 'iv'),
    ('jc-history', 'common', 'iv'),
    ('jc-italian', 'common', 'iv'),
    ('polish', 'higher', 'iv'),
    ('religious-education', 'higher', 'ev'),
    ('religious-education', 'higher', 'iv'),
    ('religious-education', 'ordinary', 'iv'),
    # English OL Paper 2 via english_p2_ol.py: lettered text blocks mirrored
    # scheme-side ("H KING LEAR" opens its exact questions + indicative
    # material).
    ('english', 'ordinary', 'ev'),
    # Bilingual-era languages (the SEC merged EV/IV into BV papers ~2019+):
    # dormant reading maps render-verified — German BV Text II Q4 opens its
    # matching answer key, French BV Text II Q6 its indicative points.
    ('french', 'higher', 'bv'),
    ('french', 'ordinary', 'bv'),
    ('german', 'higher', 'bv'),
    ('german', 'ordinary', 'bv'),
    ('jc-history', 'common', 'ev'),
    ('history-early-modern', 'higher', 'ev'),
    ('chemistry', 'higher', 'iv'),
    ('chemistry', 'ordinary', 'iv'),
    ('computer-science', 'higher', 'iv'),
    ('computer-science', 'ordinary', 'iv'),
    ('economics', 'higher', 'iv'),
    ('economics', 'ordinary', 'iv'),
    ('engineering', 'higher', 'iv'),
    ('engineering', 'ordinary', 'iv'),
    ('geography', 'higher', 'iv'),
    ('geography', 'ordinary', 'iv'),
    ('history', 'higher', 'iv'),
    # hist_dbq.py wave: Ordinary both languages, DBQ parts + labelled
    # section chips, render-verified (2019 OL Q1 Whitaker comprehension,
    # 2022 OL IV Q4 Comhthéacsúchán, Section 3 Haussmann topic answers)
    ('history', 'ordinary', 'ev'),
    ('history', 'ordinary', 'iv'),
    ('home-economics-s-and-s', 'higher', 'iv'),
    ('home-economics-s-and-s', 'ordinary', 'iv'),
    ('italian', 'higher', 'iv'),
    ('italian', 'ordinary', 'iv'),
    ('latin', 'ordinary', 'iv'),
    ('physical-education', 'higher', 'iv'),
    ('physical-education', 'ordinary', 'iv'),
    ('physics', 'higher', 'iv'),
    ('physics-and-chemistry', 'higher', 'iv'),
    ('spanish', 'ordinary', 'iv'),
    ('technology', 'higher', 'iv'),
    ('technology', 'ordinary', 'iv'),
    ('lca-sign-language', 'common', 'ev'),
    ('croatian', 'higher', 'ev'),
    ('slovakian', 'higher', 'ev'),
    ('agricultural-economics', 'higher', 'ev'),
    ('agricultural-economics', 'ordinary', 'ev'),
    ('swedish', 'higher', 'ev'),
    ('technology', 'higher', 'ev'),
    ('technology', 'ordinary', 'ev'),
    ('accounting', 'higher', 'ev'),
    ('accounting', 'ordinary', 'ev'),
    ('agricultural-science', 'higher', 'ev'),
    ('agricultural-science', 'ordinary', 'ev'),
    ('ancient-greek', 'higher', 'ev'),
    ('applied-mathematics', 'higher', 'ev'),
    ('applied-mathematics', 'ordinary', 'ev'),
    ('ancient-greek', 'ordinary', 'ev'),
    ('art', 'higher', 'ev'),
    ('art', 'ordinary', 'ev'),
    ('biology', 'higher', 'ev'),
    ('biology', 'ordinary', 'ev'),
    ('bulgarian', 'higher', 'ev'),
    ('business', 'higher', 'ev'),
    ('chemistry', 'higher', 'ev'),
    ('chemistry', 'ordinary', 'ev'),
    ('computer-science', 'higher', 'ev'),
    ('computer-science', 'ordinary', 'ev'),
    ('construction-studies', 'higher', 'ev'),
    ('construction-studies', 'ordinary', 'ev'),
    ('czech', 'higher', 'ev'),
    ('danish', 'higher', 'ev'),
    ('dutch', 'higher', 'ev'),
    ('economics', 'higher', 'ev'),
    ('economics', 'ordinary', 'ev'),
    ('engineering', 'higher', 'ev'),
    ('engineering', 'ordinary', 'ev'),
    ('english', 'higher', 'ev'),
    ('finnish', 'higher', 'ev'),
    ('geography', 'higher', 'ev'),
    ('geography', 'ordinary', 'ev'),
    ('history', 'higher', 'ev'),
    ('home-economics-s-and-s', 'higher', 'ev'),
    ('home-economics-s-and-s', 'ordinary', 'ev'),
    ('hungarian', 'higher', 'ev'),
    ('jc-business-studies', 'common', 'ev'),
    ('jc-english', 'higher', 'ev'),
    ('jc-english', 'ordinary', 'ev'),
    ('jc-geography', 'common', 'ev'),
    ('jc-home-economics', 'common', 'ev'),
    ('jc-jewish-studies', 'common', 'ev'),
    ('jc-mathematics', 'higher', 'ev'),
    ('jc-mathematics', 'ordinary', 'ev'),
    ('jc-music', 'common', 'ev'),
    ('jc-religious-education', 'common', 'ev'),
    ('jc-science', 'common', 'ev'),
    ('jc-wood-technology', 'common', 'ev'),
    ('latin', 'ordinary', 'ev'),
    ('latvian', 'higher', 'ev'),
    ('lca-agriculture-horticulture', 'common', 'ev'),
    ('lca-childcare-community-care', 'common', 'ev'),
    ('lca-crafts-and-design', 'common', 'ev'),
    ('lca-english-and-communications', 'common', 'ev'),
    ('lca-french', 'common', 'ev'),
    ('lca-german', 'common', 'ev'),
    ('lca-hair-and-beauty', 'common', 'ev'),
    ('lca-hotel-catering-and-tourism', 'common', 'ev'),
    ('lca-information-and-communication-tech', 'common', 'ev'),
    ('lca-italian', 'common', 'ev'),
    ('lca-office-admin-and-customer', 'common', 'ev'),
    ('lithuanian', 'higher', 'ev'),
    ('maltese', 'higher', 'ev'),
    ('mathematics', 'higher', 'ev'),
    ('mathematics', 'ordinary', 'ev'),
    ('modern-greek', 'higher', 'ev'),
    ('physical-education', 'higher', 'ev'),
    ('physical-education', 'ordinary', 'ev'),
    ('physics', 'higher', 'ev'),
    ('physics', 'ordinary', 'ev'),
    ('physics-and-chemistry', 'higher', 'ev'),
    ('physics-and-chemistry', 'ordinary', 'ev'),
    ('portuguese', 'higher', 'ev'),
    ('religious-education', 'ordinary', 'ev'),
    ('romanian', 'higher', 'ev'),
    ('slovenian', 'higher', 'ev'),
    # 2026 refresh wave (2026-08-31): profiles whose first sidecars arrived with
    # the 2026 papers, each render-verified per question (first/middle/last pane
    # against the real PDFs) in the 2026 audit session. Music here is the
    # LISTENING paper (component 008) only — the 2026 scheme leads with the
    # restated listening answers, so the generic band mapped the COMPOSING
    # paper (006) onto the listening block; those four sidecars were deleted
    # (2018/2022 006 maps re-verified correct — the trap is 2026-specific).
    ('latin', 'higher', 'ev'),
    ('latin', 'higher', 'iv'),
    # IV sweep wave 1 (2026-08-31, CAMPAIGN-FULL-COVERAGE Phase A): the C-token
    # detector ("C1" = Ceist 1) unlocked the Irish-medium twins of proven EV
    # layouts. Each profile render-verified (paper band vs scheme crop panes)
    # plus overlap-vs-EV-twin QA; decoy families found the same way were
    # DELETED, not lit: Art practical components 010/011/027 (criteria grids —
    # including ~25 EV maps wrongly live since the H&A wave; purged),
    # Accounting HL IV (scheme numbers its working lines), Geography OL IV
    # Part Two 2025 (anchored on the Part One short-answer key).
    # IV sweep wave 2: Maths IV after the contents-aware Páipéar band split,
    # Irish front-matter skip, and the divider-band exception to the
    # short-answer guard ('1.'-numbered papers vs 'CEIST N' scheme heads) —
    # the same fixes corrected cross-paper bands in a dozen committed EV years
    # (2019 OL P2's crescent chip opened Paper 1's Q5 before this).
    ('mathematics', 'higher', 'iv'),
    ('mathematics', 'ordinary', 'iv'),
    # JC/LCA Irish-medium wave (same sweep, JC+LB exams): every family render-
    # verified — JC Irish T2 blag task ↔ its marking bands, JC Maths C8 worked
    # solution, JC Science indicator table, JC French Lascaux reading (numbering
    # is continuous so whole-paper maps are safe), JC Applied Technology's
    # written paper is an answered copy of itself (the old "practical" ⛔ was
    # wrong for the written exam). LCA Gaeilge regenerations verified richer.
    # Wave-10 IV (same session): wave10_sections.py gained the Irish grammar
    # (Ceist headers, 'Ceist 11(b) – Ceist 16' / '12-16' range variants,
    # spaced-dot markers, Irish chip labels). Renders: Classical HL IV Q9 opens
    # the Aeinéid block; P&S HL IV Q1 its restated marking notes; essay chips
    # open the common criteria with Irish labels.
    ('classical-studies', 'higher', 'iv'),
    ('classical-studies', 'ordinary', 'iv'),
    ('politics-and-society', 'higher', 'iv'),
    ('politics-and-society', 'ordinary', 'iv'),
    # IRISH (LC001) lights for the first time: 25 committed per-question
    # léamhthuiscint maps from the IV reading wave (render-verified now — HL
    # 2024's ChatGPT questions open their exact marked answers) plus 4
    # section-level gap years via irish_sections.py ("Ceist 3 · Filíocht"
    # labelled chips onto each section's full marking block).
    # New-spec 2026 wave: CONTINUATION_CODES + the divider-exception let the
    # continuously-numbered 2026 schemes map precisely — Biology's nitrogen-
    # cycle chip (the fallback disaster's original exhibit) now opens Question
    # 6's denitrification answers; Construction Q10 its EnerPHit model answer;
    # Chemistry HL Q11 its propanone redox block; Accounting HL Q6 the Olivette
    # P&L; Applied Maths HL Q10 the completed scheduling network.
    # Dormant bespoke waves lit at last (render-verified now): JC History
    # (jc_history.py, 2022-25 — Q5's Home Rule sources open their leader
    # answers) and History Early Modern (hem_history.py, 2021-22 HL — the
    # Magrath DBQ opens its Criticism indicative points).
    # Religious Education via re_sections.py (lettered SECTION blocks; the
    # scheme restates each section's questions with marking criteria — the
    # Section F render shows the greening-of-religion questions verbatim).
    ('irish', 'foundation', 'iv'),
    ('accounting', 'higher', 'iv'),
    ('portuguese', 'higher', 'iv'),
    ('portuguese', 'ordinary', 'iv'),
    ('mandarin-chinese', 'higher', 'iv'),
    ('mandarin-chinese', 'ordinary', 'iv'),
    ('history-early-modern', 'higher', 'iv'),
    ('link-modules', 'common', 'iv'),
    ('jc-history', 'common', 'iv'),
    ('jc-italian', 'common', 'iv'),
    ('polish', 'higher', 'iv'),
    ('religious-education', 'higher', 'ev'),
    ('religious-education', 'higher', 'iv'),
    ('religious-education', 'ordinary', 'iv'),
    # English OL Paper 2 via english_p2_ol.py: lettered text blocks mirrored
    # scheme-side ("H KING LEAR" opens its exact questions + indicative
    # material).
    ('english', 'ordinary', 'ev'),
    # Bilingual-era languages (the SEC merged EV/IV into BV papers ~2019+):
    # dormant reading maps render-verified — German BV Text II Q4 opens its
    # matching answer key, French BV Text II Q6 its indicative points.
    ('french', 'higher', 'bv'),
    ('french', 'ordinary', 'bv'),
    ('german', 'higher', 'bv'),
    ('german', 'ordinary', 'bv'),
    ('jc-history', 'common', 'ev'),
    ('history-early-modern', 'higher', 'ev'),
    ('chemistry', 'higher', 'iv'),
    ('construction-studies', 'higher', 'iv'),
    ('construction-studies', 'ordinary', 'iv'),
    ('applied-mathematics', 'higher', 'iv'),
    ('irish', 'higher', 'iv'),
    ('irish', 'ordinary', 'iv'),
    ('jc-irish', 'higher', 'iv'),
    ('jc-irish', 'ordinary', 'iv'),
    ('jc-mathematics', 'higher', 'iv'),
    ('jc-mathematics', 'ordinary', 'iv'),
    ('jc-science', 'common', 'iv'),
    ('jc-french', 'common', 'iv'),
    ('jc-applied-technology', 'common', 'iv'),
    ('agricultural-science', 'higher', 'iv'),
    ('agricultural-science', 'ordinary', 'iv'),
    ('art', 'higher', 'iv'),
    ('art', 'ordinary', 'iv'),
    ('accounting', 'ordinary', 'iv'),
    ('biology', 'higher', 'iv'),
    ('biology', 'ordinary', 'iv'),
    ('lca-engineering', 'common', 'ev'),
    ('lca-gaeilge-chumarsaideach', 'common', 'iv'),
    ('link-modules', 'common', 'ev'),
    ('music', 'higher', 'iv'),
    ('music', 'ordinary', 'ev'),
    ('music', 'ordinary', 'iv'),
    ('physics', 'ordinary', 'iv'),
    ('physics-and-chemistry', 'ordinary', 'iv'),
}

# ─── Hand-written subject knowledge ──────────────────────────────────────────

# Profile-picker aliases (components/subjectData.ts LC_SUBJECTS / JC_SUBJECTS)
# keyed by registry id. The SEC display name is always prepended at emit time.
ALIAS_MAP = {
    # LC picker names that differ from the SEC archive name
    "agricultural-science": ["Ag Science"],
    "applied-mathematics": ["Applied Maths"],
    "design-and-communication-graphics": ["DCG"],
    "home-economics-s-and-s": ["Home Economics", "Home Ec"],
    "politics-and-society": ["Politics & Society"],
    "physics-and-chemistry": ["Physics and Chemistry"],
    "link-modules": ["LCVP Link Modules", "LCVP"],
    "irish": ["Gaeilge"],
    # JC picker names (SEC JC names may differ — mapped when rows appear)
    "jc-business-studies": ["Business Studies"],
    "jc-science": ["Science"],
    "jc-civic-social-and-political-education": ["CSPE"],
    "jc-social-personal-and-health-education": ["SPHE"],
    "jc-materials-technology-wood": ["Materials Technology (Wood)"],
    "jc-graphics": ["Graphics"],
    "jc-metalwork": ["Metalwork"],
    "jc-irish": ["Gaeilge"],
    "jc-irish-t1": ["Gaeilge T1", "Irish"],
    "jc-irish-t2": ["Gaeilge T2", "Irish"],
}

# Explicit curriculum links where name-matching can't get there on its own,
# keyed by (cycle, normalised SEC name) → CURRICULUM id (see curriculum.ts).
CURRICULUM_OVERRIDES = {
    ("lc", "home economics s and s"): "home-economics",
    ("lc", "home economics scientific and social"): "home-economics",
    ("lc", "link modules"): "lcvp-link-modules",
    ("jc", "irish t1"): None,        # T1 spec has no curriculum subject
    ("jc", "irish t2"): "jc-irish",  # curriculum jc-irish is 'Gaeilge T2'
    ("jc", "gaeilge t1"): None,
    ("jc", "gaeilge t2"): "jc-irish",
}


def log(msg):
    print(msg, flush=True)


def slugify(name):
    # NFKD-fold diacritics so e.g. 'Gaeilge Chumarsáideach' slugs cleanly
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = s.lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def norm_name(name, strip_parens=False):
    if strip_parens:
        name = re.sub(r"\([^)]*\)", " ", name)
    s = name.lower().replace("&", " and ")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def load_jsonl(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # tolerate a truncated trailing line mid-crawl
    return rows


def parse_curriculum():
    """[(id, name, levels)] for the 48 CURRICULUM subjects."""
    src = open(CURRICULUM_TS, encoding="utf-8").read()
    pat = re.compile(
        r'"id":\s*"([a-z0-9-]+)",\s*"name":\s*"([^"]+)",\s*"category":\s*"[^"]+",'
        r'\s*"levels":\s*\[([^\]]*)\]',
        re.S,
    )
    subs = []
    for m in pat.finditer(src):
        subs.append((m.group(1), m.group(2), re.findall(r'"(\w+)"', m.group(3))))
    if not subs:
        raise RuntimeError("could not parse CURRICULUM out of curriculum.ts")
    return subs


# ─── Row decoding ────────────────────────────────────────────────────────────

class Issues:
    """Report buckets."""

    def __init__(self):
        self.non_pdf = Counter()                 # ext -> count
        self.non_pdf_rows = defaultdict(int)     # (exam, name, year) -> count
        self.undecodable = []                    # rows we had to drop
        self.artifacts = []                      # deliberate skips: "(2)"/"hold" uploads
        self.fileid_fallback = []                # decoded from label only (e.g. LCA)
        self.level_disagree = []                 # label vs fileid level
        self.lang_disagree = []                  # label vs fileid lang
        self.component_disagree = []             # label vs fileid component
        self.bv_lang = []                        # BV rows folded into 'ev'
        self.jc_filtered = Counter()             # (name, year) -> count (old-spec)
        self.jc_irish_unmarked = []              # split applied but label has no T1/T2
        self.download_errors = []                # rows excluded: Stage 2 error
        self.bytes_pending = 0                   # docs emitted with b: 0
        self.scheme_extras = []                  # >1 scheme candidate for a key
        self.scheme_odd_component = []           # scheme component != 000
        self.sec_id_renames = []                 # one SEC id, several names
        self.unpaired_papers = []                # (subjectId, year, level, lang, n)
        self.unpaired_schemes = []               # (exam, name, year, level, lang, n)


def decode_row(row, issues):
    """Decode one PDF manifest row. Returns dict or None (dropped + reported)."""
    raw_fileid = row["fileid"]
    fix = ROW_FIXES.get((row["view"], str(row["year"]), raw_fileid), {})
    if "skip" in fix:
        issues.artifacts.append(f"{row['exam']} {row['year']} {row['view']} {raw_fileid} ({fix['skip']})")
        return None
    fileid = FILEID_FIXES.get(raw_fileid.strip(), raw_fileid.strip())
    # Pre-2010 uploads with a stray space before the extension
    # ('LC001BLPA00IV .pdf'): the index/Storage name drops it, the corpus keeps
    # the SEC name (rawFileid). Upper-case '.PDF' stays — those names are live.
    fileid = re.sub(r"\s+(?=\.\w+$)", "", fix.get("fixedFileid", fileid))
    label = html.unescape(fix.get("label", row["label"])).strip()
    # Malformed archive language tags ('(V )', '(HJ)') — the fileid carries it.
    label = MALFORMED_LANG_RE.sub("", label)
    name = html.unescape(fix.get("subjectName", row["subjectName"])).strip()
    exam = row["exam"]
    exam = EXAM_REHOME.get((exam, name), exam)
    name = NAME_MERGES.get((exam, name), name)
    if ARTIFACT_RE.search(fileid):
        issues.artifacts.append(f"{exam} {row['year']} {name} {fileid} (duplicate/held upload)")
        return None
    year = int(row["year"])
    where = f"{exam} {year} {name} {fileid}"

    m = FILEID_RE.match(fileid)
    code_level = code_lang = component = None
    level_code = None
    z_level = False
    if m:
        level_code = m.group(3).upper()
        code_level = LEVEL_BY_CODE.get(level_code)
        component = m.group(4).upper()
        code_lang = m.group(5).lower()
    else:
        issues.fileid_fallback.append(f"{where} | {label}")
        loose = LOOSE_FILEID_RE.match(fileid)
        if loose:
            level_code = loose.group(1).upper()
            code_level = LEVEL_BY_CODE.get(level_code)
            # Pre-2010 only: a one-digit paper number reads as that paper's
            # component ("1" -> "100"), so Paper One/Two pair with their own
            # schemes. (2010+ rows keep their audited pairing unchanged.)
            if year < 2010 and loose.group(2):
                component = f"{loose.group(2)}00"
            code_lang = loose.group(3).lower()

    # Language: label '(EV)' suffix wins; fileid is the fallback.
    lm = LANG_LABEL_RE.search(label)
    label_lang = lm.group(1).lower() if lm else None
    lang = label_lang or code_lang
    if row["view"] == "markingschemes":
        lang = SCHEME_LANGUAGE_OVERRIDES.get((exam, year, fileid), lang)
    if label_lang and code_lang and label_lang != code_lang:
        issues.lang_disagree.append(f"{where}: label ({label_lang}) vs fileid ({code_lang})")
    bilingual = lang == "bv"
    if bilingual:
        # From 2019 the SEC publishes a single bilingual document for some
        # subjects instead of separate EV/IV — surface it on the 'ev' side
        # and note it on the entry.
        issues.bv_lang.append(where)
        lang = "ev"
    if lang not in ("ev", "iv"):
        issues.undecodable.append(f"{where}: no language | {label}")
        return None

    # Split label into ' / ' parts; pull out level + Modified flag.
    body = LANG_LABEL_RE.sub("", label).strip()
    modified = False
    label_level = None
    parts_out = []
    # strip(' /') tolerates stray leading/trailing slashes in archive labels
    # (e.g. '/ Ordinary Level (BV)') without touching internal ones
    # ('Picture/Illustration').
    for part in (p.strip(" /") for p in body.split(" / ")):
        if MODIFIED_RE.search(part):
            modified = True
            part = re.sub(r"\s+", " ", MODIFIED_RE.sub(" ", part)).strip(" -–—:")
        if not part:
            continue
        pl = LEVEL_LABEL_RE.match(part)
        if pl:
            label_level = pl.group(1).lower()
        else:
            parts_out.append(part)

    level = label_level or code_level
    if label_level and code_level and label_level != code_level:
        issues.level_disagree.append(f"{where}: label ({label_level}) vs fileid ({code_level})")
    if level is None and level_code == "Z":
        # 'Z' = no level: one paper the SEC set for both levels (pre-2010 Map,
        # Life Sketching, Practical Paper). Modern years label the same papers
        # "Common Level", so they join the subject's common-level entries.
        level = "common"
        z_level = True
        issues.fileid_fallback.append(f"{where}: level code Z — shared by both levels")
    if level is None and exam == "lb":
        level = "common"  # LCA is a common-level programme
        issues.fileid_fallback.append(f"{where}: no level anywhere — defaulted to common (LCA)")
    if level is None:
        issues.undecodable.append(f"{where}: no level | {label}")
        return None

    kind, sitting = VIEW_KIND[row["view"]]
    kind = fix.get("kind", kind)  # a paper the archive filed among the schemes
    paper_label = " / ".join(parts_out)
    if kind == "scheme":
        if component and component != "000":
            issues.scheme_odd_component.append(f"{where} | {label}")
    else:
        if not paper_label:
            paper_label = "Exam Paper"
        # Component vs label sanity (label wins; recorded only).
        if component:
            if re.match(r"Paper One\b", paper_label) and component not in ("100", "130", "117"):
                issues.component_disagree.append(f"{where}: '{paper_label}' vs component {component}")
            if re.match(r"Paper Two\b", paper_label) and component not in ("200", "230", "217"):
                issues.component_disagree.append(f"{where}: '{paper_label}' vs component {component}")

    return {
        "view": row["view"],
        "exam": exam,
        "cycle": CYCLE_OF_EXAM[exam],
        "year": year,
        "secId": str(row["subjectId"]),
        "secName": name,
        "effName": name,  # may be rewritten by the JC Irish T1/T2 split
        "kind": kind,
        "level": level,
        "lang": lang,
        "modified": modified,
        "bilingual": bilingual,
        "paperLabel": paper_label,
        "component": component,
        "fileid": fileid,
        "rawFileid": raw_fileid,
        "zLevel": z_level,
        "sitting": sitting,
        "docId": sitting_doc_id(fileid, sitting),
    }


def jc_window_start(name):
    base = slugify(re.sub(r"\(T[12]\)", "", name))
    return JC_WINDOW_START.get(base, JC_DEFAULT_START)


def main():
    log("Paper Trail — Stage 3: build index")
    issues = Issues()

    manifest = load_jsonl(MANIFEST)
    if not manifest:
        log(f"FATAL: no rows in {MANIFEST}")
        return 1
    # Dedupe (resume-safe Stage 1 can in principle repeat rows).
    seen, rows = set(), []
    for r in manifest:
        key = (r["view"], r["exam"], r["year"], r["subjectId"], r["fileid"])
        if key not in seen:
            seen.add(key)
            rows.append(r)

    downloads_present = os.path.exists(DOWNLOADS)
    dl = {}
    for d in load_jsonl(DOWNLOADS):
        k = (d["view"], d["year"], d["fileid"])
        prev = dl.get(k)
        # A later FAILED re-fetch must never erase an earlier verified record:
        # bucket-reconstructed files (no local copy) get re-attempted by a
        # re-run of download.py, and 36 large ones timed out on 2026-09-11 —
        # last-record-wins silently dropped them from the index although the
        # verified bytes are in Storage.
        if "error" in d and prev is not None and "error" not in prev:
            continue
        dl[k] = d

    # Stage 2.5 answer maps: every COMMITTED per-paper sidecar (cumulative across
    # waves), keyed (year, paperFileid). Scanning the files (not a per-run
    # manifest) means pruning a drifted year's sidecar de-flags it, and each wave
    # only adds files — no manifest bookkeeping.
    answer_mapped = set()    # (year, paperFileid) — verified per-question crop maps
    answer_fallback = set()  # (year, paperFileid) — universal navigation fallback
    answers_root = os.path.join(HERE, "answers")
    if os.path.isdir(answers_root):
        for yd in os.listdir(answers_root):
            ydp = os.path.join(answers_root, yd)
            if yd.isdigit() and os.path.isdir(ydp):
                for fn in os.listdir(ydp):
                    if not fn.endswith(".json"):
                        continue
                    key = (int(yd), fn[:-5])  # strip .json → paperFileid
                    try:
                        is_fb = json.load(open(os.path.join(ydp, fn))).get("fallback") == 1
                    except (OSError, json.JSONDecodeError):
                        is_fb = False
                    (answer_fallback if is_fb else answer_mapped).add(key)

    subjects_json = {}
    if os.path.exists(SUBJECTS_JSON):
        subjects_json = json.load(open(SUBJECTS_JSON, encoding="utf-8"))
    listing = defaultdict(set)         # (exam, year) -> SEC names (exampapers view)
    schemes_listing = defaultdict(set)  # (exam, year) -> SEC names (markingschemes view)
    for key, subs in subjects_json.items():
        view, exam, year = key.split("|")
        if view not in ("exampapers", "markingschemes"):
            continue  # deferred sittings never explain (or fill) a June gap
        target = listing if view == "exampapers" else schemes_listing
        for _, n in subs:
            nm = html.unescape(n).strip()
            target[(exam, int(year))].add(NAME_MERGES.get((exam, nm), nm))

    crawl_views = sorted({r["view"] for r in rows})
    crawl_span = sorted({(r["exam"], int(r["year"])) for r in rows})
    log(f"  manifest: {len(rows)} unique rows | views: {', '.join(crawl_views)}")
    log(f"  downloads.jsonl: {'%d records' % len(dl) if downloads_present else 'MISSING (Stage 2 not run yet)'}")

    # ── Decode ───────────────────────────────────────────────────────────────
    # Image supplements (Geography-family aerial photos / map sheets) index as
    # ordinary docs: the SEC flips their format year to year (.pdf/.jpg/.JPG/
    # .tif), so every image row is normalised to a lowercase-.jpg fileid — the
    # corpus and Storage hold TIFF sources converted to JPEG under that name
    # (the annual refresh's image fetch step does the conversion). Audio/video
    # rows stay out of scope.
    image_re = re.compile(r"\.(jpe?g|png|tiff?)$", re.I)
    # When the SEC published the same component as BOTH a PDF and an image in
    # one year (2018 Geography Picture/Illustration), the PDF wins — it is the
    # already-live richer format; the image row is a duplicate, not a doc.
    pdf_bases = {(r["view"], r["year"], r["fileid"].rsplit(".", 1)[0].upper())
                 for r in rows if r["fileid"].lower().endswith(".pdf")}
    decoded = []
    for r in rows:
        if not r["fileid"].lower().endswith(".pdf"):
            if image_re.search(r["fileid"]):
                base = (r["view"], r["year"], image_re.sub("", r["fileid"]).upper())
                if base in pdf_bases:
                    issues.artifacts.append(
                        f"{r['exam']} {r['year']} {r['subjectName']} {r['fileid']} (image duplicate of indexed PDF)")
                    continue
                r = dict(r, fileid=image_re.sub(".jpg", r["fileid"]))
            else:
                ext = r["fileid"].rsplit(".", 1)[-1].lower()
                issues.non_pdf[ext] += 1
                issues.non_pdf_rows[(r["exam"], html.unescape(r["subjectName"]).strip(), int(r["year"]))] += 1
                continue
        d = decode_row(r, issues)
        if d:
            decoded.append(d)
    # Level-less ('Z') papers the SEC set for both levels: where the subject's
    # modern years list such papers at Common level (Geography's Map,
    # Construction Studies' practical) they join that level; otherwise (Art's
    # 1995-1999 Life Sketching) they are listed under each level that sat them.
    modern_common = {(d["exam"], d["effName"]) for d in decoded
                     if d["level"] == "common" and d["year"] >= 2010 and not d.get("zLevel")}
    spread = []
    for d in decoded:
        if not d.get("zLevel") or (d["exam"], d["effName"]) in modern_common:
            spread.append(d)
            continue
        sat = [x for x in decoded
               if x["exam"] == d["exam"] and x["effName"] == d["effName"] and x["year"] == d["year"]
               and x["kind"] == d["kind"] and not x.get("zLevel")]
        # Same-language levels first; an Irish-only Life Sketching follows the
        # levels its English-language siblings were sat at that year.
        levels = ({x["level"] for x in sat if x["lang"] == d["lang"]}
                  or {x["level"] for x in sat})
        spread.extend([dict(d, level=lv) for lv in sorted(levels, key=LEVEL_RANK.get)] or [d])
    decoded = spread

    # Official sample papers (sample-papers.json): new specifications have no
    # archive rows yet, so these join the decoded rows as sitting "sample"
    # papers — no scheme, no answers, labelled as samples everywhere.
    samples = json.load(open(SAMPLES_JSON, encoding="utf-8")) if os.path.exists(SAMPLES_JSON) else []
    for d in load_jsonl(SAMPLE_DOWNLOADS):
        dl[(d["view"], str(d["year"]), d["fileid"])] = d
    for sp in samples:
        decoded.append({
            "view": "samplepapers", "exam": sp["exam"], "cycle": CYCLE_OF_EXAM[sp["exam"]],
            "year": int(sp["year"]), "secId": str(sp["secId"]), "secName": sp["subject"],
            "effName": sp["subject"], "kind": "paper", "level": sp["level"], "lang": sp["lang"],
            "modified": False, "bilingual": False, "paperLabel": sp["label"], "component": None,
            "fileid": sp["fileid"], "rawFileid": sp["fileid"], "sitting": "sample", "docId": sp["fileid"],
        })
    log(f"  decoded: {len(decoded)} PDF rows | non-PDF skipped: {sum(issues.non_pdf.values())}"
        f" | undecodable: {len(issues.undecodable)}")

    # ── JC Irish T1/T2 split ─────────────────────────────────────────────────
    jc_irish = [d for d in decoded if d["exam"] == "jc"
                and norm_name(d["secName"]) in ("irish", "gaeilge")]
    sec_distinguishes = any(re.search(r"\bT[12]\b", d["secName"]) for d in decoded if d["exam"] == "jc")
    if jc_irish and not sec_distinguishes:
        if any(re.search(r"\bT[12]\b", d["paperLabel"]) for d in jc_irish):
            for d in jc_irish:
                tm = re.search(r"\bT([12])\b", d["paperLabel"])
                if tm:
                    d["effName"] = f"{d['secName']} (T{tm.group(1)})"
                    d["paperLabel"] = re.sub(r"\s+", " ", re.sub(r"\s*\(?\bT[12]\b\)?", " ", d["paperLabel"])).strip() or "Exam Paper"
                else:
                    d["effName"] = f"{d['secName']} (T2)"  # unmarked → mainstream T2
                    issues.jc_irish_unmarked.append(f"jc {d['year']} {d['fileid']} | {d['paperLabel']}")
    elif sec_distinguishes:
        for d in decoded:
            if d["exam"] != "jc":
                continue
            tm = re.search(r"\bT([12])\b", d["secName"])
            if tm and norm_name(re.sub(r"\bT[12]\b", "", d["secName"])) in ("irish", "gaeilge"):
                d["effName"] = f"Irish (T{tm.group(1)})"

    # ── JC new-spec filter ───────────────────────────────────────────────────
    kept = []
    for d in decoded:
        if d["exam"] == "jc" and d["year"] < jc_window_start(d["effName"]):
            issues.jc_filtered[(d["effName"], d["year"])] += 1
            continue
        kept.append(d)
    n_filtered = len(decoded) - len(kept)
    if n_filtered:
        log(f"  JC old-spec filtered: {n_filtered} rows")
    decoded = kept

    # ── SEC id ↔ name consistency check (report only) ────────────────────────
    names_by_id = defaultdict(set)
    for d in decoded:
        names_by_id[(d["exam"], d["secId"])].add(d["secName"])
    for (exam, sid), names in sorted(names_by_id.items()):
        if len(names) > 1:
            issues.sec_id_renames.append(f"{exam} SEC id {sid}: {sorted(names)}")

    # ── Attach byte counts / drop failed downloads ───────────────────────────
    RAW_FILEIDS = {v: k for k, v in FILEID_FIXES.items()}

    def doc_for(d):
        rec = (dl.get((d["view"], str(d["year"]), d["fileid"]))
               or dl.get((d["view"], str(d["year"]), RAW_FILEIDS.get(d["fileid"], "")))
               or dl.get((d["view"], str(d["year"]), d.get("rawFileid", ""))))
        if rec is None:
            issues.bytes_pending += 1
            return {"f": d["docId"], "b": 0}
        if "error" in rec:
            issues.download_errors.append(
                f"{d['exam']} {d['year']} {d['effName']} {d['view']}/{d['fileid']}: {rec['error']}")
            return None
        return {"f": d["docId"], "b": int(rec.get("bytes", 0))}

    # ── Registry from paper rows ─────────────────────────────────────────────
    papers = [d for d in decoded if d["kind"] == "paper"]
    schemes = [d for d in decoded if d["kind"] == "scheme"]

    curriculum = parse_curriculum()
    cur_by_norm = {"lc": {}, "jc": {}}
    for cid, cname, _levels in curriculum:
        # LCA subjects often share a display name with an established Leaving
        # Certificate subject (Engineering, French, German, Italian, Spanish,
        # Technology). Treating every non-JC record as LC made the later LCA
        # record overwrite the real LC curriculum link. Parenthetical stripping
        # caused the same collision between History and the retired History
        # (Early Modern) record. Exact programme-aware names keep those distinct;
        # genuine archive aliases remain explicit in CURRICULUM_OVERRIDES.
        if cid.startswith("lca-"):
            continue
        pool = "jc" if cid.startswith("jc-") else "lc"
        cur_by_norm[pool].setdefault(norm_name(cname, strip_parens=True), cid)

    def curriculum_id_for(cycle, sec_name):
        key = (("jc" if cycle == "jc" else "lc"), norm_name(sec_name))
        if key in CURRICULUM_OVERRIDES:
            return CURRICULUM_OVERRIDES[key]
        if cycle == "lca":
            return None  # LCA programme — no curriculum.ts subjects
        return cur_by_norm["jc" if cycle == "jc" else "lc"].get(norm_name(sec_name))

    registry = {}  # (exam, effName) -> subject dict
    for d in papers:
        key = (d["exam"], d["effName"])
        if key in registry:
            continue
        cycle = d["cycle"]
        sid = CYCLE_PREFIX[cycle] + slugify(d["effName"])
        aliases = [d["effName"]] + ALIAS_MAP.get(sid, [])
        aliases = sorted(set(aliases), key=lambda a: (a != d["effName"], a))  # SEC name first
        registry[key] = {
            "id": sid,
            "name": d["effName"],
            "cycle": cycle,
            "exam": d["exam"],
            "levels": set(),
            "curriculumId": curriculum_id_for(cycle, d["effName"]),
            "aliases": aliases if len(aliases) > 1 else None,
            "origNames": {d["secName"]},
        }
    for d in papers:
        registry[(d["exam"], d["effName"])]["origNames"].add(d["secName"])

    dup_ids = [i for i, c in Counter(s["id"] for s in registry.values()).items() if c > 1]
    if dup_ids:
        raise RuntimeError(f"registry id collision: {dup_ids}")

    # ── Pairing ──────────────────────────────────────────────────────────────
    def pairkey(d):
        # Sitting is part of the key: a deferred paper pairs ONLY with the
        # deferred marking scheme, never with the June scheme of its year.
        return (d["exam"], d["effName"], d["year"], d["level"], d["lang"], d["sitting"])

    schemes_by_key = defaultdict(list)
    for s in schemes:
        if s["sitting"] == "main" and (s["year"], s["fileid"]) in MISFILED_SCHEMES:
            issues.scheme_extras.append(
                f"{s['exam']} {s['year']} {s['effName']}: MISFILED in archive scheme view "
                f"(actually a paper/answer book) — excluded: {s['fileid']}")
            continue
        schemes_by_key[pairkey(s)].append(s)

    def scheme_for_paper(p, cands):
        """Pick the scheme whose component family matches THIS paper.

        The SEC publishes distinct examinations under one subject-year-level
        key (e.g. 2010-13 'Project Maths' pilot components 130/230 with their
        own 030 scheme alongside the standard 100/200 papers with the 000
        scheme). Component-blind pairing attached the WRONG examination's
        scheme — caught by adversarial audit. Tiers: exact component match,
        then same component family (last two digits), then the whole-level 000
        scheme — and a 'Project Maths' label may never cross the boundary.
        Better unpaired than wrong."""
        forced = (PAIR_OVERRIDES.get((p["exam"], p["year"], p["fileid"]))
                  if p["sitting"] == "main" else None)
        if forced:
            for sc in cands:
                if sc["fileid"] == forced:
                    return sc
            return None  # forced target absent: better unpaired than wrong
        pm_p = "project maths" in p["paperLabel"].lower()
        p_comp = p["component"] or ""
        best, best_rank = None, (9, True, "")
        for sc in cands:
            sc_comp = sc["component"] or ""
            if sc_comp == p_comp:
                tier = 0
            elif sc_comp[-2:] == p_comp[-2:] and sc_comp and p_comp:
                tier = 1
            elif sc_comp == "000":
                tier = 2
            else:
                continue
            if ("project maths" in sc["paperLabel"].lower()) != pm_p:
                continue
            rank = (tier, sc["modified"], sc["fileid"])
            if rank < best_rank:
                best, best_rank = sc, rank
        return best

    papers_by_key = defaultdict(list)
    for p in papers:
        papers_by_key[pairkey(p)].append(p)

    # entries[subject id][(year, level, lang)] = [paper objects]
    entries = defaultdict(lambda: defaultdict(list))
    entry_notes_extra = {}  # (sid, year, level, lang) -> note placed before papers
    bilingual_counts = defaultdict(lambda: [0, 0])  # (sid,y,lvl,lang) -> [bv, total]
    paired_keys = set()
    pair_counts = defaultdict(lambda: [0, 0])  # (sid, year, level) -> [papers, with-scheme]
    upload_rows = {}  # remote path -> local path (deduped; single source of truth for upload layout)
    answer_upload_rows = {}  # remote sidecar path -> local sidecar path (QA-passed only)

    def corpus_path(d):
        """Local corpus path. FILEID_FIXES rows are stored under the fixed name
        when reconstructed from the bucket, under the raw SEC name when
        downloaded fresh — prefer whichever exists."""
        fixed = f"paper-trail-corpus/{d['view']}/{d['year']}/{d['fileid']}"
        if os.path.exists(os.path.join(REPO, fixed)):
            return fixed
        for raw in (RAW_FILEIDS.get(d["fileid"]), d.get("rawFileid")):
            if raw and os.path.exists(os.path.join(REPO, f"paper-trail-corpus/{d['view']}/{d['year']}/{raw}")):
                return f"paper-trail-corpus/{d['view']}/{d['year']}/{raw}"
        return fixed

    # June sitting first within each (year, level, lang) entry, then deferred.
    for key in sorted(papers_by_key, key=lambda k: (k[:5], SITTING_RANK[k[5]])):
        exam, eff_name, year, level, lang, sitting = key
        sid = registry[(exam, eff_name)]["id"]
        cands = schemes_by_key.get(key, [])
        if cands:
            paired_keys.add(key)
        used_scheme_ids = set()
        unscheduled = 0
        group = sorted(papers_by_key[key],
                       key=lambda p: (COMPONENT_ORDER.get(p["component"], 60)
                                      if p["component"] in COMPONENT_ORDER or not (p["component"] or "").isdigit()
                                      else 60 + int(p["component"]),
                                      p["paperLabel"], p["fileid"]))
        for p in group:
            doc = doc_for(p)
            if doc is None:
                continue
            item = {"label": SITTING_LABEL_PREFIX.get(sitting, "") + p["paperLabel"], "doc": doc}
            if sitting != "main":
                item["sitting"] = sitting
            _cy = registry[(exam, eff_name)]["cycle"]
            upload_rows[f"papers/{_cy}/{sid}/{year}/paper/{p['docId']}"] = corpus_path(p)
            # Image supplements never carry a marking scheme — the scheme
            # belongs to the Source Paper item of the same entry, and pairing
            # one here would put a scheme button on a photograph.
            is_image = p["fileid"].lower().endswith(".jpg")
            prim = None if is_image else scheme_for_paper(p, cands)
            cross = CROSS_LANG_SCHEMES.get((exam, year, p["fileid"])) if sitting == "main" else None
            if cross and not prim:
                prim = next((sc for sc in schemes
                             if sc["exam"] == exam and sc["year"] == year
                             and sc["sitting"] == "main" and sc["fileid"] == cross[0]), None)
            scheme_doc = doc_for(prim) if prim else None
            if is_image:
                pass
            elif prim and scheme_doc:
                used_scheme_ids.add(id(prim))
                upload_rows[f"papers/{_cy}/{sid}/{year}/scheme/{prim['docId']}"] = corpus_path(prim)
                item["scheme"] = scheme_doc
                if cross:
                    entry_notes_extra[(sid, year, level, lang)] = cross[1]
            else:
                unscheduled += 1
            if p["modified"]:
                item["modified"] = True
            # Answer-map flag (Stage 2.5) — only for QA-passed grammar profiles,
            # and only when anchor-map.py actually mapped this paper.
            # Keyed by the INDEX name (docId): a deferred paper reuses its June
            # fileid, and must never pick up the June paper's sidecar.
            _sidecar_local = os.path.join("scripts", "paper-trail", "answers", str(year), f"{p['docId']}.json")
            _key = (year, p["docId"])
            _precise = _key in answer_mapped and (sid, level, lang) in QA_PASSED_ANSWER_PROFILES
            _fallback = _key in answer_fallback
            # A chip is only usable when the viewer can load the scheme the
            # index row points at (2014 maths has sidecars but no published
            # scheme — the flag must stay off there).
            if ((_precise or _fallback) and item.get("scheme")
                    and os.path.exists(os.path.join(REPO, _sidecar_local))):
                # Precise crop maps are gated by QA_PASSED; the universal navigation
                # fallback (sidecar "fallback":1) ships ungated — it never claims an
                # exact answer, just a per-question jump near it. File-existence gate:
                # deleting a sidecar cleanly de-flags it.
                item["answers"] = 1
                answer_upload_rows[f"papers/{_cy}/{sid}/{year}/answers/{p['docId']}.json"] = _sidecar_local
            elif _key in HOSTED_ANSWER_FLAGS and item.get("scheme") and sitting == "main":
                # Reviewed map served from Hosting (public/paper-answers/), no
                # Storage sidecar to upload — see HOSTED_ANSWER_FLAGS.
                item["answers"] = 1
            # Individually reviewed maps can predate the grammar-profile flag
            # census. Exact virtual IDs keep deferred and June papers separate.
            _reviewed = reviewed_answer(REVIEWED_ANSWER_FLAGS, sid, year, level, lang, item)
            if _reviewed:
                item["answers"] = 1
                if _reviewed["delivery"] == "storage":
                    answer_upload_rows[f"papers/{_cy}/{sid}/{year}/answers/{p['docId']}.json"] = _sidecar_local
            entries[sid][(year, level, lang, sitting)].append(item)
            bc = bilingual_counts[(sid, year, level, lang, sitting)]
            bc[0] += 1 if p["bilingual"] else 0
            bc[1] += 1
            pc = pair_counts[(sid, year, level)]
            pc[0] += 1
            pc[1] += 1 if scheme_doc else 0
        for sc in cands:
            if id(sc) not in used_scheme_ids:
                issues.scheme_extras.append(
                    f"{exam} {year} {eff_name} {level}/{lang}{'' if sitting == 'main' else ' ' + sitting}: "
                    f"unmatched scheme candidate {sc['fileid']} ({sc['paperLabel']})")
        if unscheduled and entries[sid].get((year, level, lang, sitting)):
            issues.unpaired_papers.append((sid, year, level, lang + ("" if sitting == "main" else f" {sitting}"),
                                           unscheduled))

    for key in sorted(schemes_by_key, key=lambda k: (k[:5], SITTING_RANK[k[5]])):
        if key not in paired_keys:
            exam, eff_name, year, level, lang, sitting = key
            issues.unpaired_schemes.append((exam, eff_name, year, level,
                                            lang + ("" if sitting == "main" else f" {sitting}"),
                                            len(schemes_by_key[key])))

    # Subject levels = union over surviving entries; drop empty groups.
    index = {}
    for sid in sorted(entries):
        if sid in REMOVED_SUBJECT_IDS:
            continue
        subj = next(s for s in registry.values() if s["id"] == sid)
        out = []
        for (year, level, lang, sitting), items in entries[sid].items():
            if not items:
                continue
            subj["levels"].add(level)
            # One entry per sitting: the deferred sitting (and sample papers)
            # get their own entry for the same year/level/lang, listed after
            # the June entry, so any reader that takes the first entry for a
            # year keeps getting the June papers.
            entry = {"year": year, "level": level, "lang": lang}
            if sitting != "main":
                entry["sitting"] = sitting
            if (sid, year, level, lang) in entry_notes_extra:
                entry["note"] = entry_notes_extra[(sid, year, level, lang)]
            entry["papers"] = items
            notes = [entry.pop("note")] if "note" in entry else []
            if sitting == "sample":
                notes.append(SAMPLE_ENTRY_NOTE.format(year=year))
            if sitting == "main" and ENTRY_NOTES.get((subj["cycle"], year)):
                notes.append(ENTRY_NOTES[(subj["cycle"], year)])
            bv, total = bilingual_counts[(sid, year, level, lang, sitting)]
            if total and bv == total:  # only when EVERY doc is bilingual
                notes.append("bilingual English/Irish document")
            if notes:
                if (sid, year, level, lang) in entry_notes_extra:
                    # keep the hand-curated note ahead of `papers` (PR #232 layout)
                    entry = {"year": year, "level": level, "lang": lang,
                             "note": " · ".join(notes), "papers": items}
                else:
                    entry["note"] = " · ".join(notes)
            out.append(entry)
        out.sort(key=lambda e: (-e["year"], LEVEL_RANK[e["level"]], LANG_RANK[e["lang"]],
                                SITTING_RANK[e.get("sitting", "main")]))
        if out:
            index[sid] = out

    subjects = sorted((s for s in registry.values() if s["id"] in index),
                      key=lambda s: (CYCLE_RANK[s["cycle"]], s["id"]))

    # ── Gaps ─────────────────────────────────────────────────────────────────
    decoded_paper_years = defaultdict(set)   # (exam, origName) -> years with decoded papers
    for p in papers:
        if p["sitting"] == "main":
            decoded_paper_years[(p["exam"], p["secName"])].add(p["year"])

    gaps = []
    for s in subjects:
        exam, cycle = s["exam"], s["cycle"]
        # A deferred or sample paper never fills (or hides) a June-sitting gap.
        years_with_entries = {e["year"] for e in index.get(s["id"], []) if "sitting" not in e}
        listed_years = sorted(y for (ex, y), names in listing.items()
                              if ex == exam and (names & s["origNames"]))
        if cycle == "jc":
            start = jc_window_start(s["name"])
            expected = range(start, JC_YEAR_MAX + 1)
        else:
            expected = range(LC_YEAR_MIN, LC_YEAR_MAX + 1)
        for y in expected:
            if y in years_with_entries:
                continue
            if cycle == "jc" and y in JC_CANCELLED_YEARS:
                gaps.append({"subjectId": s["id"], "year": y, "reason": JC_CANCELLED_REASON})
                continue
            if cycle == "lca" and y == 2020:
                gaps.append({"subjectId": s["id"], "year": y, "reason": LCA_CANCELLED_REASON})
                continue
            if (exam, y) not in listing:
                continue  # year not crawled (partial run) — not a verified gap
            if any(y in decoded_paper_years[(exam, n)] for n in s["origNames"]):
                gaps.append({"subjectId": s["id"], "year": y,
                             "reason": "all archived PDFs for this year failed to download"})
            elif listing[(exam, y)] & s["origNames"]:
                if any(issues.non_pdf_rows.get((exam, n, y)) for n in s["origNames"]):
                    gaps.append({"subjectId": s["id"], "year": y,
                                 "reason": "only non-PDF materials (audio/video) in the archive for this year"})
                else:
                    gaps.append({"subjectId": s["id"], "year": y,
                                 "reason": "listed in the SEC archive but no PDF materials were found"})
            elif schemes_listing.get((exam, y), set()) & s["origNames"]:
                gaps.append({"subjectId": s["id"], "year": y,
                             "reason": "no exam paper in the SEC archive for this year — marking scheme only"})
            elif listed_years and listed_years[0] < y < listed_years[-1]:
                gaps.append({"subjectId": s["id"], "year": y,
                             "reason": "not in the SEC archive subject list for this year"})
            # years outside the subject's own listed span are not holes — skip
    gaps.sort(key=lambda g: (g["subjectId"], g["year"]))

    # ── Emit paperTrailData.ts ───────────────────────────────────────────────
    def ts(obj):
        return json.dumps(obj, ensure_ascii=False)

    lines = [
        "/**",
        " * @license",
        " * SPDX-License-Identifier: Apache-2.0",
        " *",
        " * GENERATED FILE — do not edit by hand.",
        " * Built by scripts/paper-trail/build-index.py from the SEC Exam Material",
        " * Archive harvest (scripts/paper-trail/out/). Re-run the script to refresh;",
        " * see scripts/paper-trail/out/index-report.md for the build report.",
        " *",
        " * Source: State Examinations Commission Exam Material Archive",
        " * (examinations.ie). Import this module only inside the lazy Paper Trail",
        " * tool chunk — it is data-heavy.",
        " */",
        "",
    ]
    contract = os.path.exists(TYPES_TS)
    if contract:
        # types/paperTrail.ts is the generator<->UI contract: import + re-export
        # so there is exactly one declaration of these types in the repo.
        lines += [
            "import { type PaperEntry, type PaperTrailGap, type PaperTrailSubject } from './types/paperTrail';",
            "",
            "export {",
            "  type PaperCycle,",
            "  type PaperDoc,",
            "  type PaperEntry,",
            "  type PaperItem,",
            "  type PaperLang,",
            "  type PaperLevel,",
            "  type PaperTrailGap,",
            "  type PaperTrailSubject,",
            "} from './types/paperTrail';",
            "",
        ]
    else:
        # Standalone fallback — keep the generated file self-contained.
        lines += [
            "export type PaperCycle = 'lc' | 'jc' | 'lca';",
            "export type PaperLevel = 'higher' | 'ordinary' | 'foundation' | 'common';",
            "export type PaperLang = 'ev' | 'iv';",
            "",
            "export interface PaperTrailSubject {",
            "  id: string;",
            "  name: string;",
            "  cycle: PaperCycle;",
            "  levels: PaperLevel[];",
            "  /** Matching subject id in curriculum.ts, where one exists. */",
            "  curriculumId?: string;",
            "  /** SEC display name + profile-picker names that refer to this subject. */",
            "  aliases?: string[];",
            "}",
            "",
            "/** One archived PDF: f = SEC fileid, b = size in bytes (0 = size pending). */",
            "export interface PaperDoc { f: string; b: number }",
            "",
            "export interface PaperEntry {",
            "  year: number;",
            "  level: PaperLevel;",
            "  lang: PaperLang;",
            "  papers: { label: string; doc: PaperDoc; scheme?: PaperDoc; modified?: boolean }[];",
            "  note?: string;",
            "}",
            "",
            "export interface PaperTrailGap { subjectId: string; year: number; reason: string }",
            "",
        ]
    lines.append("export const PAPER_TRAIL_SUBJECTS: PaperTrailSubject[] = [")
    for s in subjects:
        obj = {"id": s["id"], "name": LCA_TITLES.get(s["id"], s["name"]), "cycle": s["cycle"],
               "levels": sorted(s["levels"], key=LEVEL_RANK.get)}
        if s["curriculumId"]:
            obj["curriculumId"] = s["curriculumId"]
        # A saved LCA profile can still carry the archive's former display name.
        aliases = list(s["aliases"] or [])
        if obj["name"] != s["name"] and s["name"] not in aliases:
            aliases.append(s["name"])
        if aliases:
            obj["aliases"] = aliases
        lines.append(f"  {ts(obj)},")
    lines += ["];", "", "export const PAPER_TRAIL_INDEX: Record<string, PaperEntry[]> = {"]
    for s in subjects:
        lines.append(f"  {ts(s['id'])}: [")
        for e in index[s["id"]]:
            lines.append(f"    {ts(e)},")
        lines.append("  ],")
    lines += ["};", "", "export const PAPER_TRAIL_GAPS: PaperTrailGap[] = ["]
    for g in gaps:
        lines.append(f"  {ts(g)},")
    lines += ["];", ""]
    with open(DATA_TS, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    n_papers = sum(len(e["papers"]) for es in index.values() for e in es)
    n_paired = sum(1 for es in index.values() for e in es for p in e["papers"] if "scheme" in p)
    log(f"  wrote {os.path.relpath(DATA_TS, REPO)} — {len(subjects)} subjects, "
        f"{sum(len(v) for v in index.values())} entries, {n_papers} papers "
        f"({n_paired} with schemes), {len(gaps)} gaps "
        f"[{os.path.getsize(DATA_TS) / 1024:.0f} KB]")

    # ── Report ───────────────────────────────────────────────────────────────
    rep = []
    w = rep.append
    w("# Paper Trail — Stage 3 build report (index-report.md)")
    w("")
    w("Generated by `scripts/paper-trail/build-index.py`. Deterministic for a given")
    w("set of harvest files; re-run after the crawl/downloads complete.")
    w("")
    w("## Inputs")
    w("")
    w(f"- manifest.jsonl: **{len(rows)}** unique rows; views seen: {', '.join(crawl_views)}")
    exams_seen = ", ".join(sorted({f'{e} {min(y for x, y in crawl_span if x == e)}-{max(y for x, y in crawl_span if x == e)}' for e, _ in crawl_span}))
    w(f"- exam/year coverage in manifest so far: {exams_seen}")
    if not downloads_present:
        w("- downloads.jsonl: **missing** — Stage 2 has not run; all byte counts emitted as 0 (pending)")
    else:
        w(f"- downloads.jsonl: {len(dl)} records ({len(issues.download_errors)} errors, "
          f"{issues.bytes_pending} docs still pending)")
    missing_views = [v for v in ("exampapers", "markingschemes") if v not in crawl_views]
    if missing_views:
        w(f"- **PARTIAL CRAWL**: no `{'`, `'.join(missing_views)}` rows yet — pairing/gap "
          f"results below will change on the full data")
    w("")
    w("## Sittings")
    w("")
    w("| sitting | cycle | papers | with scheme | years |")
    w("|---|---|---|---|---|")
    by_sitting = defaultdict(lambda: [0, 0, set()])
    for sid_, es in index.items():
        cy = next(s_["cycle"] for s_ in subjects if s_["id"] == sid_)
        for e in es:
            for it in e["papers"]:
                b = by_sitting[(it.get("sitting", "main"), cy)]
                b[0] += 1
                b[1] += 1 if "scheme" in it else 0
                b[2].add(e["year"])
    for (st, cy), (n, ns, ys) in sorted(by_sitting.items(), key=lambda kv: (SITTING_RANK[kv[0][0]], CYCLE_RANK[kv[0][1]])):
        w(f"| {st} | {cy} | {n} | {ns} | {min(ys)}–{max(ys)} |")
    w("")
    w("## Registry")
    w("")
    w(f"- {len(subjects)} subjects "
      f"(lc {sum(1 for s in subjects if s['cycle'] == 'lc')}, "
      f"jc {sum(1 for s in subjects if s['cycle'] == 'jc')}, "
      f"lca {sum(1 for s in subjects if s['cycle'] == 'lca')}); "
      f"{sum(1 for s in subjects if s['curriculumId'])} linked to curriculum.ts")
    w("")
    w("| id | SEC name | cycle | levels | curriculumId | aliases |")
    w("|---|---|---|---|---|---|")
    for s in subjects:
        w(f"| {s['id']} | {s['name']} | {s['cycle']} | "
          f"{', '.join(sorted(s['levels'], key=LEVEL_RANK.get))} | "
          f"{s['curriculumId'] or '—'} | {', '.join(s['aliases'] or []) or '—'} |")
    unmapped = [s for s in subjects if not s["curriculumId"]]
    w("")
    w(f"### Unmapped SEC subjects ({len(unmapped)}) — no curriculum.ts counterpart (expected "
      f"for EU languages, LCA, legacy subjects)")
    w("")
    for s in unmapped:
        w(f"- {s['id']} ({s['name']}, {s['cycle']})")
    w("")
    w("## Coverage (years × levels — `papers/with-scheme` per cell)")
    w("")
    all_levels = ["higher", "ordinary", "foundation", "common"]
    for s in subjects:
        w(f"### {s['name']} ({s['id']})")
        w("")
        w("| year | " + " | ".join(lv.capitalize() for lv in all_levels) + " |")
        w("|---|" + "---|" * len(all_levels))
        years = sorted({e["year"] for e in index[s["id"]]}, reverse=True)
        for y in years:
            cells = []
            for lv in all_levels:
                pc = pair_counts.get((s["id"], y, lv))
                cells.append(f"{pc[0]}/{pc[1]}" if pc else "—")
            w(f"| {y} | " + " | ".join(cells) + " |")
        w("")
    w("## Unpaired")
    w("")
    w(f"### Papers without a marking scheme ({sum(n for *_k, n in issues.unpaired_papers)} "
      f"papers in {len(issues.unpaired_papers)} subject-year-level-lang groups)")
    w("")
    if missing_views:
        w("(_expected right now — the markingschemes view has not been crawled yet_)")
        w("")
    for sid, year, level, lang, n in sorted(issues.unpaired_papers):
        w(f"- {sid} {year} {level}/{lang}: {n} paper(s)")
    w("")
    w(f"### Schemes without papers ({len(issues.unpaired_schemes)} groups)")
    w("")
    for exam, name, year, level, lang, n in sorted(issues.unpaired_schemes):
        w(f"- {exam} {name} {year} {level}/{lang}: {n} scheme(s)")
    w("")
    w("## Gaps emitted (PAPER_TRAIL_GAPS)")
    w("")
    reason_counts = Counter(g["reason"] for g in gaps)
    for reason, c in sorted(reason_counts.items()):
        w(f"- {c} × \"{reason}\"")
    w("")
    for g in gaps:
        w(f"- {g['subjectId']} {g['year']}: {g['reason']}")
    w("")
    w("## Skipped & filtered")
    w("")
    w(f"### Non-PDF assets skipped ({sum(issues.non_pdf.values())}) — v1 scope is PDFs only")
    w("")
    for ext, c in sorted(issues.non_pdf.items()):
        w(f"- .{ext}: {c}")
    w("")
    w(f"### JC old-spec rows filtered ({sum(issues.jc_filtered.values())}) — pre-window years, "
      f"not gaps")
    w("")
    for (name, year), c in sorted(issues.jc_filtered.items()):
        w(f"- {name} {year}: {c} rows")
    w("")
    w(f"### Download errors — rows excluded from the index ({len(issues.download_errors)})")
    w("")
    for line in sorted(issues.download_errors):
        w(f"- {line}")
    w("")
    w("## Decode notes")
    w("")

    def section(title, items):
        w(f"### {title} ({len(items)})")
        w("")
        for it in sorted(items):
            w(f"- {it}")
        w("")

    section("Rows dropped as undecodable", issues.undecodable)
    section("Archive artifacts skipped deliberately ('(2)'/'hold' uploads)", issues.artifacts)
    w("")
    w("## Modified (vision-impaired) documents")
    n_mod = sum(1 for sid in index for e in index[sid] for it in e["papers"] if it.get("modified"))
    if n_mod:
        w(f"{n_mod} modified documents indexed.")
    else:
        w("None found in the crawled archive views — the `modified` flag is live but unused; "
          "if the SEC exposes vision-impaired versions elsewhere, they were not enumerated.")
    w("")
    w("## Fileid-vs-subject cross-check")
    code_map = defaultdict(set)
    for d in decoded:
        m2 = FILEID_RE.match(d["fileid"])
        if m2:
            code_map[(d["exam"], m2.group(2))].add(d["effName"])
    conflicts = {k: v for k, v in code_map.items() if len(v) > 1}
    if conflicts:
        w("CONFLICTS — one SEC subject code decoding to multiple subjects (check for typo'd fileids):")
        for (exam, code), names in sorted(conflicts.items()):
            w(f"- {exam} code {code}: {sorted(names)}")
    else:
        w("Clean: every SEC subject code maps to exactly one subject per exam.")
    section("Label vs fileid LEVEL disagreements (label wins)", issues.level_disagree)
    section("Label vs fileid LANG disagreements (label wins)", issues.lang_disagree)
    section("Label vs fileid COMPONENT disagreements (label wins)", issues.component_disagree)
    section("Fileid grammar fallbacks (decoded from label only)", issues.fileid_fallback)
    section("Bilingual (BV) docs folded into 'ev'", issues.bv_lang)
    section("JC Irish rows without a T1/T2 marker (assigned to T2)", issues.jc_irish_unmarked)
    section("Extra scheme candidates (first kept)", issues.scheme_extras)
    section("Schemes with component != 000", issues.scheme_odd_component)
    section("SEC subject ids with multiple display names", issues.sec_id_renames)
    if issues.bytes_pending:
        w(f"### Byte counts pending: {issues.bytes_pending} docs emitted with `b: 0` "
          f"(Stage 2 incomplete)")
        w("")

    with open(REPORT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(rep) + "\n")
    log(f"  wrote {os.path.relpath(REPORT_MD, REPO)} ({len(rep)} lines)")
    with open(os.path.join(OUT_DIR, "upload-manifest.jsonl"), "w") as f:
        for remote in sorted(upload_rows):
            f.write(json.dumps({"remote": remote, "local": upload_rows[remote], "year": int(remote.split("/")[3])}) + "\n")
    log(f"  wrote upload-manifest.jsonl ({len(upload_rows)} objects)")
    # Answer sidecars upload separately (content-type application/json, not PDF).
    with open(os.path.join(OUT_DIR, "answers-upload-manifest.jsonl"), "w") as f:
        for remote in sorted(answer_upload_rows):
            f.write(json.dumps({"remote": remote, "local": answer_upload_rows[remote], "year": int(remote.split("/")[3])}) + "\n")
    n_flagged = sum(1 for es in index.values() for e in es for p in e["papers"] if p.get("answers"))
    log(f"  wrote answers-upload-manifest.jsonl ({len(answer_upload_rows)} sidecars; "
        f"{n_flagged} papers flagged answers:1)")
    log("DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
