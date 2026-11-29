"""Read saved PDFs with #440's unchanged reader; no shared-code writes."""
from pathlib import Path
import collections
import datetime
import hashlib
import json
import subprocess
import sys
import types
import fitz

root = Path(__file__).resolve().parent
repo = Path('/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119')
out = root / 'printed-part-differences-2100'
out.mkdir(exist_ok=True)
pin = '31e23f4694cda09ad7aeca7dffcca42d8e2337c2'
authoring = repo / 'scripts/markbank/authoring'
sys.dont_write_bytecode = True
sys.path.insert(0, str(authoring))
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda path: subprocess.check_output(['git', '-C', str(repo), 'show', pin + ':' + path])
def read(path): return json.loads(path.read_text())
def write(name, value): (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
def pinned_module(name, filename):
    raw = git('scripts/markbank/authoring/' + filename)
    m = types.ModuleType(name)
    m.__file__ = str(authoring / filename)
    sys.modules[name] = m
    exec(compile(raw, m.__file__, 'exec'), m.__dict__)
    return m
pc = pinned_module('paper_census', 'paper_census.py')
rc = pinned_module('reconcile', 'reconcile.py')
bindings = read(root / 'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json')['bindings']
manifest = read(root / 'ledger-source-census/original-pdf-hashes.json')
groups = collections.defaultdict(list)
for b in bindings:
    groups[(b['sourceIdentity']['year'], b['sourceIdentity']['sitting'])].append(b)
papers = []
details = []
for (year, sitting), bs in sorted(groups.items()):
    rel = bs[0]['paper']['path']
    path = Path(manifest[rel]['verifiedLocalPath'])
    assert sha(path.read_bytes()) == bs[0]['paper']['sha256'] == manifest[rel]['sha256']
    parts, texts, files, marks, stems = pc.census_lcvp('lcvp', year, 'cl', files=[str(path)])
    leaves = pc.leaves_of(parts)
    paper = {'year': year, 'level': 'cl', 'paper': 'Deferred' if sitting == 'deferred' else None,
             'leafCount': len(leaves), 'leaves': [{'key': list(k), 'label': pc.key_label(k, 'lcvp'), 'text': texts.get(k, '')} for k in leaves],
             'flags': []}
    papers.append(paper)
    card_to_parts = []
    by_part = collections.defaultdict(list)
    for b in bs:
        matches = rc.match_leaves(rc.parse_ref(b['questionRef']), leaves, True)
        assert matches, b['cardId']
        labels = [pc.key_label(k, 'lcvp') for k in matches]
        card_to_parts.append({'cardId': b['cardId'], 'sourceAskId': b['sourceAskId'], 'printedParts': labels})
        for label in labels:
            by_part[label].append(b['cardId'])
    assert set(by_part) == {pc.key_label(k, 'lcvp') for k in leaves}
    split_extras = sum(len(ids) - 1 for ids in by_part.values())
    multi_leaf_extras = sum(len(c['printedParts']) - 1 for c in card_to_parts)
    assert len(bs) - split_extras + multi_leaf_extras == len(leaves)
    details.append({'year': year, 'sitting': sitting, 'sourceAsks': len(bs), 'printedParts': len(leaves),
                    'additionalAsksWithinParts': split_extras, 'additionalPartsInOneCard': multi_leaf_extras,
                    'source': rel, 'sourceSha256': manifest[rel]['sha256'],
                    'multiAskParts': {k:v for k,v in by_part.items() if len(v)>1},
                    'cardsCoveringSeveralParts': [c for c in card_to_parts if len(c['printedParts'])>1],
                    'mapping': card_to_parts})
assert sum(p['leafCount'] for p in papers) == 820
write('actual-440-census.json', {'subject':'lcvp', 'mode':'sections', 'papers':papers})
write('ask-to-printed-part-map.json', details)
observed = read(root / 'ask-coverage-review/submitted-386-runtime-coverage-fields.json')
prepared = read(root / 'singleton-ruling-2100/candidate-905.json')
coverage = {}
for name, cards in [('merged-386-runtime', observed), ('prepared-905', prepared)]:
    # Substitute only explicit card records and exclusions, using the unchanged reconciler.
    rc.shipped_cards = lambda subject, cards=cards: [(c['id'], c['questionRef']) for c in cards]
    rc.load_exclusions = lambda subject: []
    result = rc.reconcile_subject('lcvp', census={'subject':'lcvp','mode':'sections','papers':papers})
    write(name+'-printed-coverage.json', result)
    coverage[name] = {k:result[k] for k in ['total','covered','excluded','open','orphans','unparsed'] if k in result}
    coverage[name]['cards'] = len(cards)
dependencies = []
for name, module in sorted(sys.modules.items()):
    file = getattr(module, '__file__', None)
    if not file or not str(file).startswith(str(authoring)) or name in ('paper_census','reconcile'):
        continue
    file = Path(file)
    if file.suffix != '.py': continue
    rel = str(file.relative_to(repo))
    assert file.read_bytes() == git(rel), rel
    dependencies.append({'path':rel,'sha256':sha(file.read_bytes())})
renders = []
for year, sitting, page_numbers in [(2010, 'main', [12, 13, 31]), (2022, 'deferred', [11])]:
    detail = next(d for d in details if d['year']==year and d['sitting']==sitting)
    path = Path(manifest[detail['source']]['verifiedLocalPath'])
    with fitz.open(path) as doc:
        for page_no in page_numbers:
            page = doc[page_no-1]
            name = f'{year}-{sitting}-paper-page-{page_no}'
            page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(out/(name+'.png'))
            (out/(name+'.txt')).write_text(page.get_text())
            renders.append({'source':detail['source'],'sourceSha256':detail['sourceSha256'],'physicalPage':page_no,'image':name+'.png'})
write('rendered-original-pages.json', renders)
summary = {'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'readerPin':pin,
           'readerPullRequest':440,'sourceAsks':905,'printedParts':820,
           'all905AsksMatchPrintedParts':True,'everyPrintedPartHasPreparedCard':True,
           'additionalAsksWithinParts':sum(d['additionalAsksWithinParts'] for d in details),
           'additionalPartsInOneCard':sum(d['additionalPartsInOneCard'] for d in details),
           'selectedSittings':[{k:d[k] for k in ['year','sitting','sourceAsks','printedParts','additionalAsksWithinParts','additionalPartsInOneCard','multiAskParts','cardsCoveringSeveralParts']} for d in details if (d['year'],d['sitting']) in [(2010,'main'),(2022,'deferred'),(2023,'deferred')]],
           'coverage':coverage,'pinnedDependencies':dependencies,'applicationChanged':False,
           'scope':'#440 reader on saved original PDFs and captured runtime/prepared inputs. #440 is not yet merged. Source-wording, scoring and headings are separate.'}
write('summary.json', summary)
print(json.dumps({k:summary[k] for k in ['sourceAsks','printedParts','additionalAsksWithinParts','additionalPartsInOneCard','all905AsksMatchPrintedParts','everyPrintedPartHasPreparedCard']}))
