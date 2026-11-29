/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The build's deferred-sitting recognizer (scripts/markbank/deferredIds.mjs).
 * build-deck.mjs refuses a card whose reviewed source says "deferred" while
 * its id is not recognised as deferred, so a subject with reviewed deferred
 * sources and no entry here cannot build its deferred cards at all: Link
 * Modules' first deferred card, lcvp-2023-cl-deferred-a1, stopped the build.
 */

import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { DEFERRED_ID, deferredCard } from '../scripts/markbank/deferredIds.mjs';
import { reviewedLcvpSource } from '../scripts/markbank/lcvpSources.mjs';
import { CARDS as LCVP_COMMON } from '../components/MarkBank/cards/lcvp/common';

describe('Link Modules deferred ids', () => {
  it('recognises the ids Codex writes for the 2022 and 2023 deferred sittings', () => {
    for (const id of ['lcvp-2023-cl-deferred-a1', 'lcvp-2023-cl-deferred-b2ii', 'lcvp-2022-cl-deferred-c6a']) {
      expect(deferredCard('lcvp', { id }), id).toBe(true);
    }
  });

  it('leaves June Link Modules ids, other levels and other subjects alone', () => {
    for (const id of ['lcvp-2023-cl-a1', 'lcvp-2014-cl-b1', 'lcvp-2023-hl-deferred-a1', 'lcvp-23-cl-deferred-a1',
      'lcvp-2023-cl-deferredx', 'xlcvp-2023-cl-deferred-a1']) {
      expect(deferredCard('lcvp', { id }), id).toBe(false);
    }
    expect(deferredCard('economics', { id: 'lcvp-2023-cl-deferred-a1' })).toBe(false);
    expect(deferredCard('lcvp', { id: 'econ-2022-hl-deferred-sa-q1-a' })).toBe(false);
    expect(deferredCard('lcvp', {})).toBe(false);
    expect(deferredCard('lcvp', undefined)).toBe(false);
  });

  it('agrees with the identity rule of the Link Modules reviewed sources', () => {
    // An id the recognizer accepts is one lcvpSources.mjs reads as a deferred
    // identity (it then asks for that sitting's review), and an id it rejects
    // is one lcvpSources.mjs refuses as a deferred identity.
    expect(deferredCard('lcvp', { id: 'lcvp-2099-cl-deferred-a1' })).toBe(true);
    expect(() => reviewedLcvpSource('lcvp-2099-cl-deferred-a1')).toThrow(/lacks reviewed sources/);
    expect(deferredCard('lcvp', { id: 'lcvp-2022-hl-deferred-a1' })).toBe(false);
    expect(() => reviewedLcvpSource('lcvp-2022-hl-deferred-a1')).toThrow(/Invalid deferred LCVP identity/);
  });

  it('marks a live Link Modules card deferred exactly when its citation names the deferred sitting', () => {
    expect(LCVP_COMMON.length).toBeGreaterThan(0);
    const disagree = LCVP_COMMON.filter(card =>
      deferredCard('lcvp', card) !== /— Deferred sitting$/.test(card.questionRef)).map(card => card.id);
    expect(disagree).toEqual([]);
  });
});

describe('the other subjects keep their recognizers', () => {
  it('lists the same subjects and patterns as before Link Modules joined', () => {
    expect(Object.fromEntries(Object.entries(DEFERRED_ID).map(([subject, pattern]) => [subject, pattern.source])))
      .toEqual({
        economics: '^econ-\\d{4}-(?:hl|ol)-deferred-',
        engineering: '^eng-\\d{4}-(?:hl|ol)-deferred-',
        history: '^hist-\\d{4}-(?:hl|ol)-deferred-',
        spanish: '^es-\\d{4}-(?:hl|ol)-deferred-',
        dcg: '^dcg-\\d{4}-(?:hl|ol)-deferred-',
        german: '^de-\\d{4}-(?:hl|ol)-deferred-',
        biology: '^bio-\\d{4}-(?:hl|ol)-deferred-',
        physics: '^phys-\\d{4}-(?:hl|ol)-deferred-',
        'home-economics': '^he-\\d{4}-(?:hl|ol)-deferred-',
        maths: '^maths-\\d{4}-(?:hl|ol|fl)-deferred-',
        chemistry: '^chem-\\d{4}-(?:hl|ol)-deferred-',
        art: '^art-\\d{4}-(?:hl|ol)-deferred-',
        music: '^mus-\\d{4}-(?:hl|ol)-deferred-',
        'agricultural-science': '^agsci-\\d{4}-(?:hl|ol)-deferred-',
        'construction-studies': '^cons-\\d{4}-(?:hl|ol)-deferred-',
        lcvp: '^lcvp-\\d{4}-cl-deferred-',
      });
  });

  it('is the recognizer the build uses, with no second copy in the build script', () => {
    const build = readFileSync('scripts/markbank/build-deck.mjs', 'utf8');
    expect(build).toContain("import { deferredCard } from './deferredIds.mjs';");
    expect(build).not.toMatch(/const DEFERRED_ID\b/);
    expect(build).not.toMatch(/const deferredCard\b/);
  });
});
