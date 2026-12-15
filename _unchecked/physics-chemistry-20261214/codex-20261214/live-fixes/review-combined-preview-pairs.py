"""Prepare paired actual captures for personal review; never accept them automatically."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw

O = Path(__file__).resolve().parent
S = O / 'next-preview-generation-v2'
raw_dirs = [S / 'app-captures', S / 'app-fast-captures', S / 'app-stable-captures']
out = S / 'app-review'
out.mkdir(exist_ok=True)
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
plan = read(S / 'app-plan.json')
indexfile = out / 'pairs.json'
index = read(indexfile) if indexfile.exists() else {}
for cid in plan['tasks']:
    for theme in ['light', 'dark']:
        raw = next((folder for folder in raw_dirs if all(
            (folder / f'{cid}-{theme}-{size}.done.json').exists() for size in ['laptop', 'phone'])), None)
        if raw is None:
            continue
        markers = [raw / f'{cid}-{theme}-{size}.done.json' for size in ['laptop', 'phone']]
        receipts = [read(p) for p in markers]
        assert all(r['binding']['commit'] == plan['commit'] and r['binding']['planSha256'] == sha(S / 'app-plan.json') for r in receipts)
        variants = [{name[len(f'{cid}-{theme}-{size}-'):-4] for name in r['images']}
                    for r, size in zip(receipts, ['laptop', 'phone'])]
        assert variants[0] == variants[1]
        for variant in sorted(variants[0]):
            key = f'{cid}-{theme}-{variant}'
            sources = []
            for receipt, size, width in zip(receipts, ['laptop', 'phone'], [1280, 390]):
                path = raw / f'{cid}-{theme}-{size}-{variant}.png'
                assert sha(path) == receipt['images'][path.name]
                sources.append({'size': size, 'image': str(path), 'sha256': sha(path), 'cssWidth': width})
            if key in index:
                assert index[key]['sources'] == sources
                assert sha(Path(index[key]['pair'])) == index[key]['pairSha256']
                continue
            images = []
            for source in sources:
                image = Image.open(source['image']).convert('RGB')
                width = source['cssWidth']
                image = image.resize((width, round(image.height*width/image.width)))
                images.append(image)
            canvas = Image.new('RGB', (1680, 26+max(i.height for i in images)), '#bdbdbd')
            draw = ImageDraw.Draw(canvas)
            for x, image, source in zip([0, 1290], images, sources):
                canvas.paste(image, (x, 26));draw.text((x+4, 4), f'{cid} {theme} {variant} {source["size"]}', fill='black')
            path = out / (key+'.jpg');canvas.save(path, quality=91)
            index[key] = {'card': cid, 'theme': theme, 'variant': variant, 'previewCommit': plan['commit'],
                          'sources': sources, 'pair': str(path), 'pairSha256': sha(path),
                          'status': 'Awaiting personal visual inspection',
                          'scope': 'Actual question/source/control presentation. DOM assertions do not grant visual acceptance.'}
indexfile.write_text(json.dumps(index, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({'pairsReady': len(index), 'personallyRecorded': sum(bool(r.get('finding')) for r in index.values())}))
