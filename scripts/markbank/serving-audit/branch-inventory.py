"""Inventory every local and fetched branch without checking it out.

Counts identify candidates, never establish completion. Candidate trees still
need a card-ID/content comparison and source/review status before release.
"""
import collections
import json
import subprocess
import sys


def git(*args):
    return subprocess.check_output(['git', *args], text=True, stderr=subprocess.DEVNULL)


refs = collections.defaultdict(list)
for line in git('for-each-ref', '--format=%(refname)\t%(objectname)\t%(committerdate:iso-strict)',
                'refs/heads', 'refs/remotes/origin').splitlines():
    name, sha, date = line.split('\t')
    refs[sha].append({'ref': name, 'date': date})
base = git('rev-parse', 'origin/main').strip()
baseline = json.loads(git('show', f'{base}:components/MarkBank/cards/sizes.json'))
size_cache = {}
tree_records = []
subject_trees = collections.defaultdict(lambda: collections.defaultdict(list))
for number, (sha, names) in enumerate(refs.items()):
    try:
        tree = git('ls-tree', f'{sha}:components/MarkBank/cards')
    except subprocess.CalledProcessError:
        continue
    subjects = {}
    sizes_sha = None
    for row in tree.splitlines():
        attributes, name = row.split('\t')
        _, kind, oid = attributes.split()
        if kind == 'tree':
            subjects[name] = oid
            subject_trees[name][oid].append(sha)
        elif name == 'sizes.json':
            sizes_sha = oid
    if sizes_sha not in size_cache:
        size_cache[sizes_sha] = json.loads(git('cat-file', 'blob', sizes_sha)) if sizes_sha else {}
    sizes = size_cache[sizes_sha]
    increased = {s: {'base': baseline.get(s, {}), 'branch': levels} for s, levels in sizes.items()
                 if any(n > baseline.get(s, {}).get(level, 0) for level, n in levels.items())}
    tree_records.append({'sha': sha, 'refs': names, 'sizesBlob': sizes_sha, 'subjects': subjects, 'higherCounts': increased})
    if number % 100 == 0:
        print(f'{number}/{len(refs)} branch tips inspected', flush=True)
result = {'base': base, 'refCount': sum(map(len, refs.values())), 'uniqueTips': len(refs),
          'distinctSizeFiles': len(size_cache), 'sizeFiles': size_cache, 'tips': tree_records,
          'subjectTrees': {s: dict(trees) for s, trees in subject_trees.items()}}
with open(sys.argv[1], 'w') as stream:
    json.dump(result, stream, indent=2)
    stream.write('\n')
print(json.dumps({'refs': result['refCount'], 'uniqueTips': len(refs),
                  'subjects': len(subject_trees), 'uniqueSubjectTrees': sum(map(len, subject_trees.values())),
                  'candidateTips': sum(bool(t['higherCounts']) for t in tree_records)}))
