import { createHash } from 'node:crypto';
import { mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { describe, expect, it } from 'vitest';
import { mountClassicalFixture } from './helpers/classicalFixture';
import { sourceMaterialRegionsFault } from '../scripts/markbank/sourceMaterialRegions.mjs';

const source = { pages: [4, 5], regions: [{ p: 4, r: [0.1, 0.6, 0.9, 0.95] }] };

describe('official source crop coordinates', () => {
  it('rejects the historical 2026 Ordinary Q11(b) blank-reader crop and accepts its reviewed endpoints', () => {
    // Scheme PDF11 quality guidance; independently reconstructed from the PDF
    // in the Classical515 crop-endpoint receipt (d537e28a, 3 December 2026).
    const material = { pages: [11], regions: [{ p: 11, r: [0.087348, 0.717408, 0.828126, 0.200732] }] };
    expect(sourceMaterialRegionsFault(material)).toMatch(/positive width and height/);
    material.regions[0].r = [0.087348, 0.717408, 0.915474, 0.91814];
    expect(sourceMaterialRegionsFault(material)).toBeNull();
  });

  it.each([
    undefined, {}, { regions: [] }, source,
    { pages: [4], regions: [[0, 0, 1, 1]] },
    { pages: [4, 5], regions: [[0.1, 0.2, 0.9, 0.8]] },
    { pages: [4], regions: [{ p: 4, r: [0.1, 0.2, 0.9, 0.3] }, { p: 4, r: [0.1, 0.5, 0.9, 0.8] }] },
    ...[0, 90, 180, 270].map(rotate => ({ pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1], rotate }] })),
  ])('retains supported full-page, positional and page-tagged source shapes: %j', candidate => {
    const before = structuredClone(candidate);
    expect(sourceMaterialRegionsFault(candidate)).toBeNull();
    expect(candidate).toEqual(before);
  });

  it.each([
    [0.1, 0.6, 0.8, 0.35], // x/y/width/height is not the endpoint contract.
    [0.3, 0.2, 0.3, 0.8], [0.1, 0.6, 0.9, 0.6],
    [0.8, 0.2, 0.1, 0.9], [0.1, 0.9, 0.8, 0.2],
    [-0.1, 0, 1, 1], [0, 0, 1.01, 1], [0, NaN, 1, 1],
    [0, 0, Infinity, 1], [0, 0, '1', 1], [0, 0, true, 1],
    [0, 0, 1], [0, 0, 1, 1, 1],
  ])('rejects invalid endpoints in both supported encodings: %j', (...rect) => {
    expect(sourceMaterialRegionsFault({ pages: [4], regions: [rect] })).toMatch(/coordinates|positive width and height/);
    expect(sourceMaterialRegionsFault({ pages: [4], regions: [{ p: 4, r: rect }] })).toMatch(/coordinates|positive width and height/);
  });

  it.each([
    { regions: '0,0,1,1' }, { regions: null },
    { pages: [], regions: [[0, 0, 1, 1]] },
    { pages: [0], regions: [[0, 0, 1, 1]] },
    { pages: [4], regions: [{ p: 5, r: [0, 0, 1, 1] }] },
    { pages: [4], regions: [{ p: '4', r: [0, 0, 1, 1] }] },
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1], rotate: 45 }] },
    { pages: [4], regions: [null] },
    { pages: [4], regions: [[0, 0, 1, 1], [0, 0, 1, 1]] },
    { pages: [4, 5], regions: [[0, 0, 1, 1], { p: 5, r: [0, 0, 1, 1] }] },
    { pages: [4, 5], regions: [{ p: 4, r: [0, 0, 1, 1] }, [0, 0, 1, 1]] },
  ])('rejects source shapes whose crops would be ignored or misbound: %j', candidate => {
    expect(sourceMaterialRegionsFault(candidate, 'additionalSourceMaterials[0]')).toMatch(/^additionalSourceMaterials\[0\]\./);
  });

  it.each(['sourceMaterial', 'additionalSourceMaterials', 'solution'])('stops compilation before writing any deck for invalid %s geometry', field => {
    const files = ['higher.ts', 'ordinary.ts'].map(name => `components/MarkBank/cards/classical-studies/${name}`);
    files.push('components/MarkBank/cards/sizes.json');
    const hashes = () => files.map(file => createHash('sha256').update(readFileSync(file)).digest('hex'));
    const before = hashes();
    const directory = mkdtempSync(join(tmpdir(), 'source-regions-test-'));
    try {
      mountClassicalFixture(resolve(__dirname, '..'), directory);
      const badSource = { ...source, regions: [{ p: 4, r: [0.1, 0.6, 0.8, 0.35] }] };
      const card = { id: 'invalid-source-regions-fixture', subjectId: 'classical-studies', year: 2023, level: 'ordinary',
        ...(field === 'solution' ? { rubric: { solution: badSource } }
          : field === 'additionalSourceMaterials' ? { additionalSourceMaterials: [badSource] }
          : { sourceMaterial: badSource }) };
      const input = join(directory, 'input.json');
      writeFileSync(input, JSON.stringify([card]));
      const result = spawnSync(process.execPath, ['scripts/markbank/build-deck.mjs', input], { cwd: directory, encoding: 'utf8' });
      expect(result.status).not.toBe(0);
      expect(result.stderr).toMatch(/invalid-source-regions-fixture: .*regions\[0\].*positive width and height/);
      expect(result.stderr).not.toContain('DROPPED');
      expect(readdirSync(join(directory, 'components/MarkBank/cards/classical-studies'))).toEqual([]);
      expect(readFileSync(join(directory, 'components/MarkBank/cards/sizes.json'))).toEqual(readFileSync('components/MarkBank/cards/sizes.json'));
      expect(hashes()).toEqual(before);
    } finally {
      rmSync(directory, { recursive: true, force: true });
    }
  });
});
