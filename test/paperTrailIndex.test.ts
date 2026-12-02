/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail index integrity — guards the generated paperTrailData.ts the
 * same way syllabusSourceOfTruth guards curriculum overlays. Shape-based, not
 * count-based, so it passes on a partial harvest and keeps passing on the
 * full corpus; anything count-sensitive (e.g. "JC subjects exist") lives in
 * jcToolVisibility.test.ts instead.
 */

import { existsSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { describe, it, expect } from 'vitest';
import { CURRICULUM } from '../curriculum';
import {
  PAPER_TRAIL_GAPS,
  PAPER_TRAIL_INDEX,
  PAPER_TRAIL_SUBJECTS,
} from '../paperTrailData';

const VALID_LEVELS = new Set(['higher', 'ordinary', 'foundation', 'common']);
const VALID_CYCLES = new Set(['lc', 'jc', 'lca']);
const subjectIds = new Set(PAPER_TRAIL_SUBJECTS.map(s => s.id));
const curriculumIds = new Set(CURRICULUM.map(s => s.id));

describe('Paper Trail subject registry', () => {
  it('subject ids are unique, kebab-case, and cycle-prefixed correctly', () => {
    expect(subjectIds.size).toBe(PAPER_TRAIL_SUBJECTS.length);
    for (const s of PAPER_TRAIL_SUBJECTS) {
      expect(s.id, s.id).toMatch(/^[a-z0-9-]+$/);
      expect(VALID_CYCLES.has(s.cycle), `${s.id} cycle`).toBe(true);
      if (s.cycle === 'jc') expect(s.id, `${s.id} should be jc- prefixed`).toMatch(/^jc-/);
      if (s.cycle === 'lca') expect(s.id, `${s.id} should be lca- prefixed`).toMatch(/^lca-/);
      if (s.cycle === 'lc') expect(s.id).not.toMatch(/^(jc|lca)-/);
    }
  });

  it('declared levels are valid and non-empty', () => {
    for (const s of PAPER_TRAIL_SUBJECTS) {
      expect(s.levels.length, `${s.id} levels`).toBeGreaterThan(0);
      s.levels.forEach(lv => expect(VALID_LEVELS.has(lv), `${s.id}: ${lv}`).toBe(true));
    }
  });

  it('curriculumId links point at real curriculum subjects', () => {
    for (const s of PAPER_TRAIL_SUBJECTS) {
      if (s.curriculumId) {
        expect(curriculumIds.has(s.curriculumId), `${s.id} → ${s.curriculumId}`).toBe(true);
      }
    }
  });

  it('curriculumId links stay inside the paper subject programme', () => {
    for (const subject of PAPER_TRAIL_SUBJECTS) {
      if (!subject.curriculumId) continue;
      if (subject.cycle === 'lc') {
        expect(subject.curriculumId, `${subject.id} must not resolve to another programme`).not.toMatch(/^(jc|lca)-/);
      } else if (subject.cycle === 'jc') {
        expect(subject.curriculumId, `${subject.id} must resolve to Junior Cycle`).toMatch(/^jc-/);
      }
    }
  });
});

describe('Paper Trail index entries', () => {
  it('pairs the three mislabeled EV Irish schemes with all eight IV paper components', () => {
    const expected: Array<[number,string,string,number,number]> = [
      [2010,'higher','LC001ALP000EV.pdf',262014,3],
      [2010,'ordinary','LC001GLP000EV.pdf',144804,3],
      [2011,'foundation','LC001BLP000EV.pdf',338784,2],
    ];
    for(const [year,level,file,bytes,count] of expected) {
      const entry=PAPER_TRAIL_INDEX.irish.find(e=>e.year===year && e.level===level && e.lang==='iv')!;
      expect(entry.papers).toHaveLength(count);
      for(const paper of entry.papers) {
        expect(paper.doc.f).toMatch(/IV\.pdf$/);
        expect(paper.scheme).toEqual({f:file,b:bytes});
        // These recovered schemes now have individually reviewed hosted maps;
        // the pinned source/identity check below guards their answer controls.
        expect(paper.answers).toBe(1);
      }
    }
    // Every 2010-2026 component has its scheme; the 1995-2009 archive is outside the entitled corpus.
    expect(PAPER_TRAIL_INDEX.irish.filter(e=>e.year>=2010).flatMap(e=>e.papers).filter(p=>!p.scheme)).toEqual([]);
  });

  it('exposes only the exact reviewed answer maps, including distinct deferred Physics papers', () => {
    const manifest = JSON.parse(readFileSync('scripts/paper-trail/reviewed-answer-flags-20261202.json', 'utf8')) as {
      papers: Array<{ subjectId: string; year: number; level: string; lang: string; fileid: string;
        schemeFileid: string; mapSha256: string; questionEntries: number }>;
    };
    expect(manifest.papers).toHaveLength(22);
    const identities = new Set<string>();
    for (const row of manifest.papers) {
      const identity = `${row.subjectId}/${row.year}/${row.level}/${row.lang}/${row.fileid}`;
      expect(identities.has(identity), identity).toBe(false);
      identities.add(identity);
      const matches = PAPER_TRAIL_INDEX[row.subjectId]
        .filter(entry => entry.year === row.year && entry.level === row.level && entry.lang === row.lang)
        .flatMap(entry => entry.papers).filter(paper => paper.doc.f === row.fileid);
      expect(matches, identity).toHaveLength(1);
      expect(matches[0].answers, identity).toBe(1);
      expect(matches[0].scheme?.f, identity).toBe(row.schemeFileid);
      const local = readFileSync(`scripts/paper-trail/answers/${row.year}/${row.fileid}.json`);
      expect(createHash('sha256').update(local).digest('hex'), identity).toBe(row.mapSha256);
      expect(readFileSync(`public/paper-answers/${row.year}/${row.fileid}.json`).equals(local), identity).toBe(true);
      const map = JSON.parse(local.toString());
      expect(map.paperFileid, identity).toBe(row.fileid);
      expect(map.schemeFileid, identity).toBe(row.schemeFileid);
      expect(map.q, identity).toHaveLength(row.questionEntries);
      expect(map.fallback, identity).toBeFalsy();
      expect(map.paperOnly, identity).toBeFalsy();
    }
  });

  it('indexes the complete 2026 Geography paper and companion set', () => {
    const entries = PAPER_TRAIL_INDEX.geography.filter(entry =>
      entry.year === 2026 && entry.lang === 'ev');
    const byLevel = new Map(entries.map(entry => [entry.level, entry]));

    expect(byLevel.get('higher')?.papers.map(paper => [
      paper.label, paper.doc.f, paper.scheme?.f,
    ])).toEqual([
      ['Part 1', 'LC005ALP042EV.pdf', 'LC005ALP000EV.pdf'],
      ['Part 2', 'LC005ALP043EV.pdf', 'LC005ALP000EV.pdf'],
    ]);
    expect(byLevel.get('ordinary')?.papers.map(paper => [
      paper.label, paper.doc.f, paper.scheme?.f,
    ])).toEqual([
      ['Part 1', 'LC005GLP042EV.pdf', 'LC005GLP000EV.pdf'],
      ['Part 2', 'LC005GLP043EV.pdf', 'LC005GLP000EV.pdf'],
    ]);
    expect(byLevel.get('common')?.papers.map(paper => [
      paper.label, paper.doc.f,
    ])).toEqual([
      ['Source Paper', 'LC005CLPC00EV.pdf'],
      ['Map', 'LC005CLP003EV.pdf'],
      ['Picture/Illustration', 'LC005CLP004EV.jpg'],
    ]);
  });

  it('every index key is a registered subject, and vice versa', () => {
    for (const id of Object.keys(PAPER_TRAIL_INDEX)) {
      expect(subjectIds.has(id), `index key ${id}`).toBe(true);
    }
    for (const s of PAPER_TRAIL_SUBJECTS) {
      const entries = PAPER_TRAIL_INDEX[s.id];
      expect(entries, `registry subject ${s.id} has index entries`).toBeTruthy();
      expect(entries.length, `${s.id} entry count`).toBeGreaterThan(0);
    }
  });

  it('entries are well-formed: sane years, declared levels, valid docs', () => {
    for (const [id, entries] of Object.entries(PAPER_TRAIL_INDEX)) {
      const subj = PAPER_TRAIL_SUBJECTS.find(s => s.id === id)!;
      for (const e of entries) {
        // The SEC archive's year list starts in 1995. Only official sample
        // papers (for a specification not yet examined) sit past the latest
        // sitting, under the specification's first examination year.
        expect(e.year, `${id} year`).toBeGreaterThanOrEqual(1995);
        const sampleOnly = e.papers.every(p => p.sitting === 'sample');
        expect(e.year, `${id} year`).toBeLessThanOrEqual(sampleOnly ? 2030 : 2026);
        expect(subj.levels.includes(e.level), `${id} ${e.year}: level ${e.level} not declared`).toBe(true);
        expect(['ev', 'iv'].includes(e.lang), `${id} ${e.year} lang`).toBe(true);
        expect(e.papers.length, `${id} ${e.year} ${e.level} ${e.lang} has papers`).toBeGreaterThan(0);
        for (const p of e.papers) {
          // Docs are PDFs, or the image supplements (Geography-family aerial
          // photo / map sheets) that build-index normalises to lowercase .jpg.
          expect(p.doc.f, `${id} ${e.year} fileid`).toMatch(/\.(pdf|jpg)$/i);
          expect(p.label.length, `${id} ${e.year} label`).toBeGreaterThan(0);
          // Schemes are always PDFs — an image never carries a marking scheme.
          if (p.scheme) expect(p.scheme.f).toMatch(/\.pdf$/i);
          if (/\.jpg$/i.test(p.doc.f)) {
            expect(p.doc.f, `${id} ${e.year}: image fileids are normalised lowercase .jpg`).toMatch(/\.jpg$/);
            expect(p.scheme, `${id} ${e.year}: image supplement with a scheme`).toBeUndefined();
          }
        }
      }
    }
  });

  it('JC entries respect the new-spec floor (no old-spec years)', () => {
    const NEW_SPEC_FLOOR: Record<string, number> = {
      'jc-english': 2017,
      'jc-science': 2019,
      'jc-business-studies': 2019,
    };
    for (const [id, entries] of Object.entries(PAPER_TRAIL_INDEX)) {
      if (!id.startsWith('jc-')) continue;
      const floor = NEW_SPEC_FLOOR[id] ?? 2022;
      for (const e of entries) {
        expect(e.year, `${id} ${e.year} below new-spec floor`).toBeGreaterThanOrEqual(floor);
        expect([2020, 2021].includes(e.year), `${id} ${e.year}: JC exams were cancelled`).toBe(false);
      }
    }
  });

  it('gaps reference registered subjects with non-empty reasons', () => {
    for (const g of PAPER_TRAIL_GAPS) {
      expect(subjectIds.has(g.subjectId), `gap subject ${g.subjectId}`).toBe(true);
      expect(g.reason.length, 'gap reason').toBeGreaterThan(10);
    }
  });
});

describe('Paper Trail sittings', () => {
  const all = Object.entries(PAPER_TRAIL_INDEX).flatMap(([subjectId, entries]) =>
    entries.flatMap(entry => entry.papers.map(item => ({ subjectId, entry, item }))));

  it('indexes the SEC deferred sitting for every year it ran (Leaving Cert, 2022-2025)', () => {
    const years = new Set(all.filter(r => r.item.sitting === 'deferred').map(r => r.entry.year));
    expect([...years].sort()).toEqual([2022, 2023, 2024, 2025]);
    for (const r of all.filter(x => x.item.sitting === 'deferred')) {
      expect(PAPER_TRAIL_SUBJECTS.find(s => s.id === r.subjectId)?.cycle, r.subjectId).toBe('lc');
    }
  });

  it('gives deferred documents their own names, scheme and label — never the June ones', () => {
    for (const { subjectId, entry, item } of all) {
      const where = `${subjectId} ${entry.year} ${entry.level}/${entry.lang} ${item.doc.f}`;
      if (item.sitting === 'deferred') {
        expect(item.label, where).toMatch(/^Deferred · /);
        expect(item.doc.f, where).toMatch(/-deferred\.(pdf|jpg)$/);
        if (item.scheme) expect(item.scheme.f, where).toMatch(/-deferred\.pdf$/);
        // A deferred paper lights only with its own reviewed answer map, keyed by
        // its own "-deferred" fileid (Maths, Physics and Home Economics since the
        // 2026-11-18 release); a June sidecar keyed by the shared SEC fileid must
        // never light it.
        if (item.answers !== undefined) {
          const own = ['../scripts/paper-trail/answers', '../public/paper-answers']
            .map(dir => `${__dirname}/${dir}/${entry.year}/${item.doc.f}.json`).find(file => existsSync(file));
          expect(own, `${where}: its own deferred answer map`).toBeDefined();
          expect(JSON.parse(readFileSync(own!, 'utf8')).paperFileid, where).toBe(item.doc.f);
        }
      } else {
        expect(item.doc.f, where).not.toMatch(/-deferred\./);
        if (item.scheme) expect(item.scheme.f, where).not.toMatch(/-deferred\./);
        expect(item.label, where).not.toMatch(/^Deferred · /);
      }
    }
  });

  it('keeps every document identity unique (recents, pins, deep links, Storage paths)', () => {
    const keys = new Set<string>();
    for (const { subjectId, entry, item } of all) {
      const key = `${subjectId}|${entry.year}|${entry.level}|${entry.lang}|${item.doc.f}`;
      expect(keys.has(key), `duplicate identity ${key}`).toBe(false);
      keys.add(key);
    }
  });

  it('gives each sitting its own entry, June first, so a first-match reader gets June', () => {
    for (const [id, entries] of Object.entries(PAPER_TRAIL_INDEX)) {
      const seen = new Set<string>();
      entries.forEach((e, i) => {
        const where = `${id} ${e.year} ${e.level}/${e.lang} ${e.sitting ?? 'june'}`;
        // Every item mirrors its entry's sitting.
        for (const p of e.papers) expect(p.sitting, where).toBe(e.sitting);
        const key = `${e.year}|${e.level}|${e.lang}|${e.sitting ?? ''}`;
        expect(seen.has(key), `${where}: duplicate entry`).toBe(false);
        seen.add(key);
        if (e.sitting === 'deferred') {
          const june = entries.findIndex(x => x.year === e.year && x.level === e.level && x.lang === e.lang && !x.sitting);
          if (june >= 0) expect(june, `${where}: June entry must come first`).toBeLessThan(i);
        }
      });
    }
  });

  it('labels official sample papers as samples, with no scheme or answers, in sample-only entries', () => {
    const samples = all.filter(r => r.item.sitting === 'sample');
    expect(new Set(samples.map(r => r.subjectId))).toEqual(new Set([
      'ancient-greek',
      'arabic',
      'biology',
      'business',
      'chemistry',
      'climate-action-and-sustainable-development',
      'drama-film-and-theatre-studies',
      'latin',
      'physics',
    ]));
    for (const { subjectId, entry, item } of samples) {
      expect(item.label, subjectId).toMatch(/^Sample Paper \d/);
      expect(item.scheme, subjectId).toBeUndefined();
      expect(item.answers, subjectId).toBeUndefined();
      expect(entry.papers.every(p => p.sitting === 'sample'), `${subjectId} ${entry.year}`).toBe(true);
      expect(entry.note, subjectId).toMatch(/sample papers/i);
    }
  });

  it('reaches back to 1995 for the Leaving Certificate, and no further', () => {
    const lcYears = Object.entries(PAPER_TRAIL_INDEX)
      .filter(([id]) => PAPER_TRAIL_SUBJECTS.find(s => s.id === id)?.cycle === 'lc')
      .flatMap(([, entries]) => entries.map(e => e.year));
    expect(Math.min(...lcYears)).toBe(1995);
  });
});

