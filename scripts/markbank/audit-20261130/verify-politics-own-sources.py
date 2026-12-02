"""Replay the five reviewed Politics corrections against their original PDFs."""
import hashlib
import json
import unicodedata
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
PROOF = json.loads((ROOT / 'scripts/markbank/audit-20261130/politics-own-questions-20261202.json').read_text())
REPAIRS = json.loads((ROOT / 'components/MarkBank/cards/politics-and-society/ownQuestions.json').read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normal(text):
    # Inspected PDF font mappings: the rendered print says "ti"/"tt", while
    # its text layer emits Ɵ/Ʃ. NFKC expands the printed fl ligature.
    return ' '.join(unicodedata.normalize('NFKC', text).replace('Ɵ', 'ti').replace('Ʃ', 'tt').split())


assert sha(ROOT / 'components/MarkBank/cards/politics-and-society/authored.json') == PROOF['authoredInputSha256']
assert set(REPAIRS) == set(PROOF['scope'])
assert len(PROOF['publishedOriginals']['records']) == 10
assert all(record['matchesOriginal'] and record['status'] == 200 for record in PROOF['publishedOriginals']['records'])
records = {record['name']: record for record in PROOF['ownCrops']['records']}
assert len(records) == 23 and all(record['actuallyViewed'] for record in records.values())
for record in records.values():
    source = Path(record['source'])
    local = ROOT / 'paper-trail-corpus' / record['kind'] / str(record['year']) / source.name
    assert sha(local) == record['sourceSha256'], record['name']
    with fitz.open(local) as document:
        page = document[record['page'] - 1]
        bounds = fitz.Rect(record['points'])
        assert page.rect.contains(bounds)
        # Native PDF text coordinates differ from the displayed viewport on
        # the rotated 2020 essay grids. Never silently compare another region.
        text = page.get_text(clip=bounds * page.derotation_matrix)
        assert text == record['text'], record['name']
        assert record['region'] == [bounds.x0 / page.rect.width, bounds.y0 / page.rect.height,
                                    bounds.x1 / page.rect.width, bounds.y1 / page.rect.height]

for card_id, repair in REPAIRS.items():
    year = int(card_id.split('-')[1])
    assert normal(repair['questionText']) == normal(repair['before']['questionText'])
    extracted = normal(records[f'{year}-question']['text'])
    # The 2026 quote is a later PDF drawing element even though it is printed
    # above its byline. Match each reviewed paragraph without reordering print.
    pieces = repair['questionText'].splitlines() if year == 2026 else [repair['questionText']]
    assert all(normal(piece) in extracted for piece in pieces if piece.strip()), card_id
    for source in [repair['sourceMaterial'], repair['schemeSource'], *repair['additionalSourceMaterials']]:
        assert source['pages'] == list(dict.fromkeys(region['p'] for region in source['regions']))
        for region in source['regions']:
            assert any(record['year'] == year and record['page'] == region['p']
                       and record['region'] == region['r']
                       and (record['kind'] == 'markingschemes') == (source['documentKind'] == 'scheme')
                       for record in records.values()), (card_id, region)

census = REPAIRS['politics-2018-ol-q1-e-i']
assert census['schemeGuidance'] == ['Top two non-Irish nationalities\nBoth non-Irish nationalities must be named 1M']
assert census['answerFromPaper']['text'] == 'Polish and UK.'
assert '(e) (ii)' not in records['2018-scheme']['text']
assert '15 x 5 marks' in records['2018-section-bonus']['text']
assert '3 additional marks' in records['2018-section-bonus']['text']

# The labelled reading copy retains the complete paragraphs and quotations.
# Chart values rasterised in the originals are separately pinned by the
# actually inspected graphic and its image hash; no inferred grey-bar values.
source = REPAIRS['politics-2021-hl-q2-e']['additionalSourceMaterials'][0]
transcript = source['transcripts']['8']
assert normal(transcript.split('\n\nQ.')[0]) in normal(records['2021-document-a']['text'])
assert transcript.count('Trust ') == 13  # legend plus the twelve original bars
assert 'News organisations: Trust 59%; Don’t trust 18%.' in transcript
assert 'The national government: Trust 59%; Don’t trust 23%.' in transcript
source = REPAIRS['politics-2024-ol-q3-e']['additionalSourceMaterials'][0]
paragraphs = source['transcripts']['10'].split('\n\n')
assert len(paragraphs) == 12
for paragraph in [paragraphs[0], *paragraphs[2:]]:
    assert normal(paragraph.removeprefix('• ')) in normal(records['2024-document-a']['text']), paragraph[:60]
assert source['pages'] == [10]
assert REPAIRS['politics-2021-hl-q2-e']['additionalSourceMaterials'][0]['pages'] == [8]
print('PASS: 10 original PDFs; 23 exact own regions; five unchanged question word sequences; complete reading copies; both-name census condition; applicable shared rules.')
