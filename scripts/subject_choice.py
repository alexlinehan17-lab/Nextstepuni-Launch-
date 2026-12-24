"""From the repo root, pass the EDA86 JSON-stat and Department 2025/26
post-primary XLSX linked in the report. Requires openpyxl and networkx. No pupil records.
County paths from Around the Corner © OpenStreetMap contributors (ODbL).
"""
import networkx as nx
import csv
import json
import sys
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from openpyxl import load_workbook

out = Path('public/assets/research/the-choice-you-never-had')
cube = json.loads(Path(sys.argv[1]).read_text())
assert cube['size'] == [16, 16, 232, 4]
def labels(key):
    cat = cube['dimension'][key]['category']
    return [cat['label'][i] for i in cat['index']]

stats, years, subjects, types = map(labels, cube['id'])
assert years[-1] == '2021' and types[0].startswith('Second level')
series = {}
for name in ['Biology','Chemistry','Physics','Applied Mathematics','Engineering','Construction Studies',
             'Spanish','German','Music','Economics','Agricultural Science','Geography']:
    rows = []
    for i, year in enumerate(years):
        row = [cube['value'][((j*16+i)*232+subjects.index(name))*4] for j in range(12)]
        assert row[0] and row[0] == sum(x or 0 for x in row[1:4])
        rows.append([year]+[int(x) if x is not None else None for x in row])
    series[name] = rows
with (out/'subjects.csv').open('w') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['Subject','School year ending']+stats[:12])
    for name, rows in series.items():
        writer.writerows([[name]+row for row in rows])

book = load_workbook(sys.argv[2], read_only=True, data_only=True)
def sheet(i):
    rows = book.worksheets[i].values
    header = next(row for row in rows if 'Roll Number' in row)
    records = (dict(zip(header,row)) for row in rows)
    return {str(r['Roll Number']).strip():r for r in records if r['Roll Number']}

schools, levels = sheet(1), sheet(2)
assert len(schools) == 721 and schools.keys() <= levels.keys()
sites = [(r['County'],r['School Latitude'],r['School Longitude'],levels[k]['LC 1'])
         for k,r in schools.items() if (levels[k]['LC 1'] or 0)>0]
def distance(a,b):
    lat,lon,u,v = map(radians,(*a[1:3],*b[1:3]))
    return 12742*asin(sqrt(sin((lat-u)/2)**2+cos(lat)*cos(u)*sin((lon-v)/2)**2))

# Match Around the Corner's projection, using original coordinates for all distances.
points = []
for a in sites:
    c,lat,lon,size = a
    x = 500+(lon+8.05)*cos(radians(53.4))*1280/4.1
    y = (55.45-lat)*1280/4.1
    km = min(distance(a,b) for b in sites if a is not b)
    points.append(dict(c=c,x=round(x,2),y=round(y,2),size=size,km=round(km,6)))
    assert all((km<=r)==(round(km,6)<=r) for r in (2,5,10,15))
# One partner per school. Maximise schools reached, then minimise total distance.
edges = [(i,j,distance(a,b)) for i,a in enumerate(sites) for j,b in enumerate(sites[:i])]
pairs = {}
for r in (2,5,10,15):
    graph = nx.Graph()
    graph.add_weighted_edges_from((i,j,-round(d*1000)) for i,j,d in edges if d<=r)
    pairs[r] = sorted(sorted(pair) for pair in nx.max_weight_matching(graph,maxcardinality=True))
    assert len(set(i for pair in pairs[r] for i in pair)) == len(pairs[r])*2
    print(r,len(pairs[r]))
with (out/'pairs.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Radius km','School index A','School index B','County A','County B','Straight-line km'])
    for r,links in pairs.items():
        for i,j in links:
            w.writerow([r,i,j,sites[i][0],sites[j][0],round(distance(sites[i],sites[j]),4)])
source = (out.parent/'around-the-corner/piece.js').read_text()
counties = json.JSONDecoder().raw_decode(source.split('window.DESERT_DATA=')[1])[0]['counties']
assert {p['c'] for p in points} <= {c['n'] for c in counties}
def summary(pts):
    return [len(pts),sum(p['size'] for p in pts)]
def counts(pts):
    return summary(pts)+[v for r in (2,5,10,15) for v in summary([p for p in pts if p['km']<=r])]
with (out/'counties.csv').open('w') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['County']+[n+' '+r for r in ['total','within 2km','within 5km','within 10km','within 15km'] for n in ('Schools','LC1 pupils')])
    for c in sorted({p['c'] for p in points}):
        w.writerow([c]+counts([p for p in points if p['c']==c]))
    w.writerow(['Ireland']+counts(points))
print(counts(points))
(out/'map.json').write_text(json.dumps(dict(points=points,counties=counties,pairs=pairs),separators=(',',':')))
Path('components/research/subjects.json').write_text(json.dumps({n:[r[1] for r in rows] for n,rows in series.items()},indent=2)+'\n')
for mode,ink in [('light','#191919'),('dark','#fafafa')]:
    drawing=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="1200" viewBox="-12 0 1024 1280">']
    for county in counties:
        drawing.append(f'<path d="{county["d"]}" fill="{ink}" fill-opacity=".034" stroke="{ink}" stroke-opacity=".44" stroke-width="1.6"/>')
    for p in sorted(points,key=lambda a:a['km']):
        far=p['km']>5
        fill=('#2370cd' if mode=='light' else '#6aabf1') if far else ink
        drawing.append(f'<circle cx="{p["x"]}" cy="{p["y"]}" r="{7 if far else 4.4}" fill="{fill}"/>')
    (out/f'cover-{mode}.svg').write_text(''.join(drawing)+'</svg>')
