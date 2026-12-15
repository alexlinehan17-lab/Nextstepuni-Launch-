import { describe, expect, it } from 'vitest';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/physics-and-chemistry/ordinary';
import { CARDS as HIGHER } from '../components/MarkBank/cards/physics-and-chemistry/higher';
import { claimableTotal, marksClaimed, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { isPointCard } from '../types/markBank';

// Expected awards are transcribed from the personally reviewed original schemes.
// This final-release regression reads the compiled cards without row overlays.
const existing = [...ORDINARY, ...HIGHER];
const cardFor = (id: string) => {
  const card = existing.find(item => item.id === id);
  if (!card || !isPointCard(card)) throw new Error('Missing compiled card ' + id);
  return card;
};

const scalarAwards = {
  "pc-2025-hl-q10-a-ii": {
    "row": "r1",
    "permittedMarks": [
      0,
      1,
      2,
      3,
      4,
      5,
      6
    ]
  },
  "pc-2025-ol-q1-a": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-b": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-d": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-e": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-f": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-g": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-h": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-i": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-j": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-k": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-l": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-n": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-p": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q1-r": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q5-b-v": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q5-b-vi": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q5-b-vii": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q6-b-iv": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q4-b-iii": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      9
    ]
  },
  "pc-2025-ol-q7-a": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q7-h": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q7-j": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q7-l": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q7-m": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q7-o": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q7-p": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q7-q": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q11-b-i": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-a": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-b": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-c": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-d": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-e": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-f": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-g": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-i": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-j": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-k": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-m": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-n": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-o": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q1-q": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q2-a-iii": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q6-b-i": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q6-b-ii": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q6-d-i": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q7-g": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q7-i": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q7-o": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q7-p": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q7-r": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q9-b-i": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q9-b-vi": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q11-a-ii": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q11-b-iv": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q12-b-ii": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q12-b-iii": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q12-c-iv": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q12-c-v": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2026-ol-q2-a-i": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      5
    ]
  },
  "pc-2025-ol-q7-k": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  },
  "pc-2025-ol-q7-r": {
    "row": "r1",
    "permittedMarks": [
      0,
      3,
      6
    ]
  }
};

const alternativeAwards = {
  "pc-2026-hl-q9-c-iii": {
    "alternativeRoute": "formula only",
    "alternativeAward": 3,
    "newRow": "r4",
    "alone": true
  },
  "pc-2026-ol-q10-c-iii": {
    "alternativeRoute": "formula only",
    "alternativeAward": 6,
    "newRow": "r4",
    "alone": true
  },
  "pc-2026-ol-q3-c-i": {
    "alternativeRoute": "partial answer",
    "alternativeAward": 3,
    "newRow": "r3",
    "alone": true
  },
  "pc-2026-ol-q4-a-iv": {
    "alternativeRoute": "labelled diagram",
    "alternativeAward": 4,
    "newRow": "r3",
    "alone": false
  },
  "pc-2026-ol-q7-m": {
    "alternativeRoute": "partial answer",
    "alternativeAward": 3,
    "newRow": "r3",
    "alone": true
  },
  "pc-2025-ol-q7-f": {
    "alternativeRoute": "partial answer",
    "alternativeAward": 3,
    "newRow": "r2",
    "alone": true
  },
  "pc-2026-ol-q1-r": {
    "alternativeRoute": "partial answer",
    "alternativeAward": 3,
    "newRow": "r2",
    "alone": true
  },
  "pc-2026-ol-q10-c-ii": {
    "alternativeRoute": "colours reversed",
    "alternativeAward": 3,
    "newRow": "r5",
    "alone": true
  },
  "pc-2026-ol-q3-a-ii": {},
  "pc-2025-ol-q2-c-ii": {
    "alternativeRoute": "partial answer",
    "alternativeAward": 3,
    "newRow": "r2",
    "alone": true
  }
};

describe('Source-approved Physics and Chemistry scalar awards', () => {
  for (const [id, source] of Object.entries(scalarAwards) as [string, { row: string; permittedMarks: number[] }][]) {
    it(id + ' accepts every published award and rejects unpriced values', () => {
      const card = cardFor(id);
      expect(card.rows).toHaveLength(1);
      expect(card.rows[0].id).toBe(source.row);
      expect(card.rows[0].permittedMarks).toEqual(source.permittedMarks);
      expect(claimableTotal(card)).toBe(card.totalMarks);
      expect(marksClaimed(card, {})).toBe(0);
      for (const award of source.permittedMarks) {
        expect(marksClaimed(card, { [source.row]: award })).toBe(award);
      }
      for (let award = -1; award <= card.totalMarks + 1; award += 0.5) {
        if (!source.permittedMarks.includes(award)) {
          expect(marksClaimed(card, { [source.row]: award })).toBe(0);
        }
      }
      const all = selectAllClaims(card);
      expect(marksClaimed(card, all.claims, all.picks)).toBe(card.totalMarks);
      // Stale/unknown row identifiers cannot contribute additional marks.
      expect(marksClaimed(card, { [source.row]: 0, 'not-a-row': card.totalMarks })).toBe(0);
    });
  }
});

describe('Physics and Chemistry source-priced alternative awards', () => {
  for (const [id, source] of Object.entries(alternativeAwards) as [string, { alternativeRoute?: string; alternativeAward?: number; newRow?: string; alone?: boolean }][]) {
    if (!source.alternativeRoute) continue;
    it(id + ' selects each complete route without combining its alternatives', () => {
      const card = cardFor(id);
      expect(claimableTotal(card)).toBe(card.totalMarks);
      const routes = [...new Set(card.rows.map(row => row.route))];
      expect(routes.every(Boolean)).toBe(true);
      for (const route of routes) {
        const selected = selectAllClaims(card, route);
        expect(marksClaimed(card, selected.claims, selected.picks)).toBe(
          route === source.alternativeRoute ? source.alternativeAward : card.totalMarks);
      }
      const row = card.rows.find(row => row.id === source.newRow)!;
      expect(row.permittedMarks).toEqual([0, source.alternativeAward]);
      expect(Boolean(row.alone)).toBe(Boolean(source.alone));
      expect(marksClaimed(card, { [row.id!]: 0 })).toBe(0);
      for (let invalid = -1; invalid <= card.totalMarks + 1; invalid += 0.5) {
        if (invalid !== 0 && invalid !== source.alternativeAward) {
          expect(marksClaimed(card, { [row.id!]: invalid })).toBe(0);
        }
      }
      // Old claims from another route must not add its award to a complete answer.
      const normal = routes.find(route => route !== source.alternativeRoute)!;
      const selected = selectAllClaims(card, normal);
      expect(marksClaimed(card, { ...selected.claims, [row.id!]: source.alternativeAward! }, selected.picks)).toBe(card.totalMarks);
    });
  }

  for (const id of ['pc-2026-hl-q9-c-iii', 'pc-2026-ol-q10-c-iii']) {
    it(id + ' gives formula-only credit only when no calculation row earns credit', () => {
      const card = cardFor(id);
      const normal = card.rows.filter(row => row.route === 'worked calculation');
      const partial = card.rows.find(row => row.route === 'formula only')!;
      expect(normal).toHaveLength(3);
      for (let mask = 0; mask < 16; mask += 1) {
        const claims: Record<string, 'yes' | 'no'> = {};
        let earned = 0;
        normal.forEach((row, i) => {
          claims[row.id!] = mask & (1 << i) ? 'yes' : 'no';
          if (mask & (1 << i)) earned += row.marks!;
        });
        claims[partial.id!] = mask & 8 ? 'yes' : 'no';
        expect(marksClaimed(card, claims)).toBe(earned || (mask & 8 ? partial.marks : 0));
      }
    });
  }

  it('only deducts one mark from label C when reflected replaces refracted', () => {
    const card = cardFor('pc-2026-ol-q3-a-ii');
    expect(card.totalMarks).toBe(9);
    expect(card.rows.map(row => row.id)).toEqual(['r1', 'r2', 'r3']);
    expect(card.rows[2].permittedMarks).toEqual([0, 2, 3]);
    for (let mask = 0; mask < 4; mask += 1) {
      for (const c of [0, 2, 3]) {
        const claims = { r1: mask & 1 ? 'yes' as const : 'no' as const,
          r2: mask & 2 ? 'yes' as const : 'no' as const, r3: c };
        expect(marksClaimed(card, claims)).toBe((mask & 1 ? 3 : 0) + (mask & 2 ? 3 : 0) + c);
      }
    }
    for (const invalid of [-1, 1, 1.5, 2.5, 4]) {
      expect(marksClaimed(card, { r1: 'yes', r2: 'yes', r3: invalid })).toBe(6);
    }
  });
});


describe('2025 Ordinary matching-table source descriptions', () => {
  it('keeps all seven complete descriptions and the published stepped awards', () => {
    const card = cardFor('pc-2025-ol-q12-b-i');
    const row = card.rows[0];
    expect(card.totalMarks).toBe(21);
    expect(row.id).toBe('r1');
    expect(row.group?.options).toHaveLength(7);
    expect(row.group?.options[3]).toBe('D number of lone pairs of electrons on the central atom of a BF₃ molecule zero');
    expect(row.group?.options[5]).toBe('F total number of types of sub-atomic particles in an atom of helium (He) three');
    expect(row.group?.perOptionSteps).toEqual([6, 5, 2, 2, 2, 2, 2]);
    const awards = [0, 6, 11, 13, 15, 17, 19, 21];
    for (let mask = 0; mask < 128; mask += 1) {
      const selected = Array.from({ length: 7 }, (_, index) => index).filter(index => mask & (1 << index));
      expect(marksClaimed(card, {}, { r1: selected })).toBe(awards[selected.length]);
      expect(marksClaimed(card, {}, { r1: [...selected, ...selected, -1, 7] })).toBe(awards[selected.length]);
    }
  });
});
