"""Prepare the exact disjoint changes of the eight reviewed release heads.

No branch, main, or worktree is changed. Results go to a temporary directory.
Conflicting scalar values are reported for explicit resolution, never guessed.
"""
import collections
import json
import pathlib
import re
import subprocess
import sys
import tempfile

BASE = 'cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d'
HEADS = {
    447: '45f75826b0cf9e5f1528773113721cad83472f1f',
    451: '0f94ea1c9063474462c0979c66b315a9562d031d',
    452: '2274aa8b82dfb0a4c631eed05ed95a534f43c329',
    455: '5b79022883079ecb32c80c5f1aaa456e6f2aa78a',
    456: '22a0cf8cf9aee7307b1b2b9198f09e613c904da5',
    457: 'bd7ebfbfcbe63a25718fbd524429c747e9058603',
    458: '61c747362ae2afcee3a16cba9dd65c63b21bee52',
    459: 'b0ac3b033bf0938f3cd75b4c9575751460d03698',
}
ABSENT = object()


def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.DEVNULL)


def read(ref, path):
    try:
        return git('show', f'{ref}:{path}')
    except subprocess.CalledProcessError:
        return None


def unique(values):
    result = []
    for value in values:
        if value not in result:
            result.append(value)
    return result


def merged(base, values, path):
    changed = unique([v for v in values if v != base])
    if not changed:
        return base
    if len(changed) == 1:
        return changed[0]
    if all(isinstance(v, dict) for v in changed) and (base is ABSENT or isinstance(base, dict)):
        old = {} if base is ABSENT else base
        keys = unique([*old, *(k for v in changed for k in v)])
        result = {k: merged(old.get(k, ABSENT), [v.get(k, ABSENT) for v in changed], path+'/'+str(k)) for k in keys}
        return {k:v for k,v in result.items() if v is not ABSENT}
    if all(isinstance(v, list) for v in changed) and (base is ABSENT or isinstance(base, list)):
        old = [] if base is ABSENT else base
        all_rows = [*old, *(r for v in changed for r in v)]
        key = None
        if all(isinstance(r, dict) and 'id' in r for r in all_rows):
            key = lambda r: str(r['id'])
        elif all(isinstance(r, dict) and all(k in r for k in ('subjectId','year','level','lang','fileid')) for r in all_rows):
            key = lambda r: json.dumps([r[k] for k in ('subjectId','year','level','lang','fileid')])
        elif all(isinstance(r, dict) and 'n' in r for r in all_rows):
            key = lambda r: str(r['n'])
        elif path.endswith('/questions') and all(isinstance(r, list) and len(r) == 6 for r in all_rows):
            key = lambda r: json.dumps(r[:5])
        elif path.endswith('/unplaced') and all(isinstance(r, list) and len(r) == 2 for r in all_rows):
            key = lambda r: str(r[0])
        if key:
            lists = [old, *changed]
            assert all(len({key(r) for r in rows}) == len(rows) for rows in lists), 'nonunique list identity: '+path
            old_map, *maps = [{key(r):r for r in rows} for rows in lists]
            return list(merged(old_map, maps, path).values())
        if all(isinstance(r, (str,int,float,bool)) for r in all_rows):
            # Explicit removals win over an unchanged baseline; retain every
            # disjoint addition. No ordered answer/mark list reaches this rule
            # because its containing card must have one reviewed owner.
            retained = [r for r in old if all(r in v for v in changed)]
            return retained + unique([r for v in changed for r in v if r not in old])
    raise ValueError('conflicting reviewed values: '+path)


def merge_card_ts(base, versions):
    pattern = re.compile(r'^  \{\n.*?^  \} as SecCard,\n', re.M | re.S)
    def split(raw):
        text = raw.decode(); matches = list(pattern.finditer(text))
        assert matches
        rows = {re.search(r'\bid: "([^"]+)"', m[0])[1]:m[0] for m in matches}
        assert len(rows) == len(matches)
        return text[:matches[0].start()], rows, text[matches[-1].end():]
    prefix, old, suffix = split(base)
    variants = [split(v) for v in versions]
    assert all(p == prefix and s == suffix for p,_,s in variants), 'runtime envelope changed'
    result = merged(old, [r for _,r,_ in variants], 'runtime-cards')
    assert set(old) <= set(result), 'a live card was removed'
    return (prefix+''.join(result.values())+suffix).encode()


def merge_text(base, versions):
    current = base or b''
    with tempfile.TemporaryDirectory(prefix='serving-text-merge-') as directory:
        paths = [pathlib.Path(directory)/n for n in ('ours','base','incoming')]
        paths[1].write_bytes(base or b'')
        for version in versions:
            if version == current or version == base:
                continue
            paths[0].write_bytes(current); paths[2].write_bytes(version)
            run = subprocess.run(['git','merge-file','-p',*[str(p) for p in paths]],capture_output=True)
            if run.returncode:
                raise ValueError('text merge needs explicit review')
            current = run.stdout
    return current


destination = pathlib.Path(sys.argv[1])
destination.mkdir(parents=True, exist_ok=True)
paths = collections.defaultdict(list)
for number, head in HEADS.items():
    for path in git('diff','--name-only',BASE+'...'+head).decode().splitlines():
        paths[path].append(number)
report = {'base':BASE, 'heads':HEADS, 'files':{}, 'pending':{}}
for path, numbers in paths.items():
    base = read(BASE,path)
    versions = unique([read(HEADS[n],path) for n in numbers])
    try:
        assert all(v is not None for v in versions), 'deletion requires explicit review'
        if len(versions) == 1:
            data = versions[0]
        elif '/reviews/' in path:
            raise ValueError('distinct evidence snapshots must be retained separately')
        elif path == 'components/MarkBank/cards/lcvp/common.ts':
            data = merge_card_ts(base, versions)
        elif path.endswith('.json'):
            old = json.loads(base) if base is not None else ABSENT
            value = merged(old, [json.loads(v) for v in versions], path)
            data = (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode()
        else:
            data = merge_text(base, versions)
        target = destination/path
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
        report['files'][path] = {'prs':numbers, 'method':'exact incoming file' if len(versions)==1 else 'disjoint three-way merge'}
    except (ValueError, AssertionError) as error:
        report['pending'][path] = {'prs':numbers,'reason':str(error)}
(destination/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'preparedFiles':len(report['files']),'pending':report['pending']},indent=2))
