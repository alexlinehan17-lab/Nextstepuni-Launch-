import { execFileSync } from 'node:child_process';
import { describe, expect, it } from 'vitest';

describe('LCVP contents pages do not become question content', () => {
  it('reads the actual 2010 work-shadowing task after hyphenated page ranges', () => {
    // Frozen original PDF blocks allow this regression to run without the large
    // ignored PDF corpus or PyMuPDF on CI. Only extraction is stubbed; the real
    // section/question/part walker and leaf selection run unchanged.
    const output = execFileSync('python3', ['-c', `
import json, sys, types
sys.modules['pymupdf'] = types.ModuleType('pymupdf')
sys.modules['fitz'] = sys.modules['pymupdf']
sys.path.insert(0, 'scripts/markbank/authoring')
import paper_census as pc
fixture = json.load(open('scripts/markbank/serving-audit/release-union/decisions-20261201/lcvp-2010-reader-blocks.json'))
pc.PP._blocks = lambda path: iter(fixture['blocks'])
parts, texts, _, _, _ = pc.census_lcvp('lcvp', 2010, 'cl', files=['frozen-original'])
print(json.dumps({'leaves': len(pc.leaves_of(parts)), 'workShadowing': texts[('C', 6, 'd', None)],
  'communicationParts': [texts[('C', 4, 'd', roman)] for roman in ['i', 'ii']],
  'inventedSubparts': [list(k) for k in parts if k[:3] == ('C', 6, 'd') and k[3] is not None]}))
`], { encoding: 'utf8' });
    const result = JSON.parse(output);
    expect(result.leaves).toBe(40);
    expect(result.workShadowing).toBe('Describe four difficulties that a student may experience during his/her work shadowing or work experience. 1 2');
    expect(result.workShadowing).not.toContain('communicat');
    expect(result.inventedSubparts).toEqual([]);
    expect(result.communicationParts[0]).toContain('good communicator');
    expect(result.communicationParts[1]).toContain('improving your communication skills');
  });
});
