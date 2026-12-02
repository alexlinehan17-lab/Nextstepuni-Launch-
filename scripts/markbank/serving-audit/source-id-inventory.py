"""Find candidate card identities across every distinct historical subject tree.

This static discovery deliberately retains old drafts and consolidated aliases.
It is not a runtime/coverage count; each candidate needs disposition against the
live deck and its reviewed source before it can be shipped.
"""
import collections
import json
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.DEVNULL)


inventory = json.load(open(sys.argv[1]))
live = json.load(open(sys.argv[2]))
live_ids = collections.defaultdict(set)
for deck in live['decks']:
    live_ids[deck['subjectId']].update(c['id'] for c in deck['cards'])
blob_cache = {}
tree_cache = {}


def blob_ids(oid, filename):
    if oid in blob_cache:
        return blob_cache[oid]
    text = git('cat-file', 'blob', oid).decode()
    ids = set()
    if filename.endswith('.json'):
        def walk(value):
            if isinstance(value, dict):
                if isinstance(value.get('id'), str) and ('conceptId' in value or 'questionRef' in value
                        or ('year' in value and 'stem' in value)):
                    ids.add(value['id'])
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)
        try:
            walk(json.loads(text))
        except json.JSONDecodeError:
            pass
    elif filename.endswith('.ts'):
        for match in re.finditer(r'^  \{\n(.*?)^  \}', text, re.M | re.S):
            block = match.group(1)
            if 'conceptId:' not in block and 'questionRef:' not in block:
                continue
            identifier = re.search(r'\bid:\s*[\"\']([^\"\']+)[\"\']', block)
            if identifier:
                ids.add(identifier.group(1))
    blob_cache[oid] = sorted(ids)
    return blob_cache[oid]


def tree_ids(tree):
    if tree not in tree_cache:
        found = collections.defaultdict(list)
        for row in git('ls-tree', '-r', tree).decode().splitlines():
            attributes, filename = row.split('\t')
            _, kind, oid = attributes.split()
            if kind != 'blob' or not filename.endswith(('.json', '.ts')):
                continue
            for identifier in blob_ids(oid, filename):
                found[identifier].append({'file': filename, 'blob': oid})
        tree_cache[tree] = dict(found)
    return tree_cache[tree]


base_trees = {}
for row in git('ls-tree', inventory['base'] + ':components/MarkBank/cards').decode().splitlines():
    attributes, name = row.split('\t')
    _, kind, oid = attributes.split()
    if kind == 'tree':
        base_trees[name] = oid
subjects = {}
for subject, trees in sorted(inventory['subjectTrees'].items()):
    main = tree_ids(base_trees[subject]) if subject in base_trees else {}
    candidates = collections.defaultdict(list)
    for tree, tips in trees.items():
        for identifier, files in tree_ids(tree).items():
            if identifier not in main and identifier not in live_ids[subject]:
                candidates[identifier].append({'tree': tree, 'tips': tips, 'files': files})
    subjects[subject] = {'liveCards': len(live_ids[subject]), 'mainStaticIds': len(main),
                         'mainStaticNotLive': sorted(set(main) - live_ids[subject]),
                         'liveNotStatic': sorted(live_ids[subject] - set(main)),
                         'historicalCandidates': dict(candidates)}
    print(f'{subject}: {len(candidates)} historical candidates; {len(set(main)-live_ids[subject])} current source IDs not served; {len(live_ids[subject]-set(main))} runtime-derived IDs', flush=True)
with open(sys.argv[3], 'w') as stream:
    json.dump({'base': inventory['base'], 'method': __doc__, 'subjects': subjects,
               'distinctBlobsRead': len(blob_cache), 'distinctTrees': len(tree_cache)}, stream, indent=2)
    stream.write('\n')
