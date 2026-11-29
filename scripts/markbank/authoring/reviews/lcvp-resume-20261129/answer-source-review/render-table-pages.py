from pathlib import Path
import hashlib,json,fitz
P=Path(__file__).resolve().parent
manifest=json.loads((P.parent/'ledger-source-census/original-pdf-hashes.json').read_text())
records=json.loads((P/'table-pair-text-check.json').read_text())
seen=set()
for row in records:
    rel=row['scheme']['path']
    source=Path(manifest[rel]['verifiedLocalPath'])
    assert hashlib.sha256(source.read_bytes()).hexdigest()==row['scheme']['sha256']
    for number in row['pages']:
        key=(rel,number)
        if key in seen:continue
        seen.add(key)
        with fitz.open(source) as doc:
            page=doc[number-1]
            name=f"{row['cardId']}-scheme-{number}"
            page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(P/(name+'.png'))
            (P/(name+'.txt')).write_text(page.get_text())
        print(name)
