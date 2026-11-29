/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Which cards build-deck.mjs treats as the SEC's DEFERRED sitting.
 *
 * A card from the deferred sitting ("econ-2022-hl-deferred-sa-q1-a",
 * "eng-2022-hl-deferred-q1-a", "dcg-2022-hl-deferred-a2a",
 * "hist-2023-hl-deferred-lm-s1-q1a", "lcvp-2023-cl-deferred-a1", cited
 * "... — Deferred sitting"): its own paper, scheme and index entry. Physics,
 * Home Economics and Maths mark theirs the same way on
 * codex/home-economics-continuation-20261101. No other subject's id matches,
 * so every other deck builds exactly as before.
 *
 * Link Modules is sat at one level, written "cl" (LEVEL_TOKEN.common), and
 * its reviewed sources (lcvpSources.mjs) already say "deferred" for these
 * ids; the build refuses a card whose reviewed source and id disagree.
 *
 * Kept in its own module, out of the build script, so a test can import it.
 */
export const DEFERRED_ID = {
  economics: /^econ-\d{4}-(?:hl|ol)-deferred-/,
  engineering: /^eng-\d{4}-(?:hl|ol)-deferred-/,
  history: /^hist-\d{4}-(?:hl|ol)-deferred-/,
  spanish: /^es-\d{4}-(?:hl|ol)-deferred-/,
  dcg: /^dcg-\d{4}-(?:hl|ol)-deferred-/,
  german: /^de-\d{4}-(?:hl|ol)-deferred-/,
  biology: /^bio-\d{4}-(?:hl|ol)-deferred-/,
  physics: /^phys-\d{4}-(?:hl|ol)-deferred-/,
  'home-economics': /^he-\d{4}-(?:hl|ol)-deferred-/,
  maths: /^maths-\d{4}-(?:hl|ol|fl)-deferred-/,
  chemistry: /^chem-\d{4}-(?:hl|ol)-deferred-/,
  art: /^art-\d{4}-(?:hl|ol)-deferred-/,
  music: /^mus-\d{4}-(?:hl|ol)-deferred-/,
  'agricultural-science': /^agsci-\d{4}-(?:hl|ol)-deferred-/,
  'construction-studies': /^cons-\d{4}-(?:hl|ol)-deferred-/,
  lcvp: /^lcvp-\d{4}-cl-deferred-/,
};

export const deferredCard = (subjectId, card) =>
  Boolean(DEFERRED_ID[subjectId]?.test(String(card?.id ?? '')));
