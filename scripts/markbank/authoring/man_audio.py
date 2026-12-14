#!/usr/bin/env python3
"""Write man_specs/audio.json from the SEC archive's own listing.

    python3 scripts/markbank/authoring/man_audio.py <saved-archive-listing.jsonl>

CARD-STANDARD 10g (coordinator, 19 Nov 2026): the recording names come from
the archive listing saved 31 Aug 2026
(sources-tools/sec-archive-manifest-20260831.jsonl), never typed and never
built from a pattern. Each year's "Sound File" row for Mandarin Chinese
(subjectId 566) gives the file id, one recording for both levels, and the
same year's "Aural Paper" rows give the listening booklets it belongs to. The
address is the archive's exampapers path for that year, as Lithuanian, Polish
and Portuguese carry it. Nothing is fetched here: lanes stay off the SEC site,
and the audio-hosting lane uploads the copy. lt_audio.py is the model.
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'man_specs', 'audio.json')
ARCHIVE = 'https://www.examinations.ie/archive/exampapers'
SUBJECT = 'Mandarin Chinese'


def listing_rows(manifest):
    rows = []
    with open(manifest, encoding='utf-8') as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get('subjectName') == SUBJECT and r.get('exam') == 'lc' and r.get('view') == 'exampapers':
                rows.append(r)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="Saved SEC archive listing; this command makes no network requests")
    rows = listing_rows(parser.parse_args().manifest)
    sound, aural = {}, {}
    for r in rows:
        label = str(r.get('label', ''))
        if label.startswith('Sound File'):
            if r['year'] in sound:
                raise SystemExit(f'two Sound File rows for {r["year"]}: {sound[r["year"]]["fileid"]}, {r["fileid"]}')
            sound[r['year']] = r
        elif label.startswith('Aural Paper') and label.endswith('(EV)'):
            aural.setdefault(r['year'], []).append(r['fileid'])
    out = []
    for year in sorted(sound, reverse=True):
        r = sound[year]
        if not aural.get(year):
            raise SystemExit(f'{year}: a Sound File row and no Aural Paper row')
        url = f'{ARCHIVE}/{year}/{r["fileid"]}'
        out.append({
            'year': int(year),
            'paperFileids': sorted(aural[year]),
            'source': {
                'kind': 'source-audio',
                'label': 'Mandarin Chinese listening',
                'title': f'{year} Mandarin Chinese · Listening Comprehension Test',
                'playbackUrl': url,
                'secFileid': r['fileid'],
                'canonicalUrl': url,
                'attribution': '© State Examinations Commission.',
                'presentationNote': ('Full official recording · Higher and Ordinary Level. '
                                     'Use the player to pause, replay or move through the recording.'),
            },
            'verification': {
                'listedAt': '2026-08-31',
                'listing': 'sources-tools/sec-archive-manifest-20260831.jsonl',
                'listingRow': {k: r[k] for k in ('view', 'exam', 'year', 'subjectId', 'fileid', 'label')},
                'method': ('File name read from the SEC archive\'s own listing (CARD-STANDARD 10g, coordinator '
                           'ruling 19 Nov 2026). Not fetched or downloaded by this lane, which stays off the SEC '
                           'site; the audio-hosting lane confirms and uploads the copy.'),
            },
        })
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print(f'{OUT}: {len(out)} years', [(o['year'], o['source']['secFileid'], o['paperFileids']) for o in out])


if __name__ == '__main__':
    main()
