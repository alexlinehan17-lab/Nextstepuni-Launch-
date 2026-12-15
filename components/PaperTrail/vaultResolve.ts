/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — resolve a topic sibling (subject/year/level/lang/fileid) to
 * its Storage URLs via the committed index. Pure lookup, no fetching.
 */

import { type PaperAnswerMap } from '../../types/paperTrail';
import { PAPER_TRAIL_SUBJECTS } from '../../paperTrailData';
import { paperAnswersPath, paperStoragePath, paperUrl } from './storage';
import { type TopicSibling } from './topics';
import { findIndexedItem } from './indexLookup';
import accountingTaskRuntime from '../../data/examTopics/accounting-task-runtime.json';

export interface ResolvedSibling {
  paperUrl: string;
  /** Null when the index has no scheme for this paper. */
  schemeUrl: string | null;
  answersUrl: string;
  /** Hosted paper-side-only anchor sidecar (public/paper-anchors/, deployed
   *  with the app — no Storage object). Tried when `answersUrl` misses; same
   *  PaperAnswerMap schema with mode:'pagejump' throughout, so the card gets
   *  its paper crop while the answer toggle stays on the honest
   *  "Open beside its marking scheme" fallback. */
  anchorsUrl: string;
  paperLabel: string;
  /** True when the hosted anchors must be tried before the Storage sidecar
   *  (numbering-conflict subject — see VAULT_PREFER_ANCHORS). */
  preferAnchors: boolean;
}

/** Hosting path for a paper's committed paper-anchors sidecar. Year + fileid
 *  is unique (fileids recur across years but encode exam/subject/level/
 *  component/lang), mirroring scripts/paper-trail/answers/<year>/<fileid>.json. */
export const hostedAnchorsUrl = (year: number, fileid: string) =>
  `/paper-anchors/${year}/${encodeURIComponent(fileid)}.json`;

/**
 * A small, audited set of rich answer maps is shipped with Hosting while its
 * corresponding Storage object is missing or stale.  Unlike paper-anchors,
 * these maps retain the verified marking-scheme regions, so both Topic Atlas
 * and the full-paper Answers tool can reveal the correct scheme crop.
 *
 * Keep this list deliberately narrow: each entry must have been visually
 * reviewed and must exist under public/paper-answers/.  Once the identical
 * Storage object is live, an entry can be removed without changing callers.
 */
export const HOSTED_ANSWER_OVERRIDES = new Set([
  // Written questions have separate legacy-paragraph and Atlas identities.
  'portuguese|2023|LC018ALP000EV.pdf',
  'portuguese|2023|LC018ALP000IV.pdf',
  'portuguese|2023|LC018GLP000IV.pdf',
  'portuguese|2025|LC018GLP000IV.pdf',
  'portuguese|2022|LC018GLP000EV.pdf',
  'portuguese|2022|LC018GLP000IV.pdf',
  // Keep the 21 shipped reading-part identities and add the three written tasks.
  'lithuanian|2024|LC550ALP000EV.pdf',
  'lithuanian|2024|LC550ALP000IV.pdf',
  'lithuanian|2025|LC550ALP000EV.pdf',
  'lithuanian|2025|LC550ALP000IV.pdf',
  // Independently reviewed 2014 LCVP written and audiovisual questions.
  'link-modules|2014|LC462CLP000EV.pdf',
  // Newly reviewed Russian 2017 Ordinary sitting.
  'russian|2017|LC099GLP000EV.pdf',
  'russian|2017|LC099GLPA00EV.pdf',
  // Newly reviewed Russian 2021 Higher sitting.
  'russian|2021|LC099ALP000BV.pdf',
  'russian|2021|LC099ALPA00BV.pdf',
  // Russian: independently reviewed written and listening task pools (the
  // 2010 and 2018-2020 Higher entries as Codex 465e0c377 binds them; its 2021
  // entries wait for the 2021 Higher sitting).
  'russian|2010|LC099ALP000EV.pdf',
  'russian|2010|LC099ALPA00EV.pdf',
  'russian|2018|LC099ALP000EV.pdf',
  'russian|2018|LC099ALPA00EV.pdf',
  'russian|2019|LC099ALP000BV.pdf',
  'russian|2019|LC099ALPA00BV.pdf',
  'russian|2020|LC099ALP000BV.pdf',
  'russian|2020|LC099ALPA00BV.pdf',
  'russian|2026|LC099ALP000BV.pdf',
  'russian|2026|LC099ALPA00BV.pdf',
  'russian|2026|LC099GLP000BV.pdf',
  'russian|2026|LC099GLPA00BV.pdf',
  'russian|2025|LC099ALP000BV.pdf',
  'russian|2025|LC099ALPA00BV.pdf',
  'russian|2025|LC099GLP000BV.pdf',
  'russian|2025|LC099GLPA00BV.pdf',
  'russian|2024|LC099ALP000BV.pdf',
  'russian|2024|LC099ALPA00BV.pdf',
  'russian|2024|LC099GLP000BV.pdf',
  'russian|2024|LC099GLPA00BV.pdf',
  'russian|2023|LC099GLP000BV.pdf',
  'russian|2023|LC099GLPA00BV.pdf',
  'russian|2023|LC099ALP000BV.pdf',
  'russian|2023|LC099ALPA00BV.pdf',
  'russian|2022|LC099ALP000BV.pdf',
  'russian|2022|LC099ALPA00BV.pdf',
  'russian|2022|LC099GLP000BV.pdf',
  'russian|2022|LC099GLPA00BV.pdf',
  'russian|2021|LC099GLP000BV.pdf',
  'russian|2021|LC099GLPA00BV.pdf',
  'russian|2019|LC099GLP000BV.pdf',
  'russian|2019|LC099GLPA00BV.pdf',
  'russian|2018|LC099GLP000EV.pdf',
  'russian|2018|LC099GLPA00EV.pdf',
  'russian|2015|LC099ALP000EV.pdf',
  'russian|2015|LC099ALPA00EV.pdf',
  'russian|2016|LC099GLP000EV.pdf',
  'russian|2016|LC099GLPA00EV.pdf',
  'russian|2016|LC099ALP000EV.pdf',
  'russian|2016|LC099ALPA00EV.pdf',
  'russian|2017|LC099ALP000EV.pdf',
  'russian|2017|LC099ALPA00EV.pdf',
  'russian|2015|LC099GLP000EV.pdf',
  'russian|2015|LC099GLPA00EV.pdf',
  'russian|2014|LC099GLP000EV.pdf',
  'russian|2014|LC099GLPA00EV.pdf',
  'russian|2014|LC099ALP000EV.pdf',
  'russian|2014|LC099ALPA00EV.pdf',
  'russian|2013|LC099GLP000EV.pdf',
  'russian|2013|LC099GLPA00EV.pdf',
  'russian|2013|LC099ALP000EV.pdf',
  'russian|2013|LC099ALPA00EV.pdf',
  'russian|2011|LC099ALP000EV.pdf',
  'russian|2011|LC099ALPA00EV.pdf',
  'russian|2012|LC099ALP000EV.pdf',
  'russian|2012|LC099ALPA00EV.pdf',
  'russian|2012|LC099GLP000EV.pdf',
  'russian|2012|LC099GLPA00EV.pdf',
  'russian|2011|LC099GLP000EV.pdf',
  'russian|2011|LC099GLPA00EV.pdf',
  'russian|2010|LC099GLP000EV.pdf',
  'russian|2010|LC099GLPA00EV.pdf',
  // Reviewed English B/C booklet: preserve Section B and append Section C.
  'home-economics-s-and-s|2023|LC098ALP039EV.pdf',
  'home-economics-s-and-s|2023|LC098GLP039EV.pdf',
  // Full-paper 2012 Ordinary links predate the Atlas's completed numbering.
  'home-economics-s-and-s|2012|LC098GLP000EV.pdf',
  'home-economics-s-and-s|2022|LC098ALP014EV-deferred.pdf',
  'home-economics-s-and-s|2022|LC098ALP039EV-deferred.pdf',
  'home-economics-s-and-s|2023|LC098ALP014EV-deferred.pdf',
  'home-economics-s-and-s|2023|LC098ALP039EV-deferred.pdf',
  // Historical questions and alternatives reconstructed from inspected crops.
  'mathematics|2010|LC003ALP230EV.pdf',
  'mathematics|2010|LC003GLP230EV.pdf',
  'mathematics|2011|LC003BLP230EV.pdf',
  'mathematics|2011|LC003ALP230EV.pdf',
  'mathematics|2011|LC003GLP230EV.pdf',
  'mathematics|2012|LC003BLP200EV.pdf',
  'mathematics|2012|LC003ALP230EV.pdf',
  'mathematics|2012|LC003ALP200EV.pdf',
  'mathematics|2012|LC003GLP230EV.pdf',
  'mathematics|2013|LC003BLP230EV.pdf',
  'mathematics|2013|LC003BLP200EV.pdf',
  'mathematics|2013|LC003ALP230EV.pdf',
  'mathematics|2013|LC003ALP200EV.pdf',
  'mathematics|2013|LC003GLP230EV.pdf',
  'mathematics|2013|LC003GLP200EV.pdf',
  'mathematics|2014|LC003ALP230EV.pdf',
  'mathematics|2014|LC003GLP230EV.pdf',
  'mathematics|2012|LC003GLP200EV.pdf',
  'mathematics|2012|LC003BLP230EV.pdf',
  // Visually reviewed deferred questions have distinct June/deferred identities.
  'mathematics|2022|LC003ALP100EV-deferred.pdf',
  'mathematics|2022|LC003ALP200EV-deferred.pdf',
  'mathematics|2022|LC003GLP100EV-deferred.pdf',
  'mathematics|2022|LC003GLP200EV-deferred.pdf',
  'mathematics|2023|LC003ALP100EV-deferred.pdf',
  'mathematics|2023|LC003ALP200EV-deferred.pdf',
  'mathematics|2023|LC003GLP100EV-deferred.pdf',
  'mathematics|2023|LC003GLP200EV-deferred.pdf',
  'mathematics|2024|LC003ALP100EV-deferred.pdf',
  'mathematics|2024|LC003ALP200EV-deferred.pdf',
  'mathematics|2024|LC003GLP100EV-deferred.pdf',
  'mathematics|2024|LC003GLP200EV-deferred.pdf',
  'mathematics|2025|LC003GLP100EV-deferred.pdf',
  'mathematics|2025|LC003GLP200EV-deferred.pdf',
  'mathematics|2025|LC003ALP100EV-deferred.pdf',
  'mathematics|2025|LC003ALP200EV-deferred.pdf',
  'applied-mathematics|2010|LC020ALP000EV.pdf',
  'applied-mathematics|2010|LC020GLP000EV.pdf',
  'applied-mathematics|2011|LC020ALP000EV.pdf',
  'applied-mathematics|2011|LC020GLP000EV.pdf',
  'applied-mathematics|2012|LC020ALP000EV.pdf',
  'applied-mathematics|2012|LC020GLP000EV.pdf',
  'applied-mathematics|2013|LC020ALP000EV.pdf',
  'applied-mathematics|2013|LC020GLP000EV.pdf',
  'applied-mathematics|2014|LC020ALP000EV.pdf',
  'applied-mathematics|2014|LC020GLP000EV.pdf',
  'applied-mathematics|2015|LC020ALP000EV.pdf',
  'applied-mathematics|2015|LC020GLP000EV.pdf',
  // The 2026 SEC task review supplies exact question and solution crops.
  // Ordinary has no Storage sidecar; Higher retains its shipped identity.
  'applied-mathematics|2016|LC020ALP000EV.pdf',
  'applied-mathematics|2016|LC020GLP000EV.pdf',
  'applied-mathematics|2017|LC020ALP000EV.pdf',
  'applied-mathematics|2017|LC020GLP000EV.pdf',
  'applied-mathematics|2018|LC020ALP000EV.pdf',
  'applied-mathematics|2018|LC020GLP000EV.pdf',
  'applied-mathematics|2019|LC020ALP000EV.pdf',
  'applied-mathematics|2019|LC020GLP000EV.pdf',
  'applied-mathematics|2020|LC020ALP000EV.pdf',
  'applied-mathematics|2021|LC020ALP000EV.pdf',
  'applied-mathematics|2021|LC020GLP000EV.pdf',
  'applied-mathematics|2022|LC020ALP000EV.pdf',
  'applied-mathematics|2022|LC020GLP000EV.pdf',
  'applied-mathematics|2023|LC020ALP000EV.pdf',
  'applied-mathematics|2023|LC020GLP000EV.pdf',
  'applied-mathematics|2024|LC020ALP000EV.pdf',
  'applied-mathematics|2024|LC020GLP000EV.pdf',
  'applied-mathematics|2025|LC020ALP000EV.pdf',
  'applied-mathematics|2025|LC020GLP000EV.pdf',
  'applied-mathematics|2026|LC020ALP000EV.pdf',
  'applied-mathematics|2026|LC020GLP000EV.pdf',
  // Applied Mathematics' deferred sittings (deferred lane): their reviewed answer maps, hosted.
  'applied-mathematics|2022|LC020ALP000EV-deferred.pdf',
  'applied-mathematics|2023|LC020ALP000EV-deferred.pdf',
  // Irish editions with independently reviewed native question and scheme regions.
  'applied-mathematics|2010|LC020ALP000IV.pdf',
  'applied-mathematics|2010|LC020GLP000IV.pdf',
  'applied-mathematics|2011|LC020ALP000IV.pdf',
  'applied-mathematics|2011|LC020GLP000IV.pdf',
  'applied-mathematics|2012|LC020ALP000IV.pdf',
  'applied-mathematics|2012|LC020GLP000IV.pdf',
  'applied-mathematics|2013|LC020ALP000IV.pdf',
  'applied-mathematics|2013|LC020GLP000IV.pdf',
  'applied-mathematics|2014|LC020ALP000IV.pdf',
  'applied-mathematics|2014|LC020GLP000IV.pdf',
  'applied-mathematics|2015|LC020ALP000IV.pdf',
  'applied-mathematics|2015|LC020GLP000IV.pdf',
  'applied-mathematics|2016|LC020ALP000IV.pdf',
  'applied-mathematics|2016|LC020GLP000IV.pdf',
  'applied-mathematics|2017|LC020ALP000IV.pdf',
  'applied-mathematics|2017|LC020GLP000IV.pdf',
  'applied-mathematics|2018|LC020ALP000IV.pdf',
  'applied-mathematics|2018|LC020GLP000IV.pdf',
  'applied-mathematics|2019|LC020ALP000IV.pdf',
  'applied-mathematics|2019|LC020GLP000IV.pdf',
  'applied-mathematics|2020|LC020ALP000IV.pdf',
  'applied-mathematics|2021|LC020ALP000IV.pdf',
  'applied-mathematics|2021|LC020GLP000IV.pdf',
  'applied-mathematics|2022|LC020ALP000IV.pdf',
  'applied-mathematics|2022|LC020GLP000IV.pdf',
  'applied-mathematics|2023|LC020ALP000IV.pdf',
  'applied-mathematics|2023|LC020GLP000IV.pdf',
  'applied-mathematics|2024|LC020ALP000IV.pdf',
  'applied-mathematics|2024|LC020GLP000IV.pdf',
  'applied-mathematics|2025|LC020ALP000IV.pdf',
  'applied-mathematics|2025|LC020GLP000IV.pdf',
  'applied-mathematics|2026|LC020ALP000IV.pdf',
  'applied-mathematics|2026|LC020GLP000IV.pdf',
  ...accountingTaskRuntime.reviewedPapers,
  // Reviewed Agricultural Science parts are additive to the frozen full
  // question maps. Storage still carries only the original whole questions.
  'agricultural-science|2010|LC024ALP000EV.pdf',
  'agricultural-science|2010|LC024ALP000IV.pdf',
  'agricultural-science|2010|LC024GLP000EV.pdf',
  'agricultural-science|2010|LC024GLP000IV.pdf',
  'agricultural-science|2011|LC024ALP000EV.pdf',
  'agricultural-science|2011|LC024ALP000IV.pdf',
  'agricultural-science|2011|LC024GLP000EV.pdf',
  'agricultural-science|2011|LC024GLP000IV.pdf',
  'agricultural-science|2012|LC024ALP000EV.pdf',
  'agricultural-science|2026|LC024ALP000EV.pdf',
  'agricultural-science|2026|LC024GLP000EV.pdf',
  'agricultural-science|2022|LC024GLP000EV.pdf',
  'agricultural-science|2022|LC024ALP000EV.pdf',
  'agricultural-science|2021|LC024ALP000EV.pdf',
  'agricultural-science|2021|LC024GLP000EV.pdf',
  'agricultural-science|2020|LC024ALP000EV.pdf',
  'agricultural-science|2012|LC024GLP000EV.pdf',
  'agricultural-science|2013|LC024GLP000EV.pdf',
  'agricultural-science|2013|LC024ALP000EV.pdf',
  'agricultural-science|2014|LC024GLP000EV.pdf',
  'agricultural-science|2014|LC024ALP000EV.pdf',
  'agricultural-science|2015|LC024GLP000EV.pdf',
  'agricultural-science|2015|LC024ALP000EV.pdf',
  'agricultural-science|2016|LC024GLP000EV.pdf',
  'agricultural-science|2016|LC024ALP000EV.pdf',
  'agricultural-science|2017|LC024GLP000EV.pdf',
  'agricultural-science|2017|LC024ALP000EV.pdf',
  'agricultural-science|2018|LC024GLP000EV.pdf',
  'agricultural-science|2018|LC024ALP000EV.pdf',
  'agricultural-science|2019|LC024GLP000EV.pdf',
  'agricultural-science|2019|LC024ALP000EV.pdf',
  'agricultural-science|2020|LC024GLP000EV.pdf',
  'agricultural-science|2023|LC024ALP000EV.pdf',
  'agricultural-science|2023|LC024GLP000EV.pdf',
  'agricultural-science|2025|LC024ALP000EV.pdf',
  'agricultural-science|2025|LC024GLP000EV.pdf',
  'agricultural-science|2024|LC024ALP000EV.pdf',
  'agricultural-science|2024|LC024GLP000EV.pdf',
  'irish|2020|LC001ALP100IV.pdf',
  'irish|2020|LC001ALP200IV.pdf',
  'irish|2020|LC001GLP100IV.pdf',
  'irish|2020|LC001GLP200IV.pdf',
  'irish|2021|LC001ALP100IV.pdf',
  'irish|2021|LC001GLP100IV.pdf',
  'irish|2021|LC001ALP200IV.pdf',
  'irish|2021|LC001GLP200IV.pdf',
  'irish|2022|LC001ALP100IV.pdf',
  'irish|2022|LC001ALP200IV.pdf',
  'irish|2022|LC001GLP000IV.pdf',
  'irish|2022|LC001GLP200IV.pdf',
  'irish|2023|LC001ALP100IV.pdf',
  'irish|2023|LC001ALP200IV.pdf',
  'irish|2023|LC001GLP100IV.pdf',
  'irish|2023|LC001GLP200IV.pdf',
  'irish|2024|LC001ALP100IV.pdf',
  'irish|2024|LC001ALP200IV.pdf',
  'irish|2024|LC001GLP100IV.pdf',
  'irish|2024|LC001GLP200IV.pdf',
  'irish|2025|LC001ALP100IV.pdf',
  'irish|2025|LC001ALP200IV.pdf',
  'irish|2025|LC001GLP100IV.pdf',
  'irish|2025|LC001GLP200IV.pdf',
  'irish|2026|LC001ALP100IV.pdf',
  'irish|2026|LC001ALP200IV.pdf',
  'irish|2026|LC001GLP100IV.pdf',
  'irish|2026|LC001GLP200IV.pdf',
  'irish|2019|LC001ALP100IV.pdf',
  'irish|2019|LC001ALP200IV.pdf',
  'irish|2019|LC001GLP100IV.pdf',
  'irish|2019|LC001GLP200IV.pdf',
  'irish|2018|LC001ALP100IV.pdf',
  'irish|2018|LC001ALP200IV.pdf',
  'irish|2018|LC001GLP100IV.pdf',
  'irish|2018|LC001GLP200IV.pdf',
  'irish|2017|LC001ALP100IV.pdf',
  'irish|2017|LC001ALP200IV.pdf',
  'irish|2017|LC001GLP100IV.pdf',
  'irish|2017|LC001GLP200IV.pdf',
  'irish|2016|LC001ALP100IV.pdf',
  'irish|2016|LC001ALP200IV.pdf',
  'irish|2016|LC001GLP100IV.pdf',
  'irish|2016|LC001GLP200IV.pdf',
  'irish|2015|LC001ALP100IV.pdf',
  'irish|2015|LC001ALP200IV.pdf',
  'irish|2015|LC001GLP100IV.pdf',
  'irish|2015|LC001GLP200IV.pdf',
  'irish|2014|LC001ALP100IV.pdf',
  'irish|2014|LC001ALP200IV.pdf',
  'irish|2014|LC001GLP100IV.pdf',
  'irish|2014|LC001GLP200IV.pdf',
  'irish|2013|LC001ALP100IV.pdf',
  'irish|2013|LC001ALP200IV.pdf',
  'irish|2013|LC001GLP100IV.pdf',
  'irish|2013|LC001GLP200IV.pdf',
  'irish|2012|LC001ALP100IV.pdf',
  'irish|2012|LC001ALP200IV.pdf',
  'irish|2012|LC001GLP100IV.pdf',
  'irish|2012|LC001GLP200IV.pdf',
  'irish|2011|LC001GLPA00IV.pdf',
  'irish|2011|LC001GLP100IV.pdf',
  'irish|2011|LC001GLP200IV.pdf',
  'irish|2011|LC001ALPA00IV.pdf',
  'irish|2011|LC001ALP100IV.pdf',
  'irish|2011|LC001ALP200IV.pdf',
  'irish|2010|LC001GLPA00IV.pdf',
  'irish|2010|LC001GLP100IV.pdf',
  'irish|2010|LC001GLP200IV.pdf',
  'irish|2010|LC001ALPA00IV.pdf',
  'irish|2010|LC001ALP100IV.pdf',
  'irish|2010|LC001ALP200IV.pdf',
  'irish|2010|LC001BLP100IV.pdf',
  'irish|2010|LC001BLPA00IV.pdf',
  'irish|2011|LC001BLP100IV.pdf',
  'irish|2011|LC001BLPA00IV.pdf',
  'irish|2012|LC001BLP000IV.pdf',
  'irish|2013|LC001BLP000IV.pdf',
  'irish|2014|LC001BLP000IV.pdf',
  'irish|2015|LC001BLP000IV.pdf',
  'irish|2016|LC001BLP000IV.pdf',
  'irish|2017|LC001BLP000IV.pdf',
  'irish|2018|LC001BLP000IV.pdf',
  'irish|2019|LC001BLP000IV.pdf',
  'irish|2020|LC001BLP000IV.pdf',
  'irish|2021|LC001BLP000IV.pdf',
  'irish|2022|LC001BLP000IV.pdf',
  'irish|2023|LC001BLP000IV.pdf',
  'irish|2024|LC001BLP000IV.pdf',
  'irish|2025|LC001BLP000IV.pdf',
  'irish|2026|LC001BLP100IV.pdf',
  'physics|2012|LC021ALP000EV.pdf',
  'physics|2024|LC021ALP000EV.pdf',
  'physics|2024|LC021ALP000IV.pdf',
  'physics|2025|LC021ALP000EV.pdf',
  'physics|2025|LC021ALP000IV.pdf',
  'physics|2025|LC021GLP000EV.pdf',
  'physics|2025|LC021GLP000IV.pdf',
  // Art's 2023–2026 written-paper cards were added during the factual-topic
  // audit. The corresponding Storage sidecars are absent/stale, so serve the
  // regenerated, visually reviewed maps from Hosting until Storage catches up.
  'art|2023|LC014ALP000EV.pdf',
  'art|2023|LC014ALP000IV.pdf',
  'art|2023|LC014GLP000EV.pdf',
  'art|2023|LC014GLP000IV.pdf',
  'art|2024|LC014ALP000EV.pdf',
  'art|2024|LC014ALP000IV.pdf',
  'art|2024|LC014GLP000EV.pdf',
  'art|2024|LC014GLP000IV.pdf',
  'art|2025|LC014ALP000EV.pdf',
  'art|2025|LC014ALP000IV.pdf',
  'art|2025|LC014GLP000EV.pdf',
  'art|2025|LC014GLP000IV.pdf',
  'art|2026|LC014ALP000EV.pdf',
  'art|2026|LC014ALP000IV.pdf',
  'art|2026|LC014GLP000EV.pdf',
  'art|2026|LC014GLP000IV.pdf',
  // English: every paper whose own independent review gate passed is
  // published to Mark Bank (scripts/markbank/authoring/english_publish.py) and
  // linked in Topic Atlas by its reviewed sidecar block numbers. The Storage
  // copies predate those reviews (Paper 1 maps hold 7 blocks, not 13; several
  // Ordinary Paper 2 maps are absent), so serve the reviewed maps from Hosting.
  'english|2010|LC002ALP100EV.pdf',
  'english|2010|LC002ALP200EV.pdf',
  'english|2010|LC002GLP100EV.pdf',
  'english|2010|LC002GLP200EV.pdf',
  'english|2011|LC002ALP100EV.pdf',
  'english|2011|LC002ALP200EV.pdf',
  'english|2011|LC002GLP100EV.pdf',
  'english|2011|LC002GLP200EV.pdf',
  'english|2012|LC002ALP100EV.pdf',
  'english|2012|LC002ALP200EV.pdf',
  'english|2012|LC002GLP100EV.pdf',
  'english|2012|LC002GLP200EV.pdf',
  'english|2013|LC002ALP100EV.pdf',
  'english|2013|LC002ALP200EV.pdf',
  'english|2013|LC002GLP100EV.pdf',
  'english|2013|LC002GLP200EV.pdf',
  'english|2014|LC002ALP100EV.pdf',
  'english|2014|LC002ALP200EV.pdf',
  'english|2014|LC002GLP100EV.pdf',
  'english|2014|LC002GLP200EV.pdf',
  'english|2015|LC002ALP100EV.pdf',
  'english|2015|LC002ALP200EV.pdf',
  'english|2015|LC002GLP100EV.pdf',
  'english|2015|LC002GLP200EV.pdf',
  'english|2016|LC002ALP100EV.pdf',
  'english|2016|LC002ALP200EV.pdf',
  'english|2016|LC002GLP100EV.pdf',
  'english|2016|LC002GLP200EV.pdf',
  'english|2017|LC002ALP100EV.pdf',
  'english|2017|LC002ALP200EV.pdf',
  'english|2017|LC002GLP100EV.pdf',
  'english|2017|LC002GLP200EV.pdf',
  'english|2018|LC002ALP100EV.pdf',
  'english|2018|LC002ALP200EV.pdf',
  'english|2018|LC002GLP100EV.pdf',
  'english|2018|LC002GLP200EV.pdf',
  'english|2019|LC002ALP100EV.pdf',
  'english|2019|LC002ALP200EV.pdf',
  'english|2019|LC002GLP100EV.pdf',
  'english|2019|LC002GLP200EV.pdf',
  'english|2020|LC002ALP100EV.pdf',
  'english|2020|LC002ALP200EV.pdf',
  'english|2020|LC002GLP100EV.pdf',
  'english|2020|LC002GLP200EV.pdf',
  'english|2021|LC002ALP100EV.pdf',
  'english|2021|LC002ALP200EV.pdf',
  'english|2021|LC002GLP100EV.pdf',
  'english|2021|LC002GLP200EV.pdf',
  'english|2022|LC002ALP100EV.pdf',
  'english|2022|LC002ALP200EV.pdf',
  'english|2022|LC002GLP100EV.pdf',
  'english|2022|LC002GLP200EV.pdf',
  'english|2023|LC002ALP100EV.pdf',
  'english|2023|LC002ALP200EV.pdf',
  'english|2023|LC002GLP100EV.pdf',
  'english|2023|LC002GLP200EV.pdf',
  'english|2024|LC002ALP100EV.pdf',
  'english|2024|LC002ALP200EV.pdf',
  'english|2024|LC002GLP100EV.pdf',
  'english|2024|LC002GLP200EV.pdf',
  'english|2025|LC002ALP100EV.pdf',
  'english|2025|LC002ALP200EV.pdf',
  'english|2025|LC002GLP100EV.pdf',
  'english|2025|LC002GLP200EV.pdf',
  // English deferred sittings, published paper by paper (english_publish.py): reviewed deferred answer maps.
  'english|2025|LC002ALP100EV-deferred.pdf',
  'english|2025|LC002ALP200EV-deferred.pdf',
  'english|2024|LC002ALP100EV-deferred.pdf',
  'english|2024|LC002ALP200EV-deferred.pdf',
  'english|2024|LC002GLP100EV-deferred.pdf',
  'english|2024|LC002GLP200EV-deferred.pdf',
  'english|2023|LC002ALP100EV-deferred.pdf',
  'english|2023|LC002ALP200EV-deferred.pdf',
  'english|2022|LC002ALP100EV-deferred.pdf',
  'english|2022|LC002ALP200EV-deferred.pdf',
  'english|2022|LC002GLP100EV-deferred.pdf',
  'english|2022|LC002GLP200EV-deferred.pdf',
  'english|2026|LC002ALP100EV.pdf',
  'english|2026|LC002ALP200EV.pdf',
  'english|2026|LC002GLP100EV.pdf',
  'english|2026|LC002GLP200EV.pdf',
  // Agricultural Science's 2023 Higher deferred sitting (deferred lane): its reviewed answer map, hosted.
  'agricultural-science|2023|LC024ALP000EV-deferred.pdf',
]);

export const hostedAnswersUrl = (year: number, fileid: string) =>
  `/paper-answers/${year}/${encodeURIComponent(fileid)}.json`;

/** These papers have two established numbering systems. Keep both identities.
 * Lithuanian retains 21 full-paper reading parts and five Atlas questions;
 * 2012 Ordinary Home Economics retains its earlier Section C link numbers.
 * The reviewed whole-question maps serve Atlas cards and their focused reader;
 * the full-paper maps retain every reading part plus the three written tasks. */
export const HOSTED_TOPIC_ANSWER_OVERRIDES = new Set([
  // Mandarin's legacy map calls printed Q6 '5'; Atlas uses the printed question numbers.
  'mandarin-chinese|2022|LC566GLP000EV.pdf',
  'mandarin-chinese|2023|LC566GLP000EV.pdf',
  'mandarin-chinese|2024|LC566GLP000EV.pdf',
  'mandarin-chinese|2025|LC566GLP000EV.pdf',
  // Written questions have separate legacy-paragraph and Atlas identities.
  'portuguese|2023|LC018ALP000EV.pdf',
  'portuguese|2023|LC018ALP000IV.pdf',
  'portuguese|2023|LC018GLP000IV.pdf',
  'portuguese|2025|LC018GLP000IV.pdf',
  'portuguese|2022|LC018GLP000EV.pdf',
  'portuguese|2022|LC018GLP000IV.pdf',
  'home-economics-s-and-s|2012|LC098GLP000EV.pdf',
  'lithuanian|2024|LC550ALP000EV.pdf',
  'lithuanian|2024|LC550ALP000IV.pdf',
  'lithuanian|2025|LC550ALP000EV.pdf',
  'lithuanian|2025|LC550ALP000IV.pdf',
]);

export const hostedTopicAnswersUrl = (year: number, fileid: string) =>
  `/paper-topic-answers/${year}/${encodeURIComponent(fileid)}.json`;

/** Prefer a committed, visually audited answer map over a missing/stale live
 * Storage sidecar. All other papers continue to use Storage. */
export const preferredAnswersUrl = (
  subjectId: string,
  year: number,
  fileid: string,
  storageUrl: string,
  context: 'paper' | 'topic' = 'paper',
) => context === 'topic' && HOSTED_TOPIC_ANSWER_OVERRIDES.has(`${subjectId}|${year}|${fileid}`)
  ? hostedTopicAnswersUrl(year, fileid)
  : HOSTED_ANSWER_OVERRIDES.has(`${subjectId}|${year}|${fileid}`)
    ? hostedAnswersUrl(year, fileid)
    : storageUrl;

/**
 * Subjects whose classic Storage sidecar uses a DIFFERENT question numbering
 * than the Topic Vault tags, so the hosted paper-anchors (generated to match
 * the tags) must be tried FIRST — otherwise the vault serves crops the tags
 * don't describe.
 *
 * Geography: a 2010-2019 booklet prints Part One (Q1..12) and then Part Two,
 * which restarts at Q1. The classic sidecar (built for the full-paper Viewer)
 * anchors Part Two only, and the live Higher sidecars stop at Q12. The hosted
 * anchors (scripts/markbank/authoring/geography_atlas_anchors.py) carry both
 * runs as a section-restart map: Part Two keeps n with the sidecar's own
 * coordinates (plus the Higher option essays, Q13..24), and Part One files as
 * n = 1000 + its printed number, as the Atlas tags do. Only they can show a
 * Part One question, so they are used for every shared-booklet tag.
 * (jc-italian / jc-french have the mirror problem the other way — their hosted
 * anchors are printed-numbered while the tags are reading-section-numbered — so
 * those anchors are REMOVED rather than preferred; see the audit.)
 *
 * Irish (TV-12): the LIVE Storage sidecars for Paper 2 (HL and OL) are STALE
 * early maps that anchor the léamhthuiscint passage's numbered PARAGRAPHS
 * (HL: 6 q, non-monotonic; OL: 5 q on the passage pages) — not the reading
 * questions the tags number 1..12 / 1..10. The corrected scheme-mapped
 * sidecars exist in scripts/paper-trail/answers/ but can't be uploaded while
 * Storage credentials are blocked (task #94), so without this preference the
 * vault serves paragraph crops. Every tagged irish fileid has hosted anchors
 * (HL P2 2013-25, OL P2 2013-25, foundation aural 2010-11 — the latter's
 * Storage sidecar 404s anyway, so it changes nothing there). When #94 lands
 * and the corrected answers/ sidecars go live, remove 'irish' from this map
 * to restore the richer crop+reveal maps.
 *
 * Japanese's reviewed Storage maps were published on 2 December 2026. All 101
 * maps match the committed source bytes, so it uses the normal Storage-first
 * route. The hosted paper anchors still overlay their audited crop metadata;
 * japaneseAnswerServing.test.ts preserves all 1,374 tagged question crops.
 *
 * German: the legacy Topic Atlas numbering enumerates reading questions while
 * several Storage maps insert grammar and short-writing cards into the same
 * numeric run. The complete audited hosted set uses stable semantic identities
 * for all 100 written/aural variants, so it must win until matching answer maps
 * are uploaded; otherwise (for example) a retained Reading Q5 can open the
 * Storage map's Grammar Q5.
 *
 * Religious Education: the classic sidecars are uneven section maps (some
 * editions expose only the numbered Section-A questions, others omit whole
 * lettered sections). The audited hosted maps use one stable card for every
 * printed section across all 58 local editions, including the five index
 * variants without a classic answer map. Prefer them until the complete
 * section maps are uploaded; inline answer reveal remains honestly disabled.
 *
 * The preference is PER-FILEID, not per-subject (TV-Q audit finding 1): the
 * geography dual-numbering conflict only exists on the combined-era single
 * booklets (…LP000…, one PDF carrying both Part One 1..12 and Part Two 1..12).
 * The split-era 2020+ booklets (…LP042/LP043…) have unambiguous numbering,
 * correct Storage sidecars, and NO hosted anchors — a blanket subject rule
 * starved them into the "can't be shown as a crop yet" fallback.
 */
export const VAULT_PREFER_ANCHORS = new Map<string, (fileid: string) => boolean>([
  ['geography', fileid => fileid.includes('LP000')],
  ['german', () => true],
  ['irish', () => true],
  ['religious-education', () => true],
]);

/**
 * Single papers (subject|year|fileid) whose Storage sidecar is numbered against a
 * different run than their Atlas rows. The ten Lithuanian overrides were
 * retired after six corrected Storage maps were verified and the four Higher
 * numbering conflicts received separate, reviewed maps for each context.
 */
export const VAULT_PREFER_ANCHOR_PAPERS = new Set<string>();

/** Ordered answer-map candidates. Normally the verified Storage sidecar first
 *  (it may carry scheme crops), then the hosted paper-only anchors. But for a
 *  numbering-conflict subject (VAULT_PREFER_ANCHORS) the classic Storage sidecar
 *  is systematically numbered against a DIFFERENT question run than the tags
 *  (geography: Part-Two essays vs the tags' Part-One shorts), so it is WRONG for
 *  every vault tag — we use only the hosted anchors, and a paper with no anchor
 *  falls back honestly to "open in the full paper" rather than showing the wrong
 *  crop. */
export const answerMapUrls = (r: ResolvedSibling): string[] =>
  r.preferAnchors ? [r.anchorsUrl] : [r.answersUrl, r.anchorsUrl];

/**
 * Shape guard for a fetched answer map. Firebase Hosting rewrites every
 * unknown path to index.html with HTTP 200, so a missing hosted sidecar comes
 * back as HTML (JSON parse fails) — and any other valid-JSON-but-wrong-shape
 * response must also read as a miss, never reach the renderer.
 */
export function isAnswerMap(v: unknown): v is PaperAnswerMap {
  if (typeof v !== 'object' || v === null) return false;
  const m = v as Record<string, unknown>;
  if (typeof m.paperFileid !== 'string' || !Array.isArray(m.q) || m.q.length === 0) return false;
  if (
    m.maxCropPages !== undefined
    && (!Number.isInteger(m.maxCropPages) || (m.maxCropPages as number) < 1 || (m.maxCropPages as number) > 10)
  ) return false;
  return m.q.every((q: unknown) => {
    if (typeof q !== 'object' || q === null) return false;
    const x = q as Record<string, unknown>;
    return (
      typeof x.n === 'string' &&
      typeof x.pP === 'number' && x.pP >= 1 &&
      Array.isArray(x.pY) && x.pY.length === 2 && x.pY.every(y => typeof y === 'number') &&
      Array.isArray(x.region) &&
      (x.mode === 'crop' || x.mode === 'pagejump')
    );
  });
}

/**
 * Preserve a verified scheme map while overlaying the independently audited
 * paper-side coordinates from a hosted paper-only map. This matters when the
 * classic answer map has a correct scheme crop but only a one-page paper start
 * anchor (for example Computer Science Section C). No scheme field is taken
 * from the paper-only map.
 */
export function mergePaperAnchorMetadata(
  answerMap: PaperAnswerMap,
  paperMap: PaperAnswerMap,
  n: string,
): PaperAnswerMap {
  if (
    paperMap.paperOnly !== 1
    || answerMap.paperOnly === 1
    || answerMap.paperFileid !== paperMap.paperFileid
  ) return answerMap;
  const answerQuestion = answerMap.q.find(question => question.n === n);
  const paperQuestion = paperMap.q.find(question => question.n === n);
  if (!answerQuestion || !paperQuestion) return answerMap;

  const mergedQuestion = {
    ...answerQuestion,
    pP: paperQuestion.pP,
    pY: [...paperQuestion.pY] as [number, number],
    ...(paperQuestion.paperRegion ? { paperRegion: paperQuestion.paperRegion } : {}),
    ...(paperQuestion.endP !== undefined ? { endP: paperQuestion.endP } : {}),
    ...(paperQuestion.endY !== undefined ? { endY: paperQuestion.endY } : {}),
    ...(paperQuestion.printOrder !== undefined ? { printOrder: paperQuestion.printOrder } : {}),
    ...(paperQuestion.label ? { label: paperQuestion.label } : {}),
    ...(paperQuestion.audioMaterial ? { audioMaterial: paperQuestion.audioMaterial } : {}),
    ...(paperQuestion.practiceInstruction ? { practiceInstruction: paperQuestion.practiceInstruction } : {}),
  };
  const maxCropPages = Math.max(
    answerMap.maxCropPages ?? 0,
    paperMap.maxCropPages ?? 0,
  );
  return {
    ...answerMap,
    ...(maxCropPages ? { maxCropPages } : {}),
    q: answerMap.q.map(question => question.n === n ? mergedQuestion : question),
  };
}

const cycleById = new Map(PAPER_TRAIL_SUBJECTS.map(s => [s.id, s.cycle]));

/** In-memory memo — the vault feed resolves the same tuple repeatedly. */
const memo = new Map<string, ResolvedSibling | null>();

export function resolveSibling(t: TopicSibling): ResolvedSibling | null {
  const key = `${t.subjectId}|${t.year}|${t.level}|${t.lang}|${t.fileid}`;
  if (memo.has(key)) return memo.get(key)!;
  const cycle = cycleById.get(t.subjectId);
  // The entry that holds this paper, not the first for the year, level and
  // language: a deferred sitting is an entry of its own listed after June's,
  // and looking for "…-deferred.pdf" among June's papers found nothing, so
  // all 927 deferred Atlas questions fell back to "can't be shown as a crop".
  const item = findIndexedItem(t.subjectId, t.year, t.level, t.lang, t.fileid)?.item;
  const out: ResolvedSibling | null = cycle && item
    ? {
        paperUrl: paperUrl(paperStoragePath(cycle, t.subjectId, t.year, 'paper', item.doc.f)),
        schemeUrl: item.scheme
          ? paperUrl(paperStoragePath(cycle, t.subjectId, t.year, 'scheme', item.scheme.f))
          : null,
        answersUrl: preferredAnswersUrl(
          t.subjectId,
          t.year,
          item.doc.f,
          paperUrl(paperAnswersPath(cycle, t.subjectId, t.year, item.doc.f)),
          'topic',
        ),
        anchorsUrl: hostedAnchorsUrl(t.year, item.doc.f),
        paperLabel: item.label,
        preferAnchors: !HOSTED_ANSWER_OVERRIDES.has(`${t.subjectId}|${t.year}|${item.doc.f}`)
          && ((VAULT_PREFER_ANCHORS.get(t.subjectId)?.(item.doc.f) ?? false)
            || VAULT_PREFER_ANCHOR_PAPERS.has(`${t.subjectId}|${t.year}|${item.doc.f}`)),
      }
    : null;
  memo.set(key, out);
  return out;
}
