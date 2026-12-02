import { describe, expect, it } from 'vitest';
import { sourceBindingRegions } from '../scripts/markbank/sourceBindingRegions.mjs';

describe('inspected source binding regions', () => {
  it('preserves existing whole-page bindings and forwards exact inspected crops', () => {
    expect(sourceBindingRegions([4], 'legacy')).toEqual({});
    expect(sourceBindingRegions({ pages: [4] }, 'whole-page')).toEqual({});
    const binding = { pages: [4], regions: [{ p: 4, r: [0.1, 0.2, 0.9, 0.8], rotate: 90 }] };
    const result = sourceBindingRegions(binding, 'reviewed');
    expect(result).toEqual({ regions: binding.regions });
    expect(result.regions).not.toBe(binding.regions);
    expect(sourceBindingRegions({ ...binding, displayInline: true }, 'inline')).toEqual({ regions: binding.regions, displayInline: true });
    expect(sourceBindingRegions({ ...binding, transcripts: { 4: 'Root hair\nRed blood cell' } }, 'reviewed-text'))
      .toEqual({ regions: binding.regions, transcripts: { 4: 'Root hair\nRed blood cell' } });
    const reading = { ...binding, displayInline: true, transcripts: { 4: 'A primary standard solution.' },
      transcriptInitiallyOpen: true, transcriptUnderlines: { 4: ['primary standard'] } };
    const { pages: _pages, ...expected } = reading;
    expect(sourceBindingRegions(reading, 'readable-original')).toEqual(expected);
  });
  it.each([
    { pages: [4], regions: [] },
    { pages: [4], displayInline: true },
    { pages: [4], transcripts: { 4: 'Unbounded text' } },
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1] }], transcriptInitiallyOpen: true },
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1] }], transcripts: { 4: 'Own text' }, transcriptUnderlines: { 4: ['Absent text'] } },
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1] }], transcripts: { 4: 'term and term' }, transcriptUnderlines: { 4: ['term'] } },
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1] }], transcripts: { 4: 'primary standard' }, transcriptUnderlines: { 4: ['primary', 'primary standard'] } },
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1] }], transcripts: { 5: 'Wrong page' } },
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1] }], transcripts: { 4: ' ' } },
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1] }], displayInline: 'true' },
    { pages: [4], regions: [{ p: 5, r: [0, 0, 1, 1] }] },
    { pages: [4, 5], regions: [{ p: 4, r: [0, 0, 1, 1] }] },
    { pages: [0], regions: [{ p: 0, r: [0, 0, 1, 1] }] },
    { pages: [4, 4], regions: [{ p: 4, r: [0, 0, 1, 1] }] },
    ...[[0, 0, 2, 1], [0.5, 0, 0.5, 1], [0, 1, 1, 0], [0, 0, NaN, 1], [0, 0, 1]].map(r => ({ pages: [4], regions: [{ p: 4, r }] })),
    { pages: [4], regions: [{ p: 4, r: [0, 0, 1, 1], rotate: 45 }] },
  ])('rejects invalid or incomplete routes: %j', binding => {
    expect(() => sourceBindingRegions(binding, 'broken-card')).toThrow('broken-card: invalid inspected source-binding regions');
  });
});
