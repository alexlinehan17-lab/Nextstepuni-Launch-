import json, sys, collections, re
sys.path.insert(0, '/private/tmp/claude-501/s/308413058962/scratchpad/eng')
import importlib, english_printed as ep
R = '/Users/alexlinehan/nsu-design-work/shared-fixes/'
inv = json.load(open(R + 'scripts/markbank/authored/english-paper-inventory.json'))
cards = {}
for lv in ('higher', 'ordinary'):
    for c in json.load(open(R + f'components/MarkBank/cards/english/published-{lv}.json'))['cards']:
        cards[c['id']] = c['questionRef']
dups = json.load(open(R + 'scripts/markbank/authored/english-printed-duplicates.json'))['duplicates']
only = sys.argv[1] if len(sys.argv) > 1 else None
tot = collections.Counter()
for p in inv['papers']:
    if only and only not in p['id']: continue
    lv = 'hl' if p['level'] == 'higher' else 'ol'
    try:
        rows = ep.read_paper(R + p['questionPaper']['path'], p['year'], lv, p['paper'], deferred=p.get('sitting') == 'deferred')
    except ep.PaperError as e:
        print('ERROR', p['id'], str(e)[:300]); tot['error'] += 1; continue
    ids = {r['id'] for r in rows}
    have = {cid for cid in list(cards) + list(dups) if cid.startswith(p['id'] + '-')}
    printed_only = sorted(ids - have); cards_only = sorted(have - ids)
    nomarks = [r['id'].replace(p['id'] + '-', '') for r in rows if r['marks'] is None]
    refdiff = [(r['id'], r['questionRef'], cards[r['id']]) for r in rows if r['id'] in cards and cards[r['id']] != r['questionRef']]
    tot['printed'] += len(ids); tot['cards+dups'] += len(have)
    status = 'ok' if not printed_only and not cards_only and not nomarks and not refdiff else 'DIFF'
    tot[status] += 1
    if status != 'ok' or only:
        print(p['id'], 'printed', len(ids), 'cards+duplicates', len(have), status)
        if printed_only: print('   printed, no card:', [x.replace(p['id'] + '-', '') for x in printed_only][:40])
        if cards_only: print('   card, not read from print:', [x.replace(p['id'] + '-', '') for x in cards_only][:40])
        if nomarks: print('   no marks read:', nomarks[:30])
        if refdiff: print('   ref differs:', refdiff[:3])
print(dict(tot))
