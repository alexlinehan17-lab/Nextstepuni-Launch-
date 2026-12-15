"""Run one <=8-card group through the existing real-app probe, under heavy.sh.

Visible button presses and read-only DOM assertions only. No app state injection.
Complex route/table controls are photographed but require their separate actions.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
from pathlib import Path
from next_preview_interactions import complex_steps

O = Path(__file__).resolve().parent
S = O / 'next-preview-generation-v2'
LANES = O.parents[2]
PHOTOS = LANES / 'tools/card-photos'
R = Path(json.loads((O / 'isolated-preview.json').read_text())['root'])
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
plan = read(S / 'app-plan.json')
index = int(sys.argv[1])
ids = plan['chunks'][index]
assert 1 <= len(ids) <= 8
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == plan['commit']
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
assert sha(S / 'generation-complete.json') == plan['generationSha256']
assert all(sha(R / p) == digest for p, digest in read(S / 'generation-complete.json')['sourceHashes'].items())
env = {**os.environ, 'CHROME_BIN': '/Users/alexlinehan/Library/Caches/ms-playwright/chromium_headless_shell-1194/chrome-mac/headless_shell'}
out = S / 'app-stable-captures'
out.mkdir(exist_ok=True)
binding = {'commit': plan['commit'], 'planSha256': sha(S / 'app-plan.json'), 'scriptSha256': sha(Path(__file__)), 'interactionHelperSha256': sha(O / 'next_preview_interactions.py'), 'probeSha256': sha(O / 'probe-stable-source-controls.mjs')}

def resources():
    assert shutil.disk_usage(R).free >= 8 * 1024**3
    battery = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
    charge = re.search(r'(\d+)%', battery)
    assert 'AC Power' in battery or (charge and int(charge.group(1)) >= 30)

def check_scalar(case, mark=None):
    labels = [f"Award {n} marks for {case['criterionText']}" for n in case['awards']]
    wanted = 'No marks selected yet.' if mark is None else f"You claimed {mark} of {case['totalMarks']} marks"
    js = "(()=>{const row=document.querySelector('.mb-criterion[aria-label=\"Marking criterion 1\"]');if(!row)throw Error('Missing criterion');const buttons=[...row.querySelectorAll('button.mb-mark-btn')];const labels=buttons.map(b=>b.getAttribute('aria-label'));"
    js += 'if(JSON.stringify(labels)!==JSON.stringify('+json.dumps(labels)+"))throw Error('Unexpected mark buttons: '+JSON.stringify(labels));"
    js += 'const wanted='+json.dumps(wanted)+";const guidance=document.querySelector('#mark-bank-grade-guidance');if(!guidance||!guidance.getBoundingClientRect().height||!guidance.innerText.includes(wanted))throw Error('Unexpected grade guidance: '+guidance?.innerText);"
    if mark is not None:
        js += 'const chosen='+json.dumps(f"Award {mark} marks for {case['criterionText']}")+";const on=buttons.filter(b=>b.getAttribute('aria-pressed')==='true');if(on.length!==1||on[0].getAttribute('aria-label')!==chosen)throw Error('Wrong selected award');"
    else:
        js += "if(buttons.some(b=>b.getAttribute('aria-pressed')==='true'))throw Error('Initial award unexpectedly selected');"
    return 'eval='+js+"return {verifiedTotal:wanted,labels};})()"

assert read(S / 'stable-control-capture-comparison.json')['status'] == 'Accepted focused capture comparison'
resources()
subprocess.run([sys.executable, str(PHOTOS / 'serve.py'), 'start', 'pcfix'], check=True, env=env)
try:
    for cid in ids:
        task = plan['tasks'][cid]
        for theme in ['light', 'dark']:
            for size, mode, width, height in [('laptop', 'desktop', 1280, 800), ('phone', 'mobile', 390, 844)]:
                resources()
                stem = out / f'{cid}-{theme}-{size}'
                prior = S / 'app-captures' / (stem.name+'.done.json')
                if prior.exists():
                    result = read(prior)
                    expected = dict(binding, scriptSha256=sha(O / 'capture-next-preview-group.py'), probeSha256=sha(PHOTOS / 'probe.mjs'))
                    assert result['binding'] == expected
                    assert all(sha(prior.parent / name) == digest for name, digest in result['images'].items())
                    assert sha(Path(str(prior)[:-10]+'.log')) == result['logSha256']
                    continue
                marker = Path(str(stem)+'.done.json')
                if marker.exists():
                    result = read(marker)
                    assert result['binding'] == binding
                    assert all(sha(out / name) == digest for name, digest in result['images'].items())
                    continue
                steps = ['wait=Reveal', 'settle']
                if size == 'laptop':
                    steps += ['tryclick=Expand', 'sleep=500', 'settle']
                images = []
                if task['captureQuestion']:
                    p = str(stem)+'-question.png';images.append(Path(p));steps += ['whole='+p]
                if task['openSourcePage']:
                    p = str(stem)+'-page.png';images.append(Path(p));steps += ['openshot='+p]
                if task['controls']:
                    steps += ['click=Reveal the marking scheme', 'sleep=500', 'settle', 'text=14000']
                    p = str(stem)+'-revealed.png';images.append(Path(p));steps += ['whole='+p]
                if task['controls'] == 'scalar':
                    case = task['scalar']
                    assert case['row'] == 'r1' and case['criterionNumber'] == 1
                    steps += [check_scalar(case)]
                    partial = next(n for n in case['awards'] if 0 < n < case['totalMarks'])
                    for mark in case['awards']:
                        steps += ['aria='+f"Award {mark} marks for {case['criterionText']}", 'sleep=200', check_scalar(case, mark)]
                        if mark in [partial, case['totalMarks']]:
                            p = str(stem)+f'-award-{mark}.png';images.append(Path(p));steps += ['whole='+p]
                    steps += ['aria='+f"Award 0 marks for {case['criterionText']}", 'sleep=200', check_scalar(case, 0)]
                if task['controls'] == 'route-or-table':
                    extra_steps, extra_images = complex_steps(cid, task['controlCard'], stem)
                    steps += extra_steps
                    images += extra_images
                src = '/card-photos/card.html?'+urllib.parse.urlencode({'subject':'physics-and-chemistry','level':task['level'],'card':cid,'paper':'1'})
                cmd = ['node', str(O / 'probe-stable-source-controls.mjs'), src, '--origin', 'http://127.0.0.1:5781', '--root', str(R), '--mode', mode, '--w', str(width), '--h', str(height), '--theme', theme]
                for step in steps:
                    cmd += ['--do', step]
                run = subprocess.run(cmd, cwd=PHOTOS, env=env, capture_output=True, text=True, timeout=300)
                log = Path(str(stem)+'.log');log.write_text(run.stdout+'\n'+run.stderr)
                assert run.returncode == 0, (cid, size, theme, str(log))
                assert not any(bad in run.stdout for bad in ['PROBE FAILED', 'CARD NOT FOUND', 'UNKNOWN SUBJECT', 'page errors:']), str(log)
                assert all(p.exists() for p in images)
                write(marker, {'binding': binding, 'card': cid, 'theme': theme, 'size': size, 'logSha256': sha(log),
                               'images': {p.name: sha(p) for p in images},
                               'scalarInteraction': 'Every permitted award, selected state, displayed score and reset checked' if task['controls'] == 'scalar' else None,
                               'complexInteraction': 'Visible full/alternative routes, published intermediate totals and reset checked' if task['controls'] == 'route-or-table' else None,
                               'status': 'Captured and DOM checks passed; personal visual review owed'})
                print(cid, theme, size, 'captured', flush=True)
finally:
    subprocess.run([sys.executable, str(PHOTOS / 'serve.py'), 'stop', 'pcfix'], check=True, env=env)
write(S / f'app-stable-group-{index:02}.done.json', {'binding': binding, 'cards': ids, 'status': 'Captured; personal visual and complex control review owed'})
