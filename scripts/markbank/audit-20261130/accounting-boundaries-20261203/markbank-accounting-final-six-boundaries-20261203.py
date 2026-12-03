import json, hashlib, fitz
from pathlib import Path
root=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/accounting-priced-20261203')
repo=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Audit-Fixes-20261130')
inventory=json.loads((root/'own-boundary-page-inventory-20261203.json').read_text())
specs={
 '2023-hl-deferred-q9a':('acc-2023-hl-deferred-q9(a)',[
  ('2023-hl-deferred-paper-20','common-context-and-own-a',[53,56,550,635]),
  ('2023-hl-deferred-scheme-19','own-a',[52,67,536,566])]),
 '2024-hl-q5b':('acc-2024-hl-q5(b)',[
  ('2024-hl-paper-12','common-context',[55,99,560,790]),
  ('2024-hl-paper-13','additional-given-stock-turnover',[202,90,470,106]),
  ('2024-hl-paper-13','own-b',[48,207,546,277]),
  ('2024-hl-scheme-19','own-b',[68,52,533,706]),
  ('2024-hl-scheme-20','own-b-continuation',[68,62,534,758])]),
 '2024-hl-q8bii':('acc-2024-hl-q8(b)(ii)',[
  ('2024-hl-paper-18','common-context',[69,492,546,661]),
  ('2024-hl-paper-18','additional-given-method',[372,680,484,697]),
  ('2024-hl-paper-18','own-bii',[99,709,420,726]),
  ('2024-hl-scheme-30','own-bii',[55,448,460,571]),
  ('2024-hl-scheme-29','associated-unpriced-purchases',[117,548,397,692]),
  ('2024-hl-scheme-30','associated-unpriced-sales',[87,62,516,234])]),
 '2024-ol-q6b':('acc-2024-ol-q6(b)',[
  ('2024-ol-paper-12','common-context',[52,55,543,740]),
  ('2024-ol-paper-13','own-b',[61,111,543,276]),
  ('2024-ol-scheme-14','own-b',[74,237,518,604])]),
 '2026-hl-q5b':('acc-2026-hl-q5(b)',[
  ('2026-hl-paper-12','common-context',[43,99,548,774]),
  ('2026-hl-paper-13','additional-given-credit-terms-first-line',[189.6,86,528,101.5]),
  ('2026-hl-paper-13','additional-given-credit-terms-second-line',[101,101.6,210,117]),
  ('2026-hl-paper-13','own-b',[43,217,528,262]),
  ('2026-hl-scheme-18','own-b',[68,48,536,757]),
  ('2026-hl-scheme-19','own-b-continuation',[68,48,539,549])]),
 '2026-hl-q8d':('acc-2026-hl-q8(d)',[
  ('2026-hl-paper-18','common-context',[69,101,557,603]),
  ('2026-hl-paper-19','additional-service-transfer-basis-first-line',[174,137,534,152]),
  ('2026-hl-paper-19','additional-service-transfer-basis-second-line',[129,152,259,168]),
  ('2026-hl-paper-19','own-d',[69,239,310,257]),
  ('2026-hl-scheme-30','own-d',[48,195,520,380])]),
}
for name,(id,regions) in specs.items():
 items=[]
 for key,kind,coords in regions:
  v=inventory[key];pdf=repo/v['source'];assert hashlib.sha256(pdf.read_bytes()).hexdigest()==v['pdfSha256']
  doc=fitz.open(pdf);page=doc[v['page']-1];rect=fitz.Rect(coords)
  assert 0<=rect.x0<rect.x1<=page.rect.width and 0<=rect.y0<rect.y1<=page.rect.height
  p=root/'candidate-crops'/f'{key}-{kind}.png';assert not p.exists(),str(p)
  page.get_pixmap(matrix=fitz.Matrix(2,2),clip=rect).save(p)
  (p.with_suffix('.txt')).write_text(page.get_textbox(rect))
  items.append({'id':id,'kind':kind,'source':v['source'],'page':v['page'],'pdfSha256':v['pdfSha256'],'rect':coords,'region':{'p':v['page'],'r':[round(coords[0]/page.rect.width,8),round(coords[1]/page.rect.height,8),round(coords[2]/page.rect.width,8),round(coords[3]/page.rect.height,8)]},'crop':str(p),'imageSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'actualView':False})
 (root/f'{name}-boundary-candidates-20261203.json').write_text(json.dumps(items,indent=2)+'\n')
 print(name,len(items))
