"""Regression checks for the reviewed-paper visibility repair."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from reviewed_answer_flags import JC_MANIFEST, MANIFEST, ROOT, load_reviewed, rebuild, reviewed_answer


class ReviewedAnswerFlagsTest(unittest.TestCase):
    def test_exact_reviewed_index_and_idempotence(self):
        reviewed = load_reviewed()
        self.assertEqual(len(load_reviewed(manifest=MANIFEST)), 22)
        jc = json.loads(JC_MANIFEST.read_text())['papers']
        self.assertEqual(len(reviewed), 22 + len(jc))
        self.assertTrue(all(r['subjectId'].startswith('jc-') and r['delivery'] == 'storage' for r in jc))
        text = (ROOT / 'paperTrailData.ts').read_text()
        self.assertEqual(rebuild(text, reviewed), (text, 0))

    def test_only_reviewed_paper_changes_and_deferred_stays_distinct(self):
        reviewed = load_reviewed()
        row = next(r for r in reviewed.values() if r['subjectId'] == 'physics')
        exact = {'doc': {'f': row['fileid']}, 'scheme': {'f': row['schemeFileid']}}
        june = copy.deepcopy(exact)
        june['doc']['f'] = row['fileid'].replace('-deferred', '')
        entry = {'year': row['year'], 'level': row['level'], 'lang': row['lang'], 'papers': [june, exact]}
        key = ('physics', row['year'], row['level'], row['lang'], row['fileid'])
        text = '\n  "physics": [\n    ' + json.dumps(entry) + '\n  ],'
        changed, count = rebuild(text, {key: row})
        expected = copy.deepcopy(entry)
        expected['papers'][1]['answers'] = 1
        self.assertEqual(count, 1)
        self.assertEqual(changed, '\n  "physics": [\n    ' + json.dumps(expected) + '\n  ],')
        self.assertEqual(rebuild(changed, {key: row}), (changed, 0))
        exact['scheme']['f'] = 'another-paper.pdf'
        with self.assertRaisesRegex(ValueError, 'scheme pairing'):
            reviewed_answer(reviewed, 'physics', row['year'], row['level'], row['lang'], exact)

    def test_source_change_and_missing_index_fail_closed(self):
        reviewed = load_reviewed()
        row = next(iter(reviewed.values()))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = Path(str(row['year'])) / (row['fileid'] + '.json')
            for base in ['scripts/paper-trail/answers', 'public/paper-answers']:
                path = root / base / relative
                path.parent.mkdir(parents=True)
                path.write_bytes((ROOT / base / relative).read_bytes() + b' ')
            manifest = root / 'manifest.json'
            manifest.write_text(json.dumps({'papers': [row]}))
            with self.assertRaisesRegex(ValueError, 'bytes changed'):
                load_reviewed(root, manifest)
        with self.assertRaisesRegex(ValueError, 'block missing'):
            rebuild('', reviewed)


if __name__ == '__main__':
    unittest.main()
