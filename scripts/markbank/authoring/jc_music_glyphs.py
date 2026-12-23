#!/usr/bin/env python3
"""
Junior Cycle Music: the Calibri glyph map for papers whose text layer has no Unicode.

    python3 scripts/markbank/authoring/jc_music_glyphs.py            # report
    python3 scripts/markbank/authoring/jc_music_glyphs.py --write    # write jc-music-sittings/calibri-glyphs.json

The 2025 paper (JC046CLP000EV) embeds its Calibri text as Type0 / Identity-H subsets with no ToUnicode map, so
the text layer reports each glyph id as the character ("YƵĞƐtiŽŶϭ" is "Question 1"). These subsets keep Calibri's
own glyph order (3879, 3949, 4875 or 7042 glyphs: the whole font, only the used outlines filled), so one glyph id is
one character in every such subset. The map is read off the ToUnicode maps of the Type0 Calibri subsets that do
carry one: the Music 2026 paper, the 2025 and 2026 Music schemes, and every Junior Cycle 2025 English-version paper
in the corpus. Nothing is typed by hand. A glyph id is kept only when every sighting agrees (ligatures compared
after NFKC) and its character is plain text; an id that disagrees, or that no sighting names, stays out, and the
paper reader leaves its glyph as U+FFFD so the lift gates refuse any card that would carry it.
"""
import glob
import json
import os
import re
import sys
import unicodedata

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(HERE, 'jc-music-sittings', 'calibri-glyphs.json')
REFERENCES = ['examiner-reports/jc-music/papers/2026-cl-paper.pdf', 'examiner-reports/jc-music/schemes/2026-cl.pdf',
              'examiner-reports/jc-music/schemes/2025-cl.pdf', 'paper-trail-corpus/exampapers/2025/JC*EV.pdf']
FULL = 3000          # a subset that keeps Calibri's glyph order keeps every slot (3879 and up)
# Plain text, and the empty box the paper prints for a tick (U+25A1; the 2026 paper's own map names it so).
PLAIN = re.compile(r'^[\u0020-\u007e\u00a0-\u00ff\u2010-\u2027\u2030-\u205e\u20ac\u25a1\ufb00-\ufb06]+$')
# One hyphen glyph read as U+002D by most maps and U+2010 by one (gid 882): the same printed mark, written U+002D.
HYPHENS = {'-', '\u2010'}


def tounicode(doc, xref):
    """CID -> text from a font's ToUnicode CMap (bfchar and bfrange), or None."""
    m = re.search(r'/ToUnicode (\d+) 0 R', doc.xref_object(xref))
    if not m:
        return None
    s = doc.xref_stream(int(m.group(1))).decode('latin1')
    out = {}
    for blk in re.findall(r'beginbfchar(.*?)endbfchar', s, re.S):
        for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            out[int(a, 16)] = bytes.fromhex(b).decode('utf-16-be')
    for blk in re.findall(r'beginbfrange(.*?)endbfrange', s, re.S):
        for a, b, c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            lo, hi, start = int(a, 16), int(b, 16), int(c, 16)
            for i in range(lo, hi + 1):
                out[i] = chr(start + i - lo)
    return out


def calibri_type0(doc):
    """xref -> glyph count for every Type0 / Identity-H Calibri font the document draws with."""
    found = {}
    for page in doc:
        for xref, _ext, kind, name, _res, enc in page.get_fonts():
            if kind == 'Type0' and 'Calibri' in name and 'Light' not in name and enc == 'Identity-H' and xref not in found:
                found[xref] = fitz.Font(fontbuffer=doc.extract_font(xref)[3]).glyph_count
    return found


def derive():
    files = sorted({f for pat in REFERENCES for f in glob.glob(os.path.join(ROOT, pat))})
    seen = {}
    for path in files:
        with fitz.open(path) as doc:
            for xref, count in calibri_type0(doc).items():
                if count < FULL:
                    continue
                for gid, text in (tounicode(doc, xref) or {}).items():
                    if text == '\ufffd':
                        continue      # a subset that names no character for this id says nothing about it
                    seen.setdefault(gid, {}).setdefault(unicodedata.normalize('NFKC', text), set()).add(os.path.relpath(path, ROOT))
    glyphs, refused = {}, {}
    for gid, readings in sorted(seen.items()):
        if len(readings) > 1 and set(readings) <= HYPHENS:
            readings = {'-': set().union(*readings.values())}
        if len(readings) == 1 and PLAIN.match(next(iter(readings))):
            text = next(iter(readings))
            glyphs[str(gid)] = {'text': text, 'sources': len(readings[text])}
        else:
            refused[str(gid)] = {t: len(s) for t, s in readings.items()}
    return {'v': 1, 'font': 'Calibri', 'references': REFERENCES, 'files': len(files), 'glyphs': glyphs, 'refused': refused}


def load():
    return {int(g): e['text'] for g, e in json.load(open(OUT))['glyphs'].items()}


def main():
    result = derive()
    print(f"{result['files']} reference files; {len(result['glyphs'])} glyph ids named, {len(result['refused'])} refused")
    for gid, readings in result['refused'].items():
        print('  refused', gid, readings)
    if '--write' in sys.argv:
        open(OUT, 'w').write(json.dumps(result, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main()
