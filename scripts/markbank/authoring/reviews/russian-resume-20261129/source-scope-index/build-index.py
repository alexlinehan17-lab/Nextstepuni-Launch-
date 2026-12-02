"""Index saved archive and existing Russian reading evidence; no new reading claim."""
from pathlib import Path
from datetime import datetime, timezone
import ast, hashlib, json
import fitz

plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
app = Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
out = Path(__file__).resolve().parent
archive = plans/'sources-tools/sec-archive-manifest-20260831.jsonl'
rows = [json.loads(line) for line in archive.open()]
rows = [row for row in rows if row.get('subjectName') == 'Russian']
labels = {'Higher Level (EV)':'hl','Higher Level (BV)':'hl',
          'Ordinary Level (EV)':'ol','Ordinary Level (BV)':'ol'}
written = [row for row in rows if row['view']=='exampapers' and row['label'] in labels]
assert len(written) == 33
assert len({(row['year'],labels[row['label']]) for row in written}) == 33
review = app/'scripts/markbank/authoring/reviews'
sittings = []
for row in written:
    year, short = int(row['year']), labels[row['label']]
    level = {'hl':'Higher','ol':'Ordinary'}[short]
    aural = [r for r in rows if r['year']==row['year'] and r['view']=='exampapers'
             and r['label'] in [f'Aural Paper / {level} Level (EV)',f'Aural Paper / {level} Level (BV)']]
    schemes = [r for r in rows if r['year']==row['year'] and r['view']=='markingschemes'
               and r['label']==f'{level} Level (EV)']
    assert len(aural)==len(schemes)==1, (year,short)
    reading = review/f'russian-resume-20261129/{year}-{short}-reading.json'
    release = review/f'russian-{year}-{short}-release-20261119/validation.json'
    record = json.loads(reading.read_text()) if reading.exists() else None
    validation = json.loads(release.read_text()) if release.exists() else None
    source_metadata = record.get('sources') if record else None
    source_hash_evidence = str(reading.relative_to(app)) if source_metadata else None
    if record and not source_metadata:
        reader = app/f'scripts/markbank/authoring/ru_review_{year}_{short}.py'
        literals = {}
        for node in ast.parse(reader.read_text()).body:
            if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
                if node.targets[0].id in ('METADATA','FILES'):
                    literals[node.targets[0].id] = ast.literal_eval(node.value)
        if 'METADATA' in literals:
            source_metadata = literals['METADATA']
        else:
            source_metadata = {k:{'sha256':v[1]} for k,v in literals['FILES'].items()}
        source_hash_evidence = str(reader.relative_to(app))
    sources = []
    for kind, relative, entry, page_key in [
        ('paper',f'papers/{year}-{short}-000-paper.pdf',row,'paperPagesInspected'),
        ('aural',f'papers/{year}-{short}-A00-paper.pdf',aural[0],'auralPagesInspected'),
        ('scheme',f'schemes/{year}-{short}.pdf',schemes[0],'schemePagesInspected'),
    ]:
        path = app/'examiner-reports/russian'/relative
        raw = path.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        with fitz.open(path) as pdf:
            pages = len(pdf)
        if record:
            assert source_metadata[kind]['sha256']==sha, path
            if 'pages' in source_metadata[kind]:
                assert source_metadata[kind]['pages']==pages, path
            assert record[page_key]==list(range(1,pages+1)), reading
        sources.append({'kind':kind,'archiveRow':entry,'localPath':str(path.relative_to(app)),
                        'sha256':sha,'pages':pages,'matchesNov29RecordedPageRead':bool(record),
                        'sourceHashEvidence':source_hash_evidence})
    if record:
        assert sum(record['countsBySection'].values())==record['totalAsks']
        count = record['totalAsks']
        kind = 'Original-paper reading record, 29 November'
    elif validation:
        count = validation['asksCarded']
        kind = 'Earlier release validation; independent reading proof must be followed separately'
    else:
        count, kind = None, 'Earlier evidence pointer not found by this index'
    sittings.append({'year':year,'level':short,'sources':sources,'recordedAsks':count,
                     'countEvidenceKind':kind,
                     'readingRecord':str(reading.relative_to(app)) if record else None,
                     'releaseValidation':str(release.relative_to(app)) if validation else None})
result = {'createdAt':datetime.now(timezone.utc).isoformat(),
          'archivePath':str(archive.relative_to(plans)),
          'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
          'archiveDate':'2026-08-31','sittings':sittings,'sittingCount':len(sittings),
          'savedPdfFilesHashed':sum(len(s['sources']) for s in sittings),
          'nov29ReadingRecordsLinked':sum(bool(s['readingRecord']) for s in sittings),
          'earlierValidationRecordsLinked':sum(not s['readingRecord'] and bool(s['releaseValidation']) for s in sittings),
          'sumOfDocumentedCounts':sum(s['recordedAsks'] or 0 for s in sittings),
          'missingCountPointers':[{'year':s['year'],'level':s['level']} for s in sittings if s['recordedAsks'] is None],
          '2020ArchiveObservation':'Higher bilingual written and aural papers, and an English Higher scheme. No Ordinary entry in this saved listing.',
          'deferredObservation':'No Russian deferred entry in this saved listing; this is not a fresh archive check or a claim of non-publication.',
          'applicationChanged':False,'freshSourceReading':False,'wholeSubjectCompletion':False,
          'nextAuditWork':'Follow the earlier sixteen sittings to their independent original-paper reading evidence before extending the existing 560-ask task checker to all 1496 asks. This index does not make those sixteen new reading records.'}
(out/'scope.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(out/'README.md').write_text('This is an evidence index, not a new source reading or a completion claim. The saved SEC listing identifies 33 English/bilingual Russian sittings, with 99 written-paper, aural-paper and scheme PDFs available locally. All local files were hashed and their page counts read. The seventeen 29 November reading records have complete recorded page ranges; thirteen pin the hashes inside those records, while four use their separately pinned source readers, explicitly identified in the index. Earlier release-validation pointers are indexed separately and must be followed to the original independent reading evidence before the task checker is widened. The initial assumption that every reading record embeds its source hashes failed; that helper failure and the initial script are retained.\n\nThe 2020 entry is Higher, not Ordinary: bilingual written and aural papers and an English Higher scheme. The saved listing contains no 2020 Ordinary or Russian deferred entry; no live SEC request was made.\n')
print(json.dumps({k:result[k] for k in ['sittingCount','savedPdfFilesHashed','nov29ReadingRecordsLinked','earlierValidationRecordsLinked','sumOfDocumentedCounts','missingCountPointers']}))
