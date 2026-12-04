"""Runs one subject's cutter over its cards and says what it made: for writing and checking a cutter.

    python3 scripts/markbank/pictures/try_cutter.py <runtime.json> <faults.json> --subject business [--module business_blocks]
        [--all] [--out report.json]

<runtime.json>: node scripts/markbank/pictures/dump-runtime.mjs <runtime.json> authored
<faults.json>:  node scripts/markbank/pictures/measure.mjs <runtime.json> --out <faults.json>
By default only the cards the wording check flags ('button') are tried; --all tries every card with an attached page.
The report lists, per card, each cut (file, regions, mode, how much of the card's own words the cut holds, pictures
in it) or the reason no cut was made. render.py draws a report as pictures.
"""
import argparse, collections, importlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('runtime'); ap.add_argument('faults')
    ap.add_argument('--subject', required=True); ap.add_argument('--module', default='question_blocks')
    ap.add_argument('--all', action='store_true'); ap.add_argument('--out')
    a = ap.parse_args()
    cutter = importlib.import_module(a.module).cuts_for_card
    faults = {r['id']: r for r in json.load(open(a.faults))['rows']}
    report, stats, fails = {}, collections.Counter(), []
    for d in json.load(open(a.runtime)):
        if d['subjectId'] != a.subject:
            continue
        for c in d['cards']:
            fault = faults.get(c['id'])
            if not a.all and not (fault and fault['fault'] == 'button'):
                continue
            made = cutter(c, fault)
            if not made:
                if fault:
                    stats['nothing to cut (no PDF page without its own regions)'] += 1
                continue
            entries = []
            for index, regions, info in made:
                e = dict(source=index, ask_text=(c.get('questionText') or '')[:300], ref=c.get('questionRef'), points=(fault or {}).get('match'), kind=(fault or {}).get('kind'))
                e.update({k: v for k, v in info.items() if k != 'path'})
                if regions is not None:
                    e['file'] = os.path.relpath(info['path'], ROOT) if info.get('path') else None
                    e['regions'] = [[p] + list(r) for p, r in regions]
                    stats['cut'] += 1; stats['mode: ' + str(info.get('mode'))] += 1
                    if (fault or {}).get('kind') == 'picture' and not info.get('images') and info.get('drawn_area', 0) < 3000:
                        stats['CHECK: points at a picture, none in the cut'] += 1; e['check'] = 'no picture in the cut'
                    if info.get('mine', 1) < 0.5:
                        stats['CHECK: under half the cut is the card\'s own words'] += 1; e['check'] = (e.get('check', '') + ' mostly not its own words').strip()
                    if info.get('height', 0) > 0.85:
                        stats['CHECK: taller than 0.85 of a page'] += 1
                else:
                    why = re.sub(r'\(.*?\)|\d+', '', str(info.get('fail')))[:44]
                    stats['FAIL: ' + why] += 1
                    fails.append((c['id'], c.get('questionRef'), info.get('fail')))
                entries.append(e)
            report[c['id']] = entries
    for k, v in sorted(stats.items()):
        print('%5d  %s' % (v, k))
    for f in fails[:40]:
        print('   ', f)
    if a.out:
        json.dump(report, open(a.out, 'w'), indent=0)
        print('report:', a.out)


if __name__ == '__main__':
    main()
