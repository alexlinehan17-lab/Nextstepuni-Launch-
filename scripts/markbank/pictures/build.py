"""Builds the picture cuts the app draws on each card: components/MarkBank/cards/pictures/<subject>.json.

    python3 scripts/markbank/pictures/build.py [--runtime authored.json] [--subject geography ...] [--report out.json]

For every card with an attached question page it measures, on the SEC paper itself, the card's own question (cut at
that question's boundary) and writes the cut. Nothing is typed or drawn; card ids, wording and marks are not touched.
The output files are generated: change the cutter and run this again, never edit them by hand.
Needs the paper corpus (paper-trail-corpus/) and PyMuPDF. test/markBankPicturesOnCard.test.ts checks the result.
"""
import argparse, collections, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
OUT = os.path.join(ROOT, 'components', 'MarkBank', 'cards', 'pictures')


def cutters():
    import geography_blocks
    return {'geography': geography_blocks.cuts_for_card}


def dump_runtime():
    path = os.path.join(tempfile.mkdtemp(prefix='markbank-pictures-'), 'authored.json')
    subprocess.run(['node', os.path.join('scripts', 'markbank', 'pictures', 'dump-runtime.mjs'), path, 'authored'], cwd=ROOT, check=True)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runtime')
    ap.add_argument('--subject', nargs='*')
    ap.add_argument('--report')
    a = ap.parse_args()
    decks = json.load(open(a.runtime or dump_runtime()))
    todo = cutters()
    report = {}
    for subject, cutter in sorted(todo.items()):
        if a.subject and subject not in a.subject:
            continue
        cuts, index, cards, notes = [], {}, {}, collections.Counter()
        detail = {}
        for d in decks:
            if d['subjectId'] != subject:
                continue
            for c in d['cards']:
                made = cutter(c)            # [(source index, [(page, [x0, y0, x1, y1])], info)] or []
                entry = []
                for source_index, regions, info in made:
                    ids = []
                    for page, r in regions:
                        key = (page, source_key(c, source_index)) + tuple(round(v, 4) for v in r)
                        if key not in index:
                            index[key] = len(cuts)
                            cuts.append([page] + [round(v, 4) for v in r])
                        ids.append(index[key])
                    entry.append([source_index, ids])
                    notes[info.get('mode', '?')] += 1
                    detail.setdefault(c['id'], []).append(dict(source=source_index, regions=[[p] + list(r) for p, r in regions], **{k: v for k, v in info.items() if k != 'path'}))
                if entry:
                    cards[c['id']] = entry
        os.makedirs(OUT, exist_ok=True)
        body = {
            'meta': {
                'what': 'Picture cuts: the part of each card\'s attached printed page that is drawn on the card. Generated; do not edit.',
                'generatedBy': 'scripts/markbank/pictures/build.py',
                'cuts': 'each is [PDF page, x0, y0, x1, y1] as fractions of the page from its top-left corner',
                'cards': 'card id -> [[source index (0 = sourceMaterial, 1.. = additionalSourceMaterials), [cut indexes]]]',
                'cardCount': len(cards), 'cutCount': len(cuts),
            },
            'cuts': cuts,
            'cards': dict(sorted(cards.items())),
        }
        with open(os.path.join(OUT, subject + '.json'), 'w') as f:
            json.dump(body, f, separators=(',', ':'), ensure_ascii=False)
            f.write('\n')
        report[subject] = detail
        print(subject, 'cards', len(cards), 'cuts', len(cuts), dict(notes))
    if a.report:
        json.dump(report, open(a.report, 'w'))


def source_key(card, source_index):
    """Two sources of one card may be different documents: a cut belongs to its document as well as its page."""
    s = card['sourceMaterial'] if source_index == 0 else card['additionalSourceMaterials'][source_index - 1]
    return (card['year'], s.get('sourceYear'), s.get('sourceFileid') or card.get('paperFileid'), 'Deferred' in card.get('questionRef', ''))


if __name__ == '__main__':
    main()
