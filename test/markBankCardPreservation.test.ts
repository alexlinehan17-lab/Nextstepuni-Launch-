import { LCVP_OLDER_ADDED_IDS } from './fixtures/lcvpOlderReviewed';
import { LCVP_APPROVED_ADDED_IDS } from './fixtures/lcvpApprovedAdded';
import { LCVP_DEFERRED_ADDED_IDS } from './fixtures/lcvpDeferredReviewed';
import { LCVP_BATCH4_ADDED_IDS } from './fixtures/lcvpBatch4Added';
import { LCVP_BATCH5_ADDED_IDS } from './fixtures/lcvpBatch5Added';
import { LCVP_BATCH6_ADDED_IDS } from './fixtures/lcvpBatch6Added';
import mathsLaunchBaseline from '../scripts/markbank/mathematics/launch-baseline.json';
import mathsLaunchReview from '../scripts/markbank/mathematics/launch-reconciliation.json';
import mathsChoicePolicy from '../scripts/markbank/mathematics/choice-policy.json';
import { CARDS as MATHS_FOUNDATION } from '../components/MarkBank/cards/maths/foundation';
import { CONSTRUCTION_2015_HIGHER_REVIEWED_IDS, CONSTRUCTION_2015_ORDINARY_REVIEWED_IDS } from './fixtures/construction2015Reviewed';
import { CONSTRUCTION_2026_HIGHER_REVIEWED_IDS, CONSTRUCTION_2026_ORDINARY_REVIEWED_IDS } from './fixtures/construction2026Reviewed';
import { CONSTRUCTION_2025_HIGHER_ADDED_IDS, CONSTRUCTION_2025_ORDINARY_ADDED_IDS } from './fixtures/construction2025Reviewed';
import { CONSTRUCTION_2024_HIGHER_ADDED_IDS, CONSTRUCTION_2024_ORDINARY_ADDED_IDS } from './fixtures/construction2024Reviewed';
import { CONSTRUCTION_2023_HIGHER_ADDED_IDS, CONSTRUCTION_2023_ORDINARY_ADDED_IDS } from './fixtures/construction2023Reviewed';
import { CONSTRUCTION_REVIEWED_HIGHER_ADDED_IDS, CONSTRUCTION_REVIEWED_ORDINARY_ADDED_IDS } from './fixtures/constructionReviewedPapers';
import { LCVP_2014_ADDED_IDS, LCVP_2015_ADDED_IDS, LCVP_2016_ADDED_IDS, LCVP_2017_ADDED_IDS, LCVP_2018_ADDED_IDS, LCVP_2019_ADDED_IDS, LCVP_2020_ADDED_IDS, LCVP_2021_ADDED_IDS, LCVP_2022_ADDED_IDS, LCVP_2023_ADDED_IDS, LCVP_2024_ADDED_IDS, LCVP_2025_ADDED_IDS, LCVP_2026_ADDED_IDS } from './fixtures/lcvpReviewed';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Frozen card-identity baseline. Curriculum migrations may remap topic metadata
 * but must never silently remove or replace a Mark Bank card. The hash is over
 * sorted stable card IDs, not topic IDs, so a legitimate canonical-topic
 * migration leaves this test green.
 *
 * When genuinely adding cards, update the affected count/hash only after
 * checking that all previous IDs remain present. Never refresh this baseline to
 * conceal a deletion.
 */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { CARDS as BIO_HIGHER } from '../components/MarkBank/cards/biology/higher';
import { CARDS as BIO_ORDINARY } from '../components/MarkBank/cards/biology/ordinary';
import { CARDS as CHEM_HIGHER } from '../components/MarkBank/cards/chemistry/higher';
import { CARDS as CHEM_ORDINARY } from '../components/MarkBank/cards/chemistry/ordinary';
import { CARDS as PHYS_HIGHER } from '../components/MarkBank/cards/physics/higher';
import { CARDS as PHYS_ORDINARY } from '../components/MarkBank/cards/physics/ordinary';
import { CARDS as AGSCI_HIGHER } from '../components/MarkBank/cards/agricultural-science/higher';
import { CARDS as AGSCI_ORDINARY } from '../components/MarkBank/cards/agricultural-science/ordinary';
import { CARDS as BUSINESS_HIGHER } from '../components/MarkBank/cards/business/higher';
import { CARDS as BUSINESS_ORDINARY } from '../components/MarkBank/cards/business/ordinary';
import { CARDS as HOME_EC_HIGHER } from '../components/MarkBank/cards/home-economics/higher';
import { CARDS as HOME_EC_ORDINARY } from '../components/MarkBank/cards/home-economics/ordinary';
import { CARDS as ECON_HIGHER } from '../components/MarkBank/cards/economics/higher';
import { CARDS as ECON_ORDINARY } from '../components/MarkBank/cards/economics/ordinary';
import { CARDS as MATHS_HIGHER } from '../components/MarkBank/cards/maths/higher';
import { CARDS as MATHS_ORDINARY } from '../components/MarkBank/cards/maths/ordinary';
import { CARDS as CONS_HIGHER } from '../components/MarkBank/cards/construction-studies/higher';
import { CARDS as CONS_ORDINARY } from '../components/MarkBank/cards/construction-studies/ordinary';
import { CARDS as ENGLISH_HIGHER } from '../components/MarkBank/cards/english/higher';
import { CARDS as ENGLISH_ORDINARY } from '../components/MarkBank/cards/english/ordinary';
import { CARDS as IRISH_HIGHER } from '../components/MarkBank/cards/irish/higher';
import { CARDS as IRISH_ORDINARY } from '../components/MarkBank/cards/irish/ordinary';
import ordinary2022P2 from '../components/MarkBank/cards/irish/ordinary-2022-p2-authored.json';
import ordinary2021P2 from '../components/MarkBank/cards/irish/ordinary-2021-p2-authored.json';
import ordinary2020P1 from '../components/MarkBank/cards/irish/ordinary-2020-p1-authored.json';
import ordinary2020P2 from '../components/MarkBank/cards/irish/ordinary-2020-p2-authored.json';
import higher2022P2 from '../components/MarkBank/cards/irish/higher-2022-p2-authored.json';
import higher2021P2 from '../components/MarkBank/cards/irish/higher-2021-p2-authored.json';
import higher2020P1 from '../components/MarkBank/cards/irish/higher-2020-p1-authored.json';
import higher2020P2 from '../components/MarkBank/cards/irish/higher-2020-p2-authored.json';
import higher2019P1 from '../components/MarkBank/cards/irish/higher-2019-p1-authored.json';
import higher2019P2 from '../components/MarkBank/cards/irish/higher-2019-p2-authored.json';
import ordinary2019P1 from '../components/MarkBank/cards/irish/ordinary-2019-p1-authored.json';
import ordinary2019P2 from '../components/MarkBank/cards/irish/ordinary-2019-p2-authored.json';
import higher2018P1 from '../components/MarkBank/cards/irish/higher-2018-p1-authored.json';
import higher2018P2 from '../components/MarkBank/cards/irish/higher-2018-p2-authored.json';
import ordinary2018P1 from '../components/MarkBank/cards/irish/ordinary-2018-p1-authored.json';
import ordinary2018P2 from '../components/MarkBank/cards/irish/ordinary-2018-p2-authored.json';
import higher2017P1 from '../components/MarkBank/cards/irish/higher-2017-p1-authored.json';
import higher2017P2 from '../components/MarkBank/cards/irish/higher-2017-p2-authored.json';
import ordinary2017P1 from '../components/MarkBank/cards/irish/ordinary-2017-p1-authored.json';
import ordinary2017P2 from '../components/MarkBank/cards/irish/ordinary-2017-p2-authored.json';
import higher2016P1 from '../components/MarkBank/cards/irish/higher-2016-p1-authored.json';
import higher2016P2 from '../components/MarkBank/cards/irish/higher-2016-p2-authored.json';
import ordinary2016P1 from '../components/MarkBank/cards/irish/ordinary-2016-p1-authored.json';
import ordinary2016P2 from '../components/MarkBank/cards/irish/ordinary-2016-p2-authored.json';
import higher2015P1 from '../components/MarkBank/cards/irish/higher-2015-p1-authored.json';
import higher2015P2 from '../components/MarkBank/cards/irish/higher-2015-p2-authored.json';
import ordinary2015P1 from '../components/MarkBank/cards/irish/ordinary-2015-p1-authored.json';
import ordinary2015P2 from '../components/MarkBank/cards/irish/ordinary-2015-p2-authored.json';
import higher2014P1 from '../components/MarkBank/cards/irish/higher-2014-p1-authored.json';
import higher2014P2 from '../components/MarkBank/cards/irish/higher-2014-p2-authored.json';
import ordinary2014P1 from '../components/MarkBank/cards/irish/ordinary-2014-p1-authored.json';
import ordinary2014P2 from '../components/MarkBank/cards/irish/ordinary-2014-p2-authored.json';
import higher2013P1 from '../components/MarkBank/cards/irish/higher-2013-p1-authored.json';
import higher2013P2 from '../components/MarkBank/cards/irish/higher-2013-p2-authored.json';
import ordinary2013P1 from '../components/MarkBank/cards/irish/ordinary-2013-p1-authored.json';
import ordinary2013P2 from '../components/MarkBank/cards/irish/ordinary-2013-p2-authored.json';
import higher2012P1 from '../components/MarkBank/cards/irish/higher-2012-p1-authored.json';
import higher2012P2 from '../components/MarkBank/cards/irish/higher-2012-p2-authored.json';
import ordinary2012P1 from '../components/MarkBank/cards/irish/ordinary-2012-p1-authored.json';
import ordinary2012P2 from '../components/MarkBank/cards/irish/ordinary-2012-p2-authored.json';
import ordinary2011Aural from '../components/MarkBank/cards/irish/ordinary-2011-aural-authored.json';
import ordinary2011P1 from '../components/MarkBank/cards/irish/ordinary-2011-p1-authored.json';
import ordinary2011P2 from '../components/MarkBank/cards/irish/ordinary-2011-p2-authored.json';
import higher2011Aural from '../components/MarkBank/cards/irish/higher-2011-aural-authored.json';
import higher2011P1 from '../components/MarkBank/cards/irish/higher-2011-p1-authored.json';
import higher2011P2 from '../components/MarkBank/cards/irish/higher-2011-p2-authored.json';
import ordinary2010Aural from '../components/MarkBank/cards/irish/ordinary-2010-aural-authored.json';
import ordinary2010P1 from '../components/MarkBank/cards/irish/ordinary-2010-p1-authored.json';
import ordinary2010P2 from '../components/MarkBank/cards/irish/ordinary-2010-p2-authored.json';
import higher2010Aural from '../components/MarkBank/cards/irish/higher-2010-aural-authored.json';
import higher2010P1 from '../components/MarkBank/cards/irish/higher-2010-p1-authored.json';
import higher2010P2 from '../components/MarkBank/cards/irish/higher-2010-p2-authored.json';
import { CARDS as ART_HIGHER } from '../components/MarkBank/cards/art/higher';
import { CARDS as ART_ORDINARY } from '../components/MarkBank/cards/art/ordinary';
import { CARDS as GEOGRAPHY_HIGHER } from '../components/MarkBank/cards/geography/higher';
import { CARDS as GEOGRAPHY_ORDINARY } from '../components/MarkBank/cards/geography/ordinary';
import geographyReview from '../scripts/markbank/authored/geography-reviewed-audit.json';
import { CARDS as COMPUTER_SCIENCE_HIGHER } from '../components/MarkBank/cards/computer-science/higher';
import { CARDS as COMPUTER_SCIENCE_ORDINARY } from '../components/MarkBank/cards/computer-science/ordinary';
import { CARDS as ENGINEERING_HIGHER } from '../components/MarkBank/cards/engineering/higher';
import { CARDS as ENGINEERING_ORDINARY } from '../components/MarkBank/cards/engineering/ordinary';
import { CARDS as RE_HIGHER } from '../components/MarkBank/cards/religious-education/higher';
import { CARDS as RE_ORDINARY } from '../components/MarkBank/cards/religious-education/ordinary';
import { CARDS as LCVP_COMMON } from '../components/MarkBank/cards/lcvp/common';
import { CARDS as HISTORY_HIGHER } from '../components/MarkBank/cards/history/higher';
import { CARDS as HISTORY_ORDINARY } from '../components/MarkBank/cards/history/ordinary';
import { CARDS as TECHNOLOGY_HIGHER } from '../components/MarkBank/cards/technology/higher';
import { CARDS as TECHNOLOGY_ORDINARY } from '../components/MarkBank/cards/technology/ordinary';
import { CARDS as FRENCH_HIGHER } from '../components/MarkBank/cards/french/higher';
import { CARDS as FRENCH_ORDINARY } from '../components/MarkBank/cards/french/ordinary';
import { FRENCH_WRITING_CARDS } from '../components/MarkBank/cards/french/writing';
import { FRENCH_LISTENING_CARDS } from '../components/MarkBank/cards/french/listening';
import { FRENCH_CLOZE_CARDS } from '../components/MarkBank/cards/french/cloze';
import { FRENCH_READING_CARDS } from '../components/MarkBank/cards/french/reading';
import { FRENCH_DEFERRED_CARDS } from '../components/MarkBank/cards/french/deferred';
import { CARDS as GERMAN_HIGHER } from '../components/MarkBank/cards/german/higher';
import { CARDS as GERMAN_ORDINARY } from '../components/MarkBank/cards/german/ordinary';
import { CARDS as SPANISH_HIGHER } from '../components/MarkBank/cards/spanish/higher';
import { CARDS as SPANISH_ORDINARY } from '../components/MarkBank/cards/spanish/ordinary';
import { CARDS as ITALIAN_HIGHER } from '../components/MarkBank/cards/italian/higher';
import { CARDS as ITALIAN_ORDINARY } from '../components/MarkBank/cards/italian/ordinary';
import { CARDS as RUSSIAN_HIGHER } from '../components/MarkBank/cards/russian/higher';
import { CARDS as RUSSIAN_ORDINARY } from '../components/MarkBank/cards/russian/ordinary';
import russianReviewedSources from '../scripts/markbank/authoring/russian-reviewed-sources.json';
import russianOriginalCardIds from './fixtures/russianOriginalCardIds.json';
import { CARDS as JAPANESE_HIGHER } from '../components/MarkBank/cards/japanese/higher';
import { CARDS as JAPANESE_ORDINARY } from '../components/MarkBank/cards/japanese/ordinary';
import japanese2026HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2026-hl-census.json';
import japanese2026OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2026-ol-census.json';
import japanese2025HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2025-hl-census.json';
import japanese2025OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2025-ol-census.json';
import japanese2024OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2024-ol-census.json';
import japanese2023OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2023-ol-census.json';
import japanese2018OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2018-ol-census.json';
import japanese2018HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2018-hl-census.json';
import japanese2010OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2010-ol-census.json';
import japanese2010HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2010-hl-census.json';
import japanese2011HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2011-hl-census.json';
import japanese2011OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2011-ol-census.json';
import japanese2012OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2012-ol-census.json';
import japanese2012HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2012-hl-census.json';
import japanese2013HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2013-hl-census.json';
import japanese2013OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2013-ol-census.json';
import japanese2014OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2014-ol-census.json';
import japanese2014HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2014-hl-census.json';
import japanese2015OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2015-ol-census.json';
import japanese2015HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2015-hl-census.json';
import japanese2016OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2016-ol-census.json';
import japanese2016HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2016-hl-census.json';
import japanese2017HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2017-hl-census.json';
import japanese2017OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2017-ol-census.json';
import japanese2019OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2019-ol-census.json';
import japanese2019HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2019-hl-census.json';
import japanese2020HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2020-hl-census.json';
import japanese2021OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2021-ol-census.json';
import japanese2021HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2021-hl-census.json';
import japanese2022HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2022-hl-census.json';
import japanese2022OrdinaryCensus from '../scripts/markbank/authoring/reviews/japanese-2022-ol-census.json';
import japanese2023HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2023-hl-census.json';
import japanese2024HigherCensus from '../scripts/markbank/authoring/reviews/japanese-2024-hl-census.json';
import japaneseAliases from '../components/MarkBank/cards/japanese/aliases.json';
import { CARDS as POLISH_HIGHER } from '../components/MarkBank/cards/polish/higher';
import { CARDS as POLISH_ORDINARY } from '../components/MarkBank/cards/polish/ordinary';
import { CARDS as PORTUGUESE_HIGHER } from '../components/MarkBank/cards/portuguese/higher';
import { CARDS as PORTUGUESE_ORDINARY } from '../components/MarkBank/cards/portuguese/ordinary';
import { CARDS as ROMANIAN_HIGHER } from '../components/MarkBank/cards/romanian/higher';
import { CARDS as DUTCH_HIGHER } from '../components/MarkBank/cards/dutch/higher';
import { CARDS as LITHUANIAN_HIGHER } from '../components/MarkBank/cards/lithuanian/higher';
import { CARDS as LITHUANIAN_ORDINARY } from '../components/MarkBank/cards/lithuanian/ordinary';
import { CARDS as LATVIAN_HIGHER } from '../components/MarkBank/cards/latvian/higher';
import { CARDS as CZECH_HIGHER } from '../components/MarkBank/cards/czech/higher';
import { CARDS as ARABIC_HIGHER } from '../components/MarkBank/cards/arabic/higher';
import { CARDS as ARABIC_ORDINARY } from '../components/MarkBank/cards/arabic/ordinary';
import { CARDS as HEBREW_STUDIES_HIGHER } from '../components/MarkBank/cards/hebrew-studies/higher';
import { CARDS as HEBREW_STUDIES_ORDINARY } from '../components/MarkBank/cards/hebrew-studies/ordinary';
import { CARDS as AGREEK_HIGHER } from '../components/MarkBank/cards/ancient-greek/higher';
import { CARDS as AGREEK_ORDINARY } from '../components/MarkBank/cards/ancient-greek/ordinary';
import { CARDS as MGREEK_HIGHER } from '../components/MarkBank/cards/modern-greek/higher';
import { CARDS as CLAS_HIGHER } from '../components/MarkBank/cards/classical-studies/higher';
import { CARDS as CLAS_ORDINARY } from '../components/MarkBank/cards/classical-studies/ordinary';
import { CARDS as LATIN_HIGHER } from '../components/MarkBank/cards/latin/higher';
import { CARDS as MUSIC_HIGHER } from '../components/MarkBank/cards/music/higher';
import { CARDS as MUSIC_ORDINARY } from '../components/MarkBank/cards/music/ordinary';
import { CARDS as LATIN_ORDINARY } from '../components/MarkBank/cards/latin/ordinary';
import { CARDS as APPLIED_MATHS_HIGHER } from '../components/MarkBank/cards/applied-maths/higher';
import { CARDS as APPLIED_MATHS_ORDINARY } from '../components/MarkBank/cards/applied-maths/ordinary';
import { CARDS as POLITICS_HIGHER } from '../components/MarkBank/cards/politics-and-society/higher';
import { CARDS as POLITICS_ORDINARY } from '../components/MarkBank/cards/politics-and-society/ordinary';
import { CARDS as ACCOUNTING_HIGHER } from '../components/MarkBank/cards/accounting/higher';
import { CARDS as ACCOUNTING_ORDINARY } from '../components/MarkBank/cards/accounting/ordinary';
import { CARD_ID_ALIASES } from '../components/MarkBank/cardAliases';
import PE_FROZEN_MANIFEST from '../scripts/markbank/authored/physical-education.json';
import businessOriginals from '../scripts/markbank/authored/business.json';
import businessReviewed from '../components/MarkBank/cards/business/rubric-authored.json';
import businessRoutePools from '../components/MarkBank/cards/business/route-pools.json';
import businessDeferred from '../components/MarkBank/cards/business/deferred-authored.json';
import { expandBusinessRoutePools } from '../components/MarkBank/cards/business/routes.mjs';
import agriculturalReview from '../scripts/markbank/authored/agricultural-science-reviewed-tasks.json';
import biologyReview from '../scripts/markbank/authored/biology-review-audit.json';
import physicsReview from '../scripts/markbank/authored/physics-review-audit.json';
import publishedEnglishHigher from '../components/MarkBank/cards/english/published-higher.json';
import publishedEnglishOrdinary from '../components/MarkBank/cards/english/published-ordinary.json';

import { CARDS as BULGARIAN_HIGHER } from '../components/MarkBank/cards/bulgarian/higher';
import { CARDS as CROATIAN_HIGHER } from '../components/MarkBank/cards/croatian/higher';
import { CARDS as DANISH_HIGHER } from '../components/MarkBank/cards/danish/higher';
import { CARDS as ESTONIAN_HIGHER } from '../components/MarkBank/cards/estonian/higher';
import { CARDS as FINNISH_HIGHER } from '../components/MarkBank/cards/finnish/higher';
import { CARDS as HUNGARIAN_HIGHER } from '../components/MarkBank/cards/hungarian/higher';
import { CARDS as MANDARIN_CHINESE_HIGHER } from '../components/MarkBank/cards/mandarin-chinese/higher';
import { CARDS as MANDARIN_CHINESE_ORDINARY } from '../components/MarkBank/cards/mandarin-chinese/ordinary';
import { CARDS as SLOVAKIAN_HIGHER } from '../components/MarkBank/cards/slovakian/higher';
import { CARDS as SLOVENIAN_HIGHER } from '../components/MarkBank/cards/slovenian/higher';
import { CARDS as SWEDISH_HIGHER } from '../components/MarkBank/cards/swedish/higher';
import { CARDS as UKRAINIAN_HIGHER } from '../components/MarkBank/cards/ukrainian/higher';
import { CARDS as MALTESE_HIGHER } from '../components/MarkBank/cards/maltese/higher';
import { CARDS as DCG_HIGHER } from '../components/MarkBank/cards/dcg/higher';
import { CARDS as DCG_ORDINARY } from '../components/MarkBank/cards/dcg/ordinary';
import { CARDS as PE_HIGHER } from '../components/MarkBank/cards/physical-education/higher';
import { CARDS as PE_ORDINARY } from '../components/MarkBank/cards/physical-education/ordinary';
// Additive partial-review routes are checked separately while the original
// Irish 215-ID hash stays frozen. Do not refresh it during the archive audit.
// The 2022/2024 optional-drama routes were withdrawn on 2026-10-12 (branch-only, never
// live): the live 2B(a) card now carries the optional film or play. The 2022 3B(a) device
// routes (-iomhanna, -codarsnacht, -mothuchain) were withdrawn on 2026-11-04 the same way
// (decision 4): the live 3B(a) card carries the printed choice.
const addedIrishRoutes = new Set([
  'irish-2022-hl-p2-prose-2a-a-an-lasair-choille',
  'irish-2024-hl-p2-prose-2a-a-an-lasair-choille',
  ...['a','b'].flatMap(passage => [1,2,3,4,5].flatMap(number =>
    ['a','bi','bii'].map(part => `irish-2024-hl-p2-reading-${passage}-q${number}-${part}`))),
  ...['a','b'].flatMap(passage => ['a','b'].map(part => `irish-2024-hl-p2-reading-${passage}-q6-${part}`)),
  ...['1-bi','4-bi','4-bii','5-bii'].flatMap(key => [1,2].map(slot => `irish-2024-hl-p2-reading-b-q${key}-${slot}`)),
  ...[1,2].map(slot => `irish-2024-hl-p2-reading-b-q6-b-${slot}`),
  // 2026 Higher Paper 1, paper-reviewed 2026-10-11: 23 listening questions and 9 composition titles.
  ...['a-f1-q1a','a-f1-q1b','a-f1-q2','a-f1-q3','a-f2-q1','a-f2-q2','a-f2-q3',
    'b-c1-first-q1','b-c1-first-q2','b-c1-first-q3','b-c1-second-q1','b-c1-second-q2',
    'b-c2-first-q1','b-c2-first-q2','b-c2-first-q3','b-c2-second-q1','b-c2-second-q2','b-c2-second-q3',
    'c-p1-q1','c-p1-q2','c-p1-q3','c-p2-q1','c-p2-q2'].map(key => `irish-2026-hl-p1-listening-${key}`),
  ...['a-a','a-b','a-c','a-d','a-e','b-a','b-b','c-a','c-b'].map(key => `irish-2026-hl-p1-composition-${key}`),
  // 2026 Higher Paper 2, paper-reviewed 2026-10-11: 56 reading cards and 16 literature routes.
  ...['a','b'].flatMap(passage => [1,2,3,4,5,6].flatMap(number => [
    `irish-2026-hl-p2-reading-${passage}-q${number}`,
    ...(number === 6 ? ['a','b'] : ['a','bi','bii']).map(part => `irish-2026-hl-p2-reading-${passage}-q${number}-${part}`),
  ])),
  ...['a-q6-b','b-q1-bii','b-q2-bi','b-q2-bii','b-q4-bii'].flatMap(key => [1,2].map(slot => `irish-2026-hl-p2-reading-${key}-${slot}`)),
  ...['prose-2a-a-caca-milis','prose-2a-a-an-lasair-choille','prose-2a-b','prose-2b-a','prose-2b-b',
    'poetry-3a-a','poetry-3a-b','poetry-3b-a','poetry-3b-b',
    'literature-4-a','literature-4-b','literature-4-c','literature-4-d','literature-4-e','literature-4-f'].map(key => `irish-2026-hl-p2-${key}`),
  // 2025 Higher Paper 2 (reviewed 2026-10-11): every published reading part beside the
  // retained whole questions, the 1 + 1 answer slots and the 6 + 6 point slots.
  ...['a','b'].flatMap(p => [1,2,3,4,5].flatMap(q => ['a','bi','bii'].map(part => `reading-${p}-q${q}-${part}`))
    .concat([`reading-${p}-q6-a`, `reading-${p}-q6-b`, `reading-${p}-q6-b-1`, `reading-${p}-q6-b-2`]))
    .concat(['reading-a-q5-bi','reading-b-q2-bi','reading-b-q4-bi','reading-b-q5-bi','reading-b-q5-bii'].flatMap(key => [`${key}-1`, `${key}-2`]))
    .map(key => `irish-2025-hl-p2-${key}`),
  // 2023 Higher Paper 2 (reviewed 2026-10-12): every published reading part, the 1 + 1 answer
  // slots and the A 6(b) trait slots (B 6(b) is opinion + two points inside one response).
  ...['a','b'].flatMap(p => [1,2,3,4,5].flatMap(q => ['a','bi','bii'].map(part => `reading-${p}-q${q}-${part}`))
    .concat([`reading-${p}-q6-a`, `reading-${p}-q6-b`]))
    .concat(['reading-a-q6-b','reading-a-q3-bi','reading-a-q4-bi','reading-b-q2-bii','reading-b-q3-bi','reading-b-q3-bii'].flatMap(key => [`${key}-1`, `${key}-2`]))
    .map(key => `irish-2023-hl-p2-${key}`),
  // 2022 onwards (archive review batch 2, 2026-11-04): each reviewed paper's practice cards, listed in its own file.
  ...higher2022P2.cards.map(card => card.id),
  ...higher2021P2.cards.map(card => card.id),
  // 2020 onwards: papers with no legacy cards, carded new from their reviewed paper and scheme.
  ...higher2020P1.cards.map(card => card.id),
  ...higher2020P2.cards.map(card => card.id),
  ...higher2019P1.cards.map(card => card.id),
  ...higher2019P2.cards.map(card => card.id),
  ...higher2018P1.cards.map(card => card.id),
  ...higher2018P2.cards.map(card => card.id),
  ...higher2017P1.cards.map(card => card.id),
  ...higher2017P2.cards.map(card => card.id),
  ...higher2016P1.cards.map(card => card.id),
  ...higher2016P2.cards.map(card => card.id),
  ...higher2015P1.cards.map(card => card.id),
  ...higher2015P2.cards.map(card => card.id),
  ...higher2014P1.cards.map(card => card.id),
  ...higher2014P2.cards.map(card => card.id),
  ...higher2013P1.cards.map(card => card.id),
  ...higher2013P2.cards.map(card => card.id),
  ...higher2012P1.cards.map(card => card.id),
  ...higher2012P2.cards.map(card => card.id),
  ...higher2011Aural.cards.map(card => card.id),
  ...higher2011P1.cards.map(card => card.id),
  ...higher2011P2.cards.map(card => card.id),
  ...higher2010Aural.cards.map(card => card.id),
  ...higher2010P1.cards.map(card => card.id),
  ...higher2010P2.cards.map(card => card.id),
]);

// Paper-reviewed Ordinary additions are tracked the same way beside the frozen
// 185-ID Ordinary hash (2026 Ordinary Papers 1 and 2, reviewed 2026-10-11).
// The SEC's deferred Irish sittings (irish_deferred.py, from 2026-11-12, "irish-2025-hl-deferred-p1-…") join as
// additions, each its own sitting and every id new (pinned per level below).
const irishDeferredIds = new Set([...IRISH_HIGHER, ...IRISH_ORDINARY]
  .filter(card => /^irish-\d{4}-(?:hl|ol)-deferred-/.test(card.id)).map(card => card.id));
const addedIrishOrdinaryRoutes = new Set([
  ...['a-f1-q1a','a-f1-q1b','a-f1-q2a','a-f1-q2b','a-f2-q1a','a-f2-q1b','a-f2-q2a','a-f2-q2b',
    'b-c1-first-q1','b-c1-first-q2','b-c1-second-q1','b-c1-second-q2','b-c2-first-q1','b-c2-first-q2','b-c2-second-q1','b-c2-second-q2',
    'c-p1-q1','c-p1-q2','c-p2-q1','c-p2-q2'].map(key => `irish-2026-ol-p1-listening-${key}`),
  // Each printed title once (choice is not a route: no two-section combination cards).
  ...['a-i','a-ii','a-iii','b-i','b-ii','c-i','c-ii','d-i','d-ii'].map(key => `irish-2026-ol-p1-composition-${key}`),
  // 2026 Ordinary Paper 2: ten reading questions and their twenty parts, and the
  // prescribed/optional literature routes with printed sub-questions (no combination cards).
  ...['a','b'].flatMap(p => [1,2,3,4,5].flatMap(q => [`reading-${p}-q${q}`, `reading-${p}-q${q}-a`, `reading-${p}-q${q}-b`]))
    .map(key => `irish-2026-ol-p2-${key}`),
  ...(() => {
    const parts = (route: string, labels: string[]) => [route, ...labels.map(label => `${route}-${label}`)];
    const five = ['i','ii','iii','iv','v'], three = ['i','ii','iii'];
    const routes = [
      ...parts('prose-2a-a-caca-milis', five), ...parts('prose-2a-a-an-lasair-choille', five), 'prose-2a-b', ...parts('prose-2a-c', five),
      // The optional film or play is one card (one grid, one Atlas heading).
      'prose-2b-a', 'prose-2b-b', 'prose-2b-c',
      ...parts('poetry-3a-a', three), ...parts('poetry-3a-b', [...three, 'i-a', 'i-b', 'i-c', 'i-d']), ...parts('poetry-3a-c', three),
      'poetry-3b-a', 'poetry-3b-b', 'poetry-3b-c',
    ];
    return routes.map(key => `irish-2026-ol-p2-${key}`);
  })(),
  // 2025 Ordinary Paper 2 (reviewed 2026-10-12): the twenty reading parts beside the retained
  // whole questions, and each prescribed poem's printed sub-questions (3A(a)(i) has three).
  ...['a','b'].flatMap(p => [1,2,3,4,5].flatMap(q => [`reading-${p}-q${q}-a`, `reading-${p}-q${q}-b`]))
    .concat(['a','b','c'].flatMap(poem => ['i','ii','iii'].map(part => `poetry-3a-${poem}-${part}`)))
    .concat(['a','b','c'].map(slot => `poetry-3a-a-i-${slot}`))
    .map(key => `irish-2025-ol-p2-${key}`),
  // 2024 Ordinary Paper 2 (reviewed 2026-10-12): reading parts, the printed 2A(a)/(b) and 3A
  // sub-questions, the four 3A(b)(i) questions and the An Lasair Choille option of 2A(c).
  ...['a','b'].flatMap(p => [1,2,3,4,5].flatMap(q => [`reading-${p}-q${q}-a`, `reading-${p}-q${q}-b`]))
    .concat(['a','b'].flatMap(text => ['i','ii','iii','iv','v'].map(part => `prose-2a-${text}-${part}`)))
    .concat(['prose-2a-c-an-lasair-choille'])
    .concat(['a','b','c'].flatMap(poem => ['i','ii','iii'].map(part => `poetry-3a-${poem}-${part}`)))
    .concat(['a','b','c','d'].map(slot => `poetry-3a-b-i-${slot}`))
    .map(key => `irish-2024-ol-p2-${key}`),
  // 2023 Ordinary Paper 2 (reviewed 2026-10-13): reading parts, the five 2A(a) Hurlamaboc and nine 3A
  // sub-questions and the An Lasair Choille option of 2A(c).
  ...['a','b'].flatMap(p => [1,2,3,4,5].flatMap(q => [`reading-${p}-q${q}-a`, `reading-${p}-q${q}-b`]))
    .concat(['i','ii','iii','iv','v'].map(part => `prose-2a-a-${part}`))
    .concat(['prose-2a-c-an-lasair-choille'])
    .concat(['a','b','c'].flatMap(poem => ['i','ii','iii'].map(part => `poetry-3a-${poem}-${part}`)))
    .map(key => `irish-2023-ol-p2-${key}`),
  // 2022 onwards (archive review batch 2, 2026-11-04): each reviewed paper's practice cards, listed in its own file.
  ...ordinary2022P2.cards.map(card => card.id),
  ...ordinary2021P2.cards.map(card => card.id),
  // 2020 onwards: papers with no legacy cards, carded new from their reviewed paper and scheme.
  ...ordinary2020P1.cards.map(card => card.id),
  ...ordinary2020P2.cards.map(card => card.id),
  ...ordinary2019P1.cards.map(card => card.id),
  ...ordinary2019P2.cards.map(card => card.id),
  ...ordinary2018P1.cards.map(card => card.id),
  ...ordinary2018P2.cards.map(card => card.id),
  ...ordinary2017P1.cards.map(card => card.id),
  ...ordinary2017P2.cards.map(card => card.id),
  ...ordinary2016P1.cards.map(card => card.id),
  ...ordinary2016P2.cards.map(card => card.id),
  ...ordinary2015P1.cards.map(card => card.id),
  ...ordinary2015P2.cards.map(card => card.id),
  ...ordinary2014P1.cards.map(card => card.id),
  ...ordinary2014P2.cards.map(card => card.id),
  ...ordinary2013P1.cards.map(card => card.id),
  ...ordinary2013P2.cards.map(card => card.id),
  ...ordinary2012P1.cards.map(card => card.id),
  ...ordinary2012P2.cards.map(card => card.id),
  ...ordinary2011Aural.cards.map(card => card.id),
  ...ordinary2011P1.cards.map(card => card.id),
  ...ordinary2011P2.cards.map(card => card.id),
  ...ordinary2010Aural.cards.map(card => card.id),
  ...ordinary2010P1.cards.map(card => card.id),
  ...ordinary2010P2.cards.map(card => card.id),
]);

const decks = [
  // 2026-10-07: new Politics corpus, 17 paper/scheme pairs visually reviewed.
  // No prior Politics IDs existed. All prior subject preservation checks and
  // zero-open/zero-orphan Politics reconciliation passed before this addition.
  // 2026-10-12: 272/814 -> 263/359, deliberately. Choice is not a route: the
  // 498 per-option and per-combination cards (286 for 2023 OL Q2(d) alone,
  // 126 for 2021 OL Q1(l)) rewrote the SEC question and flooded sessions, so
  // each of their 34 printed tasks is now ONE card. None of the 498 IDs was
  // ever on main (checked against origin/main 6652f80cc), so they are removed
  // rather than aliased; every one of the other 588 Politics cards is unchanged.
  ['politics-and-society:higher', POLITICS_HIGHER, 263, '6a1acd6ec5281c832c38795ba97751babef5c5a93aa7653a0d0d4b44f79a6bfe'],
  // Then 359 -> 360: 2021 OL Q1(f)'s printed options sit under two syllabus
  // topics (2.1 civil service; 5.5 NGOs and statutory bodies), so it is one
  // card per topic (AGENTS.md); the single branch-only q1-f ID is replaced.
  ['politics-and-society:ordinary', POLITICS_ORDINARY, 360, '0e1168ab9e3d9fcc06012554ce7ed77336e61b6d00d5f197ce331a3b15cf317b'],
  /* Biology: the 1,359 IDs shipped on main before the paper-by-paper review
   * (673 Higher / 686 Ordinary) are pinned here in the frozen form, as for
   * Business, Economics and the rest: every live 2021-2025 id the review did
   * not add, plus the bio- progress alias keys (frozenIds). The live decks and
   * the review's additions are pinned in 'adds the reviewed Biology sittings'.
   * The history of the live counts: */
  /* 2026-10-11: biology higher 673 -> 861. The 2026 Higher sitting is added
   * from a paper-by-paper review (bio_review_2026_hl.py): 184 tasks at the
   * scheme's own mark boundaries, 188 cards once Q12(c)(ii) and (iii) are
   * expanded into their three printed areas each. Nothing removed: the 673
   * cards from 2021-2025 keep their identity hash, pinned below. */
  /* 2026-10-12: biology higher 861 -> 928. The 2025 Higher sitting is
   * re-reviewed paper by paper (bio_review_2025_hl.py) and corrected in
   * place: all 106 shipped 2025 ids are kept (each mapped to the task it
   * was carding, its old fields recorded in biology-review-audit.json), and
   * the 67 tasks the old cards bundled or missed ship as new ids, one of
   * them (bio-2025-hl-q9-b-ii) an authored card the build had never shipped.
   * The frozen 2021-2025 identity hash is pinned below without them. */
  /* 2026-10-12: biology higher 928 -> 956. The 2024 Higher sitting is
   * re-reviewed the same way (bio_review_2024_hl.py): 134 of its 135 shipped
   * ids are kept (121 corrected, 13 verified), 29 tasks the old cards bundled
   * or missed ship as new ids, and bio-2024-hl-q8-b2, the second half of one
   * printed task the old cards cut in two, is withdrawn with a progress alias
   * to bio-2024-hl-q8-b1. The frozen hash below restores it. */
  /* 2026-10-12: biology higher 956 -> 1019. The 2023 Higher sitting is
   * re-reviewed the same way (bio_review_2023_hl.py): all 113 shipped ids are
   * kept (105 corrected, 8 verified) and 63 tasks the old cards bundled or
   * missed ship as new ids. bio-2023-hl-q14-b-ii-fig, an authored figure twin
   * the build never shipped, is withdrawn without an alias. */
  /* 2026-10-12: biology higher 1019 -> 1067. The 2022 Higher sitting is
   * re-reviewed the same way (bio_review_2022_hl.py): all 142 shipped ids are
   * kept (all corrected) and 48 tasks the old cards bundled or missed ship as
   * new ids. Two authored cards the build never shipped are withdrawn without
   * an alias. */
  /* 2026-10-13: biology higher 1067 -> 1078. The 2021 Higher sitting is
   * re-reviewed the same way (bio_review_2021_hl.py): all 177 shipped ids are
   * kept (168 corrected, 9 verified) and 11 tasks the old cards bundled or
   * missed ship as new ids. */
  /* 2026-10-13: biology higher 1078 -> 1228. The 2020 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2020_hl.py): 149 tasks, 150 cards once Q6(f) is split into
   * its two printed disorders. Every earlier id is unchanged. */
  /* 2026-10-14: biology higher 1228 -> 1376. The 2019 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2019_hl.py): 147 tasks, 148 cards once the four printed
   * routes are split, less Q7(b)(iii) and (iv), which the SEC withdrew as
   * outside the syllabus. Every earlier id is unchanged. */
  /* 2026-10-24: biology higher 1376 -> 1519. The 2018 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2018_hl.py): 137 tasks, 143 cards once the four printed routes
   * are split. Every earlier id is unchanged. */
  /* 2026-10-25: biology higher 1519 -> 1523. 2019 Higher Q7(b)(iii) and (iv),
   * the four tasks the SEC withdrew as outside the syllabus and first kept out
   * of the bank, are carded as printed with the footnote's effect as each
   * row's note (a printed ask is never left out). Every earlier id is
   * unchanged. */
  /* 2026-10-25: biology higher 1523 -> 1664. The 2017 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2017_hl.py): 137 tasks, 141 cards once the four printed routes
   * are split. Every earlier id is unchanged. */
  /* 2026-10-25: biology higher 1664 -> 1829. The 2016 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2016_hl.py): 163 tasks, 165 cards once the two printed routes
   * are split. Every earlier id is unchanged. */
  /* 2026-10-25: biology higher 1829 -> 1983. The 2015 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2015_hl.py): 150 tasks, 154 cards once the printed routes
   * (Q7(c)(i)2 and 3, catalase or pepsin or amylase) are split. Every earlier
   * id is unchanged. */
  /* 2026-10-25: biology higher 1983 -> 2122. The 2014 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2014_hl.py): 139 tasks, 139 cards, no printed routes. Every
   * earlier id is unchanged. */
  /* 2026-10-25: biology higher 2122 -> 2261. The 2013 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2013_hl.py): 139 tasks, 139 cards; Q5 and Q6 are each one
   * whole-question card at the Section A rubric's 20. Every earlier id is
   * unchanged. */
  /* 2026-10-25: biology higher 2261 -> 2410. The 2012 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2012_hl.py): 149 tasks, 149 cards, no printed routes. Every
   * earlier id is unchanged. */
  /* 2026-10-25: biology higher 2410 -> 2565. The 2011 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2011_hl.py): 155 tasks, 155 cards, no printed routes. Every
   * earlier id is unchanged. */
  /* 2026-10-27: biology higher 2565 -> 2705. The 2010 Higher sitting, never
   * carded before, is carded from a paper-by-paper review
   * (bio_review_2010_hl.py): 140 tasks, 140 cards, no printed routes. Every
   * earlier id is unchanged. */
  ['biology:higher', BIO_HIGHER, 673, '45f278ef15f8d35a8a4393a0e8d01d7e5484e73a881844880dc090daeb9ce836'],
  /* 2026-10-11: biology ordinary 686 -> 873. The 2026 Ordinary sitting is
   * added from the same review (bio_review_2026_ol.py): 183 tasks, 187 cards
   * once the four closed choose-one pools (Q7(c), Q13(b)(vi), Q16(c)(vi),
   * Q17(a)(iv)) are expanded, and one task (Q12(b)(ii)2) held over a scheme
   * misprint. Nothing removed: the 686 cards from 2021-2025 keep their
   * identity hash, pinned below. */
  /* 2026-10-12: biology ordinary 873 -> 915. The 2025 Ordinary sitting is
   * re-reviewed paper by paper (bio_review_2025_ol.py) and corrected in
   * place: 132 of its 133 shipped ids are kept, each mapped to the task it
   * was carding (old fields recorded in biology-review-audit.json), and 43
   * tasks the old cards bundled or missed ship as new ids. One shipped id,
   * bio-2025-ol-q16-ciii-fig, duplicated two cards already carding Q16(c)(iii)
   * and (iv); it is withdrawn with a progress alias to bio-2025-ol-q16-c-iii.
   * The frozen 2021-2025 identity hash is pinned below with it restored. */
  /* 2026-10-12: biology ordinary 915 -> 959. The 2024 Ordinary sitting is
   * re-reviewed the same way (bio_review_2024_ol.py): all 124 shipped ids are
   * kept (122 corrected, 2 verified) and 44 tasks the old cards bundled or
   * missed ship as new ids. */
  /* 2026-10-12: biology ordinary 959 -> 1042. The 2023 Ordinary sitting is
   * re-reviewed the same way (bio_review_2023_ol.py): all 99 shipped ids are
   * kept (98 corrected, 1 verified) and 83 tasks the old cards bundled or
   * missed ship as new ids. bio-2023-ol-q16b-ii-v-fig, an authored figure
   * twin the build never shipped, is withdrawn without an alias. */
  /* 2026-10-13: biology ordinary 1042 -> 1060. The 2022 Ordinary sitting is
   * re-reviewed the same way (bio_review_2022_ol.py): all 166 shipped ids are
   * kept (156 corrected, 10 verified) and 18 tasks the old cards bundled or
   * missed ship as new ids. bio-2022-ol-q16-a-ii-fig, an authored figure twin
   * the build never shipped, is withdrawn without an alias. */
  /* 2026-10-13: biology ordinary 1060 -> 1092. The 2021 Ordinary sitting is
   * re-reviewed the same way (bio_review_2021_ol.py): all 164 shipped ids are
   * kept (153 corrected, 11 verified) and 32 tasks the old cards bundled or
   * missed ship as new ids. Four authored figure twins the build never
   * shipped are withdrawn without an alias. */
  /* 2026-10-14: biology ordinary 1092 -> 1278. The 2020 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2020_ol.py): 186 tasks, 186 cards. Every earlier id is
   * unchanged. */
  /* 2026-10-24: biology ordinary 1278 -> 1404. The 2019 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2019_ol.py): 126 tasks, 126 cards; seven parts whose scheme
   * prints answers but no per-response tariff they fit are each one whole-part
   * card at the printed part total, every row unpriced. Every earlier id is
   * unchanged. */
  /* 2026-10-25: biology ordinary 1404 -> 1577. The 2018 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2018_ol.py): 173 tasks, 173 cards. Every earlier id is
   * unchanged. */
  /* 2026-10-25: biology ordinary 1577 -> 1748. The 2017 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2017_ol.py): 170 tasks, 171 cards once Q11(c)(iv)'s plant or
   * animal route is split. Every earlier id is unchanged. */
  /* 2026-10-25: biology ordinary 1748 -> 1914. The 2016 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2016_ol.py): 166 tasks, 166 cards, each of the two printed
   * routes (Q4(e) arthritis or osteoporosis, Q15(c)(vi) Parkinson's disease or
   * paralysis) authored as its own task. Every earlier id is unchanged. */
  /* 2026-10-25: biology ordinary 1914 -> 2077. The 2015 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2015_ol.py): 163 tasks, 163 cards, no printed routes. Every
   * earlier id is unchanged. */
  /* 2026-10-25: biology ordinary 2077 -> 2238. The 2014 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2014_ol.py): 161 tasks, 161 cards, no printed routes. Every
   * earlier id is unchanged. */
  /* 2026-10-25: biology ordinary 2238 -> 2395. The 2013 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2013_ol.py): 157 tasks, 157 cards; Section B's Q7, Q8 and Q9
   * (a) are each one whole-part card at the rubric's 6. Every earlier id is
   * unchanged. */
  /* 2026-10-25: biology ordinary 2395 -> 2526. The 2012 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2012_ol.py): 131 tasks, 131 cards; Section A's six questions
   * are each one whole-question card at 20. Every earlier id is unchanged. */
  /* 2026-10-27: biology ordinary 2526 -> 2669. The 2011 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2011_ol.py): 143 tasks, 143 cards; Question 11's three parts
   * are each one whole-part card at the paper's printed part total. Every
   * earlier id is unchanged. */
  /* 2026-10-27: biology ordinary 2669 -> 2833. The 2010 Ordinary sitting,
   * never carded before, is carded from a paper-by-paper review
   * (bio_review_2010_ol.py): 164 tasks, 164 cards; Q11(c)(vii) is left open
   * (its scheme prints no answer; excluded with that page evidence on
   * 2026-10-27, no card). Every earlier id is unchanged. */
  /* 2026-10-28: biology ordinary 2833 -> 2834. Every printed ask gets a card
   * (Alex, 2026-10-28): 2010 Ordinary Q11(c)(vii), excluded the day before, is
   * carded as bio-2010-ol-q11-c-vii, its one row "The scheme prints no answer
   * for this part." (scheme p7 prints no (vii) row). The 2010 Ordinary review
   * is now 165 tasks, 165 cards. Every earlier id is unchanged. */
  /* 2026-10-28: biology ordinary 2834 -> 2835. The last Biology exclusion,
   * 2026 Ordinary Q12(b)(ii)2 (excluded 2026-10-12), is carded as
   * bio-2026-ol-q12-b-ii-2 under the same rule: both rows the scheme's printed
   * "Rr", the second row's note saying the scheme's own phenotype for that row
   * is White, so its genotype is the SEC's misprint. The 2026 Ordinary review
   * is now 183 tasks, 188 cards. Every earlier id is unchanged. */
  ['biology:ordinary', BIO_ORDINARY, 686, '5792567a2b95584be782d44956c9fe7961eeec2e061683c83f32096fdf4de55e'],
  /* 2026-08-30: chemistry 482/364 -> 486/377. SEVENTEEN cards added, none
   * removed, coverage 1088/1211 -> 1105/1211 and open asks 123 -> 106.
   *
   * They are lifted through chem_scheme.py, a reader written for this
   * subject's own five-column table after the two generic parsers were shown
   * to be unusable on it -- one flattens the columns into each other, the
   * other keys the answers to a question number it takes from whichever block
   * last looked like a heading. 1136 of the 1211 paper asks (93%) now have
   * scheme text at their own key.
   *
   * Every topic was assigned by hand. chem_topics.py suggests one and scores
   * 54% against the cards already carrying a topic, which is not good enough
   * to file by.
   *
   * Two cards were written and then withdrawn, both caught by a check rather
   * than by judgement: 2022 HL Q4(b) opens "The diagram shows the origin of
   * one of the lines in the Balmer series" and no crop of that diagram
   * exists, which card lint flagged as a ghost figure; and 2025 OL Q8(a)(iii)
   * and (iv) had already been refused by chem_2025_ol.py for pointing at a
   * reaction scheme whose only crops are truncated.
   *
   * One existing card CHANGED and is better for it: chem-2022-ol-q3-b-i was
   * carrying part (ii)'s ask welded onto its own, because the paper prints
   * (ii) and (iii) as lowercase continuations of the cue (i) ends with and
   * the census had been reading straight past them. Both are now carded in
   * their own right. */
  /* 2026-08-30 (second pass): chemistry 486/377 -> 488/379, coverage
   * 1105/1211 -> 1109/1211, open 106 -> 102. Four more, none removed.
   *
   * Two of them carry the marking scheme's own DRAWING, cropped by
   * chem_figures.py and published as a solution figure the session screen
   * holds back until the student commits -- the mechanism Economics used for
   * its worked calculations. 2021 OL Q5(d)(ii) is the case that shows why it
   * is worth doing: the scheme prints BOTH accepted dot-and-cross
   * representations of O2 side by side, with the criteria beneath them, and
   * the text layer under that picture reads "x x / O O x x x x".
   *
   * The other two came free from a fix to the reader's row clustering. A term
   * carrying a SUPERSCRIPT starts higher than the marker beside it -- the mass
   * numbers in 2022 HL Q5(d)(ii)'s alpha decay open 3.7 points above their
   * "(ii)" -- so at a 3-point tolerance the whole equation clustered into the
   * row above and was filed under (d)(i), which is "Define radioactivity".
   * Widening to 5 points (line spacing there is 13) unbled that answer and
   * made it cardable. */
  /* 2026-08-30 (figure pass): chemistry 488/379 -> 496/382, coverage
   * 1109/1211 -> 1120/1211, open 102 -> 91. Eleven more, none removed.
   *
   * Every one points at something PRINTED -- "Identify the elimination
   * reaction in the scheme", "which of A, B, C or D is a graph of the boiling
   * points" -- and could not be carded at all before, because the scheme's
   * answer to the second is the single letter "D". chem_question_figures.py
   * crops the diagram from the paper and it is bound to the card.
   *
   * The raster extractor could not have supplied these. A reaction scheme is
   * drawn in VECTOR strokes with its compound names set as ordinary text
   * beside them, so 2023 HL page 9 holds thirteen image fragments and
   * twenty-two paths for what a reader sees as one picture. The cropper
   * clusters the artwork and grows each band to the labels printed inside it.
   *
   * Where one band ends and the next begins is decided by the question's own
   * PROSE, not by a gap: 2022 HL page 5 sets a Balmer energy-level diagram
   * and a photograph of a diamond 26 points apart and they answer different
   * parts, while the reaction scheme on 2023 HL page 9 has a 23-point gap
   * inside it. A sentence printed between two runs of artwork is what makes
   * them two figures.
   *
   * Every crop was opened and looked at before it was bound, and the alt text
   * on each was written from that -- a generated description would be a guess
   * about a picture, and it is the only thing a screen reader gets. */
  /* 2026-10-13 on, the Chemistry audit: these are the PRE-AUDIT sets, as
   * origin/main built them (496 Higher, 380 Ordinary), and they stay frozen.
   * The audit re-cards each sitting from its paper and scheme and records every
   * id it touches in scripts/markbank/authored/chemistry-audit-ledger.json.
   * The check below rebuilds the frozen set from the live deck -- less the
   * ids the ledger lists as added, plus the shipped ids it lists as withdrawn
   * (each aliased to a live card) -- so a removed or replaced id fails it. */
  ['chemistry:higher', CHEM_HIGHER, 496, 'ef4c5a891f86986b4ba3091bb89a527ac4019d01f1f2590b8c465e35f2db71cc'],
  ['chemistry:ordinary', CHEM_ORDINARY, 380, 'f15304f5ef306c5d0002c1cacd3ce85f3d8e83ccece53772a739f7a2d9460eb8'],
  /* 2026-08-23: physics drops from 487/477 to 486/475. Three cards -- one
   * Higher (2021 q13a(v)) and two Ordinary (2022 q3(ii) and q3(viii)) -- quote
   * a stacked fraction the scheme's font renders as a diagonal slash whose
   * operands extract out of order, so "1/l" arrived as "1 l⁄". They were
   * shipping that text. build-deck.mjs now refuses any card still carrying a
   * glyph no font table resolves, and refusing beats printing the wrong
   * expression in front of a student. Recoverable once the fraction reader
   * covers the Physics papers; not a deletion of content that was correct. */
  /* 2026-08-24: physics 486/475 -> 567/563 — the backfill fleet's second
   * subject. Ten agents closed every open paper ask (card, exclusion with
   * scheme evidence, figure-needed, or named refusal); the ledger reads 95.1%
   * with the residue catalogued by kind. Two defective 2024 OL cards were
   * repaired IN PLACE (same ids): q1-v now lifts the clockwise-moments line
   * its question asks for, q10-iv the closed-pipe harmonic instead of another
   * part's answer. Nothing removed. */
  /* 2026-09-03: restored phys-2021-hl-q13a-v. Its valid card content had been
   * rejected only because a non-shipping author note documented corrupt OCR
   * from the preceding part. Notes are now excluded from the shipped-text
   * glyph gate; no prior Physics ID was removed or replaced. */
  ['physics:higher', PHYS_HIGHER, 570, '9712686995c6b73f612200773855e1054ae6a5ec13ceaf5a82427934ea590007'],
  ['physics:ordinary', PHYS_ORDINARY, 563, '67dee7bc4ede4f829b03a569374b5cf94de35dd92bed3af580263667cf2a5f40'],
  ['agricultural-science:higher', AGSCI_HIGHER, 438, '31e25662626e35ca1db55e96e1cdfe0492648666c6cd35365f2c1e6d92c35f6a'],
  ['agricultural-science:ordinary', AGSCI_ORDINARY, 431, '2dbd6e7635bb73941a16773ce9d3c654741a863280c002f783fc45cd0d7e8dbd'],
  ['business:higher', BUSINESS_HIGHER, 272, 'a61655818cee2ce61307eb08fe6dad282193791674b4e5e8a893e203b64af976'],
  ['business:ordinary', BUSINESS_ORDINARY, 334, '6d62fbc00d4b0f4c411cd23c17d76ddaa63cb066325bb2974c881c8b81073b18'],
  ['home-economics:higher', HOME_EC_HIGHER, 283, 'a6b8f1f2ff2f0a3da489b38f0a6b4b8fd1476e227ae23cc6753695e4e4aa53b9'],
  ['home-economics:ordinary', HOME_EC_ORDINARY, 266, '736a4e2f0ff0ee152398eab18b9096e2d8b00b8e8b9561d85944b469aceeffd7'],
  /* 2026-08-24: economics 234/152 -> 301/243 — the backfill campaign's
   * first subject. A ten-agent fleet authored every open paper ask; the ledger
   * (reconcile.py) now reads 100.0%: 498 covered + 160 excluded-with-evidence
   * = all 658 asks the 2021-2025 papers print. Nothing removed; all prior ids
   * remain. */
  /* 2026-08-29 (twenty-first wave): economics 377/306 -> 383/314. The TICK,
   * TABLE and OTHER buckets. Six completed tick tables and three completed
   * tables cropped as solution figures — a drawn tick keeps its glyph and loses
   * its COLUMN in extraction, and the column is the answer. Coverage 637/658 ->
   * 651/658, exclusions 21 -> 7. Nothing removed. */
  /* 2026-08-29 (twentieth wave): economics 368/299 -> 377/306. The rest of the
   * DIAGRAM bucket, Higher and Ordinary. Sixteen more model diagrams cropped
   * from the schemes and bound as solution figures. Coverage 621/658 ->
   * 637/658, exclusions 37 -> 21. Nothing removed. */
  /* 2026-08-29 (nineteenth wave): economics 368/290 -> 368/299. The first nine
   * DIAGRAM asks, all Ordinary Level. The scheme answers these graphically, so
   * the crop of its completed diagram is the card's solution figure and the row
   * carries whatever contiguous run the scheme prints. Coverage 612/658 ->
   * 621/658, exclusions 46 -> 37. Nothing removed. */
  /* 2026-08-29 (eighteenth wave): economics 364/280 -> 368/290. The
   * CHART-LOOKUP bucket, 15 asks, cleared. Six of these charts had never been
   * extracted at all — a chart drawn in vector strokes is invisible to the
   * raster extractor — so they were cropped from the paper and bound. One
   * exclusion, "2024 OL Section A Q8(i) and Q8(ii)", was a COMPOUND ref that is
   * not a census ask at all and had been inflating the exclusion count by one.
   * Coverage 598/658 -> 612/658, exclusions 60 -> 46. Nothing removed. */
  /* 2026-08-29 (seventeenth wave): economics 354/268 -> 364/280. The whole
   * WORKED-CALCULATION bucket, 23 asks, cleared. Most needed a picture and not
   * a text row: set as fractions or with superscripts, the scheme's own working
   * flattens into something not merely ugly but FALSE — the HHI reads
   * "482 + 272 + ... = 3172" once the squares are lost, the multiplier reads
   * "0.1 + 0.4 = 2", and the 2023 census percentage loses its numerator
   * outright. Thirteen crops of the scheme's working now ride with those cards
   * as solution figures, the mechanism the tick tables already use. Coverage
   * 576/658 -> 598/658, exclusions 82 -> 60. Nothing removed. */
  /* 2026-08-29 (sixteenth wave): economics 350/268 -> 354/268. Four more, all
   * two-cell diagram-and-explanation parts, plus the blank market diagram the
   * 2022 HL paper prints in the Q15(a)(iii) answer space — cropped from its
   * vector strokes, which the raster extractor cannot see. Coverage
   * 572/658 -> 576/658, exclusions 86 -> 82. */
  /* 2026-08-29 (fifteenth wave): economics 348/268 -> 350/268. Two more of the
   * diagram-and-explanation class. Coverage 570/658 -> 572/658, exclusions
   * 88 -> 86. */
  /* 2026-08-29 (fourteenth wave): economics 343/268 -> 348/268. Five cards from
   * a class I had been reading wrong. Two mark cells beside a part that asks for
   * a labelled diagram AND an explanation are the two HALVES of one ask, not two
   * candidates for one tariff — the scheme even says so ("1 mark per label = 11
   * marks"). Reported as "cannot tell which prices this part" and refused; they
   * are two rows. Coverage 565/658 -> 570/658, exclusions 93 -> 88. */
  /* 2026-08-29 (thirteenth wave): economics 342/267 -> 343/268. Two cards, both
   * unblocked by correcting a mis-keyed crop: the gender-pay-gap chart was
   * catalogued under Q15(a)(i) (which asks about MILK production) and the
   * €105.4bn expenditure pie under Q13(a)(i) (which asks about the factor of
   * production labour). Fifth and sixth such correction. Coverage 563/658 ->
   * 565/658, exclusions 95 -> 93. */
  /* 2026-08-29 (twelfth wave): economics 341/267 -> 342/267. One card: the YED
   * necessity/luxury part, carried as ONE row of ⟨6⟩ rather than split 3 and 3,
   * because the scheme prints one total over two asks and halving it would be
   * arithmetic rather than a printed split. Coverage 562/658 -> 563/658. */
  /* 2026-08-29 (eleventh wave): economics 335/263 -> 341/267. Ten cards, none
   * removed. Coverage 552/658 -> 562/658, exclusions 106 -> 96. A fourth
   * mis-keyed crop was corrected on the way (the 2025 OL HDI table, catalogued
   * under Q15 when the paper prints it on page 22 under Q14(c)). */
  /* 2026-08-29 (tenth wave): economics 325/259 -> 335/263. Fourteen cards, none
   * removed. The backfill run proper: a drafter proposes a tariff from the
   * scheme's own cells and a figure from the ref hierarchy, and every proposal
   * is checked before it is used. Coverage 538/658 -> 552/658, exclusions
   * 120 -> 106. */
  /* 2026-08-29 (ninth wave): economics 323/259 -> 325/259. Two cards added,
   * both unblocked by a TOOL fix rather than by new authoring: a crop is
   * catalogued against whatever ref the inspecting agent judged it to belong
   * to, and that is usually the parent question, so the scout's ref matching
   * had to walk the whole hierarchy instead of one level. It had been
   * reporting 43 asks as needing a crop that was never taken; the real number
   * is far smaller. Coverage 536/658 -> 538/658, exclusions 122 -> 120. */
  /* 2026-08-29 (eighth wave): economics 322/259 -> 323/259. One card added:
   * 2022 HL Section A Q7(a)(ii), the justification half of a "which chart"
   * pair. Part (i) is deliberately NOT carded — the paper prints Figure A and
   * Figure B side by side and only Figure B is catalogued, so a student would
   * be asked to choose between two charts while seeing one. Its exclusion
   * reason now says that rather than calling it a tick question. */
  /* 2026-08-29 (seventh wave): economics 320/257 -> 322/259. Four more tick
   * tables, none removed. Two of them carry a Reason column, where the scheme
   * prints prose AND states the categorisation with a drawn ✔ — extraction
   * interleaves the two into "Farmers in This is a visible export. Ireland
   * selling The money leaves Germany", so the crop is the only faithful form.
   * Coverage 531/658 -> 535/658, exclusions 127 -> 123. */
  /* 2026-08-29 (sixth wave): economics 319/253 -> 320/257. Five more tick
   * tables, none removed. Each is the scheme's completed table cropped and
   * bound as a solution figure, because the ✔ is drawn and extraction loses the
   * column it sits in. Coverage 526/658 -> 531/658, exclusions 132 -> 127. */
  /* 2026-08-29 (fifth wave): economics 317/252 -> 319/253. Three cards ADDED,
   * none removed — the first tick tables in the deck. Their ✔ is DRAWN, not set
   * in the text layer, so extraction keeps the tick and loses the column it
   * sits in, and the column is the whole answer. The scheme's completed table
   * is cropped and bound as a SOLUTION figure instead (the mechanism the Maths
   * deck already uses for 819 printed model solutions: hidden until reveal,
   * rendered large). Coverage 523/658 -> 526/658, exclusions 135 -> 132. */
  /* 2026-08-29 (fourth wave): economics 316/251 -> 317/252. Two cards ADDED,
   * none removed. Diagram parts where the paper also says "Explain" and the
   * scheme prints that explanation as prose — the drawing was never the whole
   * ask. Coverage 521/658 -> 523/658, exclusions 137 -> 135. */
  /* 2026-08-29 (third wave): economics 314/250 -> 316/251. Three cards ADDED,
   * none removed. Worked calculations whose scheme sets the fraction as a
   * stacked 2-D layout — extraction flattens it, putting the denominator after
   * the answer, so each card's note says how to read the order rather than
   * pretending the layout survived. Coverage 518/658 -> 521/658, exclusions
   * 140 -> 137. Two pre-existing cards also gained the figure they had always
   * referred to ("The diagram shows...") and card lint is now clean. */
  /* 2026-08-29 (second wave): economics 303/247 -> 314/250. Fourteen cards
   * ADDED, none removed or renamed. All thirteen came out of the exclusion
   * list, where they had been recorded as "answered by reading the chart" or
   * "the response is the worked calculation" — descriptions of the answer, not
   * blockers. The charts were already catalogued; the schemes print formula,
   * substitution and result in full. Coverage 504/658 -> 517/658, exclusions
   * 154 -> 140. The fourteenth is 2024 OL Q14(b)(ii), a tick question whose
   * paper ALSO says "explain your choice": the tick was never the whole ask,
   * and the scheme prints the explanation as ordinary prose. */
  /* 2026-08-29: economics 301/243 -> 303/247. Six cards ADDED, none removed or
   * renamed. All six are parts that had been excluded as "answered by reading
   * the chart printed with it" — which described the response and was never a
   * reason to leave the ask out, because the chart itself was already
   * catalogued with verified alt text and an md5 the build re-checks. Binding
   * it gives the student what the candidate in the hall had:
   *   econ-2021-hl-q16-a-i-trend  air passenger numbers 2017-2020
   *   econ-2023-hl-q14-a-i        monthly unemployment rate, Mar 21 - Sep 22
   *   econ-2023-ol-q14-a-i        petrol prices, Apr - Sep 2022
   *   econ-2021-ol-q14-c-i        income tax on €18,000 across five countries
   *   econ-2022-ol-seca-q6-i      peak months of unemployment, Nov 20 - Nov 21
   *   econ-2024-ol-q12-c-i        overall trend in Irish unemployment, 2022
   * The -trend suffix on the first is forced: econ-2021-hl-q16-a-i is taken by
   * a card whose citation econ_refs.py corrects to Q16(c)(i), and an id is
   * never renamed because it keys a student's review history. */
  ['economics:higher', ECON_HIGHER, 383, '5b20aa9c7995f859109e8fedd3a0c83918da8830f7669f2cfc99987768630de8'],
  ['economics:ordinary', ECON_ORDINARY, 314, '57849527e60dbbe653c00a4a050629661184c6d805e8c654fc8d0bb20334ffd0'],
  /* 2026-08-23: the two newest subjects had shipped with NO identity baseline
   * at all — found by the ratchet-soundness review, which means every earlier
   * count in this file was guarding seven decks while two rode along
   * unprotected. First recorded at their current shipped state. */
  /* 2026-08-23 (same day): maths 389/396 -> 391/398. The user caught a card
   * with no context ("find the probability..." with nothing saying 15% or 11
   * players) — the fix ships every part's paper stem, and four cards whose
   * question texts previously collided as duplicates are disambiguated by
   * their stems and now ship. Nothing was removed; all prior ids remain. */
  /* 2026-08-30: maths 387/397 -> 391/400. Not new authoring — a scheme-reader
   * repair. A Maths credit band lists the ALTERNATIVE ways to reach that rung,
   * one bullet each, and answer_rows joined every line in a band into one
   * string: 274 of 799 cards stated something the scheme never said. Fixing
   * that, recognising a bare "Partial Credit:" header, and reading the letter
   * gate case-sensitively recovered seven parts. Nothing removed. */
  /* 2026-08-30 (second pass): maths 391/400 -> 393/420. The scheme reader split
   * every page at a constant x=300; across the ten schemes the "Marking Notes"
   * header actually sits between 276 and 369. Twelve pages print it LEFT of
   * 300, so it landed in the solution column, the reader found no notes on the
   * right and skipped the page outright -- every part on it unmarked. The cut
   * is now read off each page, bounded so it can only move LEFT (see
   * mathtext.reader_cut for why moving it right loses units). Coverage
   * 881/989 -> 907/989. Nothing removed. */
  /* 2026-08-30 (third pass): maths 393/420 -> 395/424, and NINE Ordinary cards
   * REMOVED. Each was defective and is listed here rather than pinned over.
   *
   * A unit's band runs from its own Scale line and the part marker prints a
   * little above it, so the reader looked back 8 points. 2021 OL scheme page 9
   * sets Q1(d)'s marker 14.6 points above its scale, outside that window, so
   * the unit shipped LETTERLESS -- keyed as the whole of Q1, carrying a crop of
   * all four parts and a 10-mark tariff against a 30-mark question. Five cards
   * were like that (2021 OL P1 Q1, Q6, Q7, Q8 and P2 Q6) and four more cited a
   * part the paper does not print (P1 Q9(iii), P2 Q1(ii), Q4(ii), Q9(ii)).
   * The band above already identified each marker and discarded it as "the
   * next unit's"; it is now handed forward instead. Q1 is (a) 5 + (b) 5 +
   * (c) 10 + (d) 10 = the 30 the paper prints.
   *
   * That in turn showed the topic vote leaning on the welding: "Find the
   * length of the runway" files nothing, and 2021 OL P2 Q9 only ever filed
   * because its text carried the aircraft stem glued on. Where the paper's
   * wording names nothing, the SCHEME states the method and the method is the
   * topic -- Q9 files as Trigonometry from "x/(sin 47) = 260/(sin 36)".
   * Coverage 907/989 -> 916/989. */
  /* 2026-08-30 (fourth pass): maths 395/424 -> 397/435, coverage 916/989 ->
   * 939/989, and FOURTEEN cards removed. Every removal is listed below; none
   * of them cost a paper ask its coverage (checked against the census, part
   * by part, before re-pinning).
   *
   * The pass fixed ten faults in how the scheme's two-column table is read.
   * The one that mattered most is a missing SPACE: the 2021 Ordinary scheme
   * prints "Scale10D (0, 3, 5, 8, 10)" eleven times, and both the regex that
   * finds a band and the one that reads its ladder required "Scale ". So the
   * band was invisible; and once the first regex was widened the second still
   * refused what it found, "the scheme prints no ladder for this part", on
   * eleven units that print one. 2021 OL P2 Q2(b) had a marker, a printed
   * solution and a full credit ladder, and no card.
   *
   * The rest are the reader mistaking one printed thing for another:
   *   - the model solution ECHOES its part marker mid-answer ("(b) h'(x) =
   *     3(2x^2) - 2(28.5x) + 105" on 2022 HL page 20). Taken for the next
   *     unit's heading it was handed to the band below, which carried the real
   *     letter past the last band: Q7 and Q8 both lost their (c), and Q8
   *     shipped two cards claiming (b). An echo is printed at the SOLUTION
   *     indent, a heading in the marker column -- x separates them, and
   *     nothing else does.
   *   - a scheme page can hold TWO questions. Page 20 of the 2023 Higher
   *     scheme heads "Q6" at y=62 and "Q7" at y=330; the whole page was filed
   *     under Q6, so Q7(a) and Q7(b) collided with the real Q6(b).
   *   - "(i) (ii)" on one line is two ROMANS, not a letter and a roman.
   *   - "(a)(i)" then "(a)(ii)" over one scale is one unit with two romans;
   *     read as a second letter it was carried down and the band that really
   *     marks 2024 HL P2 Q7(b)(i) was keyed (a)(ii).
   *   - a band handed its letter from above met that same marker again in its
   *     own lookback and re-carried it, shifting every later letter up one:
   *     2021 OL P1 Q3, Q7 and Q8 each emitted (b) twice and dropped (c).
   *   - which letter heads the NEXT band is positional, not a distance. 2023
   *     OL page 39 sets "(a)" and "(b)" 32 points apart over ONE scale while
   *     2021 OL page 11 sets them 225 apart over two. Only the last letter
   *     above the next scale can head the next unit; the others share this
   *     band's scale, and the card now cites "Q5(a), (b)" so both are credited.
   *
   * REMOVED -- ten cited a part the paper never prints, so they were answering
   * an address that does not exist: 2021 OL P1 Q9(a), P2 Q1(c), Q3(b), Q4(a),
   * Q9(b); 2023 HL P1 Q6(a), Q9(a); 2025 OL P1 Q10(c), P2 Q9(a), Q9(b).
   * Four more are the same ask under a corrected id and are still covered:
   * 2021 OL P2 Q6(b)(ii), 2022 HL P1 Q10(c)(ii), 2023 OL P1 Q10(b)(ii),
   * 2024 OL P2 Q1(a)(ii). Open asks 73 -> 50.
   *
   * Then one more, ADDED not removed: 2025 HL scheme page 8 heads a unit
   * "(c)(d)" -- two letters on one line, over a single scale. The second went
   * into the ROMAN slot, so the card cited "Q8(c)(d)" and the paper reader,
   * asked for a part (d) underneath a letter (c), found no question text and
   * refused. It cites "Q8(c), (d)" now. 939/989 -> 941/989, open 50 -> 48. */
  /* 2026-09-14: 833 -> 854. The scheme reader was filing some Scale lines
   * under the wrong unit, which shifted every model-solution crop on a page
   * by one: 29 live cards showed a NEIGHBOURING part's worked solution --
   * 2021 OL P1 Q1(c)-(d), Q2(a), Q6(a)(iii), Q6(b), Q7(a)-(e), Q8(a)-(c),
   * Q9(a)(i)-(v); P2 Q1(c)(i)-(ii), Q4(a)(i)-(ii), Q9(a)(i)-(ii),
   * Q9(b)(i)-(ii); 2023 HL P1 Q6(b), Q7(a), P2 Q2(a). Each now shows its own,
   * and every changed image was opened. No card ID changed for those.
   *
   * TWO cards are REMOVED, and both carry progress through CARD_ID_ALIASES:
   * maths-2021-ol-p2-q3 was Q3(a)'s alternative marking route filed as a
   * letterless question, and maths-2021-ol-p2-q6 was Q6(b)(ii)'s own scale
   * (now the card maths-2021-ol-p2-q6-b-ii). 23 are ADDED, each an ask the
   * paper prints that had no card: 2021 HL P1 Q9(a)(i); 2021 OL P2 Q1(b)(i),
   * Q6(b)(ii); 2022 HL P2 Q2(a), Q4(a)(ii), Q8(a)(v)+(b); 2022 OL P1
   * Q5(a); 2023 HL P1 Q2(b), Q8(b), Q8(d), P2 Q1(b), Q2(b), Q8(b)(i),
   * Q8(d)(ii); 2023 OL P1 Q2(a)(iv), P2 Q7(c); 2024 HL P1 Q9(b); 2024 OL P1
   * Q2(c), Q3(a); 2025 HL P2 Q2(a)(ii), Q3(b), Q9(b); 2025 OL P1 Q3(c).
   * Seven more asks are HELD in maths_lib.HELD_UNITS with the reason
   * recorded there (a drawn answer key the cropper cannot see, or rows that
   * mix methods). Coverage 943/989 -> 974/989. */
  ['maths:higher', MATHS_HIGHER, 413, '408f77898efcdda78dee3f8243a84241f9e8a7710e146fdb4aa2fbd295536668'],
  ['maths:ordinary', MATHS_ORDINARY, 441, '94db4616bf64733c0d61293b8a7d7ade1d91c8675fbc0d1b1705dda57943e6d2'],
  ['construction-studies:higher', CONS_HIGHER, 255, 'b74a39fd589f1082d6378190aee778d528eff0968d7af0ee9144525f2e40d57b'],
  ['construction-studies:ordinary', CONS_ORDINARY, 250, 'f56985e32cc1f02a2e2f7a7eb300a44646b75cf3604a12b5a478bde2a520d2da'],
  /* 2026-08-30: English 19/0 -> 210/450. Every independently selectable
   * response on all twenty 2021-2025 Higher and Ordinary papers is carded.
   * This includes all three OL prescribed-poetry Q2 alternatives per poem;
   * compulsory linked parts remain together but retain separate PCLM grids.
   * 205 cards open the real paper passage or poem in the source reader. */
  /* 2026-10-11: English 210/440 -> 605/1571. 1,526 cards ADDED, none removed
   * or renamed: the 33 papers whose own independent review gate passes
   * (2010-2015 all four, 2016 HL/OL P1, 2018 all four, 2026 OL P2, HL P1,
   * HL P2) are published by english_publish.py as separately practicable
   * tasks and finite printed routes, each on its own year's printed grid and
   * cap rule. Every one of the 650 legacy 2021-2025 ids is unchanged; the
   * legacy-only hashes below are the previous frozen baselines verbatim. */
  /* English (2026-10-11/12). Legacy 2021-2025 cards come from authored.json;
   * independently reviewed papers are published by english_publish.py. A
   * legacy paper is published only through english-legacy-bridge.json: each
   * legacy id is kept by its reviewed card or becomes a progress alias, and
   * the legacy proof below reproduces the frozen 210/440-id hashes from live
   * plus bridged ids. A printed choice marked identically for every option is
   * one card, and a task printed twice on a paper is one card (coordinator
   * rule, 2026-10-12); the 778 route cards and 8 repeats that rule removed
   * existed only on the English branch, never on main.
   * 2026-10-23 ship: all 68 English-version papers 2010-2026 published, 2,685
   * cards (738 Higher, 1,947 Ordinary). These pins stay main's frozen 210/440
   * identities; the reviewed cards are additions on top (englishAdditionIds)
   * and the 125 bridged legacy ids withdrawn onto a reviewed card are alias
   * keys of the frozen form (frozenIds). Never rebaseline these two pins. */
  ['english:higher', ENGLISH_HIGHER, 210, '231477c3f869811a39610398ed61ff14a4f3e5f087ebaa053a5d1b8daabc3df0'],
  ['english:ordinary', ENGLISH_ORDINARY, 440, '9e667c2b7181e951fcb7b875ab7a0fb009f5db1389d75d89131dacebbc90994f'],
  /* Original 400 Irish identities. Their presence does not establish coverage
   * of every task or route; the full 2010–2026 review remains in progress. */
  ['irish:higher', IRISH_HIGHER.filter(card => !addedIrishRoutes.has(card.id) && !irishDeferredIds.has(card.id)), 215, '47cc840774127e9368d60a0965951e7fc39bd3a2a02c1d9fddd11738cc18255b'],
  ['irish:ordinary', IRISH_ORDINARY.filter(card => !addedIrishOrdinaryRoutes.has(card.id) && !irishDeferredIds.has(card.id)), 185, '34e18ac058529e14ac0337a030264ab74329f72dabdd0dee8d9b912107dd343c'],
  /* 2026-08-30: complete Art written-paper launch. All 462 separately marked
   * tasks and finite printed answer routes across 2021–2025 are present. This
   * includes all ten heading pairs for 2025 OL Q4(a), while keeping Section
   * B/C holistic descriptor essays intact and splitting only at published
   * task and mark boundaries. */
  ['art:higher', ART_HIGHER, 222, '720e68e98f7d3254af15e7834a3fdbd6098ca319d00ccce82fa570d411fb15a9'],
  ['art:ordinary', ART_ORDINARY, 240, 'fcf4b64bd5bad786856087dfc8cefdc133233a12a74516166205d1f8898e193b'],
  /* 2026-08-31: Geography now covers 2021-2026. All 563 answerable base tasks
   * are present, with every finite route expanded into a usable card. The 85
   * historical tasks whose separate OS map/aerial source is not yet held stay
   * census-held; every 2026 task ships with its complete official source set.
   * The 2021 HL Q6C choose-two audit also adds its nine missing combinations
   * while retaining the original card id for saved-progress continuity. */
  ['geography:higher', GEOGRAPHY_HIGHER, 445, '7768fb37a748daf2cda31ae9f8c97b6bb632b44f1243332ce5edfac06361bacc'],
  ['geography:ordinary', GEOGRAPHY_ORDINARY, 309, '350dc90c7120b0efe314d07115ceb88f3ea49a55d79a55b48b819c188068cee7'],
  /* Recovered from the completed Computer Science authoring branch and rebuilt
   * through the same source, tariff, figure and structural guards as every
   * other subject.
   * 2026-11-05, the every-printed-ask lane (compsci_lane.py, one module per
   * sitting): the 336 shipped cards are unchanged and keep their ids; each
   * sitting's open asks are added on top. 2026 Higher, 48 asks, 48 cards:
   * 209 -> 257. 2026 Ordinary, 41 asks, 41 cards: 127 -> 168.
   * 2025 Higher, the 15 asks the August cards missed: 257 -> 272.
   * 2025 Ordinary, the 8 asks the August cards missed: 168 -> 176.
   * 2024 Higher, the 3 asks the August cards missed: 272 -> 275.
   * 2024 Ordinary, the 3 asks the August cards missed: 176 -> 179.
   * 2023 Higher, the 10 asks the August cards missed: 275 -> 285.
   * 2023 Ordinary, the 10 asks the August cards missed: 179 -> 189.
   * 2022 Higher, the 8 asks the August cards missed: 285 -> 293.
   * 2022 Ordinary, the 16 asks the August cards missed: 189 -> 205.
   * 2021 Higher, the 9 asks the August cards missed: 293 -> 302.
   * 2021 Ordinary, the 4 asks the August cards missed: 205 -> 209.
   * 2020 Higher, every printed ask (the bank held none): 302 -> 349.
   * 2023 Ordinary Q13 split (coordinator, 5 Nov): cs-2023-ol-q13, a card for all of Q13 beside its part cards, withdrawn and aliased onto cs-2023-ol-q13-b-i; (b)(i)-(iv) and (c)(i) carded: 209 -> 213.
   * 2025 Ordinary re-authored (batch 1b); its whole-question cards cs-2025-ol-q13, -q14 and -q15 split per the coordinator's ruling of 5 Nov and withdrawn onto -q13-a-ii, -q14-c and -q15-b-i: 213 -> 215.
   * 2022 Higher re-authored (batch 1b); its whole-question card cs-2022-hl-q14 split per the coordinator's ruling of 5 Nov and withdrawn onto -q14-a-i: 349 -> 350.
   * 2022 Ordinary re-authored (batch 1b); its Section C card cs-2022-ol-q16 (seven parts, over the six-row cap) split into Q16(a)(i)-(vii) and withdrawn onto -q16-a-i: 215 -> 221.
   * 2024 Ordinary re-authored (batch 1b); its whole-question card cs-2024-ol-q16, beside cs-2024-ol-q16-b, split per the coordinator's ruling of 5 Nov into Q16(a)(i)-(vi) and withdrawn onto -q16-a-i: 221 -> 226.
   * 2021 Ordinary re-authored (batch 1b); cs-2021-ol-q15 (whole Q15 beside its part cards) withdrawn onto -q15-b-i and cs-2021-ol-q16 (whole Section C, seven parts) onto -q16-a-i, per the coordinator's ruling of 5 Nov: 226 -> 232. */
  ['computer-science:higher', COMPUTER_SCIENCE_HIGHER, 350, '909b43be51e58055828602aafa0b8ee95b8735dbc7d18422b15f89a8374a4249'],
  ['computer-science:ordinary', COMPUTER_SCIENCE_ORDINARY, 232, '73a289b4847405f7c65dfc4fb6b2fa059345d43a855e4c87ad2910e3ebad1ba1'],
  /* Engineering landed after this test's previous update. Enrol it explicitly
   * so a later regeneration cannot silently omit or replace any of its cards. */
  /* 2026-09-11: five agents, one per sitting, worked Engineering's open asks
   * against the papers. 466 cards -> 550, and coverage 585/806 -> 675/816 —
   * the denominator itself was wrong, because every paper sets Question 1
   * (a) to (m) and the reader's letter run stopped at (l).
   *
   * ELEVEN letter cards are gone and none is lost: each carried FIVE
   * questions at once, because the paper prints a cue and its five romans
   * beneath it, and each roman is now its own card. CARD_ID_ALIASES carries
   * a student's progress to the first of them.
   *
   * eng-2024-hl-q1-l is withdrawn outright: it carried Question 1(m)'s ask
   * welded onto (l)'s, which is what the letter run stopping at (l) did to
   * every paper. Read properly, (l) states one thing and files under no
   * syllabus topic.
   *
   * 2026-09-14: eng-e3/e4/e5's missing pieces, ported by hand. 550 -> 554,
   * coverage 675/816 -> 679/816. Five cards added, none replacing anything:
   * eng-2025-hl-q1-h, eng-2025-hl-q4-a-i and eng-2025-hl-q4-b-i (the 2025
   * Higher tariff grid read on its baseline, and a reviewed judgement that
   * Q1(h)'s carabiner photograph is decorative), eng-2025-ol-q7-a-i (the same
   * judgement for the sand car), and eng-2022-ol-q7-c-i -- 2022 Ordinary's
   * PCB-branch "Light bulb / L.E.D.", which the scheme answers past an OR at
   * the key its instrument (i) also uses.
   *
   * eng-2025-ol-q2-c-i is withdrawn (authoring/withdrawn/engineering.json):
   * it answered "a suitable material for EACH of the parts labelled" with
   * the seat's material alone, for a tariff read one row out of line. No
   * alias: nothing replaces it, and 2025 OL Q2(c)(i) is open again. */
  ['engineering:higher', ENGINEERING_HIGHER, 360, '923149d5876c26dbff49440de27f4899d4298005e7043a263e3377306f3ebe1e'],
  ['engineering:ordinary', ENGINEERING_ORDINARY, 194, '4db6b2da1890e2bb262ee816e1bbb8d97e86ead5cb99531609170a75594a075b'],
  /* 2026-09-10: Religious Education, the sixteenth subject, lands complete —
   * 288 cards against the 288 asks its ten papers print, every one of them
   * added and none replacing anything. Nothing in any other deck moved.
   * 2026-11-05: the RE lane builds a sitting at a time as band-grid cards (re_lane.py, rubric-authored.json), ids kept. 2026 Higher, 28 cards, added.
   * 2026 Ordinary, 29 band-grid cards, added.
   * 2025 Higher's 28 point cards rebuilt as band-grid cards, ids kept; nothing withdrawn.
   * 2025 Ordinary's 33 point cards rebuilt as band-grid cards, ids kept; nothing withdrawn.
   * 2020 Higher, 25 band-grid cards, added.
   * 2019 Higher, 24 band-grid cards, added; I(b)(i) held for a ruling, no card.
   * 2019 Ordinary, 23 band-grid cards, added.
   * 2018 Higher, 22 band-grid cards, added; B(a)(i) held for a ruling, no card.
   * 2018 Ordinary, 27 band-grid cards, added.
   * 2019 Higher I(b)(i) and 2018 Higher B(a)(i), held for the overlapping-band ruling, added: 2 band-grid cards.
   * 2017 Higher, 21 band-grid cards, added.
   * 2017 Ordinary, 25 band-grid cards, added; C(a) held.
   * 2016 Higher, 18 band-grid cards, added.
   * 2016 Ordinary, 20 band-grid cards, added; six held.
   * 2015 Higher, 23 band-grid cards, added; B(a)(ii) held.
   * 2015 Ordinary, 26 band-grid cards, added.
   * 2014 Higher, 19 band-grid cards, added.
   * 2014 Ordinary, 20 band-grid cards, added; three held.
   * 2017 Higher re-read with the Question Descriptor table; ids kept.
   * 2017 Ordinary C(a), held for the 10-mark ruling, added.
   * 2016 Higher re-read with the Question Descriptor table; ids kept.
   * 2016 Ordinary's six held 10-mark asks added.
   * 2015 Higher B(a)(ii), held for the 10-mark ruling, added.
   * 2015 Ordinary re-read with the Question Descriptor table; ids kept.
   * 2014 Higher re-read with the Question Descriptor table; ids kept.
   * 2014 Ordinary's three held 10-mark asks added.
   * 2012 Higher, 20 band-grid cards, added.
   * 2012 Ordinary, 25 band-grid cards, added.
   * 2011 Higher, 20 band-grid cards, added.
   * 2011 Ordinary, 24 band-grid cards, added.
   * 2010 Higher, 19 band-grid cards, added.
   * 2010 Ordinary, 27 band-grid cards, added; RE 786/786. */
  ['religious-education:higher', RE_HIGHER, 377, 'e1ddd166820471f24d92b0f1dd503e76b88358236a711083e810180cd3039082'],
  ['religious-education:ordinary', RE_ORDINARY, 409, '5636dcd4ddba13d3760eee5d50ba7075a5fc3df46bb4c2c6490ad6c0ead11da4'],
  /* 2026-09-10: LCVP's Link Modules enrolled, 321 cards, NONE removed or
   * replaced — it is a new subject and this is its first baseline. It ships
   * as ONE deck because the paper is common level: there is no Higher or
   * Ordinary sibling to pair it with, which is why it appears here once. */
  ['lcvp:common', LCVP_COMMON, 314, '2f0310a433d9736ccf8a4a7a31a816de16abeaac995c881848fc3c2f827d82d2'],
  /* Technology is the sixteenth subject and the first to be authored end to
   * end from a paper-anchored census in one pass. Enrolled explicitly so a
   * later regeneration cannot silently omit or replace any of its cards. */
  ['technology:higher', TECHNOLOGY_HIGHER, 587, '1d3600446805ab2f2eeb48058610757d2d5d3d554f52977264010a15d9960fc4'],
  ['technology:ordinary', TECHNOLOGY_ORDINARY, 501, '462352d0cf35eceddd6d466761efb0fa348d6de93ebf73c9d6b85188f7b1d439'],
  /* 2026-09-10: History, the nineteenth subject, and the first carded
   * against TWO papers per sitting — a candidate sits either the Later
   * Modern or the Early Modern field of study, and both are now in the
   * corpus. Every card is new; none replaces anything. The Ordinary deck
   * is much the larger because Ordinary is where this paper states its
   * answers: its Part A prints five priced one-line answers per topic,
   * while Higher answers everything outside the documents question with a
   * marking ceiling and no content. */
  ['history:higher', HISTORY_HIGHER, 80, '6ab586c6a2d83048d82aab13f5c7171ebcdf02fe61532a697c39556adaa0d657'],
  ['history:ordinary', HISTORY_ORDINARY, 669, '7c781ff7d97974fe5679d021cbdf85299542783432fda549997830c5c6bcfdf9'],
  /* French is the first modern language carded, and the first subject whose
   * cards carry the passage they quote: every reading card binds the pages of
   * its own comprehension in the QUESTION paper. New subject, first baseline —
   * nothing removed and nothing replaced. */
  ['french:higher', FRENCH_HIGHER, 110, '086e17874bb4922e9b80d358f4a666c6b3383c04004f21371614476fb91df9fc'],
  ['french:ordinary', FRENCH_ORDINARY, 150, 'aab034b970b7b0313a2bb4f16da64542b2fce2482b0299e71c10ea22b111581e'],
  /* German is the second modern language carded and the twenty-second subject.
   * Its cards carry the TEXT they quote, as French's do, and each states the
   * language its own answer must be in — which differs WITHIN one reading
   * comprehension, so it cannot ride on the subject. New subject, first
   * baseline — nothing removed and nothing replaced. */
  ['german:higher', GERMAN_HIGHER, 111, '1e7b9a40d87f6aabc6a930548f04a6ecbc17c3655d973fa5ab4b75d59298672e'],
  ['german:ordinary', GERMAN_ORDINARY, 153, '1bec5e64b16fa1e80235f02dbe51f50151dabb358213a2e1265a55f5515e79d3'],
  /* Italian is the second modern language and the twenty-first subject. Every
   * card is new; none replaces anything. Like French, every reading card
   * carries the printed matter it is answered from — a passage, an
   * advertisement or a literary extract, bound to the page of the question
   * paper facing its own questions. */
  ['italian:higher', ITALIAN_HIGHER, 172, '28bebc58e0f4a6691c5d069624a0fd36fe9aced034bc8a1d03f321d54422fb64'],
  ['italian:ordinary', ITALIAN_ORDINARY, 178, 'cb669b9c536926731311350530b448e7a3d24f940e1f46bea180d351935ba9d8'],
  /* Applied Maths is the seventeenth subject and the first to straddle a
   * syllabus break: 2021-2022 are the outgoing mechanics course and 2023-2025
   * the specification first examined in 2023. Enrolled explicitly so a later
   * regeneration cannot silently omit or replace any of its cards. */
  /* 2026-09-11: Applied Maths gets the figure cropper it never had. Until
   * today the subject had ZERO figures bound while its sibling Maths had
   * 1,834, and that single absence was what 111 of its open asks were waiting
   * on. 275 cards -> 388, coverage 286/498 -> 401/498.
   *
   * Three cards are gone. am-2021-hl-2 cited a whole question while holding
   * half of it and is re-cited as am-2021-hl-2-a-i/-a-ii, with an alias
   * carrying progress. am-2023-hl-3-iv and -3-v had a "Show that" imported
   * into their stems by a page-furniture fault, which is what let them past
   * the printed-matter gate; with their own stems they are figure-blocked
   * like the rest of Question 3, and they go back to the open list. */
  // 2026-10-07: visually reviewed 2026 papers add 45 HL and 58 OL tasks;
  // 2010–2025 contain 671 HL and 712 OL reviewed tasks, including 383 explicit
  // corrections at shipped IDs. The archive review is ongoing.
  // The old 175/208 ID hashes remain independently pinned in
  // markBankAppliedMathematics.test.tsx. Older corpus completion is ongoing.
  ['applied-maths:higher', APPLIED_MATHS_HIGHER, 716, '923aa61e94606e2f17655df1359c9ea8b2f33c037200d7265459efd0e3d414a4'],
  ['applied-maths:ordinary', APPLIED_MATHS_ORDINARY, 770, '1383838e7fedf7e49fff8eb8570b0a77fa58e5139ee855474785ec46481faf21'],
  /* Spanish is the second modern language carded, and the first subject whose
   * cards bind a source printed in a DIFFERENT booklet: its Higher Section B
   * article is a two-page loose sheet with its own SEC file id, and those 80
   * cards carry it rather than the question paper. New subject, first baseline
   * — nothing removed and nothing replaced. */
  ['spanish:higher', SPANISH_HIGHER, 204, '2dc8d8c0e05c628ecf86b1d0fe8cd99a78460d37d47009606e3005ee8dfce5bb'],
  ['spanish:ordinary', SPANISH_ORDINARY, 143, 'f42cb5ebc5dbe2a1e959e5a71c4a72d3864eabcdc84789481716a2e98c7f6be1'],
  /* Russian is the fifth modern language and the twenty-second subject. Every
   * card is new; none replaces anything. Like French and Italian, every
   * reading card carries the printed matter it is answered from, bound to the
   * pages of the question paper it was printed on; unlike them, fourteen of
   * its cards are answered in RUSSIAN rather than in English or Irish and say
   * so on their face. */
  ['russian:higher', RUSSIAN_HIGHER, 83, '28a15e33be6d11b7077181773cc7611e2681f8c34c057fa8361077b386491392'],
  ['russian:ordinary', RUSSIAN_ORDINARY, 116, '7a1246357f052dda6f3e337e5c05b1a7df6ce1ec213f8d3eb9cb648576fa8e49'],
  /* Japanese is the twenty-second subject and the first set in a non-Latin
   * script. Every card is new; none replaces anything. Two things are true of
   * it and of no deck before it: a card may carry KANA AND KANJI, with the
   * SEC's own furigana folded into the line in brackets (ja_text.py), and the
   * answer language changes inside one question, so every card states which
   * language its answer must be in. */
  ['japanese:higher', JAPANESE_HIGHER, 339, 'a06378e0d982a6331919f663c9335bc1e9099560170ed6c98908d7b0108fc510'],
  ['japanese:ordinary', JAPANESE_ORDINARY, 261, '460f3973e9d10e7a1f5a2797fb68d0c82530b3cb70bd2eadeaec015a4a807392'],
  /* Polish is the twenty-fourth subject and the first NON-CURRICULAR EU
   * LANGUAGE in the bank — a subject with no Leaving Certificate syllabus,
   * examined against the language itself. Every card is new; none replaces
   * anything. Two things are true of it and of no deck before it: the
   * examination was REBUILT in 2022, from one 70-mark booklet sat at a single
   * level to Section A Reading and Section B Written Production at two levels
   * with a Listening Comprehension Test beside them, so one deck holds both
   * papers; and its true/false answers are read from the COLUMN the scheme's
   * tick stands in, which is the only place that answer is written down. */
  ['polish:higher', POLISH_HIGHER, 115, '3cf1b2909433bcb50931d0d7162ff44fa529ca44752a16cc50dcddcad6ffe6a5'],
  ['polish:ordinary', POLISH_ORDINARY, 122, '7b75f4690d22e1070ed66cb946f5eeeba80f3b83f73f4bc774cf9fd9d649083b'],
  /* Portuguese is the twenty-sixth subject and the second NON-CURRICULAR EU
   * LANGUAGE. Every card is new; none replaces anything. It is the first deck
   * whose two halves are priced by DIFFERENT DOCUMENTS: the 2022-2025 cards
   * take their tariff from the marking scheme, which prices every ask, and the
   * 2021 cards take it from the QUESTION PAPER's right-hand margin, because
   * the scheme of that examination prints answers with no marks anywhere in
   * it. Both are printed; neither is inferred. */
  ['portuguese:higher', PORTUGUESE_HIGHER, 94, 'af660d48d9959b5d40dffc4ea99d293223e5c62c3f3d93d95cc131ef6c386701'],
  ['portuguese:ordinary', PORTUGUESE_ORDINARY, 79, '116e68ce1fdda8fd35a294e16e7f0df8b6d71906963ea88fede497c925dfc016'],
  /* Romanian and Dutch are the twenty-seventh and twenty-eighth subjects, and
   * the first two whose whole deck is priced by the QUESTION PAPER: their
   * marking schemes print answers with no marks anywhere in them, and the
   * tariff for every card here is the "(5 puncte)" or "(1 punt)" the paper
   * sets in its own right-hand margin. Every card is new; none replaces
   * anything. Both are sat at ONE level, so each ships a Higher deck only. */
  ['romanian:higher', ROMANIAN_HIGHER, 50, 'f48554eeb516fd17cc9b89520eaf76ebe3e46c564ac0b41d0225653e225216ba'],
  ['dutch:higher', DUTCH_HIGHER, 42, '62df13c5837ef5cabcd391e637a318fc25b106bcdf90744ffdddc4d10d6a70c4'],
  /* Lithuanian, added 10 September 2026 — the second NON-CURRICULAR EU
   * LANGUAGE, and the deepest corpus in the bank: twenty-two sittings from
   * 2010 to 2026, because that is what the SEC published for it and every one
   * of them is the same examination. Every card is new; none replaces
   * anything. Its 306 cards cover 306 of the 826 asks its papers print and
   * the other 520 are excluded with the scheme's own printed line — 280
   * listening asks the recording answers, 99 written tasks answered by a
   * marking grid or a model paragraph, 35 matching tasks whose answer is a
   * letter naming a box the card cannot carry, and the rest named in
   * scripts/markbank/authoring/exclusions/lithuanian.json. It is the first
   * deck whose text needed a repair map derived from the LANGUAGE rather than
   * from a font: two of its schemes embed a subset nothing else in the bank
   * shares, and lt_glyphs.py settles their glyphs by which words they make. */
  ['lithuanian:higher', LITHUANIAN_HIGHER, 163, '8492d0ed851e7023f0daae360420bc38e6aef456cfe45b7f62efc30c8e86fba3'],
  ['lithuanian:ordinary', LITHUANIAN_ORDINARY, 143, '60d9e670bf51d7ff41846017985015d94031954562e82edeb0e6ace4b0d9e0d8'],
  /* Latvian and Czech, added 10 September 2026 on Lithuanian's reader — the
   * third and fourth non-curricular EU languages. Every card is new; none
   * replaces anything. They are the SMALLEST decks in the bank and that is
   * the measurement, not a shortfall: their seventeen sittings each print the
   * old examination whose scheme answers five of its six reading questions,
   * its commentary and its essay with continuous model prose and prices
   * nothing inside any of it. What it does price is the vocabulary task, once
   * on the question and not on its parts — so those card as `questionTotal`,
   * one card per sitting carrying the SEC's gloss for each of five
   * expressions, and every other ask is excluded with the printed line that
   * refuses it. Latvian covers 68 of its 218 paper asks and Czech 75 of 219,
   * with nothing open in either. */
  ['latvian:higher', LATVIAN_HIGHER, 20, '03f3c7fdefa700a5437e95efc5bc7ab01f544851a497f4c129f2027f9f24a957'],
  ['czech:higher', CZECH_HIGHER, 15, 'cf2e36d688faf72c658c8cb191fb3580e87ec1c934fd3a3017bdd0847a71ae56'],
  /* Classical Studies is the twenty-second subject, entered on a RE-MEASURE:
   * the bank had it recorded as rejected on a band grid that turns out to
   * belong to the Research Study Report, which is coursework, not the written
   * paper. Every card is new; none replaces anything. It is the second subject
   * to straddle a syllabus break — 2021-2022 are the ten-topic syllabus and
   * 2023-2025 the specification first examined in 2023 — and 271 of its cards
   * bind an official SEC source, most of them the accompanying Paper X of
   * photographs and images. */
  ['classical-studies:higher', CLAS_HIGHER, 309, '32cc2fe7a99cf1429b0eaa28cbac5a3f2b7054ac3bf0a20273034b07a6fb4a74'],
  ['classical-studies:ordinary', CLAS_ORDINARY, 377, 'b0c7bb613d34a75bcb18dcf4f886f8e520f6f336f433d88c0a923e7b1e3436c1'],
  /* Latin, added 10 September 2026 — the twenty-second subject, and the
   * seventh language. Every card is new; none replaces anything. Its 227
   * cards cover 237 of the 328 asks its eight papers print, and the 91 that
   * are not carded are excluded with the scheme's own printed line: every
   * TRANSLATION ask (the scheme prices the source text by segment and never
   * states a model answer) and every principal-parts and scansion ask (the
   * scheme prices them and never states them). 101 of its cards bind an
   * official SEC source — the Latin passage a comprehension is answered from,
   * or the plate pages a Question 5 photograph question is about. */
  ['latin:higher', LATIN_HIGHER, 145, '9062777f248fece7c2c345612d362a19bfd571f3461df962da78ba93b149a2c6'],
  ['latin:ordinary', LATIN_ORDINARY, 82, 'c6d74830e3497c5862cc9e9727ecd9a57bdb4d27d8ef43b87860378e63960a94'],
  /* Arabic is the twenty-third subject and the first written RIGHT TO LEFT.
   * Every card is new; none replaces anything. It cards two corners of a paper
   * that is otherwise marked by a Communication-and-Content grid: the reading
   * comprehension's multiple choice, whose option words are the paper's own,
   * and the whole of Part 3, Use of Language. Nothing about it was readable
   * until ara_text.py and ara_glyphs.py — see ARABIC.md — so a card ID here is
   * also a claim that the Arabic on it is the Arabic the SEC printed. */
  ['arabic:higher', ARABIC_HIGHER, 125, 'e28afb1be279b23f9180b61cd90115f0633c895049fef70c4e4cbd448366e301'],
  ['arabic:ordinary', ARABIC_ORDINARY, 125, 'e2ae63496b37a0f46053f3b96bffb7bb9a827e223508451dff6d8f62523e0c40'],
  /* 2026-12-08: Hebrew Studies, first carded. Every card is new; none
   * replaces anything. 288 cards for the 289 asks its twelve English-version
   * papers print (2010, 2011, 2014, 2015, 2018, 2019, both levels; 2011 OL
   * Section C Q2(a) prints (i) and (ii) under one 25 marks, carded as the
   * letter). The SEC published a scheme for five of the twelve sittings and it
   * is a marking grid, not answers: those 120 cards carry their own sitting's
   * grid; the other 168 carry "The SEC published no marking scheme for this
   * paper." (R4). The Hebrew passages show as pictures of the printed paper.
   * 2026-12-10: the two part (b) asks worded "Write a short note on…" (2018 HL
   * Section D Q1(b), 2019 HL Section C Q1(b)) take the scheme's brief-note grid,
   * 13 + 12, in place of 25 whole (Alex: "split"). Same ids, same count.
   * 2026-12-11: the nine other part (b) asks on a sitting with a scheme that are
   * neither parsing nor a title (heb-2010-hl-c-q1-b, -c-q2-b, -d-q1-b;
   * heb-2014-hl-a-q1-b; heb-2015-ol-a-q2-b, -c-q1-b; heb-2018-hl-a-q1-b,
   * -a-q2-b, -d-q2-b; worded "Comment on…", "Explain briefly why…", "Why does
   * the author emphasise…", "Write an explanatory note…" and the like) take the
   * same brief-note grid, 13 + 12, lifted from their own sitting's scheme, in
   * place of 25 whole (Alex, 11 Dec 2026: "Split"). Same ids, same count. */
  ['hebrew-studies:higher', HEBREW_STUDIES_HIGHER, 144, 'd8336940135ebeb654ad2b58a8df80755c988089cfe3f519bb75862087f5ce23'],
  ['hebrew-studies:ordinary', HEBREW_STUDIES_ORDINARY, 144, '5b1b1922efcd96396842f0f77ce4803051fbeae0c1b3e6f33a36e6a35216f913'],
  /* Ancient Greek is Latin's sibling and the deepest corpus in the bank: 27
   * papers over fifteen years, 2010 to 2024. Every card is new; none replaces
   * anything. One thing is true of it and of no deck before it: every sitting
   * before 2023 sets its Greek in SPIonic, a pre-Unicode font embedded with no
   * ToUnicode map, so a card ID here is also a claim that the polytonic Greek
   * on it is the Greek the SEC printed (agr_text.py, and the audit it runs).
   * Keep the original 383 pins. The 21 question-only prototypes and one
   * audit split are pinned separately, as are the final 348 cards. */
  ['ancient-greek:higher', AGREEK_HIGHER, 369, 'e42e8aed0c67f36ef470d5d75acae61736068cf28d40b6d190cd08a6a842fdc1'],
  ['ancient-greek:ordinary', AGREEK_ORDINARY, 14, 'd4d868a488b2671d8c104506674b32ef0aa33dc94a4e67974349a8b1b9132492'],
  /* Modern Greek is the second NON-CURRICULAR EU LANGUAGE in the bank and the
   * first subject in it examined at ONE level: the SEC's file letter is 'A' in
   * all sixteen sittings and there is no Ordinary paper to card. Every card is
   * new; none replaces anything. Its 79 cards cover 79 of the 142 asks its
   * papers print, and the 63 that are not carded are the two written-production
   * groups, the two sittings on which neither document states a per-question
   * tariff, and 2015, whose scheme returns no Greek at all from its text
   * layer. It is the first deck whose questions AND answers are both in the
   * language examined, so every row says so on its face. */
  ['modern-greek:higher', MGREEK_HIGHER, 79, 'd41a4a9affec25b7d9da9fac3eb514825d2d1d7da9c087c9c51bc786ee090ac3'],
['bulgarian:higher', BULGARIAN_HIGHER, 141, '41075c3ba6d95e9133f8d491bf0b1c6f67dcc3924b07233394f631ada612df8b'],
  ['croatian:higher', CROATIAN_HIGHER, 100, 'bdc6cbd4e562d05ebaf2ba1c42912b48982ab9a115c8bcad428f962966f78e8a'],
  ['danish:higher', DANISH_HIGHER, 79, 'bc3f4cd2777fa14b0842f6ea0c07929c989d11c8091dba4f09aea34cc38a7e67'],
  ['estonian:higher', ESTONIAN_HIGHER, 107, '541f9881661d7f5781026ae6c11d4682b7379c54c6d6927c37322ef49605b583'],
  ['finnish:higher', FINNISH_HIGHER, 90, '584277d25fa47d8b6ca5872bb6f5fc5180efd09f7d6dbf4e78550429c360b8e9'],
  ['hungarian:higher', HUNGARIAN_HIGHER, 168, '2086ae49469f6825d08c15fa521a2c896efb84000ce304d4a6c997bd729e9a9f'],
  ['mandarin-chinese:higher', MANDARIN_CHINESE_HIGHER, 153, '5145fdc8a0a5386359ab6712eee22de25b566c013206e7316903bd7fbb8a1e2d'],
  ['mandarin-chinese:ordinary', MANDARIN_CHINESE_ORDINARY, 174, 'e9138169396140e6667c4e503913bf482e621235654b3739359e2d4428f37a6d'],
  ['slovakian:higher', SLOVAKIAN_HIGHER, 140, 'e8baef98d00f5b37334847c1720b92b70fc65117eee42ead02625a180f996ebd'],
  ['slovenian:higher', SLOVENIAN_HIGHER, 23, '5a91c38d5a570c77dcec2866a705c302bc67a7b0d33bcdeea95cd249beb149f0'],
  ['swedish:higher', SWEDISH_HIGHER, 121, 'ff499eff76dc0efe1a00cf9f20f85a3f2f508c9afd5de4ec01f2f1f8da966b56'],
  ['ukrainian:higher', UKRAINIAN_HIGHER, 20, '7d38d604f1faac1ee8726f9facc9f0ab3d303b066bf610ea8e9c7de8a8d0becd'],
  /* 2026-09-11: Design & Communication Graphics, first carded. 545 cards
   * against the 478 leaf asks its 2019-2026 papers print -- 478/478 covered,
   * nothing excluded and nothing open. More cards than asks because the
   * scheme divides one printed ask into several priced units: 2021 Ordinary
   * B-3(b) is priced as "Interpenetration on Left Hand Side" and "... Right
   * Hand Side", and each is a card citing the paper's own (b). A drawing
   * subject cards because the scheme states the CRITERIA -- every card's rows
   * are the construction steps the SEC prints, at the marks the SEC prints
   * beside them.
   * Higher 302 -> 307 in the completeness audit: 2022 Higher C-5 prints
   * "Base (13)" over steps that price 4+3+2+3 = 12, and that one wrong digit
   * made every later component head read as a group inside an unpaid Base,
   * so Vertical Spindle, Vice Pivot, Lower Jaw Spindle, Clamping Jaw and
   * Rotating Boss & Dowel were never carded at all -- 31 of the question's 60
   * marks. The misprint is recorded in dcg_scheme.HEAD_MISPRINTS and the five
   * components are cards dcg-2022-hl-c5-3 .. -7. Nothing removed. */
  ['dcg:higher', DCG_HIGHER, 307, '0f693f13e6222711fc241d1d1c8c0e00d3dfd765530de8243d5117da0a1729fc'],
  ['dcg:ordinary', DCG_ORDINARY, 238, 'd0398830a5866de46dfbe76ed96ac0f924ee1764f6dad6728bc7260ae8e3e61a'],
  /* Physical Education: the 221 IDs frozen on main (125 Higher / 96 Ordinary,
   * main's original hashes) in the additive form: the frozen identity is every
   * live ID of the frozen manifest plus any Physical Education alias key, and
   * the reviewed corpus's additions are pinned separately below. 2026-10-12: a
   * printed choice is one card, so 101 branch-only route cards were withdrawn;
   * the five live route-family IDs (q15ci, q15cii 2020 HL; q14aii 2025 HL;
   * q17cii 2021 OL; q16c 2023 OL) are the collapsed cards' own IDs. */
  ['physical-education:higher', PE_HIGHER, 125, '2b937885f9ae0c9d7c2952d43c0c2cb44275bd31414d813dee6c98d20bb8525e'],
  ['physical-education:ordinary', PE_ORDINARY, 96, '9f4fab469becb01ab3ce73e4b6301a270e68ea5310bd0225322b0cb65a1ca23f'],
  // New Accounting decks, enrolled after the complete paper/scheme sweep,
  // zero-open reconciliation and legacy Atlas/answer-ID preservation passed.
  // 2026-10-12: Higher 726 -> 721, deliberately. 2022 HL Q6(c) (explain two of
  // four printed concepts) is one card, not six per-pair cards; Accounting has
  // never been on main (checked against origin/main 6652f80cc), so the six
  // withdrawn IDs are branch-only and are not aliased.
  ['accounting:higher', ACCOUNTING_HIGHER, 721, 'c602456b31e6f07e77ce952d9724b599d8793622db3f6f80a371c23bed9a3132'],
  ['accounting:ordinary', ACCOUNTING_ORDINARY, 644, '0a35e37e0360979df909459b44024d1a62b749b268594b214bf620ebaf18db86'],
] as const;

// [count, idHash] of eng_residue/additions.json, re-pinned as each sitting lands.
const ENGINEERING_ADDITIONS = [1715, 'c1ec971168a80aeb0ede9e80cded118f1e330946232b46c222b750ca3fbc5501'] as const;
const idHash = (ids: readonly string[]) => createHash('sha256')
  .update([...ids].sort().join('\n'))
  .digest('hex');

type ChemistryLedgerRecord = { status: 'added' | 'corrected' | 'unchanged' | 'withdrawn';
  replacementId?: string; shipped?: boolean };
const chemistryLedger = JSON.parse(readFileSync(resolve(__dirname, '..',
  'scripts/markbank/authored/chemistry-audit-ledger.json'), 'utf8')) as {
  papers: Record<string, Record<string, ChemistryLedgerRecord>> };
const chemistryRecords = Object.values(chemistryLedger.papers).flatMap(paper => Object.entries(paper));
const chemistryAdded = new Set(chemistryRecords
  .filter(([, record]) => record.status === 'added').map(([id]) => id));
const chemistryWithdrawn = chemistryRecords.filter(([, record]) => record.status === 'withdrawn');
const chemistryWithdrawnShipped = chemistryWithdrawn
  .filter(([, record]) => record.shipped).map(([id]) => id);
// The pre-audit id set of one level, rebuilt from its live Chemistry deck.
const chemistryFrozenView = (cards: readonly { id: string }[], level: 'hl' | 'ol') => [
  ...cards.filter(card => !chemistryAdded.has(card.id)),
  ...chemistryWithdrawnShipped.filter(id => new RegExp(`^chem-\\d{4}-${level}-`).test(id))
    .map(id => ({ id })),
];

/* Art keeps its 462 pre-collapse IDs frozen (222 Higher + 240 Ordinary, the
 * original identity hashes above). The one-card-per-printed-task rule withdraws
 * the per-option cards of a printed choice whose options share one Topic Atlas
 * heading, and every choose-two route; each withdrawn ID is an explicit
 * cardAliases.ts key resolving in one step to the card for its own part, so the
 * frozen identity = live 2021–2025 Art IDs + Art alias keys. Every other
 * year's papers (2026, and 2020 back towards 2010) are added on top
 * (ART_ADDED below), never folded into the frozen hashes. */
const artAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('art-'));
const ART_ADDED: Record<number, { higher: number; ordinary: number }> = {
  2026: { higher: 26, ordinary: 26 },
  2020: { higher: 62, ordinary: 57 },
  2019: { higher: 62, ordinary: 57 },
  2018: { higher: 62, ordinary: 57 },
  2017: { higher: 62, ordinary: 57 },
  2016: { higher: 62, ordinary: 57 },
  2015: { higher: 63, ordinary: 57 },
  2014: { higher: 65, ordinary: 57 },
  2013: { higher: 64, ordinary: 68 },
  2012: { higher: 55, ordinary: 55 },
  2011: { higher: 59, ordinary: 57 },
  2010: { higher: 58, ordinary: 57 },
};
/* The SEC's deferred sittings (art_cards.py DEFERRED_SITTINGS), all new cards (art-<year>-<lvl>-deferred-…), pinned
 * per level beside the June additions and never folded into the frozen hashes. */
const ART_DEFERRED_ADDED = { higher: 62 + 26, ordinary: 26 };
const isArtDeferred = (id: string) => /^art-\d{4}-(?:hl|ol)-deferred-/.test(id);
/* Accounting's deferred sittings (accounting/build.py CARDED_DEFERRED_YEARS) are new cards, acc-<year>-hl-deferred-q…,
 * pinned per level here and never folded into the frozen 721 / 644. */
const ACCOUNTING_DEFERRED_ADDED = { higher: 43 + 34, ordinary: 0 };
const isAccountingDeferred = (id: string) => /^acc-\d{4}-(?:hl|ol)-deferred-q/.test(id);
const accountingDeferredTotal = ACCOUNTING_DEFERRED_ADDED.higher + ACCOUNTING_DEFERRED_ADDED.ordinary;
/* Applied Mathematics' deferred sittings (reviewed/applied-maths/<year>-deferred.json), am-<year>-hl-deferred-…: new
 * cards on top of the frozen 716 / 770, pinned here. */
const APPLIED_MATHS_DEFERRED_ADDED = { higher: 42 + 53, ordinary: 0 };
const isAppliedMathsDeferred = (id: string) => /^am-\d{4}-(?:hl|ol)-deferred-/.test(id);
const appliedMathsDeferredTotal = APPLIED_MATHS_DEFERRED_ADDED.higher + APPLIED_MATHS_DEFERRED_ADDED.ordinary;
/* Physical Education's deferred sittings (pe_review_<year>_hl_deferred.py), pe-<year>-hl-deferred-…: new cards beside the
 * pinned June additions, 2022 Higher 60 and 2023 Higher 54. */
const PE_DEFERRED_ADDED = { higher: 60 + 54, ordinary: 0 };
const isPeDeferred = (id: string) => /^pe-\d{4}-(?:hl|ol)-deferred-/.test(id);
const peDeferredTotal = PE_DEFERRED_ADDED.higher + PE_DEFERRED_ADDED.ordinary;
const isArtAdded = (id: string) => Number(id.slice(4, 8)) in ART_ADDED || isArtDeferred(id);
/* Spanish keeps its 347 2021-2025 IDs frozen (204 Higher + 143 Ordinary, the
 * identity hashes above). The languages lane (2026-11-05) cards every further
 * sitting on top, one sitting per commit, pinned here per year and level and
 * never folded into the frozen hashes. */
const SPANISH_ADDED: Record<number, { higher: number; ordinary: number }> = {
  2026: { higher: 74, ordinary: 55 },
  2020: { higher: 73, ordinary: 51 },
  2019: { higher: 74, ordinary: 55 },
  2018: { higher: 74, ordinary: 55 },
  2017: { higher: 74, ordinary: 53 },
  2016: { higher: 75, ordinary: 53 },
  2015: { higher: 76, ordinary: 57 },
  2014: { higher: 76, ordinary: 54 },
  2013: { higher: 76, ordinary: 57 },
  2012: { higher: 76, ordinary: 55 },
  2011: { higher: 74, ordinary: 56 },
  2010: { higher: 77, ordinary: 56 },
};
/* 2021-2025 shipped their reading cards before the lane; their listening,
 * writing and direction asks were excluded then and are carded on top (batch
 * 2, from 2026-11-12), one sitting per commit, pinned here per year and level.
 * Those cards are known by their address: Section L, Higher B Q5 and Section C,
 * Higher A1a Q5 and A1b Q4, Ordinary Section B. No frozen id has one. */
const SPANISH_ADDED_TO_FROZEN: Record<number, { higher: number; ordinary: number }> = {
  2025: { higher: 33, ordinary: 25 },
  2024: { higher: 33, ordinary: 25 },
  2023: { higher: 33, ordinary: 25 },
  2022: { higher: 33, ordinary: 25 },
  2021: { higher: 33, ordinary: 26 },
};
const SPANISH_ADDED_TO_FROZEN_ID = /^es-202[1-5]-(?:hl-(?:l-|b-5$|c-|a1a-5$|a1b-4$)|ol-(?:l-|b-))/;
/* The SEC's deferred sittings (es_all.py DEFERRED_CARDED, from 2026-11-12,
 * "es-2022-hl-deferred-…", cited "… — Deferred sitting") join as additions,
 * each its own sitting and every id new, pinned per year and level. */
const SPANISH_DEFERRED: Record<number, { higher: number; ordinary: number }> = {
  2022: { higher: 74, ordinary: 0 },
};
const SPANISH_DEFERRED_ID = /^es-\d{4}-(?:hl|ol)-deferred-/;
const isSpanishAdded = (id: string) => /^es-\d{4}-/.test(id) && (SPANISH_DEFERRED_ID.test(id)
  || Number(id.slice(3, 7)) in SPANISH_ADDED
  || (Number(id.slice(3, 7)) in SPANISH_ADDED_TO_FROZEN && SPANISH_ADDED_TO_FROZEN_ID.test(id)));
const spanishAddedTotal = [...Object.values(SPANISH_ADDED), ...Object.values(SPANISH_ADDED_TO_FROZEN),
  ...Object.values(SPANISH_DEFERRED)]
  .reduce((sum, counts) => sum + counts.higher + counts.ordinary, 0);

/* German keeps its 264 2021-2025 reading IDs frozen (111 Higher + 153
 * Ordinary, the identity hashes above). The languages lane (2026-11-12) cards
 * every further sitting on top, one sitting per commit, pinned here per year
 * and level and never folded into the frozen hashes: new sittings whole, and
 * the 2021-2025 listening asks (Section L1-L4) the bank excluded until then. */
const GERMAN_ADDED: Record<number, { higher: number; ordinary: number }> = {
  2026: { higher: 49, ordinary: 63 },
  2020: { higher: 48, ordinary: 59 },
  2019: { higher: 46, ordinary: 58 },
  2018: { higher: 46, ordinary: 53 },
  2017: { higher: 44, ordinary: 52 },
  2016: { higher: 45, ordinary: 53 },
  2015: { higher: 46, ordinary: 51 },
  2014: { higher: 46, ordinary: 52 },
  2013: { higher: 44, ordinary: 49 },
  2012: { higher: 44, ordinary: 47 },
  2011: { higher: 43, ordinary: 48 },
  2010: { higher: 44, ordinary: 47 },
};
const GERMAN_ADDED_TO_FROZEN: Record<number, { higher: number; ordinary: number }> = {
  2025: { higher: 27, ordinary: 32 },
  2024: { higher: 26, ordinary: 29 },
  2023: { higher: 28, ordinary: 31 },
  2022: { higher: 27, ordinary: 30 },
  2021: { higher: 26, ordinary: 30 },
};
const GERMAN_ADDED_TO_FROZEN_ID = /^de-202[1-5]-(?:hl|ol)-(?:l[1-4]-|at-|sp-)/;
/* The SEC's deferred sitting (de_all.py DEFERRED_CARDED, from 2026-11-13,
 * "de-2022-hl-deferred-…", cited "… — Deferred sitting") joins as additions,
 * its own sitting and every id new, pinned per year and level. */
const GERMAN_DEFERRED: Record<number, { higher: number; ordinary: number }> = {
  2022: { higher: 49, ordinary: 0 },
};
const GERMAN_DEFERRED_ID = /^de-\d{4}-(?:hl|ol)-deferred-/;
const isGermanAdded = (id: string) => /^de-\d{4}-/.test(id) && (GERMAN_DEFERRED_ID.test(id)
  || Number(id.slice(3, 7)) in GERMAN_ADDED
  || (Number(id.slice(3, 7)) in GERMAN_ADDED_TO_FROZEN && GERMAN_ADDED_TO_FROZEN_ID.test(id)));
const germanAddedTotal = [...Object.values(GERMAN_ADDED), ...Object.values(GERMAN_ADDED_TO_FROZEN),
  ...Object.values(GERMAN_DEFERRED)]
  .reduce((sum, counts) => sum + counts.higher + counts.ordinary, 0);

/* Polish (the languages-q3 lane, from 2026-11-19, treatment D): the frozen set
 * is the 237 cards of 2021-2025 Reading. Every further sitting joins on top,
 * one sitting per commit, pinned per year and level and never folded into the
 * frozen hashes, as German does: new sittings whole, and in a frozen sitting
 * the asks it excluded until then, its Listening Comprehension Test (Część
 * A-E, sections LA-LE), its written tasks (Section B) and the reading asks
 * the old reader refused, each named. */
const POLISH_ADDED: Record<number, { higher: number; ordinary: number }> = {
  2026: { higher: 65, ordinary: 74 },
  2020: { higher: 13, ordinary: 0 },
  2019: { higher: 16, ordinary: 0 },
  2018: { higher: 13, ordinary: 0 },
  2017: { higher: 13, ordinary: 0 },
  2016: { higher: 13, ordinary: 0 },
  2015: { higher: 10, ordinary: 0 },
  2014: { higher: 10, ordinary: 0 },
  2013: { higher: 15, ordinary: 0 },
  2012: { higher: 14, ordinary: 0 },
  2011: { higher: 13, ordinary: 0 },
  2010: { higher: 10, ordinary: 0 },
};
const POLISH_ADDED_TO_FROZEN: Record<number, { higher: number; ordinary: number }> = {
  2025: { higher: 38, ordinary: 36 },
  2024: { higher: 31, ordinary: 29 },
  2023: { higher: 36, ordinary: 35 },
  2022: { higher: 38, ordinary: 41 },
  2021: { higher: 5, ordinary: 0 },
};
const POLISH_ADDED_TO_FROZEN_ID = /^pl-202[1-5]-(?:hl|ol)-(?:l[a-e]-|b-)/;
const POLISH_ADDED_TO_FROZEN_READING = new Set<string>([
  'pl-2025-hl-a-2-a-ii', 'pl-2025-hl-a-2-h-i', 'pl-2025-hl-a-2-h-ii',
  'pl-2025-ol-a-1-d', 'pl-2025-ol-a-2-b-i', 'pl-2025-ol-a-2-b-ii', 'pl-2025-ol-a-2-c-vi',
  'pl-2024-ol-a-2-c-v', 'pl-2023-hl-a-1-d-ii',
  'pl-2023-ol-a-1-g', 'pl-2023-ol-a-2-d', 'pl-2023-ol-a-3-a-i', 'pl-2023-ol-a-3-a-ii',
  'pl-2023-ol-a-3-a-iii', 'pl-2023-ol-a-3-a-iv',
  'pl-2022-hl-a-2-e-i', 'pl-2022-hl-a-2-e-ii',
  'pl-2022-ol-a-1-f', 'pl-2022-ol-a-2-b', 'pl-2022-ol-a-3-a', 'pl-2022-ol-a-3-d-i',
  'pl-2022-ol-a-3-d-ii',
  'pl-2021-hl-i-4', 'pl-2021-hl-i-5', 'pl-2021-hl-i-6', 'pl-2021-hl-ii-1', 'pl-2021-hl-ii-2',
]);
const isPolishAdded = (id: string) => /^pl-\d{4}-/.test(id) && (Number(id.slice(3, 7)) in POLISH_ADDED
  || (Number(id.slice(3, 7)) in POLISH_ADDED_TO_FROZEN
    && (POLISH_ADDED_TO_FROZEN_ID.test(id) || POLISH_ADDED_TO_FROZEN_READING.has(id))));
const polishAddedTotal = [...Object.values(POLISH_ADDED), ...Object.values(POLISH_ADDED_TO_FROZEN)]
  .reduce((sum, counts) => sum + counts.higher + counts.ordinary, 0);

/* Portuguese (the languages-q3 lane, from 2026-11-19): additions on top of
 * the frozen 2021-2025 identity, as Polish does: new sittings whole (2026),
 * and in a frozen sitting its Listening Comprehension Test (Partes A-E,
 * sections LA-LE), its written tasks (Section B) and the reading asks the
 * shared reader refused, each named. */
const PORTUGUESE_ADDED: Record<number, { higher: number; ordinary: number }> = {
  2026: { higher: 60, ordinary: 58 },
  2019: { higher: 13, ordinary: 0 },
  2018: { higher: 13, ordinary: 0 },
  2017: { higher: 13, ordinary: 0 },
  2016: { higher: 13, ordinary: 0 },
  2015: { higher: 13, ordinary: 0 },
  2014: { higher: 13, ordinary: 0 },
  2013: { higher: 13, ordinary: 0 },
  2012: { higher: 13, ordinary: 0 },
  2011: { higher: 13, ordinary: 0 },
  2010: { higher: 13, ordinary: 0 },
};
const PORTUGUESE_ADDED_TO_FROZEN: Record<number, { higher: number; ordinary: number }> = {
  2025: { higher: 40, ordinary: 40 },
  2024: { higher: 45, ordinary: 37 },
  2023: { higher: 43, ordinary: 44 },
  2022: { higher: 36, ordinary: 36 },
  2021: { higher: 2, ordinary: 0 },
};
const PORTUGUESE_ADDED_TO_FROZEN_ID = /^por-202[1-5]-(?:hl|ol)-(?:l[a-e]-|b-)/;
const PORTUGUESE_ADDED_TO_FROZEN_READING = new Set<string>([
  'por-2025-hl-a-1-b-ii',
  'por-2025-hl-a-1-i',
  'por-2025-hl-a-2-j-i',
  'por-2025-ol-a-1-d',
  'por-2025-ol-a-1-h',
  'por-2025-ol-a-2-f-i',
  'por-2025-ol-a-2-f-ii',
  'por-2025-ol-a-2-g',
  'por-2025-ol-a-3-b',
  'por-2024-hl-a-1-i',
  'por-2024-hl-a-2-j',
  'por-2024-ol-a-1-e',
  'por-2023-hl-a-1-e',
  'por-2023-hl-a-2-g',
  'por-2023-ol-a-1-c',
  'por-2023-ol-a-1-e',
  'por-2023-ol-a-1-g',
  'por-2023-ol-a-2-a',
  'por-2023-ol-a-2-h',
  'por-2023-ol-a-3-b',
  'por-2022-ol-a-1-d',
  'por-2022-ol-a-2-d',
  'por-2022-ol-a-3-g',
  'por-2021-hl-ii-1',
  'por-2021-hl-ii-2',
]);
const isPortugueseAdded = (id: string) => /^por-\d{4}-/.test(id) && (Number(id.slice(4, 8)) in PORTUGUESE_ADDED
  || (Number(id.slice(4, 8)) in PORTUGUESE_ADDED_TO_FROZEN
    && (PORTUGUESE_ADDED_TO_FROZEN_ID.test(id) || PORTUGUESE_ADDED_TO_FROZEN_READING.has(id))));
const portugueseAddedTotal = [...Object.values(PORTUGUESE_ADDED), ...Object.values(PORTUGUESE_ADDED_TO_FROZEN)]
  .reduce((sum, counts) => sum + counts.higher + counts.ordinary, 0);

/* Lithuanian (the languages-q3 lane, from 2026-11-20): additions on top of
 * the frozen 306 cards of every sitting, never a replacement: each sitting's
 * Listening Comprehension Test (sections LA-LE, CARD-STANDARD 10g), and then
 * the asks the shared generator refused, each named; the old examination
 * (2010-2021 Higher: Section I Q2-Q6, Section II, Section III) by its ids. */
const LITHUANIAN_ADDED_TO_FROZEN: Record<number, { higher: number; ordinary: number }> = {
  2026: { higher: 41, ordinary: 47 },
  2025: { higher: 37, ordinary: 40 },
  2024: { higher: 36, ordinary: 41 },
  2023: { higher: 35, ordinary: 32 },
  2022: { higher: 34, ordinary: 32 },
  2021: { higher: 7, ordinary: 0 },
  2020: { higher: 8, ordinary: 0 },
  2019: { higher: 8, ordinary: 0 },
  2018: { higher: 8, ordinary: 0 },
  2017: { higher: 8, ordinary: 0 },
  2016: { higher: 8, ordinary: 0 },
  2015: { higher: 8, ordinary: 0 },
  2014: { higher: 8, ordinary: 0 },
  2013: { higher: 8, ordinary: 0 },
  2012: { higher: 8, ordinary: 0 },
  2011: { higher: 7, ordinary: 0 },
  2010: { higher: 8, ordinary: 0 },
};
/* The listening booklet (sections LA-LE) and Section B's written tasks, which
 * have no live card, by their ids; the reading asks the generator refused, by
 * name, since their ids share the live cards' form. */
const LITHUANIAN_ADDED_TO_FROZEN_ID =
  /^lt-(?:202[2-6]-(?:hl|ol)-(?:l[a-e]-|b-)|20(?:1\d|2[01])-hl-(?:i-[2-6]|ii|ii-[12]|iii-[12])$)/;
const LITHUANIAN_ADDED_TO_FROZEN_READING = new Set<string>([
  'lt-2022-ol-a-1-h',
  'lt-2022-ol-a-3-f',
  'lt-2023-hl-a-1-a',
  'lt-2023-ol-a-1-h',
  'lt-2024-ol-a-1-e-ii',
  'lt-2024-ol-a-1-e-iii',
  'lt-2024-ol-a-1-e-iv',
  'lt-2024-ol-a-1-e-v',
  'lt-2024-ol-a-1-g',
  'lt-2024-ol-a-2-e',
  'lt-2024-ol-a-2-h',
  'lt-2024-ol-a-3-e',
  'lt-2025-ol-a-1-f',
  'lt-2025-ol-a-1-i',
  'lt-2025-ol-a-2-h',
  'lt-2025-ol-a-3-g',
  'lt-2026-hl-a-2-a',
  'lt-2026-ol-a-1-e-ii',
  'lt-2026-ol-a-1-e-iii',
  'lt-2026-ol-a-1-e-iv',
  'lt-2026-ol-a-1-e-v',
  'lt-2026-ol-a-1-g',
  'lt-2026-ol-a-2-a',
  'lt-2026-ol-a-2-h-ii',
  'lt-2026-ol-a-2-h-iii',
  'lt-2026-ol-a-2-h-iv',
  'lt-2026-ol-a-2-h-v',
  'lt-2026-ol-a-3-g',
]);
const isLithuanianAdded = (id: string) => /^lt-\d{4}-/.test(id)
  && Number(id.slice(3, 7)) in LITHUANIAN_ADDED_TO_FROZEN
  && (LITHUANIAN_ADDED_TO_FROZEN_ID.test(id) || LITHUANIAN_ADDED_TO_FROZEN_READING.has(id));
const lithuanianAddedTotal = Object.values(LITHUANIAN_ADDED_TO_FROZEN)
  .reduce((sum, counts) => sum + counts.higher + counts.ordinary, 0);

/* Technology (the 2010-2019 lane, from 2026-11-04): every 2010-2019 card is an
 * addition on top of the frozen 2020-2026 set, never a replacement -- those
 * sittings had no card at all before. Pinned per level, count and id hash,
 * beside the frozen set (technologyAdditions below). */
const isTechnologyAdded = (id: string) => /^tech-201\d-/.test(id);
/* Italian (classics-italian lane, from 2026-11-19): every new card is an
 * addition on top of the 350 frozen 2021-2025 reading cards, never a
 * replacement. New sittings (2010-2020, 2026) are added whole; in 2021-2025 the
 * additions are the asks those cards left out: listening (Section LA, the three
 * dialogues LB1-LB3), writing (C), the Higher essays (B3A, B3B), and the reading
 * asks the generator refused (ITALIAN_ADDED_READING). Pinned per level, count
 * and id hash, beside the frozen set (italianAdditions below). */
const ITALIAN_ADDED_READING = new Set(['it-2025-hl-a-3-b', 'it-2024-hl-b2b-1-a', 'it-2023-hl-a-4-b',
  'it-2022-hl-a-5', 'it-2021-hl-a-5']);
const isItalianAdded = (id: string) => /^it-(?:201\d|2020|2026)-/.test(id)
  || /^it-202[1-5]-(?:hl|ol)-(?:la|lb\d|c|b3[ab])-/.test(id)
  || ITALIAN_ADDED_READING.has(id);
/* Arabic (Arabic lane, from 2026-11-29): every new card is an addition on top of
 * the 250 frozen 2021-2025 cards (Q1-4 and the grammar Q10-14), never a
 * replacement. New sittings (2010-2020, 2026) are added whole; in 2021-2025 the
 * additions are the grid asks those cards left out: Q5, Q6, the literature
 * alternatives Q7-9 (a)-(c) and the composition Q15. Pinned per level, count and
 * id hash, beside the frozen set (arabicAdditions below). */
const isArabicAdded = (id: string) => /^ara-(?:201\d|2020|2026)-/.test(id)
  || /^ara-202[1-5]-(?:hl|ol)-q(?:5|6|[789]-[a-c]|15)$/.test(id);
/* Design & Communication Graphics (the 2010-2018 lane, from 2026-11-05):
 * every 2010-2018 card is an addition on top of the frozen 2019-2026 set,
 * never a replacement -- those sittings had no card at all before. So is
 * every card of the SEC's deferred sittings ("dcg-2022-hl-deferred-...",
 * from 2026-11-12), each its own paper. Pinned per level, count and id hash,
 * beside the frozen set (dcgAdditions below). */
const isDcgAdded = (id: string) => /^dcg-201[0-8]-/.test(id) || /^dcg-\d{4}-(?:hl|ol)-deferred-/.test(id);
const artAdded = (level: 'higher' | 'ordinary') => Object.values(ART_ADDED)
  .reduce((sum, counts) => sum + counts[level], ART_DEFERRED_ADDED[level]);

/* Additive, alias-aware decks: the frozen set is pinned with main's own count and
 * hash, and reviewed additions are pinned separately, so a deliberate change to
 * the additions can never rewrite or hide a frozen identity. */
const peFrozen = new Set(PE_FROZEN_MANIFEST.map(card => card.id));
const peAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('pe-'));
// Keep the original 606 Business IDs frozen (272 Higher + 334 Ordinary, same
// count and identity hash). Source-reviewed rubric cards and expanded printed
// routes that did not exist before are tracked as explicit additions on top;
// corrected legacy cards keep their IDs and stay inside the frozen hash.
const businessOriginalIds = new Set(businessOriginals.map(card => card.id));
// The deferred sittings' cards (deferred-authored.json) are additions too: new ids naming their sitting.
const businessAdditionIds = new Set([
  ...businessReviewed.cards,
  ...expandBusinessRoutePools(businessRoutePools.pools),
  ...businessDeferred.cards,
].map(card => card.id).filter(id => !businessOriginalIds.has(id)));
// Engineering lane (2026-11-04 on): the 554 pre-lane cards stay frozen in the
// deck pins; each sitting's added cards are listed in the lane's ledger
// (scripts/markbank/authoring/eng_residue/additions.json) and counted on top,
// pinned by their own count and hash below. Cards a sitting rebuilds under
// their own ids are not additions and stay in the frozen hash.
const engineeringAdditionIds = new Set<string>((JSON.parse(readFileSync(resolve(__dirname, '..',
  'scripts/markbank/authoring/eng_residue/additions.json'), 'utf8')) as { ids: string[] }).ids);
/* The small languages (Claude queue 5, from 2026-11-20): every card that lane
 * adds is listed by subject and sitting in sl_additions.json (written by
 * scripts/markbank/authoring/sl_batch.py) and held apart from its deck's frozen
 * pre-lane identity above, never folded into it. Each sitting is pinned by
 * count and id hash (SMALL_LANGUAGE_SITTINGS below). */
const smallLanguageAdditions = JSON.parse(readFileSync(resolve(__dirname, '..',
  'scripts/markbank/authoring/sl_additions.json'), 'utf8')) as Record<string, Record<string, string[]>>;
const smallLanguageAddedIds = new Set(Object.values(smallLanguageAdditions).flatMap(bySitting => Object.values(bySitting).flat()));
// Keep the original French count/hash frozen. Reviewed additions have their own
// source-and-route audit in frenchWriting.test.ts; never rebaseline missing IDs.
const frenchAdditionIds = new Set([
  ...FRENCH_WRITING_CARDS,
  // Reviewed corrections retain legacy IDs and remain in the frozen hash.
  ...FRENCH_READING_CARDS.filter(card => card.id.includes('-reading-')),
  ...FRENCH_CLOZE_CARDS, ...FRENCH_LISTENING_CARDS,
  // The deferred sittings' reviewed cards (2022 and 2023): new, never a frozen identity.
  ...FRENCH_DEFERRED_CARDS,
].map(card => card.id));
/* Economics keeps its 697 pre-review IDs frozen (383 Higher + 314 Ordinary, the
 * original identity hashes above). The paper-by-paper physical review
 * (2021-2026, English editions; Irish attachments unchanged) does two things on
 * top of that set, and nothing else:
 *   - a frozen card that was one heading of a required pair is withdrawn and its
 *     ID becomes an explicit cardAliases.ts key resolving to the combined card,
 *     so the frozen identity = live frozen IDs + Economics alias keys;
 *   - every reviewed route, split or missing task that did not exist before is
 *     an explicit addition below. An addition never reuses a frozen ID or an
 *     alias key, so the frozen hash still proves no original ID was replaced. */
const economicsAdditionIds = new Set([
  // 2021 Ordinary: 1
  'econ-2021-ol-q14-b-ii-services',
  // 2022 Higher: 4
  'econ-2022-hl-q16-b-ii-citizens', 'econ-2022-hl-sa-q4-c', 'econ-2022-hl-sa-q6-a-b',
  'econ-2022-hl-sa-q6-a-c',
  // 2022 Ordinary: 1
  'econ-2022-ol-q13-a-ii-capital',
  // 2023 Higher: 3
  'econ-2023-hl-q15-b-iii-euro-no', 'econ-2023-hl-q16-a-i', 'econ-2023-hl-sa-q10-c',
  // 2023 Ordinary: 1
  'econ-2023-ol-q13-b-ii-trade',
  // 2024 Higher: 7
  'econ-2024-hl-q11-b-i-meaning', 'econ-2024-hl-q11-c-i-diagram',
  'econ-2024-hl-q11-c-ii-diagram', 'econ-2024-hl-q11-c-iii-diagram',
  'econ-2024-hl-q14-b-i-explanation', 'econ-2024-hl-q16-b-ii-meaning',
  'econ-2024-hl-sa-q6-a-diagram',
  // 2024 Ordinary: 1
  'econ-2024-ol-q14-a-i-education',
  // 2025 Higher: 6
  'econ-2025-hl-q11-b-i-explanation', 'econ-2025-hl-q12-a-i-gdp', 'econ-2025-hl-q14-b-ii',
  'econ-2025-hl-q16-b-i-diseconomies', 'econ-2025-hl-q16-b-ii-explanation',
  'econ-2025-hl-q16-c-ii',
  // 2025 Ordinary: 4
  'econ-2025-ol-q13-b-ii-mr', 'econ-2025-ol-q13-c-i',
  'econ-2025-ol-q14-b-i-negative', 'econ-2025-ol-q14-b-i-positive',
  // 2026 Higher: 90
  'econ-2026-hl-q11-a-i', 'econ-2026-hl-q11-a-ii', 'econ-2026-hl-q11-b-i',
  'econ-2026-hl-q11-b-i-explanation', 'econ-2026-hl-q11-b-ii', 'econ-2026-hl-q11-c-i',
  'econ-2026-hl-q11-c-i-meaning', 'econ-2026-hl-q11-c-ii-agree',
  'econ-2026-hl-q11-c-ii-disagree', 'econ-2026-hl-q11-c-iii', 'econ-2026-hl-q12-a-i-exports',
  'econ-2026-hl-q12-a-i-imports', 'econ-2026-hl-q12-a-ii-benefit',
  'econ-2026-hl-q12-a-ii-challenge', 'econ-2026-hl-q12-a-iii', 'econ-2026-hl-q12-b-i',
  'econ-2026-hl-q12-b-ii', 'econ-2026-hl-q12-b-iii', 'econ-2026-hl-q12-c-i',
  'econ-2026-hl-q12-c-i-influence', 'econ-2026-hl-q12-c-ii-option-a',
  'econ-2026-hl-q12-c-ii-option-b', 'econ-2026-hl-q12-c-iii', 'econ-2026-hl-q13-a-i',
  'econ-2026-hl-q13-a-ii', 'econ-2026-hl-q13-b-i', 'econ-2026-hl-q13-b-ii',
  'econ-2026-hl-q13-b-iii', 'econ-2026-hl-q13-c-i', 'econ-2026-hl-q13-c-ii',
  'econ-2026-hl-q13-c-iii-agree', 'econ-2026-hl-q13-c-iii-disagree', 'econ-2026-hl-q14-a-i',
  'econ-2026-hl-q14-a-ii', 'econ-2026-hl-q14-a-iii', 'econ-2026-hl-q14-b-i',
  'econ-2026-hl-q14-b-ii', 'econ-2026-hl-q14-b-iii-agree', 'econ-2026-hl-q14-b-iii-disagree',
  'econ-2026-hl-q14-c-i', 'econ-2026-hl-q14-c-ii', 'econ-2026-hl-q14-c-iii',
  'econ-2026-hl-q15-a-i', 'econ-2026-hl-q15-a-ii', 'econ-2026-hl-q15-a-iii',
  'econ-2026-hl-q15-b-i', 'econ-2026-hl-q15-b-ii', 'econ-2026-hl-q15-b-iii-agree',
  'econ-2026-hl-q15-b-iii-disagree', 'econ-2026-hl-q15-c-i', 'econ-2026-hl-q15-c-ii',
  'econ-2026-hl-q15-c-iii-narrow', 'econ-2026-hl-q15-c-iii-widen', 'econ-2026-hl-q16-a-i',
  'econ-2026-hl-q16-a-ii', 'econ-2026-hl-q16-a-iii', 'econ-2026-hl-q16-b-i',
  'econ-2026-hl-q16-b-ii', 'econ-2026-hl-q16-b-iii', 'econ-2026-hl-q16-c-i',
  'econ-2026-hl-q16-c-ii', 'econ-2026-hl-q16-c-iii', 'econ-2026-hl-sa-q1-a',
  'econ-2026-hl-sa-q1-b', 'econ-2026-hl-sa-q10-a', 'econ-2026-hl-sa-q10-b',
  'econ-2026-hl-sa-q2-a-events', 'econ-2026-hl-sa-q2-a-streaming', 'econ-2026-hl-sa-q2-b',
  'econ-2026-hl-sa-q2-c', 'econ-2026-hl-sa-q3-a-agree', 'econ-2026-hl-sa-q3-a-disagree',
  'econ-2026-hl-sa-q3-b', 'econ-2026-hl-sa-q3-c', 'econ-2026-hl-sa-q4-a',
  'econ-2026-hl-sa-q4-b', 'econ-2026-hl-sa-q4-c', 'econ-2026-hl-sa-q5-a-irrational',
  'econ-2026-hl-sa-q5-a-rational', 'econ-2026-hl-sa-q5-b', 'econ-2026-hl-sa-q6-a',
  'econ-2026-hl-sa-q6-b', 'econ-2026-hl-sa-q7-a-subsidy', 'econ-2026-hl-sa-q7-a-tax',
  'econ-2026-hl-sa-q7-b-no', 'econ-2026-hl-sa-q7-b-yes', 'econ-2026-hl-sa-q8-a',
  'econ-2026-hl-sa-q8-b', 'econ-2026-hl-sa-q9-a', 'econ-2026-hl-sa-q9-b',
  // 2026 Ordinary: 74
  'econ-2026-ol-q11-a-i', 'econ-2026-ol-q11-a-ii', 'econ-2026-ol-q11-b-i',
  'econ-2026-ol-q11-b-ii', 'econ-2026-ol-q11-b-iii', 'econ-2026-ol-q11-c-i',
  'econ-2026-ol-q11-c-ii-agree', 'econ-2026-ol-q11-c-ii-disagree', 'econ-2026-ol-q12-a-i',
  'econ-2026-ol-q12-a-ii', 'econ-2026-ol-q12-b-i', 'econ-2026-ol-q12-b-ii',
  'econ-2026-ol-q12-c-i', 'econ-2026-ol-q12-c-ii', 'econ-2026-ol-q12-c-iii',
  'econ-2026-ol-q13-a-i', 'econ-2026-ol-q13-a-ii', 'econ-2026-ol-q13-a-ii-negative',
  'econ-2026-ol-q13-a-ii-positive', 'econ-2026-ol-q13-a-iii', 'econ-2026-ol-q13-b-i-economy',
  'econ-2026-ol-q13-b-i-households', 'econ-2026-ol-q13-b-ii', 'econ-2026-ol-q13-b-iii-agree',
  'econ-2026-ol-q13-b-iii-disagree', 'econ-2026-ol-q13-c-i', 'econ-2026-ol-q13-c-ii',
  'econ-2026-ol-q14-a-i', 'econ-2026-ol-q14-a-ii-no', 'econ-2026-ol-q14-a-ii-yes',
  'econ-2026-ol-q14-b-i-employee', 'econ-2026-ol-q14-b-i-employer', 'econ-2026-ol-q14-b-ii',
  'econ-2026-ol-q14-b-iii', 'econ-2026-ol-q14-c-i', 'econ-2026-ol-q14-c-ii',
  'econ-2026-ol-q14-c-iii', 'econ-2026-ol-q15-a-i', 'econ-2026-ol-q15-a-ii-agree',
  'econ-2026-ol-q15-a-ii-disagree', 'econ-2026-ol-q15-b-i', 'econ-2026-ol-q15-b-ii',
  'econ-2026-ol-q15-b-iii', 'econ-2026-ol-q15-c-i', 'econ-2026-ol-q15-c-ii',
  'econ-2026-ol-q16-a-i', 'econ-2026-ol-q16-a-ii', 'econ-2026-ol-q16-a-iii',
  'econ-2026-ol-q16-b-i', 'econ-2026-ol-q16-b-ii', 'econ-2026-ol-q16-b-iii',
  'econ-2026-ol-q16-c-i', 'econ-2026-ol-q16-c-ii', 'econ-2026-ol-q16-c-iii',
  'econ-2026-ol-sa-q1-i', 'econ-2026-ol-sa-q1-ii', 'econ-2026-ol-sa-q10-i',
  'econ-2026-ol-sa-q10-ii', 'econ-2026-ol-sa-q2-a-private', 'econ-2026-ol-sa-q2-a-social',
  'econ-2026-ol-sa-q2-b-government', 'econ-2026-ol-sa-q2-b-retailers',
  'econ-2026-ol-sa-q3-a', 'econ-2026-ol-sa-q3-b', 'econ-2026-ol-sa-q4-a',
  'econ-2026-ol-sa-q4-b-advantage', 'econ-2026-ol-sa-q4-b-disadvantage',
  'econ-2026-ol-sa-q5-advantage', 'econ-2026-ol-sa-q5-disadvantage', 'econ-2026-ol-sa-q6',
  'econ-2026-ol-sa-q7', 'econ-2026-ol-sa-q8-agree', 'econ-2026-ol-sa-q8-disagree',
  'econ-2026-ol-sa-q9',
  // 2019 Higher (old syllabus, the paper's first cards, 2026-11-04): 70, none replacing a frozen ID
  'econ-2019-hl-sa-q1-a', 'econ-2019-hl-sa-q1-b', 'econ-2019-hl-sa-q2', 'econ-2019-hl-sa-q3',
  'econ-2019-hl-sa-q4', 'econ-2019-hl-sa-q5-i', 'econ-2019-hl-sa-q5-ii', 'econ-2019-hl-sa-q5-iii',
  'econ-2019-hl-sa-q6', 'econ-2019-hl-sa-q7-a', 'econ-2019-hl-sa-q7-b', 'econ-2019-hl-sa-q8',
  'econ-2019-hl-sa-q9-a', 'econ-2019-hl-sa-q9-b', 'econ-2019-hl-sb-q1-a-i', 'econ-2019-hl-sb-q1-a-ii',
  'econ-2019-hl-sb-q1-b-i', 'econ-2019-hl-sb-q1-b-ii', 'econ-2019-hl-sb-q1-b-iii',
  'econ-2019-hl-sb-q1-c-i', 'econ-2019-hl-sb-q1-c-ii', 'econ-2019-hl-sb-q2-a-i',
  'econ-2019-hl-sb-q2-a-ii', 'econ-2019-hl-sb-q2-b-i', 'econ-2019-hl-sb-q2-b-ii',
  'econ-2019-hl-sb-q2-c-i', 'econ-2019-hl-sb-q2-c-ii', 'econ-2019-hl-sb-q3-a-i',
  'econ-2019-hl-sb-q3-a-ii', 'econ-2019-hl-sb-q3-b-i', 'econ-2019-hl-sb-q3-b-ii',
  'econ-2019-hl-sb-q3-b-iii', 'econ-2019-hl-sb-q3-c-i', 'econ-2019-hl-sb-q3-c-ii',
  'econ-2019-hl-sb-q4-a-i', 'econ-2019-hl-sb-q4-a-ii', 'econ-2019-hl-sb-q4-b-i',
  'econ-2019-hl-sb-q4-b-ii', 'econ-2019-hl-sb-q4-b-iii', 'econ-2019-hl-sb-q4-b-iv',
  'econ-2019-hl-sb-q4-c-i', 'econ-2019-hl-sb-q4-c-ii', 'econ-2019-hl-sb-q5-a-i',
  'econ-2019-hl-sb-q5-a-ii', 'econ-2019-hl-sb-q5-b', 'econ-2019-hl-sb-q5-c-i',
  'econ-2019-hl-sb-q5-c-ii', 'econ-2019-hl-sb-q5-c-iii', 'econ-2019-hl-sb-q6-a-i',
  'econ-2019-hl-sb-q6-a-ii', 'econ-2019-hl-sb-q6-a-iii', 'econ-2019-hl-sb-q6-b-i',
  'econ-2019-hl-sb-q6-b-ii', 'econ-2019-hl-sb-q6-b-iii', 'econ-2019-hl-sb-q6-c',
  'econ-2019-hl-sb-q7-a-i', 'econ-2019-hl-sb-q7-a-ii', 'econ-2019-hl-sb-q7-b-i',
  'econ-2019-hl-sb-q7-b-ii', 'econ-2019-hl-sb-q7-b-iii', 'econ-2019-hl-sb-q7-b-iv',
  'econ-2019-hl-sb-q7-c-i', 'econ-2019-hl-sb-q7-c-ii', 'econ-2019-hl-sb-q8-a-i',
  'econ-2019-hl-sb-q8-a-ii-yes', 'econ-2019-hl-sb-q8-a-ii-no', 'econ-2019-hl-sb-q8-b-i',
  'econ-2019-hl-sb-q8-b-ii', 'econ-2019-hl-sb-q8-c-i', 'econ-2019-hl-sb-q8-c-ii',
  // 2019 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 66, none replacing a frozen ID
  'econ-2019-ol-sa-q1', 'econ-2019-ol-sa-q2-i', 'econ-2019-ol-sa-q2-ii', 'econ-2019-ol-sa-q3',
  'econ-2019-ol-sa-q4', 'econ-2019-ol-sa-q5-i', 'econ-2019-ol-sa-q5-ii', 'econ-2019-ol-sa-q6',
  'econ-2019-ol-sa-q7-i', 'econ-2019-ol-sa-q7-ii', 'econ-2019-ol-sa-q8-a', 'econ-2019-ol-sa-q8-b',
  'econ-2019-ol-sa-q9', 'econ-2019-ol-sb-q1-a-i', 'econ-2019-ol-sb-q1-a-ii', 'econ-2019-ol-sb-q1-b-i',
  'econ-2019-ol-sb-q1-b-ii', 'econ-2019-ol-sb-q1-c', 'econ-2019-ol-sb-q2-a-i', 'econ-2019-ol-sb-q2-a-ii',
  'econ-2019-ol-sb-q2-a-iii', 'econ-2019-ol-sb-q2-b-i', 'econ-2019-ol-sb-q2-b-ii', 'econ-2019-ol-sb-q2-b-iii',
  'econ-2019-ol-sb-q2-c-i', 'econ-2019-ol-sb-q2-c-ii', 'econ-2019-ol-sb-q2-c-iii', 'econ-2019-ol-sb-q3-a',
  'econ-2019-ol-sb-q3-b-i', 'econ-2019-ol-sb-q3-b-ii', 'econ-2019-ol-sb-q3-b-iii', 'econ-2019-ol-sb-q3-c-i',
  'econ-2019-ol-sb-q3-c-ii', 'econ-2019-ol-sb-q4-a', 'econ-2019-ol-sb-q4-b-i', 'econ-2019-ol-sb-q4-b-ii',
  'econ-2019-ol-sb-q4-b-iii', 'econ-2019-ol-sb-q4-c-i', 'econ-2019-ol-sb-q4-c-ii-yes',
  'econ-2019-ol-sb-q4-c-ii-no', 'econ-2019-ol-sb-q4-c-iii', 'econ-2019-ol-sb-q5-a', 'econ-2019-ol-sb-q5-b',
  'econ-2019-ol-sb-q5-c-i', 'econ-2019-ol-sb-q5-c-ii', 'econ-2019-ol-sb-q6-a-i', 'econ-2019-ol-sb-q6-a-ii',
  'econ-2019-ol-sb-q6-b-i', 'econ-2019-ol-sb-q6-b-ii', 'econ-2019-ol-sb-q6-b-iii', 'econ-2019-ol-sb-q6-c',
  'econ-2019-ol-sb-q7-a-i', 'econ-2019-ol-sb-q7-a-ii', 'econ-2019-ol-sb-q7-a-iii', 'econ-2019-ol-sb-q7-b-i',
  'econ-2019-ol-sb-q7-b-ii', 'econ-2019-ol-sb-q7-b-iii', 'econ-2019-ol-sb-q7-c-i', 'econ-2019-ol-sb-q7-c-ii',
  'econ-2019-ol-sb-q7-c-iii', 'econ-2019-ol-sb-q8-a', 'econ-2019-ol-sb-q8-b-i', 'econ-2019-ol-sb-q8-b-ii',
  'econ-2019-ol-sb-q8-b-iii', 'econ-2019-ol-sb-q8-c-i', 'econ-2019-ol-sb-q8-c-ii',
  // 2020 Higher (old syllabus, the paper's first cards, 2026-11-04): 75, none replacing a frozen ID
  'econ-2020-hl-sa-q1', 'econ-2020-hl-sa-q2', 'econ-2020-hl-sa-q3-a', 'econ-2020-hl-sa-q3-b',
  'econ-2020-hl-sa-q4-i', 'econ-2020-hl-sa-q4-ii', 'econ-2020-hl-sa-q5-a', 'econ-2020-hl-sa-q5-b',
  'econ-2020-hl-sa-q6-i', 'econ-2020-hl-sa-q6-ii-yes', 'econ-2020-hl-sa-q6-ii-no', 'econ-2020-hl-sa-q7',
  'econ-2020-hl-sa-q8', 'econ-2020-hl-sa-q9-i', 'econ-2020-hl-sa-q9-ii', 'econ-2020-hl-sa-q9-iii',
  'econ-2020-hl-sb-q1-a-i', 'econ-2020-hl-sb-q1-a-ii', 'econ-2020-hl-sb-q1-a-iii', 'econ-2020-hl-sb-q1-a-iv',
  'econ-2020-hl-sb-q1-b-i', 'econ-2020-hl-sb-q1-b-ii', 'econ-2020-hl-sb-q1-c-i', 'econ-2020-hl-sb-q1-c-ii',
  'econ-2020-hl-sb-q2-a-i', 'econ-2020-hl-sb-q2-a-ii', 'econ-2020-hl-sb-q2-b-i', 'econ-2020-hl-sb-q2-b-ii',
  'econ-2020-hl-sb-q2-c-i', 'econ-2020-hl-sb-q2-c-ii', 'econ-2020-hl-sb-q2-c-iii-yes',
  'econ-2020-hl-sb-q2-c-iii-no', 'econ-2020-hl-sb-q3-a-i', 'econ-2020-hl-sb-q3-a-ii', 'econ-2020-hl-sb-q3-b',
  'econ-2020-hl-sb-q3-c', 'econ-2020-hl-sb-q4-a-i', 'econ-2020-hl-sb-q4-a-ii', 'econ-2020-hl-sb-q4-b-i',
  'econ-2020-hl-sb-q4-b-ii', 'econ-2020-hl-sb-q4-c-i', 'econ-2020-hl-sb-q4-c-ii', 'econ-2020-hl-sb-q4-c-iii',
  'econ-2020-hl-sb-q5-a-i', 'econ-2020-hl-sb-q5-a-ii', 'econ-2020-hl-sb-q5-b-i', 'econ-2020-hl-sb-q5-b-ii',
  'econ-2020-hl-sb-q5-b-iii', 'econ-2020-hl-sb-q5-c-i', 'econ-2020-hl-sb-q5-c-ii', 'econ-2020-hl-sb-q5-c-iii',
  'econ-2020-hl-sb-q6-a-i', 'econ-2020-hl-sb-q6-a-ii', 'econ-2020-hl-sb-q6-a-iii', 'econ-2020-hl-sb-q6-b-i',
  'econ-2020-hl-sb-q6-b-ii', 'econ-2020-hl-sb-q6-c-i', 'econ-2020-hl-sb-q6-c-ii', 'econ-2020-hl-sb-q7-a-i',
  'econ-2020-hl-sb-q7-a-ii', 'econ-2020-hl-sb-q7-b-i', 'econ-2020-hl-sb-q7-b-ii', 'econ-2020-hl-sb-q7-b-iii',
  'econ-2020-hl-sb-q7-c-i-yes', 'econ-2020-hl-sb-q7-c-i-no', 'econ-2020-hl-sb-q7-c-ii',
  'econ-2020-hl-sb-q8-a', 'econ-2020-hl-sb-q8-b-i', 'econ-2020-hl-sb-q8-b-ii', 'econ-2020-hl-sb-q8-b-iii',
  'econ-2020-hl-sb-q8-b-iv', 'econ-2020-hl-sb-q8-b-v', 'econ-2020-hl-sb-q8-c-i', 'econ-2020-hl-sb-q8-c-ii',
  'econ-2020-hl-sb-q8-c-iii',
  // 2018 Higher (old syllabus, the paper's first cards, 2026-11-04): 72, none replacing a frozen ID
  'econ-2018-hl-sa-q1-a', 'econ-2018-hl-sa-q1-b', 'econ-2018-hl-sa-q2', 'econ-2018-hl-sa-q3',
  'econ-2018-hl-sa-q4-a', 'econ-2018-hl-sa-q4-b', 'econ-2018-hl-sa-q5', 'econ-2018-hl-sa-q6',
  'econ-2018-hl-sa-q7-a', 'econ-2018-hl-sa-q7-b', 'econ-2018-hl-sa-q8', 'econ-2018-hl-sa-q9-a',
  'econ-2018-hl-sa-q9-b', 'econ-2018-hl-sb-q1-a-i', 'econ-2018-hl-sb-q1-a-ii', 'econ-2018-hl-sb-q1-b-i',
  'econ-2018-hl-sb-q1-b-ii', 'econ-2018-hl-sb-q1-b-iii', 'econ-2018-hl-sb-q1-b-iv', 'econ-2018-hl-sb-q1-c-i',
  'econ-2018-hl-sb-q1-c-ii', 'econ-2018-hl-sb-q2-a-i', 'econ-2018-hl-sb-q2-a-ii', 'econ-2018-hl-sb-q2-b-i',
  'econ-2018-hl-sb-q2-b-ii', 'econ-2018-hl-sb-q2-c-i', 'econ-2018-hl-sb-q2-c-ii', 'econ-2018-hl-sb-q3-a-i',
  'econ-2018-hl-sb-q3-a-ii', 'econ-2018-hl-sb-q3-a-iii', 'econ-2018-hl-sb-q3-a-iv', 'econ-2018-hl-sb-q3-b-i',
  'econ-2018-hl-sb-q3-b-ii', 'econ-2018-hl-sb-q3-b-iii', 'econ-2018-hl-sb-q3-c-i', 'econ-2018-hl-sb-q3-c-ii',
  'econ-2018-hl-sb-q4-a-i', 'econ-2018-hl-sb-q4-a-ii', 'econ-2018-hl-sb-q4-b-i', 'econ-2018-hl-sb-q4-b-ii',
  'econ-2018-hl-sb-q4-b-iii', 'econ-2018-hl-sb-q4-c-i', 'econ-2018-hl-sb-q4-c-ii', 'econ-2018-hl-sb-q4-c-iii',
  'econ-2018-hl-sb-q5-a-i', 'econ-2018-hl-sb-q5-a-ii-monetary', 'econ-2018-hl-sb-q5-a-ii-fiscal',
  'econ-2018-hl-sb-q5-b-i', 'econ-2018-hl-sb-q5-b-ii', 'econ-2018-hl-sb-q5-b-iii', 'econ-2018-hl-sb-q5-c-i',
  'econ-2018-hl-sb-q5-c-ii', 'econ-2018-hl-sb-q5-c-iii-no', 'econ-2018-hl-sb-q5-c-iii-yes',
  'econ-2018-hl-sb-q6-a-i', 'econ-2018-hl-sb-q6-a-ii', 'econ-2018-hl-sb-q6-b', 'econ-2018-hl-sb-q6-c',
  'econ-2018-hl-sb-q7-a-i', 'econ-2018-hl-sb-q7-a-ii', 'econ-2018-hl-sb-q7-a-iii', 'econ-2018-hl-sb-q7-a-iv',
  'econ-2018-hl-sb-q7-b', 'econ-2018-hl-sb-q7-c-i', 'econ-2018-hl-sb-q7-c-ii', 'econ-2018-hl-sb-q8-a-i',
  'econ-2018-hl-sb-q8-a-ii', 'econ-2018-hl-sb-q8-a-iii', 'econ-2018-hl-sb-q8-a-iv', 'econ-2018-hl-sb-q8-b',
  'econ-2018-hl-sb-q8-c-i', 'econ-2018-hl-sb-q8-c-ii',
  // 2018 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 72, none replacing a frozen ID
  'econ-2018-ol-sa-q1', 'econ-2018-ol-sa-q2-i', 'econ-2018-ol-sa-q2-ii', 'econ-2018-ol-sa-q3',
  'econ-2018-ol-sa-q4-i', 'econ-2018-ol-sa-q4-ii-smith', 'econ-2018-ol-sa-q4-ii-malthus',
  'econ-2018-ol-sa-q4-ii-ricardo', 'econ-2018-ol-sa-q4-ii-marx', 'econ-2018-ol-sa-q4-ii-keynes',
  'econ-2018-ol-sa-q4-ii-friedman', 'econ-2018-ol-sa-q5', 'econ-2018-ol-sa-q6-i', 'econ-2018-ol-sa-q6-ii',
  'econ-2018-ol-sa-q7-i', 'econ-2018-ol-sa-q7-ii', 'econ-2018-ol-sa-q8-i', 'econ-2018-ol-sa-q8-ii',
  'econ-2018-ol-sa-q9', 'econ-2018-ol-sb-q1-a-i', 'econ-2018-ol-sb-q1-a-ii', 'econ-2018-ol-sb-q1-b-i',
  'econ-2018-ol-sb-q1-b-ii', 'econ-2018-ol-sb-q1-b-iii', 'econ-2018-ol-sb-q1-c', 'econ-2018-ol-sb-q2-a-i',
  'econ-2018-ol-sb-q2-a-ii', 'econ-2018-ol-sb-q2-a-iii', 'econ-2018-ol-sb-q2-b-i', 'econ-2018-ol-sb-q2-b-ii',
  'econ-2018-ol-sb-q2-b-iii', 'econ-2018-ol-sb-q2-c-i', 'econ-2018-ol-sb-q2-c-ii', 'econ-2018-ol-sb-q3-a',
  'econ-2018-ol-sb-q3-b-i', 'econ-2018-ol-sb-q3-b-ii', 'econ-2018-ol-sb-q3-b-iii', 'econ-2018-ol-sb-q3-c',
  'econ-2018-ol-sb-q4-a', 'econ-2018-ol-sb-q4-b-i', 'econ-2018-ol-sb-q4-b-ii', 'econ-2018-ol-sb-q4-c-i',
  'econ-2018-ol-sb-q4-c-ii', 'econ-2018-ol-sb-q5-a-i', 'econ-2018-ol-sb-q5-a-ii', 'econ-2018-ol-sb-q5-a-iii',
  'econ-2018-ol-sb-q5-b-i', 'econ-2018-ol-sb-q5-b-ii', 'econ-2018-ol-sb-q5-b-iii', 'econ-2018-ol-sb-q5-c-i',
  'econ-2018-ol-sb-q5-c-ii', 'econ-2018-ol-sb-q6-a-i', 'econ-2018-ol-sb-q6-a-ii', 'econ-2018-ol-sb-q6-b-i',
  'econ-2018-ol-sb-q6-b-ii', 'econ-2018-ol-sb-q6-b-iii', 'econ-2018-ol-sb-q6-c-i', 'econ-2018-ol-sb-q6-c-ii',
  'econ-2018-ol-sb-q6-c-iii', 'econ-2018-ol-sb-q7-a-i', 'econ-2018-ol-sb-q7-a-ii', 'econ-2018-ol-sb-q7-b-i',
  'econ-2018-ol-sb-q7-b-ii', 'econ-2018-ol-sb-q7-b-iii', 'econ-2018-ol-sb-q7-c-i', 'econ-2018-ol-sb-q7-c-ii',
  'econ-2018-ol-sb-q7-c-iii', 'econ-2018-ol-sb-q8-a-i', 'econ-2018-ol-sb-q8-a-ii', 'econ-2018-ol-sb-q8-b',
  'econ-2018-ol-sb-q8-c-i', 'econ-2018-ol-sb-q8-c-ii',
  // 2017 Higher (old syllabus, the paper's first cards, 2026-11-04): 62, none replacing a frozen ID
  'econ-2017-hl-sa-q1', 'econ-2017-hl-sa-q2', 'econ-2017-hl-sa-q3-a', 'econ-2017-hl-sa-q3-b',
  'econ-2017-hl-sa-q4', 'econ-2017-hl-sa-q5', 'econ-2017-hl-sa-q6-a', 'econ-2017-hl-sa-q6-b',
  'econ-2017-hl-sa-q7-a', 'econ-2017-hl-sa-q7-b', 'econ-2017-hl-sa-q8', 'econ-2017-hl-sa-q9',
  'econ-2017-hl-sb-q1-a', 'econ-2017-hl-sb-q1-b-i', 'econ-2017-hl-sb-q1-b-ii', 'econ-2017-hl-sb-q1-b-iii',
  'econ-2017-hl-sb-q1-c-i', 'econ-2017-hl-sb-q1-c-ii', 'econ-2017-hl-sb-q2-a-i', 'econ-2017-hl-sb-q2-a-ii',
  'econ-2017-hl-sb-q2-b-i', 'econ-2017-hl-sb-q2-b-ii', 'econ-2017-hl-sb-q2-c-i', 'econ-2017-hl-sb-q2-c-ii',
  'econ-2017-hl-sb-q3-a-i', 'econ-2017-hl-sb-q3-a-ii', 'econ-2017-hl-sb-q3-a-iii', 'econ-2017-hl-sb-q3-a-iv',
  'econ-2017-hl-sb-q3-b-i', 'econ-2017-hl-sb-q3-b-ii', 'econ-2017-hl-sb-q3-c-i', 'econ-2017-hl-sb-q3-c-ii',
  'econ-2017-hl-sb-q4-a-i', 'econ-2017-hl-sb-q4-a-ii', 'econ-2017-hl-sb-q4-b-i', 'econ-2017-hl-sb-q4-b-ii',
  'econ-2017-hl-sb-q4-c-i', 'econ-2017-hl-sb-q4-c-ii', 'econ-2017-hl-sb-q5-a-i', 'econ-2017-hl-sb-q5-a-ii',
  'econ-2017-hl-sb-q5-b-i', 'econ-2017-hl-sb-q5-b-ii', 'econ-2017-hl-sb-q5-c-i', 'econ-2017-hl-sb-q5-c-ii',
  'econ-2017-hl-sb-q5-c-iii', 'econ-2017-hl-sb-q6-a-i', 'econ-2017-hl-sb-q6-a-ii', 'econ-2017-hl-sb-q6-b-i',
  'econ-2017-hl-sb-q6-b-ii-good', 'econ-2017-hl-sb-q6-b-ii-bad', 'econ-2017-hl-sb-q6-b-iii',
  'econ-2017-hl-sb-q6-c-i', 'econ-2017-hl-sb-q6-c-ii', 'econ-2017-hl-sb-q7-a', 'econ-2017-hl-sb-q7-b-i',
  'econ-2017-hl-sb-q7-b-ii', 'econ-2017-hl-sb-q7-c', 'econ-2017-hl-sb-q8-a-i', 'econ-2017-hl-sb-q8-a-ii',
  'econ-2017-hl-sb-q8-a-iii', 'econ-2017-hl-sb-q8-b', 'econ-2017-hl-sb-q8-c',
  // 2017 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 63, none replacing a frozen ID
  'econ-2017-ol-sa-q1', 'econ-2017-ol-sa-q2-i', 'econ-2017-ol-sa-q2-ii', 'econ-2017-ol-sa-q3', 'econ-2017-ol-sa-q4',
  'econ-2017-ol-sa-q5', 'econ-2017-ol-sa-q6', 'econ-2017-ol-sa-q7-i', 'econ-2017-ol-sa-q7-ii', 'econ-2017-ol-sa-q8',
  'econ-2017-ol-sa-q9-i', 'econ-2017-ol-sa-q9-ii', 'econ-2017-ol-sb-q1-a-i', 'econ-2017-ol-sb-q1-a-ii',
  'econ-2017-ol-sb-q1-b', 'econ-2017-ol-sb-q1-c-i', 'econ-2017-ol-sb-q1-c-ii', 'econ-2017-ol-sb-q2-a-i',
  'econ-2017-ol-sb-q2-a-ii', 'econ-2017-ol-sb-q2-b', 'econ-2017-ol-sb-q2-c-i', 'econ-2017-ol-sb-q2-c-ii',
  'econ-2017-ol-sb-q3-a', 'econ-2017-ol-sb-q3-b-i', 'econ-2017-ol-sb-q3-b-ii', 'econ-2017-ol-sb-q3-b-iii',
  'econ-2017-ol-sb-q3-c-i', 'econ-2017-ol-sb-q3-c-ii', 'econ-2017-ol-sb-q4-a-i', 'econ-2017-ol-sb-q4-a-ii',
  'econ-2017-ol-sb-q4-a-iii', 'econ-2017-ol-sb-q4-b-i', 'econ-2017-ol-sb-q4-b-ii', 'econ-2017-ol-sb-q4-c-i',
  'econ-2017-ol-sb-q4-c-ii', 'econ-2017-ol-sb-q5-a-i', 'econ-2017-ol-sb-q5-a-ii', 'econ-2017-ol-sb-q5-a-iii',
  'econ-2017-ol-sb-q5-b-i', 'econ-2017-ol-sb-q5-b-ii', 'econ-2017-ol-sb-q5-b-iii', 'econ-2017-ol-sb-q5-c-i',
  'econ-2017-ol-sb-q5-c-ii', 'econ-2017-ol-sb-q6-a-i', 'econ-2017-ol-sb-q6-a-ii', 'econ-2017-ol-sb-q6-a-iii',
  'econ-2017-ol-sb-q6-b', 'econ-2017-ol-sb-q6-c-i', 'econ-2017-ol-sb-q6-c-ii-yes', 'econ-2017-ol-sb-q6-c-ii-no',
  'econ-2017-ol-sb-q7-a-i', 'econ-2017-ol-sb-q7-a-ii', 'econ-2017-ol-sb-q7-a-iii', 'econ-2017-ol-sb-q7-b-i',
  'econ-2017-ol-sb-q7-b-ii', 'econ-2017-ol-sb-q7-c-i', 'econ-2017-ol-sb-q7-c-ii', 'econ-2017-ol-sb-q8-a-i',
  'econ-2017-ol-sb-q8-a-ii', 'econ-2017-ol-sb-q8-a-iii', 'econ-2017-ol-sb-q8-b', 'econ-2017-ol-sb-q8-c-i',
  'econ-2017-ol-sb-q8-c-ii',
  // 2016 Higher (old syllabus, the paper's first cards, 2026-11-04): 62, none replacing a frozen ID
  'econ-2016-hl-sa-q1-a', 'econ-2016-hl-sa-q1-b-i', 'econ-2016-hl-sa-q1-b-ii', 'econ-2016-hl-sa-q2',
  'econ-2016-hl-sa-q3', 'econ-2016-hl-sa-q4', 'econ-2016-hl-sa-q5-a', 'econ-2016-hl-sa-q5-b', 'econ-2016-hl-sa-q6-i',
  'econ-2016-hl-sa-q6-ii', 'econ-2016-hl-sa-q7-a', 'econ-2016-hl-sa-q7-b', 'econ-2016-hl-sa-q8',
  'econ-2016-hl-sa-q9', 'econ-2016-hl-sb-q1-a-i', 'econ-2016-hl-sb-q1-a-ii', 'econ-2016-hl-sb-q1-b-i',
  'econ-2016-hl-sb-q1-b-ii', 'econ-2016-hl-sb-q1-b-iii', 'econ-2016-hl-sb-q1-b-iv', 'econ-2016-hl-sb-q1-c',
  'econ-2016-hl-sb-q2-a-i', 'econ-2016-hl-sb-q2-a-ii', 'econ-2016-hl-sb-q2-a-iii', 'econ-2016-hl-sb-q2-b-i',
  'econ-2016-hl-sb-q2-b-ii', 'econ-2016-hl-sb-q2-c', 'econ-2016-hl-sb-q3-a', 'econ-2016-hl-sb-q3-b-i',
  'econ-2016-hl-sb-q3-b-ii', 'econ-2016-hl-sb-q3-c', 'econ-2016-hl-sb-q4-a-i', 'econ-2016-hl-sb-q4-a-ii',
  'econ-2016-hl-sb-q4-b-i', 'econ-2016-hl-sb-q4-b-ii', 'econ-2016-hl-sb-q4-b-iii', 'econ-2016-hl-sb-q4-c-i',
  'econ-2016-hl-sb-q4-c-ii', 'econ-2016-hl-sb-q5-a-i', 'econ-2016-hl-sb-q5-a-ii', 'econ-2016-hl-sb-q5-b-i',
  'econ-2016-hl-sb-q5-b-ii', 'econ-2016-hl-sb-q5-b-iii', 'econ-2016-hl-sb-q5-b-iv', 'econ-2016-hl-sb-q5-c',
  'econ-2016-hl-sb-q6-a-i', 'econ-2016-hl-sb-q6-a-ii', 'econ-2016-hl-sb-q6-b-i', 'econ-2016-hl-sb-q6-b-ii',
  'econ-2016-hl-sb-q6-b-iii', 'econ-2016-hl-sb-q6-c', 'econ-2016-hl-sb-q7-a', 'econ-2016-hl-sb-q7-b-i',
  'econ-2016-hl-sb-q7-b-ii', 'econ-2016-hl-sb-q7-c', 'econ-2016-hl-sb-q8-a-growth', 'econ-2016-hl-sb-q8-a-prices',
  'econ-2016-hl-sb-q8-a-unemployment', 'econ-2016-hl-sb-q8-a-interest', 'econ-2016-hl-sb-q8-b-i',
  'econ-2016-hl-sb-q8-b-ii', 'econ-2016-hl-sb-q8-c',
  // 2016 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 81, none replacing a frozen ID
  'econ-2016-ol-sa-q1', 'econ-2016-ol-sa-q2', 'econ-2016-ol-sa-q3-a', 'econ-2016-ol-sa-q3-b', 'econ-2016-ol-sa-q4-a',
  'econ-2016-ol-sa-q4-b', 'econ-2016-ol-sa-q4-c', 'econ-2016-ol-sa-q5', 'econ-2016-ol-sa-q6', 'econ-2016-ol-sa-q7-a',
  'econ-2016-ol-sa-q7-b', 'econ-2016-ol-sa-q8-a', 'econ-2016-ol-sa-q8-b', 'econ-2016-ol-sa-q9',
  'econ-2016-ol-sb-q1-a-i', 'econ-2016-ol-sb-q1-a-ii', 'econ-2016-ol-sb-q1-b-i', 'econ-2016-ol-sb-q1-b-ii',
  'econ-2016-ol-sb-q1-c-i', 'econ-2016-ol-sb-q1-c-ii', 'econ-2016-ol-sb-q1-c-iii', 'econ-2016-ol-sb-q2-a-i',
  'econ-2016-ol-sb-q2-a-ii', 'econ-2016-ol-sb-q2-a-iii', 'econ-2016-ol-sb-q2-a-iv', 'econ-2016-ol-sb-q2-b-i',
  'econ-2016-ol-sb-q2-b-ii', 'econ-2016-ol-sb-q2-b-iii', 'econ-2016-ol-sb-q2-c-i', 'econ-2016-ol-sb-q2-c-ii',
  'econ-2016-ol-sb-q2-c-iii', 'econ-2016-ol-sb-q3-a-i', 'econ-2016-ol-sb-q3-a-ii', 'econ-2016-ol-sb-q3-b-i',
  'econ-2016-ol-sb-q3-b-ii', 'econ-2016-ol-sb-q3-b-iii', 'econ-2016-ol-sb-q3-c-i', 'econ-2016-ol-sb-q3-c-ii',
  'econ-2016-ol-sb-q4-a-i', 'econ-2016-ol-sb-q4-a-ii', 'econ-2016-ol-sb-q4-a-iii', 'econ-2016-ol-sb-q4-a-iv',
  'econ-2016-ol-sb-q4-b-i', 'econ-2016-ol-sb-q4-b-ii', 'econ-2016-ol-sb-q4-b-iii', 'econ-2016-ol-sb-q4-c-i',
  'econ-2016-ol-sb-q4-c-ii', 'econ-2016-ol-sb-q4-c-iii', 'econ-2016-ol-sb-q5-a-i', 'econ-2016-ol-sb-q5-a-ii',
  'econ-2016-ol-sb-q5-a-iii-for', 'econ-2016-ol-sb-q5-a-iii-against', 'econ-2016-ol-sb-q5-b-i',
  'econ-2016-ol-sb-q5-b-ii', 'econ-2016-ol-sb-q5-c-i', 'econ-2016-ol-sb-q5-c-ii', 'econ-2016-ol-sb-q5-c-iii',
  'econ-2016-ol-sb-q6-a-i', 'econ-2016-ol-sb-q6-a-ii', 'econ-2016-ol-sb-q6-b-i', 'econ-2016-ol-sb-q6-b-ii',
  'econ-2016-ol-sb-q6-b-iii', 'econ-2016-ol-sb-q6-c-i', 'econ-2016-ol-sb-q6-c-ii', 'econ-2016-ol-sb-q6-c-iii',
  'econ-2016-ol-sb-q6-c-iv', 'econ-2016-ol-sb-q7-a-i', 'econ-2016-ol-sb-q7-a-ii', 'econ-2016-ol-sb-q7-a-iii',
  'econ-2016-ol-sb-q7-b-i', 'econ-2016-ol-sb-q7-b-ii', 'econ-2016-ol-sb-q7-c-i', 'econ-2016-ol-sb-q7-c-ii',
  'econ-2016-ol-sb-q7-c-iii', 'econ-2016-ol-sb-q8-a-i', 'econ-2016-ol-sb-q8-a-ii', 'econ-2016-ol-sb-q8-a-iii',
  'econ-2016-ol-sb-q8-b-i', 'econ-2016-ol-sb-q8-b-ii', 'econ-2016-ol-sb-q8-b-iii', 'econ-2016-ol-sb-q8-c',
  // 2015 Higher (old syllabus, the paper's first cards, 2026-11-04): 58, none replacing a frozen ID
  'econ-2015-hl-sa-q1', 'econ-2015-hl-sa-q2-a', 'econ-2015-hl-sa-q2-b', 'econ-2015-hl-sa-q3-a',
  'econ-2015-hl-sa-q3-b', 'econ-2015-hl-sa-q4-a', 'econ-2015-hl-sa-q4-b', 'econ-2015-hl-sa-q5-a',
  'econ-2015-hl-sa-q5-b', 'econ-2015-hl-sa-q6', 'econ-2015-hl-sa-q7', 'econ-2015-hl-sa-q8-a', 'econ-2015-hl-sa-q8-b',
  'econ-2015-hl-sa-q9', 'econ-2015-hl-sb-q1-a-i', 'econ-2015-hl-sb-q1-a-ii', 'econ-2015-hl-sb-q1-b-i',
  'econ-2015-hl-sb-q1-b-ii', 'econ-2015-hl-sb-q1-b-iii', 'econ-2015-hl-sb-q1-c', 'econ-2015-hl-sb-q2-a-i',
  'econ-2015-hl-sb-q2-a-ii', 'econ-2015-hl-sb-q2-b-i', 'econ-2015-hl-sb-q2-b-ii', 'econ-2015-hl-sb-q2-c',
  'econ-2015-hl-sb-q3-a', 'econ-2015-hl-sb-q3-b-i', 'econ-2015-hl-sb-q3-b-ii', 'econ-2015-hl-sb-q3-b-iii',
  'econ-2015-hl-sb-q3-c', 'econ-2015-hl-sb-q4-a-i', 'econ-2015-hl-sb-q4-a-ii', 'econ-2015-hl-sb-q4-b-i',
  'econ-2015-hl-sb-q4-b-ii', 'econ-2015-hl-sb-q4-c-i', 'econ-2015-hl-sb-q4-c-ii', 'econ-2015-hl-sb-q5-a-i',
  'econ-2015-hl-sb-q5-a-ii', 'econ-2015-hl-sb-q5-b', 'econ-2015-hl-sb-q5-c', 'econ-2015-hl-sb-q6-a-i',
  'econ-2015-hl-sb-q6-a-ii', 'econ-2015-hl-sb-q6-b-i', 'econ-2015-hl-sb-q6-b-ii', 'econ-2015-hl-sb-q6-c-i',
  'econ-2015-hl-sb-q6-c-ii', 'econ-2015-hl-sb-q6-c-iii', 'econ-2015-hl-sb-q7-a-i', 'econ-2015-hl-sb-q7-a-ii',
  'econ-2015-hl-sb-q7-b', 'econ-2015-hl-sb-q7-c-i', 'econ-2015-hl-sb-q7-c-ii', 'econ-2015-hl-sb-q8-a-agree',
  'econ-2015-hl-sb-q8-a-disagree', 'econ-2015-hl-sb-q8-b-i', 'econ-2015-hl-sb-q8-b-ii', 'econ-2015-hl-sb-q8-c-i',
  'econ-2015-hl-sb-q8-c-ii',
  // 2015 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 71, none replacing a frozen ID
  'econ-2015-ol-sa-q1', 'econ-2015-ol-sa-q2', 'econ-2015-ol-sa-q3', 'econ-2015-ol-sa-q4', 'econ-2015-ol-sa-q5',
  'econ-2015-ol-sa-q6', 'econ-2015-ol-sa-q7-i', 'econ-2015-ol-sa-q7-ii', 'econ-2015-ol-sa-q8',
  'econ-2015-ol-sa-q9-a', 'econ-2015-ol-sa-q9-b', 'econ-2015-ol-sb-q1-a-i', 'econ-2015-ol-sb-q1-a-ii',
  'econ-2015-ol-sb-q1-b-i', 'econ-2015-ol-sb-q1-b-ii', 'econ-2015-ol-sb-q1-c-i', 'econ-2015-ol-sb-q1-c-ii',
  'econ-2015-ol-sb-q1-c-iii', 'econ-2015-ol-sb-q2-a', 'econ-2015-ol-sb-q2-b-i', 'econ-2015-ol-sb-q2-b-ii',
  'econ-2015-ol-sb-q2-b-iii', 'econ-2015-ol-sb-q2-c-i', 'econ-2015-ol-sb-q2-c-ii', 'econ-2015-ol-sb-q3-a-i',
  'econ-2015-ol-sb-q3-a-ii', 'econ-2015-ol-sb-q3-a-iii', 'econ-2015-ol-sb-q3-b-i', 'econ-2015-ol-sb-q3-b-ii',
  'econ-2015-ol-sb-q3-c-i', 'econ-2015-ol-sb-q3-c-ii', 'econ-2015-ol-sb-q4-a', 'econ-2015-ol-sb-q4-b-i',
  'econ-2015-ol-sb-q4-b-ii', 'econ-2015-ol-sb-q4-b-iii', 'econ-2015-ol-sb-q4-c-i', 'econ-2015-ol-sb-q4-c-ii-marx',
  'econ-2015-ol-sb-q4-c-ii-smith', 'econ-2015-ol-sb-q4-c-ii-malthus', 'econ-2015-ol-sb-q4-c-ii-ricardo',
  'econ-2015-ol-sb-q5-a-i', 'econ-2015-ol-sb-q5-a-ii', 'econ-2015-ol-sb-q5-a-iii', 'econ-2015-ol-sb-q5-b-i',
  'econ-2015-ol-sb-q5-b-ii', 'econ-2015-ol-sb-q5-b-iii', 'econ-2015-ol-sb-q5-c', 'econ-2015-ol-sb-q6-a-i',
  'econ-2015-ol-sb-q6-a-ii', 'econ-2015-ol-sb-q6-a-iii', 'econ-2015-ol-sb-q6-b-i', 'econ-2015-ol-sb-q6-b-ii',
  'econ-2015-ol-sb-q6-b-iii', 'econ-2015-ol-sb-q6-c-i', 'econ-2015-ol-sb-q6-c-ii', 'econ-2015-ol-sb-q6-c-iii',
  'econ-2015-ol-sb-q7-a-i', 'econ-2015-ol-sb-q7-a-ii', 'econ-2015-ol-sb-q7-a-iii', 'econ-2015-ol-sb-q7-b-i',
  'econ-2015-ol-sb-q7-b-ii', 'econ-2015-ol-sb-q7-c-i', 'econ-2015-ol-sb-q7-c-ii', 'econ-2015-ol-sb-q8-a-i',
  'econ-2015-ol-sb-q8-a-ii', 'econ-2015-ol-sb-q8-a-iii', 'econ-2015-ol-sb-q8-b-i', 'econ-2015-ol-sb-q8-b-ii',
  'econ-2015-ol-sb-q8-b-iii', 'econ-2015-ol-sb-q8-c-i', 'econ-2015-ol-sb-q8-c-ii',
  // 2014 Higher (old syllabus, the paper's first cards, 2026-11-04): 54, none replacing a frozen ID
  'econ-2014-hl-sa-q1', 'econ-2014-hl-sa-q2-i', 'econ-2014-hl-sa-q2-ii', 'econ-2014-hl-sa-q3', 'econ-2014-hl-sa-q4',
  'econ-2014-hl-sa-q5', 'econ-2014-hl-sa-q6', 'econ-2014-hl-sa-q7', 'econ-2014-hl-sa-q8', 'econ-2014-hl-sa-q9',
  'econ-2014-hl-sb-q1-a-i', 'econ-2014-hl-sb-q1-a-ii', 'econ-2014-hl-sb-q1-b-i', 'econ-2014-hl-sb-q1-b-ii',
  'econ-2014-hl-sb-q1-b-iii', 'econ-2014-hl-sb-q1-c-i', 'econ-2014-hl-sb-q1-c-ii', 'econ-2014-hl-sb-q2-a-i',
  'econ-2014-hl-sb-q2-a-ii', 'econ-2014-hl-sb-q2-b-i', 'econ-2014-hl-sb-q2-b-ii', 'econ-2014-hl-sb-q2-c',
  'econ-2014-hl-sb-q3-a-i', 'econ-2014-hl-sb-q3-a-ii', 'econ-2014-hl-sb-q3-b', 'econ-2014-hl-sb-q3-c-i',
  'econ-2014-hl-sb-q3-c-ii', 'econ-2014-hl-sb-q4-a', 'econ-2014-hl-sb-q4-b-i', 'econ-2014-hl-sb-q4-b-ii',
  'econ-2014-hl-sb-q4-c-i', 'econ-2014-hl-sb-q4-c-ii', 'econ-2014-hl-sb-q5-a-i', 'econ-2014-hl-sb-q5-a-ii',
  'econ-2014-hl-sb-q5-a-iii', 'econ-2014-hl-sb-q5-a-iv', 'econ-2014-hl-sb-q5-b', 'econ-2014-hl-sb-q5-c-i',
  'econ-2014-hl-sb-q5-c-ii', 'econ-2014-hl-sb-q5-c-iii', 'econ-2014-hl-sb-q6-a-i', 'econ-2014-hl-sb-q6-a-ii',
  'econ-2014-hl-sb-q6-b', 'econ-2014-hl-sb-q6-c', 'econ-2014-hl-sb-q7-a-i', 'econ-2014-hl-sb-q7-a-ii',
  'econ-2014-hl-sb-q7-b-i', 'econ-2014-hl-sb-q7-b-ii', 'econ-2014-hl-sb-q7-c-i', 'econ-2014-hl-sb-q7-c-ii',
  'econ-2014-hl-sb-q8-a', 'econ-2014-hl-sb-q8-b-i', 'econ-2014-hl-sb-q8-b-ii', 'econ-2014-hl-sb-q8-c',
  // 2014 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 70, none replacing a frozen ID
  'econ-2014-ol-sa-q1', 'econ-2014-ol-sa-q2', 'econ-2014-ol-sa-q3', 'econ-2014-ol-sa-q4', 'econ-2014-ol-sa-q5',
  'econ-2014-ol-sa-q6', 'econ-2014-ol-sa-q7', 'econ-2014-ol-sa-q8', 'econ-2014-ol-sa-q9', 'econ-2014-ol-sb-q1-a-i',
  'econ-2014-ol-sb-q1-a-ii', 'econ-2014-ol-sb-q1-b-i', 'econ-2014-ol-sb-q1-b-ii', 'econ-2014-ol-sb-q1-c-i',
  'econ-2014-ol-sb-q1-c-ii', 'econ-2014-ol-sb-q2-a-i', 'econ-2014-ol-sb-q2-a-ii', 'econ-2014-ol-sb-q2-b-i',
  'econ-2014-ol-sb-q2-b-ii', 'econ-2014-ol-sb-q2-b-iii', 'econ-2014-ol-sb-q2-c-i', 'econ-2014-ol-sb-q2-c-ii',
  'econ-2014-ol-sb-q2-c-iii', 'econ-2014-ol-sb-q3-a-i', 'econ-2014-ol-sb-q3-a-ii', 'econ-2014-ol-sb-q3-a-iii',
  'econ-2014-ol-sb-q3-b-i', 'econ-2014-ol-sb-q3-b-ii', 'econ-2014-ol-sb-q3-b-iii', 'econ-2014-ol-sb-q3-c-i',
  'econ-2014-ol-sb-q3-c-ii', 'econ-2014-ol-sb-q4-a-i', 'econ-2014-ol-sb-q4-a-ii', 'econ-2014-ol-sb-q4-a-iii',
  'econ-2014-ol-sb-q4-b-i', 'econ-2014-ol-sb-q4-b-ii', 'econ-2014-ol-sb-q4-c-jobseekers',
  'econ-2014-ol-sb-q4-c-dirt', 'econ-2014-ol-sb-q4-c-tobacco', 'econ-2014-ol-sb-q5-a-i', 'econ-2014-ol-sb-q5-a-ii',
  'econ-2014-ol-sb-q5-b-i', 'econ-2014-ol-sb-q5-b-ii', 'econ-2014-ol-sb-q5-b-iii', 'econ-2014-ol-sb-q5-c-i',
  'econ-2014-ol-sb-q5-c-ii', 'econ-2014-ol-sb-q6-a-i', 'econ-2014-ol-sb-q6-a-ii', 'econ-2014-ol-sb-q6-a-iii',
  'econ-2014-ol-sb-q6-b-i', 'econ-2014-ol-sb-q6-b-ii', 'econ-2014-ol-sb-q6-b-iii', 'econ-2014-ol-sb-q6-c-i',
  'econ-2014-ol-sb-q6-c-ii', 'econ-2014-ol-sb-q6-c-iii', 'econ-2014-ol-sb-q7-a-i', 'econ-2014-ol-sb-q7-a-ii',
  'econ-2014-ol-sb-q7-a-iii', 'econ-2014-ol-sb-q7-b-i', 'econ-2014-ol-sb-q7-b-ii', 'econ-2014-ol-sb-q7-b-iii',
  'econ-2014-ol-sb-q7-c-i', 'econ-2014-ol-sb-q7-c-ii', 'econ-2014-ol-sb-q8-a-i', 'econ-2014-ol-sb-q8-a-ii',
  'econ-2014-ol-sb-q8-a-iii', 'econ-2014-ol-sb-q8-b-i', 'econ-2014-ol-sb-q8-b-ii', 'econ-2014-ol-sb-q8-c-i',
  'econ-2014-ol-sb-q8-c-ii',
  // 2013 Higher (old syllabus, the paper's first cards, 2026-11-04): 57, none replacing a frozen ID
  'econ-2013-hl-sa-q1', 'econ-2013-hl-sa-q2', 'econ-2013-hl-sa-q3', 'econ-2013-hl-sa-q4-a', 'econ-2013-hl-sa-q4-b',
  'econ-2013-hl-sa-q5', 'econ-2013-hl-sa-q6', 'econ-2013-hl-sa-q7', 'econ-2013-hl-sa-q8', 'econ-2013-hl-sa-q9',
  'econ-2013-hl-sb-q1-a-i', 'econ-2013-hl-sb-q1-a-ii', 'econ-2013-hl-sb-q1-b-i', 'econ-2013-hl-sb-q1-b-ii',
  'econ-2013-hl-sb-q1-b-iii', 'econ-2013-hl-sb-q1-c-i', 'econ-2013-hl-sb-q1-c-ii', 'econ-2013-hl-sb-q2-a-i',
  'econ-2013-hl-sb-q2-a-ii', 'econ-2013-hl-sb-q2-b', 'econ-2013-hl-sb-q2-c-i', 'econ-2013-hl-sb-q2-c-ii',
  'econ-2013-hl-sb-q2-c-iii', 'econ-2013-hl-sb-q3-a', 'econ-2013-hl-sb-q3-b', 'econ-2013-hl-sb-q3-c-i',
  'econ-2013-hl-sb-q3-c-ii', 'econ-2013-hl-sb-q3-d', 'econ-2013-hl-sb-q4-a-i', 'econ-2013-hl-sb-q4-a-ii',
  'econ-2013-hl-sb-q4-b-i', 'econ-2013-hl-sb-q4-b-ii', 'econ-2013-hl-sb-q4-c', 'econ-2013-hl-sb-q5-a',
  'econ-2013-hl-sb-q5-b-i', 'econ-2013-hl-sb-q5-b-ii', 'econ-2013-hl-sb-q5-b-iii', 'econ-2013-hl-sb-q5-c-i',
  'econ-2013-hl-sb-q5-c-ii', 'econ-2013-hl-sb-q6-a-i-reserve-ratio', 'econ-2013-hl-sb-q6-a-i-balance-sheet',
  'econ-2013-hl-sb-q6-a-ii', 'econ-2013-hl-sb-q6-b-i', 'econ-2013-hl-sb-q6-b-ii', 'econ-2013-hl-sb-q6-c-i',
  'econ-2013-hl-sb-q6-c-ii', 'econ-2013-hl-sb-q6-c-iii', 'econ-2013-hl-sb-q7-a-i', 'econ-2013-hl-sb-q7-a-ii',
  'econ-2013-hl-sb-q7-a-iii', 'econ-2013-hl-sb-q7-b', 'econ-2013-hl-sb-q7-c', 'econ-2013-hl-sb-q8-a-i',
  'econ-2013-hl-sb-q8-a-ii', 'econ-2013-hl-sb-q8-b-i', 'econ-2013-hl-sb-q8-b-ii', 'econ-2013-hl-sb-q8-c',
  // 2013 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 70, none replacing a frozen ID
  'econ-2013-ol-sa-q1', 'econ-2013-ol-sa-q2', 'econ-2013-ol-sa-q3', 'econ-2013-ol-sa-q4', 'econ-2013-ol-sa-q5',
  'econ-2013-ol-sa-q6-a', 'econ-2013-ol-sa-q6-b-i', 'econ-2013-ol-sa-q6-b-ii', 'econ-2013-ol-sa-q7',
  'econ-2013-ol-sa-q8-a', 'econ-2013-ol-sa-q8-b', 'econ-2013-ol-sa-q9', 'econ-2013-ol-sb-q1-a-i',
  'econ-2013-ol-sb-q1-a-ii', 'econ-2013-ol-sb-q1-b-i', 'econ-2013-ol-sb-q1-b-ii', 'econ-2013-ol-sb-q1-c-i',
  'econ-2013-ol-sb-q1-c-ii', 'econ-2013-ol-sb-q1-c-iii', 'econ-2013-ol-sb-q2-a', 'econ-2013-ol-sb-q2-b-i',
  'econ-2013-ol-sb-q2-b-ii', 'econ-2013-ol-sb-q2-c-i', 'econ-2013-ol-sb-q2-c-ii', 'econ-2013-ol-sb-q3-a-i',
  'econ-2013-ol-sb-q3-a-ii', 'econ-2013-ol-sb-q3-a-iii', 'econ-2013-ol-sb-q3-b-i', 'econ-2013-ol-sb-q3-b-ii',
  'econ-2013-ol-sb-q3-b-iii', 'econ-2013-ol-sb-q3-c-i', 'econ-2013-ol-sb-q3-c-ii', 'econ-2013-ol-sb-q4-a-i',
  'econ-2013-ol-sb-q4-a-ii', 'econ-2013-ol-sb-q4-a-iii', 'econ-2013-ol-sb-q4-b-i', 'econ-2013-ol-sb-q4-b-ii',
  'econ-2013-ol-sb-q4-b-iii', 'econ-2013-ol-sb-q4-c', 'econ-2013-ol-sb-q5-a-i', 'econ-2013-ol-sb-q5-a-ii',
  'econ-2013-ol-sb-q5-b-i', 'econ-2013-ol-sb-q5-b-ii', 'econ-2013-ol-sb-q5-c-i', 'econ-2013-ol-sb-q5-c-ii',
  'econ-2013-ol-sb-q5-c-iii', 'econ-2013-ol-sb-q6-a-i', 'econ-2013-ol-sb-q6-a-ii', 'econ-2013-ol-sb-q6-a-iii',
  'econ-2013-ol-sb-q6-b-i', 'econ-2013-ol-sb-q6-b-ii', 'econ-2013-ol-sb-q6-c-i', 'econ-2013-ol-sb-q6-c-ii',
  'econ-2013-ol-sb-q6-c-iii', 'econ-2013-ol-sb-q7-a-i', 'econ-2013-ol-sb-q7-a-ii', 'econ-2013-ol-sb-q7-a-iii',
  'econ-2013-ol-sb-q7-b-i', 'econ-2013-ol-sb-q7-b-ii', 'econ-2013-ol-sb-q7-c-i', 'econ-2013-ol-sb-q7-c-ii',
  'econ-2013-ol-sb-q7-c-iii', 'econ-2013-ol-sb-q8-a-i', 'econ-2013-ol-sb-q8-a-ii', 'econ-2013-ol-sb-q8-a-iii',
  'econ-2013-ol-sb-q8-b-i', 'econ-2013-ol-sb-q8-b-ii', 'econ-2013-ol-sb-q8-c-i', 'econ-2013-ol-sb-q8-c-ii',
  'econ-2013-ol-sb-q8-c-iii',
  // 2012 Higher (old syllabus, the paper's first cards, 2026-11-04): 60, none replacing a frozen ID
  'econ-2012-hl-sa-q1', 'econ-2012-hl-sa-q2', 'econ-2012-hl-sa-q3', 'econ-2012-hl-sa-q4', 'econ-2012-hl-sa-q5-a',
  'econ-2012-hl-sa-q5-b', 'econ-2012-hl-sa-q6-i', 'econ-2012-hl-sa-q6-ii', 'econ-2012-hl-sa-q7',
  'econ-2012-hl-sa-q8-yes', 'econ-2012-hl-sa-q8-no', 'econ-2012-hl-sa-q9-a', 'econ-2012-hl-sa-q9-b',
  'econ-2012-hl-sb-q1-a-i', 'econ-2012-hl-sb-q1-a-ii', 'econ-2012-hl-sb-q1-b', 'econ-2012-hl-sb-q1-c-i',
  'econ-2012-hl-sb-q1-c-ii', 'econ-2012-hl-sb-q2-a-i', 'econ-2012-hl-sb-q2-a-ii', 'econ-2012-hl-sb-q2-b-i',
  'econ-2012-hl-sb-q2-b-ii', 'econ-2012-hl-sb-q2-c', 'econ-2012-hl-sb-q3-a-i', 'econ-2012-hl-sb-q3-a-ii',
  'econ-2012-hl-sb-q3-b-i', 'econ-2012-hl-sb-q3-b-ii', 'econ-2012-hl-sb-q3-c', 'econ-2012-hl-sb-q4-a-i',
  'econ-2012-hl-sb-q4-a-ii', 'econ-2012-hl-sb-q4-b', 'econ-2012-hl-sb-q4-c-i', 'econ-2012-hl-sb-q4-c-ii',
  'econ-2012-hl-sb-q5-a-i', 'econ-2012-hl-sb-q5-a-ii', 'econ-2012-hl-sb-q5-b-i', 'econ-2012-hl-sb-q5-b-ii',
  'econ-2012-hl-sb-q5-c-i', 'econ-2012-hl-sb-q5-c-ii-yes', 'econ-2012-hl-sb-q5-c-ii-no', 'econ-2012-hl-sb-q6-a',
  'econ-2012-hl-sb-q6-b-i', 'econ-2012-hl-sb-q6-b-ii', 'econ-2012-hl-sb-q6-b-iii', 'econ-2012-hl-sb-q6-c',
  'econ-2012-hl-sb-q7-a-i', 'econ-2012-hl-sb-q7-a-ii-option-1', 'econ-2012-hl-sb-q7-a-ii-option-2',
  'econ-2012-hl-sb-q7-a-ii-option-3', 'econ-2012-hl-sb-q7-a-iii', 'econ-2012-hl-sb-q7-b-i',
  'econ-2012-hl-sb-q7-b-ii', 'econ-2012-hl-sb-q7-c', 'econ-2012-hl-sb-q8-a-i-push', 'econ-2012-hl-sb-q8-a-i-pull',
  'econ-2012-hl-sb-q8-a-ii', 'econ-2012-hl-sb-q8-b-i', 'econ-2012-hl-sb-q8-b-ii', 'econ-2012-hl-sb-q8-c-i',
  'econ-2012-hl-sb-q8-c-ii',
  // 2012 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 70, none replacing a frozen ID
  'econ-2012-ol-sa-q1-a', 'econ-2012-ol-sa-q1-b', 'econ-2012-ol-sa-q2', 'econ-2012-ol-sa-q3', 'econ-2012-ol-sa-q4',
  'econ-2012-ol-sa-q5', 'econ-2012-ol-sa-q6', 'econ-2012-ol-sa-q7', 'econ-2012-ol-sa-q8', 'econ-2012-ol-sa-q9',
  'econ-2012-ol-sb-q1-a-i', 'econ-2012-ol-sb-q1-a-ii', 'econ-2012-ol-sb-q1-b-i', 'econ-2012-ol-sb-q1-b-ii',
  'econ-2012-ol-sb-q1-c-i', 'econ-2012-ol-sb-q1-c-ii', 'econ-2012-ol-sb-q2-a-i', 'econ-2012-ol-sb-q2-a-ii',
  'econ-2012-ol-sb-q2-a-iii', 'econ-2012-ol-sb-q2-b-i', 'econ-2012-ol-sb-q2-b-ii', 'econ-2012-ol-sb-q2-b-iii',
  'econ-2012-ol-sb-q2-c-i', 'econ-2012-ol-sb-q2-c-ii', 'econ-2012-ol-sb-q3-a-i', 'econ-2012-ol-sb-q3-a-ii',
  'econ-2012-ol-sb-q3-a-iii', 'econ-2012-ol-sb-q3-b-i', 'econ-2012-ol-sb-q3-b-ii', 'econ-2012-ol-sb-q3-b-iii',
  'econ-2012-ol-sb-q3-c-i', 'econ-2012-ol-sb-q3-c-ii', 'econ-2012-ol-sb-q4-a-i', 'econ-2012-ol-sb-q4-a-ii',
  'econ-2012-ol-sb-q4-a-iii', 'econ-2012-ol-sb-q4-b-i', 'econ-2012-ol-sb-q4-b-ii', 'econ-2012-ol-sb-q4-b-iii',
  'econ-2012-ol-sb-q4-c-i', 'econ-2012-ol-sb-q4-c-ii', 'econ-2012-ol-sb-q4-c-iii', 'econ-2012-ol-sb-q5-a-i',
  'econ-2012-ol-sb-q5-a-ii', 'econ-2012-ol-sb-q5-a-iii', 'econ-2012-ol-sb-q5-b-i', 'econ-2012-ol-sb-q5-b-ii',
  'econ-2012-ol-sb-q5-c-i', 'econ-2012-ol-sb-q5-c-ii', 'econ-2012-ol-sb-q5-c-iii', 'econ-2012-ol-sb-q6-a-i',
  'econ-2012-ol-sb-q6-a-ii', 'econ-2012-ol-sb-q6-a-iii', 'econ-2012-ol-sb-q6-b-i', 'econ-2012-ol-sb-q6-b-ii',
  'econ-2012-ol-sb-q6-c-i', 'econ-2012-ol-sb-q6-c-ii', 'econ-2012-ol-sb-q7-a-i', 'econ-2012-ol-sb-q7-a-ii',
  'econ-2012-ol-sb-q7-a-iii', 'econ-2012-ol-sb-q7-b-i', 'econ-2012-ol-sb-q7-b-ii', 'econ-2012-ol-sb-q7-c-i',
  'econ-2012-ol-sb-q7-c-ii', 'econ-2012-ol-sb-q7-c-iii', 'econ-2012-ol-sb-q8-a', 'econ-2012-ol-sb-q8-b-i',
  'econ-2012-ol-sb-q8-b-ii', 'econ-2012-ol-sb-q8-c-i', 'econ-2012-ol-sb-q8-c-ii', 'econ-2012-ol-sb-q8-c-iii',
  // 2011 Higher (old syllabus, the paper's first cards, 2026-11-04): 51, none replacing a frozen ID
  'econ-2011-hl-sa-q1', 'econ-2011-hl-sa-q2', 'econ-2011-hl-sa-q3', 'econ-2011-hl-sa-q4', 'econ-2011-hl-sa-q5',
  'econ-2011-hl-sa-q6', 'econ-2011-hl-sa-q7', 'econ-2011-hl-sa-q8', 'econ-2011-hl-sa-q9', 'econ-2011-hl-sb-q1-a-i',
  'econ-2011-hl-sb-q1-a-ii', 'econ-2011-hl-sb-q1-b-i', 'econ-2011-hl-sb-q1-b-ii', 'econ-2011-hl-sb-q1-c-i',
  'econ-2011-hl-sb-q1-c-ii', 'econ-2011-hl-sb-q2-a-i', 'econ-2011-hl-sb-q2-a-ii', 'econ-2011-hl-sb-q2-b',
  'econ-2011-hl-sb-q2-c', 'econ-2011-hl-sb-q3-a-i', 'econ-2011-hl-sb-q3-a-ii', 'econ-2011-hl-sb-q3-a-iii',
  'econ-2011-hl-sb-q3-b-i', 'econ-2011-hl-sb-q3-b-ii', 'econ-2011-hl-sb-q3-c', 'econ-2011-hl-sb-q4-a-i',
  'econ-2011-hl-sb-q4-a-ii', 'econ-2011-hl-sb-q4-b-i', 'econ-2011-hl-sb-q4-b-ii', 'econ-2011-hl-sb-q4-c',
  'econ-2011-hl-sb-q5-a-i', 'econ-2011-hl-sb-q5-a-ii', 'econ-2011-hl-sb-q5-b-i', 'econ-2011-hl-sb-q5-b-ii-favour',
  'econ-2011-hl-sb-q5-b-ii-against', 'econ-2011-hl-sb-q5-c', 'econ-2011-hl-sb-q6-a-i', 'econ-2011-hl-sb-q6-a-ii',
  'econ-2011-hl-sb-q6-a-iii', 'econ-2011-hl-sb-q6-b', 'econ-2011-hl-sb-q6-c', 'econ-2011-hl-sb-q7-a-i',
  'econ-2011-hl-sb-q7-a-ii', 'econ-2011-hl-sb-q7-b-i', 'econ-2011-hl-sb-q7-b-ii', 'econ-2011-hl-sb-q7-b-iii',
  'econ-2011-hl-sb-q7-c', 'econ-2011-hl-sb-q8-a', 'econ-2011-hl-sb-q8-b', 'econ-2011-hl-sb-q8-c-i',
  'econ-2011-hl-sb-q8-c-ii',
  // 2011 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 71, none replacing a frozen ID
  'econ-2011-ol-sa-q1', 'econ-2011-ol-sa-q2', 'econ-2011-ol-sa-q3', 'econ-2011-ol-sa-q4-a', 'econ-2011-ol-sa-q4-b',
  'econ-2011-ol-sa-q5', 'econ-2011-ol-sa-q6', 'econ-2011-ol-sa-q7', 'econ-2011-ol-sa-q8', 'econ-2011-ol-sa-q9',
  'econ-2011-ol-sb-q1-a-i', 'econ-2011-ol-sb-q1-a-ii', 'econ-2011-ol-sb-q1-b', 'econ-2011-ol-sb-q1-c-i',
  'econ-2011-ol-sb-q1-c-ii', 'econ-2011-ol-sb-q1-c-iii', 'econ-2011-ol-sb-q2-a', 'econ-2011-ol-sb-q2-b',
  'econ-2011-ol-sb-q2-c-i-advantage', 'econ-2011-ol-sb-q2-c-i-disadvantage', 'econ-2011-ol-sb-q2-c-ii',
  'econ-2011-ol-sb-q2-c-iii', 'econ-2011-ol-sb-q3-a-i', 'econ-2011-ol-sb-q3-a-ii', 'econ-2011-ol-sb-q3-a-iii',
  'econ-2011-ol-sb-q3-b-i', 'econ-2011-ol-sb-q3-b-ii', 'econ-2011-ol-sb-q3-c-i', 'econ-2011-ol-sb-q3-c-ii',
  'econ-2011-ol-sb-q3-c-iii', 'econ-2011-ol-sb-q4-a-i', 'econ-2011-ol-sb-q4-a-ii', 'econ-2011-ol-sb-q4-a-iii',
  'econ-2011-ol-sb-q4-b-i', 'econ-2011-ol-sb-q4-b-ii', 'econ-2011-ol-sb-q4-c-i', 'econ-2011-ol-sb-q4-c-ii',
  'econ-2011-ol-sb-q4-c-iii', 'econ-2011-ol-sb-q5-a-i', 'econ-2011-ol-sb-q5-a-ii', 'econ-2011-ol-sb-q5-b-i',
  'econ-2011-ol-sb-q5-b-ii', 'econ-2011-ol-sb-q5-c-i', 'econ-2011-ol-sb-q5-c-ii', 'econ-2011-ol-sb-q5-c-iii',
  'econ-2011-ol-sb-q5-c-iv', 'econ-2011-ol-sb-q6-a-i', 'econ-2011-ol-sb-q6-a-ii', 'econ-2011-ol-sb-q6-a-iii',
  'econ-2011-ol-sb-q6-b-i', 'econ-2011-ol-sb-q6-b-ii', 'econ-2011-ol-sb-q6-b-iii', 'econ-2011-ol-sb-q6-c-i',
  'econ-2011-ol-sb-q6-c-ii', 'econ-2011-ol-sb-q6-c-iii', 'econ-2011-ol-sb-q7-a-i', 'econ-2011-ol-sb-q7-a-ii',
  'econ-2011-ol-sb-q7-a-iii', 'econ-2011-ol-sb-q7-b-i', 'econ-2011-ol-sb-q7-b-ii', 'econ-2011-ol-sb-q7-c-i',
  'econ-2011-ol-sb-q7-c-ii-agree', 'econ-2011-ol-sb-q7-c-ii-disagree', 'econ-2011-ol-sb-q8-a-i',
  'econ-2011-ol-sb-q8-a-ii', 'econ-2011-ol-sb-q8-a-iii', 'econ-2011-ol-sb-q8-b-i', 'econ-2011-ol-sb-q8-b-ii',
  'econ-2011-ol-sb-q8-c-i', 'econ-2011-ol-sb-q8-c-ii', 'econ-2011-ol-sb-q8-c-iii',
  // 2010 Higher (old syllabus, the paper's first cards, 2026-11-04): 54, none replacing a frozen ID
  'econ-2010-hl-sa-q1', 'econ-2010-hl-sa-q2', 'econ-2010-hl-sa-q3', 'econ-2010-hl-sa-q4', 'econ-2010-hl-sa-q5',
  'econ-2010-hl-sa-q6', 'econ-2010-hl-sa-q7', 'econ-2010-hl-sa-q8', 'econ-2010-hl-sa-q9', 'econ-2010-hl-sb-q1-a-i',
  'econ-2010-hl-sb-q1-a-ii', 'econ-2010-hl-sb-q1-a-iii', 'econ-2010-hl-sb-q1-b-i', 'econ-2010-hl-sb-q1-b-ii',
  'econ-2010-hl-sb-q1-c', 'econ-2010-hl-sb-q2-a-i', 'econ-2010-hl-sb-q2-a-ii', 'econ-2010-hl-sb-q2-b-i',
  'econ-2010-hl-sb-q2-b-ii', 'econ-2010-hl-sb-q2-c', 'econ-2010-hl-sb-q3-a', 'econ-2010-hl-sb-q3-b-i',
  'econ-2010-hl-sb-q3-b-ii', 'econ-2010-hl-sb-q3-c-i', 'econ-2010-hl-sb-q3-c-ii', 'econ-2010-hl-sb-q4-a-i',
  'econ-2010-hl-sb-q4-a-ii', 'econ-2010-hl-sb-q4-b-i', 'econ-2010-hl-sb-q4-b-ii', 'econ-2010-hl-sb-q4-c',
  'econ-2010-hl-sb-q5-a-i', 'econ-2010-hl-sb-q5-a-ii', 'econ-2010-hl-sb-q5-b-i-prices',
  'econ-2010-hl-sb-q5-b-i-long-run', 'econ-2010-hl-sb-q5-b-ii-prices', 'econ-2010-hl-sb-q5-b-ii-long-run',
  'econ-2010-hl-sb-q5-c-i', 'econ-2010-hl-sb-q5-c-ii', 'econ-2010-hl-sb-q6-a-i', 'econ-2010-hl-sb-q6-a-ii',
  'econ-2010-hl-sb-q6-b-i', 'econ-2010-hl-sb-q6-b-ii', 'econ-2010-hl-sb-q6-c', 'econ-2010-hl-sb-q7-a-i',
  'econ-2010-hl-sb-q7-a-ii', 'econ-2010-hl-sb-q7-b-i', 'econ-2010-hl-sb-q7-b-ii', 'econ-2010-hl-sb-q7-c-imf',
  'econ-2010-hl-sb-q7-c-world-bank', 'econ-2010-hl-sb-q8-a', 'econ-2010-hl-sb-q8-b-i', 'econ-2010-hl-sb-q8-b-ii',
  'econ-2010-hl-sb-q8-c-i', 'econ-2010-hl-sb-q8-c-ii',
  // 2010 Ordinary (old syllabus, the paper's first cards, 2026-11-04): 65, none replacing a frozen ID
  'econ-2010-ol-sa-q1', 'econ-2010-ol-sa-q2', 'econ-2010-ol-sa-q3', 'econ-2010-ol-sa-q4', 'econ-2010-ol-sa-q5',
  'econ-2010-ol-sa-q6', 'econ-2010-ol-sa-q7', 'econ-2010-ol-sa-q8', 'econ-2010-ol-sa-q9', 'econ-2010-ol-sb-q1-a-i',
  'econ-2010-ol-sb-q1-a-ii', 'econ-2010-ol-sb-q1-b', 'econ-2010-ol-sb-q1-c-i', 'econ-2010-ol-sb-q1-c-ii',
  'econ-2010-ol-sb-q1-c-iii', 'econ-2010-ol-sb-q2-a-i', 'econ-2010-ol-sb-q2-a-ii', 'econ-2010-ol-sb-q2-a-iii',
  'econ-2010-ol-sb-q2-b-i', 'econ-2010-ol-sb-q2-b-ii', 'econ-2010-ol-sb-q2-b-iii', 'econ-2010-ol-sb-q2-c-i',
  'econ-2010-ol-sb-q2-c-ii', 'econ-2010-ol-sb-q2-c-iii', 'econ-2010-ol-sb-q3-a', 'econ-2010-ol-sb-q3-b-i',
  'econ-2010-ol-sb-q3-b-ii', 'econ-2010-ol-sb-q3-b-iii', 'econ-2010-ol-sb-q3-c-i', 'econ-2010-ol-sb-q3-c-ii',
  'econ-2010-ol-sb-q4-a-i', 'econ-2010-ol-sb-q4-a-ii', 'econ-2010-ol-sb-q4-b-i', 'econ-2010-ol-sb-q4-b-ii',
  'econ-2010-ol-sb-q4-c-i', 'econ-2010-ol-sb-q4-c-ii', 'econ-2010-ol-sb-q4-c-iii', 'econ-2010-ol-sb-q5-a',
  'econ-2010-ol-sb-q5-b-i', 'econ-2010-ol-sb-q5-b-ii', 'econ-2010-ol-sb-q5-c-i', 'econ-2010-ol-sb-q5-c-ii',
  'econ-2010-ol-sb-q5-c-iii', 'econ-2010-ol-sb-q6-a', 'econ-2010-ol-sb-q6-b-i', 'econ-2010-ol-sb-q6-b-ii',
  'econ-2010-ol-sb-q6-b-iii', 'econ-2010-ol-sb-q6-c-i', 'econ-2010-ol-sb-q6-c-ii', 'econ-2010-ol-sb-q6-c-iii',
  'econ-2010-ol-sb-q7-a-i', 'econ-2010-ol-sb-q7-a-ii', 'econ-2010-ol-sb-q7-a-iii', 'econ-2010-ol-sb-q7-b-i',
  'econ-2010-ol-sb-q7-b-ii', 'econ-2010-ol-sb-q7-b-iii', 'econ-2010-ol-sb-q7-c-i', 'econ-2010-ol-sb-q7-c-ii',
  'econ-2010-ol-sb-q7-c-iii', 'econ-2010-ol-sb-q8-a-i', 'econ-2010-ol-sb-q8-a-ii', 'econ-2010-ol-sb-q8-b-i',
  'econ-2010-ol-sb-q8-b-ii', 'econ-2010-ol-sb-q8-b-iii', 'econ-2010-ol-sb-q8-c',
  // 2022 Higher, the deferred sitting (its own paper, 2026-11-04): 70, every ID new
  'econ-2022-hl-deferred-sa-q1-a', 'econ-2022-hl-deferred-sa-q1-b', 'econ-2022-hl-deferred-sa-q2-a',
  'econ-2022-hl-deferred-sa-q2-b', 'econ-2022-hl-deferred-sa-q3-a', 'econ-2022-hl-deferred-sa-q3-b',
  'econ-2022-hl-deferred-sa-q4-a', 'econ-2022-hl-deferred-sa-q4-b', 'econ-2022-hl-deferred-sa-q5-a',
  'econ-2022-hl-deferred-sa-q5-b', 'econ-2022-hl-deferred-sa-q5-c', 'econ-2022-hl-deferred-sa-q6-a',
  'econ-2022-hl-deferred-sa-q6-b', 'econ-2022-hl-deferred-sa-q7-a', 'econ-2022-hl-deferred-sa-q7-b',
  'econ-2022-hl-deferred-sa-q7-c', 'econ-2022-hl-deferred-sa-q8-a', 'econ-2022-hl-deferred-sa-q8-b',
  'econ-2022-hl-deferred-sa-q9-a', 'econ-2022-hl-deferred-sa-q9-b', 'econ-2022-hl-deferred-sa-q9-c',
  'econ-2022-hl-deferred-sa-q10-a', 'econ-2022-hl-deferred-sa-q10-b', 'econ-2022-hl-deferred-q11-a-i',
  'econ-2022-hl-deferred-q11-a-ii', 'econ-2022-hl-deferred-q11-a-iii', 'econ-2022-hl-deferred-q11-b-i',
  'econ-2022-hl-deferred-q11-b-ii', 'econ-2022-hl-deferred-q11-c-i', 'econ-2022-hl-deferred-q11-c-ii',
  'econ-2022-hl-deferred-q11-c-iii', 'econ-2022-hl-deferred-q12-a-i', 'econ-2022-hl-deferred-q12-a-ii',
  'econ-2022-hl-deferred-q12-b-i', 'econ-2022-hl-deferred-q12-b-ii', 'econ-2022-hl-deferred-q12-b-iii',
  'econ-2022-hl-deferred-q12-c-i', 'econ-2022-hl-deferred-q12-c-ii', 'econ-2022-hl-deferred-q12-c-iii',
  'econ-2022-hl-deferred-q13-a-i', 'econ-2022-hl-deferred-q13-a-ii', 'econ-2022-hl-deferred-q13-a-iii',
  'econ-2022-hl-deferred-q13-b-i', 'econ-2022-hl-deferred-q13-b-ii', 'econ-2022-hl-deferred-q13-c-i',
  'econ-2022-hl-deferred-q13-c-ii', 'econ-2022-hl-deferred-q13-c-iii', 'econ-2022-hl-deferred-q14-a-i',
  'econ-2022-hl-deferred-q14-a-ii', 'econ-2022-hl-deferred-q14-a-iii', 'econ-2022-hl-deferred-q14-b-i',
  'econ-2022-hl-deferred-q14-b-ii', 'econ-2022-hl-deferred-q14-c-i', 'econ-2022-hl-deferred-q14-c-ii',
  'econ-2022-hl-deferred-q14-c-iii', 'econ-2022-hl-deferred-q15-a-i', 'econ-2022-hl-deferred-q15-a-ii',
  'econ-2022-hl-deferred-q15-b-i', 'econ-2022-hl-deferred-q15-b-ii', 'econ-2022-hl-deferred-q15-c-i',
  'econ-2022-hl-deferred-q15-c-ii', 'econ-2022-hl-deferred-q15-c-iii', 'econ-2022-hl-deferred-q16-a-i',
  'econ-2022-hl-deferred-q16-a-ii', 'econ-2022-hl-deferred-q16-b-i', 'econ-2022-hl-deferred-q16-b-ii',
  'econ-2022-hl-deferred-q16-b-iii', 'econ-2022-hl-deferred-q16-c-i', 'econ-2022-hl-deferred-q16-c-ii',
  'econ-2022-hl-deferred-q16-c-iii',
]);
const economicsAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('econ-'));
/* Agricultural Science keeps its 869 pre-audit IDs frozen (438 Higher + 431
 * Ordinary, the identity hashes above). Source-reviewed tasks for 2010-2026
 * (agricultural-science-reviewed-tasks.json addedCardIds) are explicit
 * additions on top; cards corrected in place keep their IDs inside the frozen
 * set; per-item cards consolidated into one printed task are withdrawn onto a
 * progress alias (withdrawnCardIds), so the frozen form is the live
 * non-additions plus those alias keys. Never rebaseline the frozen count or hash. */
const agriAdditionIds = new Set<string>(agriculturalReview.addedCardIds);
const agriWithdrawn: Record<string, string> = (agriculturalReview as { withdrawnCardIds?: Record<string, string> }).withdrawnCardIds ?? {};
const agriAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('agsci-'));
/* Construction Studies keeps its 505 pre-audit IDs frozen (255 Higher + 250
 * Ordinary, the identity hashes above). Source-reviewed tasks (2010-2026
 * theory papers, scripts/markbank/authoring/construction_*.py) are explicit
 * additions on top; pre-audit per-item cards consolidated into one printed
 * choice ("choice is not a route", 2026-10-12) keep their identity through an
 * explicit progress alias, so the frozen form is the live non-additions plus
 * the Construction alias keys. Never rebaseline the frozen count or hash. */
const constructionAdditionIds = new Set([
  ...CONSTRUCTION_2015_HIGHER_REVIEWED_IDS, ...CONSTRUCTION_2015_ORDINARY_REVIEWED_IDS,
  ...CONSTRUCTION_2026_HIGHER_REVIEWED_IDS, ...CONSTRUCTION_2026_ORDINARY_REVIEWED_IDS,
  ...CONSTRUCTION_2025_HIGHER_ADDED_IDS, ...CONSTRUCTION_2025_ORDINARY_ADDED_IDS,
  ...CONSTRUCTION_2024_HIGHER_ADDED_IDS, ...CONSTRUCTION_2024_ORDINARY_ADDED_IDS,
  ...CONSTRUCTION_2023_HIGHER_ADDED_IDS, ...CONSTRUCTION_2023_ORDINARY_ADDED_IDS,
  ...CONSTRUCTION_REVIEWED_HIGHER_ADDED_IDS, ...CONSTRUCTION_REVIEWED_ORDINARY_ADDED_IDS,
]);
const constructionAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('cons-'));
// Keep the original Geography count/hash frozen (445 Higher + 309 Ordinary).
// Independently reviewed sittings (scripts/markbank/authored/geography-reviewed-audit.json)
// keep every shipped ID -- an ID that named a whole question now names its first
// separately priced part -- and add new IDs for the other printed parts and
// routes, tracked here on top of the frozen set. Choice is not a route
// (2026-10-12): the 93 shipped choose-N combination cards are withdrawn onto
// progress aliases, so the frozen identity = live non-additions + Geography alias keys.
const geographyLegacyIds = new Set(geographyReview.reviewedSittings
  .flatMap(sitting => sitting.legacyIds));
const geographyAdditionIds = new Set<string>(geographyReview.reviewedSittings
  .flatMap(sitting => sitting.addedIds));
const geographyAliasedIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('geography-'));
/* English keeps its 650 pre-review IDs frozen (210 Higher + 440 Ordinary, the
 * identity hashes above). english_publish.py publishes every reviewed paper;
 * a 2021-2025 paper publishes only through english-legacy-bridge.json, which
 * lists the paper's legacy IDs (bridgedLegacyIds): each is kept by its reviewed
 * card under the same ID or withdrawn onto one through a progress alias
 * (bridgeAliases). The frozen form is the live bridged IDs plus those alias
 * keys; every other published card is an explicit addition. */
const englishPublishedIds = new Set([...publishedEnglishHigher.cards, ...publishedEnglishOrdinary.cards]
  .map(card => card.id));
const englishBridgedIds = new Set<string>([
  ...publishedEnglishHigher.bridgedLegacyIds, ...publishedEnglishOrdinary.bridgedLegacyIds]);
const englishAdditionIds = new Set([...englishPublishedIds].filter(id => !englishBridgedIds.has(id)));
const englishAliasIds = [...englishBridgedIds].filter(id => id in CARD_ID_ALIASES);
/* Biology keeps its 1,359 pre-review IDs frozen (673 Higher + 686 Ordinary,
 * the identity hashes above): every 2021-2025 card it shipped before the
 * paper-by-paper review. The review's additions are explicit: each id a
 * reviewed 2021-2025 sitting first ships (review.added in
 * biology-review-audit.json, plus bio-2025-hl-q9-b-ii, an authored card the
 * build had never shipped), the 2026 sittings, and every sitting before 2021,
 * carded for the first time. A shipped id a review withdraws survives as a
 * progress alias, so the frozen form is the live non-additions plus the bio-
 * alias keys. Never rebaseline the frozen count or hash. */
type BiologyReviewSitting = { review?: { added: string[] } };
const BIOLOGY_REVIEW_ADDED = new Set([
  ...Object.values((biologyReview as unknown as { sittings: Record<string, BiologyReviewSitting> })
    .sittings).flatMap(sitting => sitting.review?.added ?? []),
  'bio-2025-hl-q9-b-ii',
]);
// The SEC's deferred sittings (bio_review_<year>_<level>_deferred.py, from 2026-11-19,
// "bio-2022-hl-deferred-…", cited "… — Deferred sitting") join as additions: every id is new.
const BIOLOGY_DEFERRED_ID = /^bio-\d{4}-(?:hl|ol)-deferred-/;
const isBiologyAdded = (id: string) => {
  const year = Number(id.slice('bio-'.length, 'bio-'.length + 4));
  return year < 2021 || year > 2025 || BIOLOGY_REVIEW_ADDED.has(id) || BIOLOGY_DEFERRED_ID.test(id);
};
const biologyAdditionIds = new Set([...BIO_HIGHER, ...BIO_ORDINARY]
  .map(card => card.id).filter(isBiologyAdded));
const biologyAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('bio-'));
/* 2026-11-04: History's essays, its Ordinary parts B and C and the documents
 * question's Q4 are carded as `history-essay` rubric cards (the scheme marks
 * them by paragraph or by Core Statement and prints no model answer); 2026 is
 * carded for the first time; and the one documents part priced by its split
 * alone becomes a point card. Every one is NEW: no id is replaced and the
 * frozen History set above is unchanged, so the additions are pinned on their
 * own below. The years before 2021 join the same way, a paper at a time,
 * from 2020 back (lane batch 3). */
const HISTORY_NEW_POINT_IDS = new Set(['hist-2021-ol-lm-s1-q3b']);
const HISTORY_ADDITIONS = {
  counts: [1775, 2419],
  hashes: ['edd7cca52497d08fc3979826d166f90f4f0e57b385e56d918bd61fc55fc4c69d', 'bdd6851049300440081b2e6e59d5695fcbd0466a08b7a95594508aeb9651eb28'],
};
// The deferred sittings (2022-2023, "hist-2023-hl-deferred-lm-...") join the
// same way, each its own sitting and every id new.
const historyEssayIds = new Set([...HISTORY_HIGHER, ...HISTORY_ORDINARY]
  .filter(card => card.kind === 'rubric' || card.year === 2026 || card.year <= 2020 || HISTORY_NEW_POINT_IDS.has(card.id)
    || card.id.includes('-deferred-'))
  .map(card => card.id));
const russianFrozen = new Set([...russianOriginalCardIds.higher, ...russianOriginalCardIds.ordinary]);
const russianAdditionIds = new Set(russianReviewedSources.map(card => card.id).filter(id => !russianFrozen.has(id)));
const mathsFrozen = new Set([...mathsLaunchBaseline.higher, ...mathsLaunchBaseline.ordinary]);
const mathsNewAliases = new Set([...Object.keys(mathsLaunchReview.choiceAliases), ...Object.keys(mathsLaunchReview.identityMigrations).filter(id => id !== 'maths-2021-ol-p2-q6')]);
const mathsNet = MATHS_HIGHER.length + MATHS_ORDINARY.length - mathsFrozen.size;
// Physics (the paper-by-paper review, 2026-10-28): its 570/563 pre-review
// 2021-2025 cards stay frozen; 2010-2020 and 2026 are carded for the first
// time and the tasks the reviewed 2021-2025 sittings had bundled or missed are
// added, all counted on top. A shipped id a review withdraws becomes an alias.
// A pre-existing id the deck build never shipped at the baseline (it dropped
// it, e.g. for a broken glyph) carries no student progress: counted with the
// additions (the review's unshippedBefore).
type PhysicsReviewSitting = { review?: { added: string[]; unshippedBefore?: string[] } };
const PHYSICS_REVIEW_ADDED = new Set(Object.values(
  (physicsReview as unknown as { sittings: Record<string, PhysicsReviewSitting> }).sittings)
  .flatMap(sitting => [...(sitting.review?.added ?? []), ...(sitting.review?.unshippedBefore ?? [])]));
const isPhysicsAdded = (id: string) => {
  const year = Number(id.slice('phys-'.length, 'phys-'.length + 4));
  return year < 2021 || year > 2025 || id.includes('-deferred-') || PHYSICS_REVIEW_ADDED.has(id);
};
const physicsAdditionIds = new Set([...PHYS_HIGHER, ...PHYS_ORDINARY]
  .map(card => card.id).filter(isPhysicsAdded));
const physicsAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('phys-'));
// Source-reviewed missing tasks. Keep the original 283/266 identity hashes
// frozen; these additions must never disguise a removed older card.
// These newly consolidated identities belong to the frozen 283/266 set.
// The older 22 he- aliases are already accounted for in the historical 158 aliases.
const homeEconomicsAliasIds = ['he-2022-hl-sc-q1aii-properties',
  'he-2025-hl-sb-q1b-mono', 'he-2025-hl-sb-q1b-poly', 'he-2025-hl-sb-q4b-features'];
const homeEconomicsAdditionIds = new Set([
  // 2019 Ordinary: 52 source-reviewed tasks reconcile all 54 independent original leaves.
  'he-2019-ol-sa-q1', 'he-2019-ol-sa-q2', 'he-2019-ol-sa-q3',
  'he-2019-ol-sa-q4', 'he-2019-ol-sa-q5', 'he-2019-ol-sa-q6',
  'he-2019-ol-sa-q7', 'he-2019-ol-sa-q8', 'he-2019-ol-sa-q9',
  'he-2019-ol-sa-q10', 'he-2019-ol-sa-q11', 'he-2019-ol-sa-q12',
  'he-2019-ol-sb-q1ai', 'he-2019-ol-sb-q1aii', 'he-2019-ol-sb-q1b',
  'he-2019-ol-sb-q1c', 'he-2019-ol-sb-q1d', 'he-2019-ol-sb-q2a',
  'he-2019-ol-sb-q2b', 'he-2019-ol-sb-q2c', 'he-2019-ol-sb-q3a',
  'he-2019-ol-sb-q3bi', 'he-2019-ol-sb-q3bii', 'he-2019-ol-sb-q3c',
  'he-2019-ol-sb-q4a', 'he-2019-ol-sb-q4bi', 'he-2019-ol-sb-q4bii',
  'he-2019-ol-sb-q4c', 'he-2019-ol-sb-q5ai', 'he-2019-ol-sb-q5aii',
  'he-2019-ol-sb-q5b', 'he-2019-ol-sb-q5c', 'he-2019-ol-sc-q1ai',
  'he-2019-ol-sc-q1aii', 'he-2019-ol-sc-q1aiii', 'he-2019-ol-sc-q1bi',
  'he-2019-ol-sc-q1bii', 'he-2019-ol-sc-q1ci', 'he-2019-ol-sc-q1cii',
  'he-2019-ol-sc-q2ai', 'he-2019-ol-sc-q2aii', 'he-2019-ol-sc-q2b',
  'he-2019-ol-sc-q2ci', 'he-2019-ol-sc-q2cii', 'he-2019-ol-sc-q3ai',
  'he-2019-ol-sc-q3aii', 'he-2019-ol-sc-q3aiii', 'he-2019-ol-sc-q3aiv',
  'he-2019-ol-sc-q3bi', 'he-2019-ol-sc-q3bii', 'he-2019-ol-sc-q3ci',
  'he-2019-ol-sc-q3cii',
  // 2020 Higher: 49 source-reviewed whole tasks cover 53 original leaves; all prior cards remain frozen.
  'he-2020-hl-sa-q1', 'he-2020-hl-sa-q2', 'he-2020-hl-sa-q3',
  'he-2020-hl-sa-q4', 'he-2020-hl-sa-q5', 'he-2020-hl-sa-q6',
  'he-2020-hl-sa-q7', 'he-2020-hl-sa-q8', 'he-2020-hl-sa-q9',
  'he-2020-hl-sa-q10', 'he-2020-hl-sa-q11', 'he-2020-hl-sa-q12',
  'he-2020-hl-sb-q1a', 'he-2020-hl-sb-q1b', 'he-2020-hl-sb-q1c',
  'he-2020-hl-sb-q1d', 'he-2020-hl-sb-q2a', 'he-2020-hl-sb-q2b',
  'he-2020-hl-sb-q2c', 'he-2020-hl-sb-q3a', 'he-2020-hl-sb-q3b',
  'he-2020-hl-sb-q3c', 'he-2020-hl-sb-q4a', 'he-2020-hl-sb-q4b',
  'he-2020-hl-sb-q4c', 'he-2020-hl-sb-q5a', 'he-2020-hl-sb-q5b',
  'he-2020-hl-sb-q5c', 'he-2020-hl-sc-q1ai', 'he-2020-hl-sc-q1aii',
  'he-2020-hl-sc-q1aiii', 'he-2020-hl-sc-q1bi', 'he-2020-hl-sc-q1bii',
  'he-2020-hl-sc-q1ci', 'he-2020-hl-sc-q1cii', 'he-2020-hl-sc-q2ai',
  'he-2020-hl-sc-q2aii', 'he-2020-hl-sc-q2bi', 'he-2020-hl-sc-q2bii',
  'he-2020-hl-sc-q2ci', 'he-2020-hl-sc-q2cii', 'he-2020-hl-sc-q3ai',
  'he-2020-hl-sc-q3aii', 'he-2020-hl-sc-q3aiii', 'he-2020-hl-sc-q3bi',
  'he-2020-hl-sc-q3bii', 'he-2020-hl-sc-q3biii', 'he-2020-hl-sc-q3ci',
  'he-2020-hl-sc-q3cii',

  // 2020 Ordinary: 55 original leaves, 56 separately priced tasks.
  'he-2020-ol-sa-q1', 'he-2020-ol-sa-q2', 'he-2020-ol-sa-q3',
  'he-2020-ol-sa-q4', 'he-2020-ol-sa-q5', 'he-2020-ol-sa-q6-definition',
  'he-2020-ol-sa-q6-additives', 'he-2020-ol-sa-q7', 'he-2020-ol-sa-q8-foods',
  'he-2020-ol-sa-q8-careers', 'he-2020-ol-sa-q9', 'he-2020-ol-sa-q10-advantages',
  'he-2020-ol-sa-q10-payment', 'he-2020-ol-sa-q11', 'he-2020-ol-sa-q12',
  'he-2020-ol-sb-q1ai', 'he-2020-ol-sb-q1aii', 'he-2020-ol-sb-q1b',
  'he-2020-ol-sb-q1c', 'he-2020-ol-sb-q1d', 'he-2020-ol-sb-q2ai',
  'he-2020-ol-sb-q2aii', 'he-2020-ol-sb-q2b', 'he-2020-ol-sb-q2c',
  'he-2020-ol-sb-q3a', 'he-2020-ol-sb-q3b', 'he-2020-ol-sb-q3c',
  'he-2020-ol-sb-q4a', 'he-2020-ol-sb-q4b', 'he-2020-ol-sb-q4c',
  'he-2020-ol-sb-q5ai', 'he-2020-ol-sb-q5aii', 'he-2020-ol-sb-q5b',
  'he-2020-ol-sb-q5c', 'he-2020-ol-sc-q1ai', 'he-2020-ol-sc-q1aii',
  'he-2020-ol-sc-q1aiii', 'he-2020-ol-sc-q1aiv', 'he-2020-ol-sc-q1bi',
  'he-2020-ol-sc-q1bii', 'he-2020-ol-sc-q1ci', 'he-2020-ol-sc-q1cii',
  'he-2020-ol-sc-q2ai', 'he-2020-ol-sc-q2aii', 'he-2020-ol-sc-q2bi',
  'he-2020-ol-sc-q2bii', 'he-2020-ol-sc-q2ci', 'he-2020-ol-sc-q2cii',
  'he-2020-ol-sc-q3ai', 'he-2020-ol-sc-q3aii', 'he-2020-ol-sc-q3aiii',
  'he-2020-ol-sc-q3aiv', 'he-2020-ol-sc-q3bi', 'he-2020-ol-sc-q3bii',
  'he-2020-ol-sc-q3ci', 'he-2020-ol-sc-q3cii',
  // 2019 Higher: 51 independently source-reviewed additions; all prior cards remain frozen.
  'he-2019-hl-sa-q1', 'he-2019-hl-sa-q2', 'he-2019-hl-sa-q3',
  'he-2019-hl-sa-q4', 'he-2019-hl-sa-q5', 'he-2019-hl-sa-q6',
  'he-2019-hl-sa-q7', 'he-2019-hl-sa-q8', 'he-2019-hl-sa-q9',
  'he-2019-hl-sa-q10', 'he-2019-hl-sa-q11', 'he-2019-hl-sa-q12',
  'he-2019-hl-sb-q1a', 'he-2019-hl-sb-q1b', 'he-2019-hl-sb-q1c',
  'he-2019-hl-sb-q1d', 'he-2019-hl-sb-q1e', 'he-2019-hl-sb-q2a',
  'he-2019-hl-sb-q2bi', 'he-2019-hl-sb-q2bii', 'he-2019-hl-sb-q2c',
  'he-2019-hl-sb-q3a', 'he-2019-hl-sb-q3b', 'he-2019-hl-sb-q3c',
  'he-2019-hl-sb-q4a', 'he-2019-hl-sb-q4b', 'he-2019-hl-sb-q4c',
  'he-2019-hl-sb-q5a', 'he-2019-hl-sb-q5b', 'he-2019-hl-sb-q5c',
  'he-2019-hl-sc-q1ai', 'he-2019-hl-sc-q1aii', 'he-2019-hl-sc-q1aiii',
  'he-2019-hl-sc-q1bi', 'he-2019-hl-sc-q1bii', 'he-2019-hl-sc-q1ci',
  'he-2019-hl-sc-q1cii', 'he-2019-hl-sc-q2ai', 'he-2019-hl-sc-q2aii',
  'he-2019-hl-sc-q2bi', 'he-2019-hl-sc-q2bii', 'he-2019-hl-sc-q2ci',
  'he-2019-hl-sc-q2cii', 'he-2019-hl-sc-q3ai', 'he-2019-hl-sc-q3aii',
  'he-2019-hl-sc-q3aiii', 'he-2019-hl-sc-q3aiv', 'he-2019-hl-sc-q3bi',
  'he-2019-hl-sc-q3bii', 'he-2019-hl-sc-q3ci', 'he-2019-hl-sc-q3cii',
  // 2018 Ordinary: 53 source-reviewed additions; 54 original leaves reconciled through shared and separately priced asks.
  'he-2018-ol-sa-q1', 'he-2018-ol-sa-q10', 'he-2018-ol-sa-q11',
  'he-2018-ol-sa-q12', 'he-2018-ol-sa-q2', 'he-2018-ol-sa-q3',
  'he-2018-ol-sa-q4', 'he-2018-ol-sa-q5', 'he-2018-ol-sa-q6',
  'he-2018-ol-sa-q7', 'he-2018-ol-sa-q8', 'he-2018-ol-sa-q9',
  'he-2018-ol-sb-q1ai', 'he-2018-ol-sb-q1aii', 'he-2018-ol-sb-q1b',
  'he-2018-ol-sb-q1c', 'he-2018-ol-sb-q1d', 'he-2018-ol-sb-q2a',
  'he-2018-ol-sb-q2b', 'he-2018-ol-sb-q2c', 'he-2018-ol-sb-q3a',
  'he-2018-ol-sb-q3b', 'he-2018-ol-sb-q3ci', 'he-2018-ol-sb-q3cii',
  'he-2018-ol-sb-q4a', 'he-2018-ol-sb-q4bi', 'he-2018-ol-sb-q4bii',
  'he-2018-ol-sb-q4c', 'he-2018-ol-sb-q5a', 'he-2018-ol-sb-q5b',
  'he-2018-ol-sb-q5c-definition', 'he-2018-ol-sb-q5c-ways', 'he-2018-ol-sc-q1ai',
  'he-2018-ol-sc-q1aii', 'he-2018-ol-sc-q1aiii', 'he-2018-ol-sc-q1bi',
  'he-2018-ol-sc-q1bii', 'he-2018-ol-sc-q1ci', 'he-2018-ol-sc-q1cii',
  'he-2018-ol-sc-q2ai', 'he-2018-ol-sc-q2aii', 'he-2018-ol-sc-q2bi',
  'he-2018-ol-sc-q2bii', 'he-2018-ol-sc-q2ci', 'he-2018-ol-sc-q2cii',
  'he-2018-ol-sc-q3ai', 'he-2018-ol-sc-q3aii', 'he-2018-ol-sc-q3aiii',
  'he-2018-ol-sc-q3aiv', 'he-2018-ol-sc-q3bi', 'he-2018-ol-sc-q3bii',
  'he-2018-ol-sc-q3ci', 'he-2018-ol-sc-q3cii',
  // 2018 Higher: 49 independently source-reviewed additions; all prior cards remain frozen.
  'he-2018-hl-sa-q1', 'he-2018-hl-sa-q10', 'he-2018-hl-sa-q11',
  'he-2018-hl-sa-q12', 'he-2018-hl-sa-q2', 'he-2018-hl-sa-q3',
  'he-2018-hl-sa-q4', 'he-2018-hl-sa-q5', 'he-2018-hl-sa-q6',
  'he-2018-hl-sa-q7', 'he-2018-hl-sa-q8', 'he-2018-hl-sa-q9',
  'he-2018-hl-sb-q1a', 'he-2018-hl-sb-q1b', 'he-2018-hl-sb-q1c',
  'he-2018-hl-sb-q1d', 'he-2018-hl-sb-q1e', 'he-2018-hl-sb-q2a',
  'he-2018-hl-sb-q2b', 'he-2018-hl-sb-q2c', 'he-2018-hl-sb-q3a',
  'he-2018-hl-sb-q3b', 'he-2018-hl-sb-q3c', 'he-2018-hl-sb-q4a',
  'he-2018-hl-sb-q4b', 'he-2018-hl-sb-q4c', 'he-2018-hl-sb-q5a',
  'he-2018-hl-sb-q5b', 'he-2018-hl-sb-q5c', 'he-2018-hl-sc-q1ai',
  'he-2018-hl-sc-q1aii', 'he-2018-hl-sc-q1aiii', 'he-2018-hl-sc-q1bi',
  'he-2018-hl-sc-q1bii', 'he-2018-hl-sc-q1ci', 'he-2018-hl-sc-q1cii',
  'he-2018-hl-sc-q2ai', 'he-2018-hl-sc-q2aii', 'he-2018-hl-sc-q2bi',
  'he-2018-hl-sc-q2bii', 'he-2018-hl-sc-q2ci', 'he-2018-hl-sc-q2cii',
  'he-2018-hl-sc-q3ai', 'he-2018-hl-sc-q3aii', 'he-2018-hl-sc-q3aiii',
  'he-2018-hl-sc-q3bi', 'he-2018-hl-sc-q3bii', 'he-2018-hl-sc-q3ci',
  'he-2018-hl-sc-q3cii',
  // 2017 Ordinary: 52 source-reviewed additions; shared and separately priced asks reconciled before authoring.
  'he-2017-ol-sa-q1', 'he-2017-ol-sa-q10', 'he-2017-ol-sa-q11',
  'he-2017-ol-sa-q12', 'he-2017-ol-sa-q2', 'he-2017-ol-sa-q3',
  'he-2017-ol-sa-q4', 'he-2017-ol-sa-q5', 'he-2017-ol-sa-q6',
  'he-2017-ol-sa-q7', 'he-2017-ol-sa-q8', 'he-2017-ol-sa-q9',
  'he-2017-ol-sb-q1ai', 'he-2017-ol-sb-q1aii', 'he-2017-ol-sb-q1b',
  'he-2017-ol-sb-q1c', 'he-2017-ol-sb-q1d', 'he-2017-ol-sb-q2ai',
  'he-2017-ol-sb-q2aii', 'he-2017-ol-sb-q2b', 'he-2017-ol-sb-q2c',
  'he-2017-ol-sb-q3a', 'he-2017-ol-sb-q3bi', 'he-2017-ol-sb-q3bii',
  'he-2017-ol-sb-q3c', 'he-2017-ol-sb-q4a', 'he-2017-ol-sb-q4b',
  'he-2017-ol-sb-q4c', 'he-2017-ol-sb-q5a', 'he-2017-ol-sb-q5b',
  'he-2017-ol-sb-q5c', 'he-2017-ol-sc-q1ai', 'he-2017-ol-sc-q1aii',
  'he-2017-ol-sc-q1aiii', 'he-2017-ol-sc-q1bi', 'he-2017-ol-sc-q1bii',
  'he-2017-ol-sc-q1ci', 'he-2017-ol-sc-q1cii', 'he-2017-ol-sc-q2ai',
  'he-2017-ol-sc-q2aii', 'he-2017-ol-sc-q2bi', 'he-2017-ol-sc-q2bii',
  'he-2017-ol-sc-q2ci', 'he-2017-ol-sc-q2cii', 'he-2017-ol-sc-q3ai-definition',
  'he-2017-ol-sc-q3ai-types', 'he-2017-ol-sc-q3aii', 'he-2017-ol-sc-q3aiii',
  'he-2017-ol-sc-q3bi', 'he-2017-ol-sc-q3bii', 'he-2017-ol-sc-q3ci',
  'he-2017-ol-sc-q3cii',
  // 2017 Higher: 48 independently source-reviewed additions; prior cards and frozen hashes unchanged.
  'he-2017-hl-sa-q1', 'he-2017-hl-sa-q10', 'he-2017-hl-sa-q11',
  'he-2017-hl-sa-q12', 'he-2017-hl-sa-q2', 'he-2017-hl-sa-q3',
  'he-2017-hl-sa-q4', 'he-2017-hl-sa-q5', 'he-2017-hl-sa-q6',
  'he-2017-hl-sa-q7', 'he-2017-hl-sa-q8', 'he-2017-hl-sa-q9',
  'he-2017-hl-sb-q1a', 'he-2017-hl-sb-q1b', 'he-2017-hl-sb-q1c',
  'he-2017-hl-sb-q1d', 'he-2017-hl-sb-q1e', 'he-2017-hl-sb-q2a',
  'he-2017-hl-sb-q2b', 'he-2017-hl-sb-q2c', 'he-2017-hl-sb-q3a',
  'he-2017-hl-sb-q3b', 'he-2017-hl-sb-q3c', 'he-2017-hl-sb-q4a',
  'he-2017-hl-sb-q4b', 'he-2017-hl-sb-q4c', 'he-2017-hl-sb-q5a',
  'he-2017-hl-sb-q5b', 'he-2017-hl-sb-q5c', 'he-2017-hl-sc-q1ai',
  'he-2017-hl-sc-q1aii', 'he-2017-hl-sc-q1aiii', 'he-2017-hl-sc-q1bi',
  'he-2017-hl-sc-q1bii', 'he-2017-hl-sc-q1ci', 'he-2017-hl-sc-q1cii',
  'he-2017-hl-sc-q2ai', 'he-2017-hl-sc-q2aii', 'he-2017-hl-sc-q2b',
  'he-2017-hl-sc-q2ci', 'he-2017-hl-sc-q2cii', 'he-2017-hl-sc-q3ai',
  'he-2017-hl-sc-q3aii', 'he-2017-hl-sc-q3aiii', 'he-2017-hl-sc-q3bi',
  'he-2017-hl-sc-q3bii', 'he-2017-hl-sc-q3ci', 'he-2017-hl-sc-q3cii',
  // 2016 Ordinary: 48 independently source-reviewed additions; prior cards and frozen hashes unchanged.
  'he-2016-ol-sa-q1', 'he-2016-ol-sa-q10', 'he-2016-ol-sa-q11',
  'he-2016-ol-sa-q12', 'he-2016-ol-sa-q2', 'he-2016-ol-sa-q3',
  'he-2016-ol-sa-q4', 'he-2016-ol-sa-q5', 'he-2016-ol-sa-q6',
  'he-2016-ol-sa-q7', 'he-2016-ol-sa-q8', 'he-2016-ol-sa-q9',
  'he-2016-ol-sb-q1a', 'he-2016-ol-sb-q1b', 'he-2016-ol-sb-q1c',
  'he-2016-ol-sb-q1d', 'he-2016-ol-sb-q2a', 'he-2016-ol-sb-q2b',
  'he-2016-ol-sb-q2c', 'he-2016-ol-sb-q3a', 'he-2016-ol-sb-q3b',
  'he-2016-ol-sb-q3c', 'he-2016-ol-sb-q4a', 'he-2016-ol-sb-q4b',
  'he-2016-ol-sb-q4c', 'he-2016-ol-sb-q5a', 'he-2016-ol-sb-q5b',
  'he-2016-ol-sb-q5c', 'he-2016-ol-sc-q1ai', 'he-2016-ol-sc-q1aii',
  'he-2016-ol-sc-q1aiii', 'he-2016-ol-sc-q1bi', 'he-2016-ol-sc-q1bii',
  'he-2016-ol-sc-q1ci', 'he-2016-ol-sc-q1cii', 'he-2016-ol-sc-q2ai',
  'he-2016-ol-sc-q2aii', 'he-2016-ol-sc-q2bi', 'he-2016-ol-sc-q2bii',
  'he-2016-ol-sc-q2ci', 'he-2016-ol-sc-q2cii', 'he-2016-ol-sc-q3ai',
  'he-2016-ol-sc-q3aii', 'he-2016-ol-sc-q3aiii', 'he-2016-ol-sc-q3bi',
  'he-2016-ol-sc-q3bii', 'he-2016-ol-sc-q3ci', 'he-2016-ol-sc-q3cii',
  // 2016 Higher: 53 independently source-reviewed additions; every prior card and frozen hash unchanged.
  'he-2016-hl-sa-q1', 'he-2016-hl-sa-q10', 'he-2016-hl-sa-q11',
  'he-2016-hl-sa-q12', 'he-2016-hl-sa-q2', 'he-2016-hl-sa-q3',
  'he-2016-hl-sa-q4', 'he-2016-hl-sa-q5', 'he-2016-hl-sa-q6',
  'he-2016-hl-sa-q7', 'he-2016-hl-sa-q8', 'he-2016-hl-sa-q9',
  'he-2016-hl-sb-q1a', 'he-2016-hl-sb-q1b', 'he-2016-hl-sb-q1c',
  'he-2016-hl-sb-q1d', 'he-2016-hl-sb-q1e', 'he-2016-hl-sb-q2a',
  'he-2016-hl-sb-q2b', 'he-2016-hl-sb-q2c', 'he-2016-hl-sb-q3a',
  'he-2016-hl-sb-q3b', 'he-2016-hl-sb-q3c', 'he-2016-hl-sb-q4a',
  'he-2016-hl-sb-q4b', 'he-2016-hl-sb-q4c', 'he-2016-hl-sb-q5a',
  'he-2016-hl-sb-q5b', 'he-2016-hl-sb-q5c', 'he-2016-hl-sc-q1ai',
  'he-2016-hl-sc-q1aii', 'he-2016-hl-sc-q1aiii', 'he-2016-hl-sc-q1bi',
  'he-2016-hl-sc-q1bii', 'he-2016-hl-sc-q1ci-principles', 'he-2016-hl-sc-q1ci-profile',
  'he-2016-hl-sc-q1cii', 'he-2016-hl-sc-q2ai', 'he-2016-hl-sc-q2aii',
  'he-2016-hl-sc-q2aiii', 'he-2016-hl-sc-q2bi', 'he-2016-hl-sc-q2bii-colour',
  'he-2016-hl-sc-q2bii-design', 'he-2016-hl-sc-q2ci', 'he-2016-hl-sc-q2cii',
  'he-2016-hl-sc-q3ai', 'he-2016-hl-sc-q3aii', 'he-2016-hl-sc-q3aiii',
  'he-2016-hl-sc-q3aiv', 'he-2016-hl-sc-q3bi', 'he-2016-hl-sc-q3bii',
  'he-2016-hl-sc-q3ci', 'he-2016-hl-sc-q3cii',
  // 2015 Ordinary:51 independently source-reviewed additions; frozen hashes unchanged.
  'he-2015-ol-sa-q1', 'he-2015-ol-sa-q10', 'he-2015-ol-sa-q11',
  'he-2015-ol-sa-q12', 'he-2015-ol-sa-q2', 'he-2015-ol-sa-q3',
  'he-2015-ol-sa-q4', 'he-2015-ol-sa-q5', 'he-2015-ol-sa-q6',
  'he-2015-ol-sa-q7', 'he-2015-ol-sa-q8', 'he-2015-ol-sa-q9',
  'he-2015-ol-sb-q1a', 'he-2015-ol-sb-q1b', 'he-2015-ol-sb-q1ci',
  'he-2015-ol-sb-q1cii', 'he-2015-ol-sb-q1d', 'he-2015-ol-sb-q2ai',
  'he-2015-ol-sb-q2aii', 'he-2015-ol-sb-q2b', 'he-2015-ol-sb-q2c',
  'he-2015-ol-sb-q3a', 'he-2015-ol-sb-q3b-explanation', 'he-2015-ol-sb-q3b-methods',
  'he-2015-ol-sb-q3c', 'he-2015-ol-sb-q4a', 'he-2015-ol-sb-q4b',
  'he-2015-ol-sb-q4c', 'he-2015-ol-sb-q5a', 'he-2015-ol-sb-q5b',
  'he-2015-ol-sb-q5c', 'he-2015-ol-sc-q1ai-evaluation', 'he-2015-ol-sc-q1ai-modifications',
  'he-2015-ol-sc-q1aii', 'he-2015-ol-sc-q1aiii', 'he-2015-ol-sc-q1bi',
  'he-2015-ol-sc-q1bii', 'he-2015-ol-sc-q1ci', 'he-2015-ol-sc-q1cii',
  'he-2015-ol-sc-q2ai', 'he-2015-ol-sc-q2aii', 'he-2015-ol-sc-q2b',
  'he-2015-ol-sc-q2ci', 'he-2015-ol-sc-q2cii', 'he-2015-ol-sc-q3ai',
  'he-2015-ol-sc-q3aii', 'he-2015-ol-sc-q3aiii', 'he-2015-ol-sc-q3bi',
  'he-2015-ol-sc-q3bii', 'he-2015-ol-sc-q3ci', 'he-2015-ol-sc-q3cii',
  // 2015 Higher: 48 independently source-reviewed additions; frozen identity hashes unchanged.
  'he-2015-hl-sa-q1', 'he-2015-hl-sa-q10', 'he-2015-hl-sa-q11',
  'he-2015-hl-sa-q12', 'he-2015-hl-sa-q2', 'he-2015-hl-sa-q3',
  'he-2015-hl-sa-q4', 'he-2015-hl-sa-q5', 'he-2015-hl-sa-q6',
  'he-2015-hl-sa-q7', 'he-2015-hl-sa-q8', 'he-2015-hl-sa-q9',
  'he-2015-hl-sb-q1a', 'he-2015-hl-sb-q1b', 'he-2015-hl-sb-q1ci',
  'he-2015-hl-sb-q1cii', 'he-2015-hl-sb-q1d', 'he-2015-hl-sb-q2a',
  'he-2015-hl-sb-q2b', 'he-2015-hl-sb-q3a', 'he-2015-hl-sb-q3b',
  'he-2015-hl-sb-q3c', 'he-2015-hl-sb-q4a', 'he-2015-hl-sb-q4b',
  'he-2015-hl-sb-q4c', 'he-2015-hl-sb-q5ai', 'he-2015-hl-sb-q5aii',
  'he-2015-hl-sb-q5b', 'he-2015-hl-sb-q5c', 'he-2015-hl-sc-q1ai',
  'he-2015-hl-sc-q1aii', 'he-2015-hl-sc-q1aiii', 'he-2015-hl-sc-q1bi',
  'he-2015-hl-sc-q1bii', 'he-2015-hl-sc-q1ci', 'he-2015-hl-sc-q1cii',
  'he-2015-hl-sc-q2ai', 'he-2015-hl-sc-q2aii', 'he-2015-hl-sc-q2b',
  'he-2015-hl-sc-q2ci', 'he-2015-hl-sc-q2cii', 'he-2015-hl-sc-q3ai',
  'he-2015-hl-sc-q3aii', 'he-2015-hl-sc-q3aiii', 'he-2015-hl-sc-q3bi',
  'he-2015-hl-sc-q3bii', 'he-2015-hl-sc-q3ci', 'he-2015-hl-sc-q3cii',
  // 2014 Ordinary: 51 independently source-reviewed additions; frozen identity hashes unchanged.
  'he-2014-ol-sa-q1', 'he-2014-ol-sa-q10', 'he-2014-ol-sa-q11',
  'he-2014-ol-sa-q12', 'he-2014-ol-sa-q2', 'he-2014-ol-sa-q3',
  'he-2014-ol-sa-q4', 'he-2014-ol-sa-q5', 'he-2014-ol-sa-q6',
  'he-2014-ol-sa-q7', 'he-2014-ol-sa-q8', 'he-2014-ol-sa-q9',
  'he-2014-ol-sb-q1a', 'he-2014-ol-sb-q1b', 'he-2014-ol-sb-q1c',
  'he-2014-ol-sb-q1d', 'he-2014-ol-sb-q2a', 'he-2014-ol-sb-q2b',
  'he-2014-ol-sb-q2c', 'he-2014-ol-sb-q3a', 'he-2014-ol-sb-q3bi',
  'he-2014-ol-sb-q3bii', 'he-2014-ol-sb-q3c', 'he-2014-ol-sb-q4a',
  'he-2014-ol-sb-q4bi', 'he-2014-ol-sb-q4bii', 'he-2014-ol-sb-q4c',
  'he-2014-ol-sb-q5a', 'he-2014-ol-sb-q5b', 'he-2014-ol-sb-q5c',
  'he-2014-ol-sc-q1ai', 'he-2014-ol-sc-q1aii', 'he-2014-ol-sc-q1aiii',
  'he-2014-ol-sc-q1bi', 'he-2014-ol-sc-q1bii', 'he-2014-ol-sc-q1ci',
  'he-2014-ol-sc-q1cii', 'he-2014-ol-sc-q2ai', 'he-2014-ol-sc-q2aii',
  'he-2014-ol-sc-q2aiii', 'he-2014-ol-sc-q2bi', 'he-2014-ol-sc-q2bii',
  'he-2014-ol-sc-q2ci', 'he-2014-ol-sc-q2cii', 'he-2014-ol-sc-q3ai',
  'he-2014-ol-sc-q3aii', 'he-2014-ol-sc-q3aiii', 'he-2014-ol-sc-q3bi',
  'he-2014-ol-sc-q3bii', 'he-2014-ol-sc-q3ci', 'he-2014-ol-sc-q3cii',
  // 2014 Higher: 49 independently source-reviewed additions; frozen identity hashes unchanged.
  'he-2014-hl-sa-q1', 'he-2014-hl-sa-q10', 'he-2014-hl-sa-q11',
  'he-2014-hl-sa-q12', 'he-2014-hl-sa-q2', 'he-2014-hl-sa-q3',
  'he-2014-hl-sa-q4', 'he-2014-hl-sa-q5', 'he-2014-hl-sa-q6',
  'he-2014-hl-sa-q7', 'he-2014-hl-sa-q8', 'he-2014-hl-sa-q9',
  'he-2014-hl-sb-q1a', 'he-2014-hl-sb-q1b', 'he-2014-hl-sb-q1c',
  'he-2014-hl-sb-q1d', 'he-2014-hl-sb-q2a', 'he-2014-hl-sb-q2b-factors',
  'he-2014-hl-sb-q2b-methods', 'he-2014-hl-sb-q2c', 'he-2014-hl-sb-q3a',
  'he-2014-hl-sb-q3b', 'he-2014-hl-sb-q3c', 'he-2014-hl-sb-q4a',
  'he-2014-hl-sb-q4b', 'he-2014-hl-sb-q4c', 'he-2014-hl-sb-q5a',
  'he-2014-hl-sb-q5bi', 'he-2014-hl-sb-q5bii', 'he-2014-hl-sb-q5c',
  'he-2014-hl-sc-q1ai', 'he-2014-hl-sc-q1aii', 'he-2014-hl-sc-q1aiii',
  'he-2014-hl-sc-q1bi', 'he-2014-hl-sc-q1bii', 'he-2014-hl-sc-q1ci',
  'he-2014-hl-sc-q1cii', 'he-2014-hl-sc-q2ai', 'he-2014-hl-sc-q2aii',
  'he-2014-hl-sc-q2bi', 'he-2014-hl-sc-q2bii', 'he-2014-hl-sc-q2ci',
  'he-2014-hl-sc-q2cii', 'he-2014-hl-sc-q3ai', 'he-2014-hl-sc-q3aii',
  'he-2014-hl-sc-q3aiii', 'he-2014-hl-sc-q3b', 'he-2014-hl-sc-q3ci',
  'he-2014-hl-sc-q3cii',
  // 2013 Ordinary: 52 independently source-reviewed additions; frozen identity hashes unchanged.
  'he-2013-ol-sa-q1', 'he-2013-ol-sa-q10', 'he-2013-ol-sa-q11',
  'he-2013-ol-sa-q12', 'he-2013-ol-sa-q2', 'he-2013-ol-sa-q3',
  'he-2013-ol-sa-q4', 'he-2013-ol-sa-q5', 'he-2013-ol-sa-q6',
  'he-2013-ol-sa-q7', 'he-2013-ol-sa-q8', 'he-2013-ol-sa-q9',
  'he-2013-ol-sb-q1a', 'he-2013-ol-sb-q1b', 'he-2013-ol-sb-q1c',
  'he-2013-ol-sb-q1d', 'he-2013-ol-sb-q2a', 'he-2013-ol-sb-q2b-guidelines',
  'he-2013-ol-sb-q2b-menu', 'he-2013-ol-sb-q2c', 'he-2013-ol-sb-q3a',
  'he-2013-ol-sb-q3b', 'he-2013-ol-sb-q3c', 'he-2013-ol-sb-q4a',
  'he-2013-ol-sb-q4b', 'he-2013-ol-sb-q4c', 'he-2013-ol-sb-q4d',
  'he-2013-ol-sb-q5a', 'he-2013-ol-sb-q5bi', 'he-2013-ol-sb-q5bii',
  'he-2013-ol-sb-q5c-definition', 'he-2013-ol-sb-q5c-ways', 'he-2013-ol-sc-q1ai',
  'he-2013-ol-sc-q1aii', 'he-2013-ol-sc-q1aiii', 'he-2013-ol-sc-q1aiv',
  'he-2013-ol-sc-q1bi', 'he-2013-ol-sc-q1bii', 'he-2013-ol-sc-q1ci',
  'he-2013-ol-sc-q1cii', 'he-2013-ol-sc-q2ai', 'he-2013-ol-sc-q2aii',
  'he-2013-ol-sc-q2b', 'he-2013-ol-sc-q2ci', 'he-2013-ol-sc-q2cii',
  'he-2013-ol-sc-q3ai', 'he-2013-ol-sc-q3aii', 'he-2013-ol-sc-q3aiii',
  'he-2013-ol-sc-q3bi', 'he-2013-ol-sc-q3bii', 'he-2013-ol-sc-q3ci',
  'he-2013-ol-sc-q3cii',
  // 2013 Higher: 49 independently source-reviewed additions; frozen identity hashes unchanged.
  'he-2013-hl-sa-q1', 'he-2013-hl-sa-q10', 'he-2013-hl-sa-q11',
  'he-2013-hl-sa-q12', 'he-2013-hl-sa-q2', 'he-2013-hl-sa-q3',
  'he-2013-hl-sa-q4', 'he-2013-hl-sa-q5', 'he-2013-hl-sa-q6',
  'he-2013-hl-sa-q7', 'he-2013-hl-sa-q8', 'he-2013-hl-sa-q9',
  'he-2013-hl-sb-q1a', 'he-2013-hl-sb-q1b', 'he-2013-hl-sb-q1c',
  'he-2013-hl-sb-q1d', 'he-2013-hl-sb-q1e', 'he-2013-hl-sb-q2a',
  'he-2013-hl-sb-q2bi', 'he-2013-hl-sb-q2bii', 'he-2013-hl-sb-q2c',
  'he-2013-hl-sb-q3a', 'he-2013-hl-sb-q3b', 'he-2013-hl-sb-q3c',
  'he-2013-hl-sb-q4a', 'he-2013-hl-sb-q4b', 'he-2013-hl-sb-q4c',
  'he-2013-hl-sb-q5a', 'he-2013-hl-sb-q5b', 'he-2013-hl-sb-q5c',
  'he-2013-hl-sc-q1ai', 'he-2013-hl-sc-q1aii', 'he-2013-hl-sc-q1aiii',
  'he-2013-hl-sc-q1bi', 'he-2013-hl-sc-q1bii', 'he-2013-hl-sc-q1ci',
  'he-2013-hl-sc-q1cii', 'he-2013-hl-sc-q2ai', 'he-2013-hl-sc-q2aii',
  'he-2013-hl-sc-q2aiii', 'he-2013-hl-sc-q2b', 'he-2013-hl-sc-q2ci',
  'he-2013-hl-sc-q2cii', 'he-2013-hl-sc-q3ai', 'he-2013-hl-sc-q3aii',
  'he-2013-hl-sc-q3aiii', 'he-2013-hl-sc-q3bi', 'he-2013-hl-sc-q3bii',
  'he-2013-hl-sc-q3c',
  // 2012 Ordinary: fifty-three source-reviewed additions; frozen identity hashes unchanged.
  'he-2012-ol-sa-q1', 'he-2012-ol-sa-q10', 'he-2012-ol-sa-q11',
  'he-2012-ol-sa-q12', 'he-2012-ol-sa-q2', 'he-2012-ol-sa-q3',
  'he-2012-ol-sa-q4', 'he-2012-ol-sa-q5', 'he-2012-ol-sa-q6',
  'he-2012-ol-sa-q7', 'he-2012-ol-sa-q8', 'he-2012-ol-sa-q9',
  'he-2012-ol-sb-q1a', 'he-2012-ol-sb-q1b', 'he-2012-ol-sb-q1c',
  'he-2012-ol-sb-q1d', 'he-2012-ol-sb-q2a-reasons', 'he-2012-ol-sb-q2a-sources',
  'he-2012-ol-sb-q2b', 'he-2012-ol-sb-q2c-consumption', 'he-2012-ol-sb-q2c-definition',
  'he-2012-ol-sb-q3a', 'he-2012-ol-sb-q3b', 'he-2012-ol-sb-q3c',
  'he-2012-ol-sb-q4a', 'he-2012-ol-sb-q4b', 'he-2012-ol-sb-q4c-reasons',
  'he-2012-ol-sb-q4c-schemes', 'he-2012-ol-sb-q5ai', 'he-2012-ol-sb-q5aii',
  'he-2012-ol-sb-q5b', 'he-2012-ol-sb-q5c', 'he-2012-ol-sc-q1ai',
  'he-2012-ol-sc-q1aii', 'he-2012-ol-sc-q1aiii', 'he-2012-ol-sc-q1bi',
  'he-2012-ol-sc-q1bii-difference', 'he-2012-ol-sc-q1bii-procedure', 'he-2012-ol-sc-q1ci',
  'he-2012-ol-sc-q1cii', 'he-2012-ol-sc-q2ai', 'he-2012-ol-sc-q2aii',
  'he-2012-ol-sc-q2aiii', 'he-2012-ol-sc-q2bi', 'he-2012-ol-sc-q2bii',
  'he-2012-ol-sc-q2ci', 'he-2012-ol-sc-q2cii', 'he-2012-ol-sc-q3ai',
  'he-2012-ol-sc-q3aii', 'he-2012-ol-sc-q3bi', 'he-2012-ol-sc-q3bii',
  'he-2012-ol-sc-q3ci', 'he-2012-ol-sc-q3cii',
  // 2012 Higher: fifty-one source-reviewed additions; frozen identities unchanged.
  'he-2012-hl-sa-q1', 'he-2012-hl-sa-q10', 'he-2012-hl-sa-q11',
  'he-2012-hl-sa-q12', 'he-2012-hl-sa-q2', 'he-2012-hl-sa-q3',
  'he-2012-hl-sa-q4', 'he-2012-hl-sa-q5', 'he-2012-hl-sa-q6',
  'he-2012-hl-sa-q7', 'he-2012-hl-sa-q8', 'he-2012-hl-sa-q9',
  'he-2012-hl-sb-q1a', 'he-2012-hl-sb-q1b', 'he-2012-hl-sb-q1c',
  'he-2012-hl-sb-q1d', 'he-2012-hl-sb-q2a', 'he-2012-hl-sb-q2b',
  'he-2012-hl-sb-q2c', 'he-2012-hl-sb-q3a', 'he-2012-hl-sb-q3b',
  'he-2012-hl-sb-q3c', 'he-2012-hl-sb-q4a', 'he-2012-hl-sb-q4b',
  'he-2012-hl-sb-q4c', 'he-2012-hl-sb-q5a', 'he-2012-hl-sb-q5b-child',
  'he-2012-hl-sb-q5b-parent', 'he-2012-hl-sb-q5c', 'he-2012-hl-sc-q1ai',
  'he-2012-hl-sc-q1aii', 'he-2012-hl-sc-q1aiii', 'he-2012-hl-sc-q1bi',
  'he-2012-hl-sc-q1bii', 'he-2012-hl-sc-q1ci', 'he-2012-hl-sc-q1cii',
  'he-2012-hl-sc-q2ai', 'he-2012-hl-sc-q2aii', 'he-2012-hl-sc-q2bi',
  'he-2012-hl-sc-q2bii', 'he-2012-hl-sc-q2c-colour', 'he-2012-hl-sc-q2c-construction',
  'he-2012-hl-sc-q2c-design', 'he-2012-hl-sc-q3ai', 'he-2012-hl-sc-q3aii',
  'he-2012-hl-sc-q3aiii', 'he-2012-hl-sc-q3bi-definition', 'he-2012-hl-sc-q3bi-value',
  'he-2012-hl-sc-q3bii', 'he-2012-hl-sc-q3ci', 'he-2012-hl-sc-q3cii',
  // 2011 Ordinary: fifty-two source-reviewed additions; frozen identity hashes unchanged.
  'he-2011-ol-sa-q1', 'he-2011-ol-sa-q10', 'he-2011-ol-sa-q11',
  'he-2011-ol-sa-q11-uses', 'he-2011-ol-sa-q12', 'he-2011-ol-sa-q2',
  'he-2011-ol-sa-q3', 'he-2011-ol-sa-q4', 'he-2011-ol-sa-q5',
  'he-2011-ol-sa-q6', 'he-2011-ol-sa-q7', 'he-2011-ol-sa-q8',
  'he-2011-ol-sa-q9', 'he-2011-ol-sb-q1a', 'he-2011-ol-sb-q1b',
  'he-2011-ol-sb-q1c-essential', 'he-2011-ol-sb-q1c-omega3', 'he-2011-ol-sb-q1d',
  'he-2011-ol-sb-q2a', 'he-2011-ol-sb-q2b', 'he-2011-ol-sb-q2c',
  'he-2011-ol-sb-q3a', 'he-2011-ol-sb-q3b', 'he-2011-ol-sb-q3c',
  'he-2011-ol-sb-q4a', 'he-2011-ol-sb-q4b', 'he-2011-ol-sb-q4c',
  'he-2011-ol-sb-q5ai', 'he-2011-ol-sb-q5aii', 'he-2011-ol-sb-q5bi',
  'he-2011-ol-sb-q5bii', 'he-2011-ol-sc-q1ai', 'he-2011-ol-sc-q1aii',
  'he-2011-ol-sc-q1aiii', 'he-2011-ol-sc-q1bi', 'he-2011-ol-sc-q1bii',
  'he-2011-ol-sc-q1ci', 'he-2011-ol-sc-q1cii', 'he-2011-ol-sc-q2ai',
  'he-2011-ol-sc-q2aii', 'he-2011-ol-sc-q2aiii', 'he-2011-ol-sc-q2bi',
  'he-2011-ol-sc-q2bii', 'he-2011-ol-sc-q2ci', 'he-2011-ol-sc-q2cii',
  'he-2011-ol-sc-q3ai', 'he-2011-ol-sc-q3aii', 'he-2011-ol-sc-q3aiii',
  'he-2011-ol-sc-q3bi', 'he-2011-ol-sc-q3bii', 'he-2011-ol-sc-q3ci',
  'he-2011-ol-sc-q3cii',
  // 2011 Higher: forty-eight source-reviewed additions; frozen identity hashes unchanged.
  'he-2011-hl-sa-q1', 'he-2011-hl-sa-q10', 'he-2011-hl-sa-q11',
  'he-2011-hl-sa-q12', 'he-2011-hl-sa-q2', 'he-2011-hl-sa-q3',
  'he-2011-hl-sa-q4', 'he-2011-hl-sa-q5', 'he-2011-hl-sa-q6',
  'he-2011-hl-sa-q7', 'he-2011-hl-sa-q8', 'he-2011-hl-sa-q9',
  'he-2011-hl-sb-q1a', 'he-2011-hl-sb-q1b', 'he-2011-hl-sb-q1c',
  'he-2011-hl-sb-q1d', 'he-2011-hl-sb-q2a', 'he-2011-hl-sb-q2b',
  'he-2011-hl-sb-q2c', 'he-2011-hl-sb-q3a', 'he-2011-hl-sb-q3b',
  'he-2011-hl-sb-q3c', 'he-2011-hl-sb-q4a', 'he-2011-hl-sb-q4b',
  'he-2011-hl-sb-q4c', 'he-2011-hl-sb-q5a-definition', 'he-2011-hl-sb-q5a-universality',
  'he-2011-hl-sb-q5b', 'he-2011-hl-sb-q5c', 'he-2011-hl-sc-q1ai',
  'he-2011-hl-sc-q1aii', 'he-2011-hl-sc-q1aiii', 'he-2011-hl-sc-q1bi',
  'he-2011-hl-sc-q1bii', 'he-2011-hl-sc-q1ci', 'he-2011-hl-sc-q1cii',
  'he-2011-hl-sc-q2ai', 'he-2011-hl-sc-q2aii', 'he-2011-hl-sc-q2b',
  'he-2011-hl-sc-q2ci', 'he-2011-hl-sc-q2cii', 'he-2011-hl-sc-q3ai',
  'he-2011-hl-sc-q3aii', 'he-2011-hl-sc-q3aiii', 'he-2011-hl-sc-q3bi',
  'he-2011-hl-sc-q3bii', 'he-2011-hl-sc-q3ci', 'he-2011-hl-sc-q3cii',
  // 2010 Ordinary: fifty source-reviewed tasks; frozen identities and hashes unchanged.
  'he-2010-ol-sa-q1', 'he-2010-ol-sa-q1-sources', 'he-2010-ol-sa-q10',
  'he-2010-ol-sa-q10-assurance', 'he-2010-ol-sa-q11', 'he-2010-ol-sa-q12',
  'he-2010-ol-sa-q2', 'he-2010-ol-sa-q3', 'he-2010-ol-sa-q4',
  'he-2010-ol-sa-q5', 'he-2010-ol-sa-q6', 'he-2010-ol-sa-q6-careers',
  'he-2010-ol-sa-q7', 'he-2010-ol-sa-q8', 'he-2010-ol-sa-q9',
  'he-2010-ol-sa-q9-symbol', 'he-2010-ol-sb-q1a', 'he-2010-ol-sb-q1b',
  'he-2010-ol-sb-q1c', 'he-2010-ol-sb-q1d', 'he-2010-ol-sb-q2a',
  'he-2010-ol-sb-q2b', 'he-2010-ol-sb-q2c', 'he-2010-ol-sb-q3a',
  'he-2010-ol-sb-q3b', 'he-2010-ol-sb-q3c', 'he-2010-ol-sb-q4a',
  'he-2010-ol-sb-q4b', 'he-2010-ol-sb-q4c', 'he-2010-ol-sb-q5a',
  'he-2010-ol-sb-q5b', 'he-2010-ol-sb-q5c', 'he-2010-ol-sc-q1ai',
  'he-2010-ol-sc-q1aii', 'he-2010-ol-sc-q1aiii', 'he-2010-ol-sc-q1bi',
  'he-2010-ol-sc-q1bii', 'he-2010-ol-sc-q1ci', 'he-2010-ol-sc-q1cii',
  'he-2010-ol-sc-q2ai', 'he-2010-ol-sc-q2aii', 'he-2010-ol-sc-q2bi',
  'he-2010-ol-sc-q2bii', 'he-2010-ol-sc-q2c', 'he-2010-ol-sc-q3ai',
  'he-2010-ol-sc-q3aii', 'he-2010-ol-sc-q3aiii', 'he-2010-ol-sc-q3bi',
  'he-2010-ol-sc-q3bii', 'he-2010-ol-sc-q3c',
  // 2010 Higher: fifty source-reviewed tasks; all frozen identities/hashes unchanged.
  'he-2010-hl-sa-q1', 'he-2010-hl-sa-q10', 'he-2010-hl-sa-q11',
  'he-2010-hl-sa-q12', 'he-2010-hl-sa-q2', 'he-2010-hl-sa-q3',
  'he-2010-hl-sa-q4', 'he-2010-hl-sa-q5', 'he-2010-hl-sa-q6',
  'he-2010-hl-sa-q7', 'he-2010-hl-sa-q8', 'he-2010-hl-sa-q9',
  'he-2010-hl-sb-q1ai', 'he-2010-hl-sb-q1aii', 'he-2010-hl-sb-q1b',
  'he-2010-hl-sb-q1c', 'he-2010-hl-sb-q1d', 'he-2010-hl-sb-q2a',
  'he-2010-hl-sb-q2b', 'he-2010-hl-sb-q2c', 'he-2010-hl-sb-q3a',
  'he-2010-hl-sb-q3b', 'he-2010-hl-sb-q3c', 'he-2010-hl-sb-q4a',
  'he-2010-hl-sb-q4b', 'he-2010-hl-sb-q4c', 'he-2010-hl-sb-q5a',
  'he-2010-hl-sb-q5b', 'he-2010-hl-sb-q5c-importance', 'he-2010-hl-sb-q5c-procedure',
  'he-2010-hl-sc-q1ai', 'he-2010-hl-sc-q1aii', 'he-2010-hl-sc-q1aiii',
  'he-2010-hl-sc-q1bi', 'he-2010-hl-sc-q1bii', 'he-2010-hl-sc-q1ci',
  'he-2010-hl-sc-q1cii', 'he-2010-hl-sc-q2ai', 'he-2010-hl-sc-q2aii',
  'he-2010-hl-sc-q2aiii', 'he-2010-hl-sc-q2b', 'he-2010-hl-sc-q2ci',
  'he-2010-hl-sc-q2cii', 'he-2010-hl-sc-q3ai', 'he-2010-hl-sc-q3aii',
  'he-2010-hl-sc-q3aiii', 'he-2010-hl-sc-q3bi', 'he-2010-hl-sc-q3bii',
  'he-2010-hl-sc-q3ci', 'he-2010-hl-sc-q3cii',
  // 2026 Ordinary: fifty-eight independently reviewed tasks; frozen baseline unchanged.
  'he-2026-ol-sa-q1', 'he-2026-ol-sa-q10', 'he-2026-ol-sa-q11',
  'he-2026-ol-sa-q12', 'he-2026-ol-sa-q13', 'he-2026-ol-sa-q14',
  'he-2026-ol-sa-q2', 'he-2026-ol-sa-q3', 'he-2026-ol-sa-q4',
  'he-2026-ol-sa-q4-source', 'he-2026-ol-sa-q5', 'he-2026-ol-sa-q6',
  'he-2026-ol-sa-q7', 'he-2026-ol-sa-q8', 'he-2026-ol-sa-q9',
  'he-2026-ol-sb-q1a', 'he-2026-ol-sb-q1b', 'he-2026-ol-sb-q1c',
  'he-2026-ol-sb-q1d', 'he-2026-ol-sb-q1e', 'he-2026-ol-sb-q2a',
  'he-2026-ol-sb-q2b', 'he-2026-ol-sb-q2c', 'he-2026-ol-sb-q3a',
  'he-2026-ol-sb-q3b', 'he-2026-ol-sb-q3c', 'he-2026-ol-sb-q4a',
  'he-2026-ol-sb-q4b', 'he-2026-ol-sb-q4c', 'he-2026-ol-sb-q5a',
  'he-2026-ol-sb-q5b', 'he-2026-ol-sb-q5c', 'he-2026-ol-sc-q1ai',
  'he-2026-ol-sc-q1aii', 'he-2026-ol-sc-q1aiii', 'he-2026-ol-sc-q1bi',
  'he-2026-ol-sc-q1bii', 'he-2026-ol-sc-q1ci', 'he-2026-ol-sc-q1cii',
  'he-2026-ol-sc-q2ai', 'he-2026-ol-sc-q2aii', 'he-2026-ol-sc-q2b',
  'he-2026-ol-sc-q2ci', 'he-2026-ol-sc-q2cii', 'he-2026-ol-sc-q3ai',
  'he-2026-ol-sc-q3aii', 'he-2026-ol-sc-q3aiii', 'he-2026-ol-sc-q3bi',
  'he-2026-ol-sc-q3bii', 'he-2026-ol-sc-q3ci', 'he-2026-ol-sc-q3cii',
  'he-2026-ol-sc-q4ai', 'he-2026-ol-sc-q4aii', 'he-2026-ol-sc-q4aiii',
  'he-2026-ol-sc-q4bi', 'he-2026-ol-sc-q4bii', 'he-2026-ol-sc-q4ci',
  'he-2026-ol-sc-q4cii',
  // 2026 Higher: sixty independently source-reviewed tasks; frozen identities/hashes unchanged.
  'he-2026-hl-sa-q1', 'he-2026-hl-sa-q10', 'he-2026-hl-sa-q11',
  'he-2026-hl-sa-q12', 'he-2026-hl-sa-q13', 'he-2026-hl-sa-q14',
  'he-2026-hl-sa-q2', 'he-2026-hl-sa-q3', 'he-2026-hl-sa-q4',
  'he-2026-hl-sa-q5', 'he-2026-hl-sa-q6', 'he-2026-hl-sa-q6-factors',
  'he-2026-hl-sa-q7', 'he-2026-hl-sa-q8', 'he-2026-hl-sa-q9',
  'he-2026-hl-sb-q1a', 'he-2026-hl-sb-q1b', 'he-2026-hl-sb-q1c',
  'he-2026-hl-sb-q1d', 'he-2026-hl-sb-q1e', 'he-2026-hl-sb-q2a',
  'he-2026-hl-sb-q2b', 'he-2026-hl-sb-q2c', 'he-2026-hl-sb-q3a',
  'he-2026-hl-sb-q3b', 'he-2026-hl-sb-q3c', 'he-2026-hl-sb-q4a',
  'he-2026-hl-sb-q4b', 'he-2026-hl-sb-q4c', 'he-2026-hl-sb-q5a',
  'he-2026-hl-sb-q5b', 'he-2026-hl-sb-q5c', 'he-2026-hl-sb-q5c-procedure',
  'he-2026-hl-sc-q1ai', 'he-2026-hl-sc-q1aii', 'he-2026-hl-sc-q1aiii',
  'he-2026-hl-sc-q1bi', 'he-2026-hl-sc-q1bii', 'he-2026-hl-sc-q1ci',
  'he-2026-hl-sc-q1cii', 'he-2026-hl-sc-q2ai', 'he-2026-hl-sc-q2aii',
  'he-2026-hl-sc-q2aiii', 'he-2026-hl-sc-q2b', 'he-2026-hl-sc-q2ci',
  'he-2026-hl-sc-q2cii', 'he-2026-hl-sc-q3ai', 'he-2026-hl-sc-q3aii',
  'he-2026-hl-sc-q3aiii', 'he-2026-hl-sc-q3bi', 'he-2026-hl-sc-q3bii',
  'he-2026-hl-sc-q3ci', 'he-2026-hl-sc-q3cii', 'he-2026-hl-sc-q4ai',
  'he-2026-hl-sc-q4aii', 'he-2026-hl-sc-q4aiii', 'he-2026-hl-sc-q4bi',
  'he-2026-hl-sc-q4bii', 'he-2026-hl-sc-q4ci', 'he-2026-hl-sc-q4cii',
  // Seven independently recovered 2025 Ordinary main tasks; frozen IDs/hashes unchanged.
  'he-2025-ol-sa-q2-source', 'he-2025-ol-sa-q10-benefit', 'he-2025-ol-sa-q14',
  'he-2025-ol-sb-q1a', 'he-2025-ol-sb-q2a', 'he-2025-ol-sb-q2b',
  'he-2025-ol-sc-q1cii-examples',
  // 2024 Ordinary: four independently reviewed published task boundaries. Frozen baseline unchanged.
  'he-2024-ol-sa-q2-source', 'he-2024-ol-sa-q4-methods', 'he-2024-ol-sb-q2a', 'he-2024-ol-sb-q2b',
  // 2025 Higher A: independent sodium-source prompt; frozen baseline unchanged.
  'he-2025-hl-sa-q3-sources',
  // 2025 Higher B2: independent risk task; existing calcium and cheese IDs retained.
  'he-2025-hl-sb-q2a-risk',
  // 2025 Higher C: independent ventilation-effects and meat-tenderising tasks.
  'he-2025-hl-sc-q1aiii-effects', 'he-2025-hl-sc-q4aii-methods',
  'he-2024-hl-sa-q2-sources', 'he-2024-hl-sb-q1d', 'he-2024-hl-sb-q4b', 'he-2024-hl-sc-q1ci-methods',
  'he-2021-ol-sa-q3-methods', 'he-2021-ol-sa-q10-payment', 'he-2021-ol-sa-q11-disposal', 'he-2021-ol-sa-q14',
  'he-2021-ol-sb-q1a', 'he-2021-ol-sb-q2b', 'he-2021-ol-sb-q3a', 'he-2021-ol-sb-q3b-storage',
  'he-2021-hl-sa-q4-factors', 'he-2021-hl-sa-q8-advantages',
  'he-2021-hl-sb-q2a', 'he-2021-hl-sb-q3b', 'he-2021-hl-sb-q5a-universality', 'he-2021-hl-sc-q1cii-strategies',
  'he-2022-hl-sa-q1-absorption', 'he-2022-hl-sa-q3-example', 'he-2022-hl-sa-q6-advantage', 'he-2022-hl-sb-q5c-procedure',
  'he-2022-ol-sa-q14', 'he-2022-ol-sa-q2-source', 'he-2022-ol-sa-q11-car',
  'he-2022-ol-sb-q1a', 'he-2022-ol-sb-q2a', 'he-2022-ol-sb-q2b', 'he-2022-ol-sb-q3a',
  'he-2022-ol-sc-q3ai-terms',
  'he-2022-hl-deferred-sc-q1ai', 'he-2022-hl-deferred-sc-q1aii', 'he-2022-hl-deferred-sc-q1aiii',
  'he-2022-hl-deferred-sc-q1bi', 'he-2022-hl-deferred-sc-q1bii', 'he-2022-hl-deferred-sc-q1ci',
  'he-2022-hl-deferred-sc-q1cii', 'he-2022-hl-deferred-sc-q2ai', 'he-2022-hl-deferred-sc-q2aii',
  'he-2022-hl-deferred-sc-q2b', 'he-2022-hl-deferred-sc-q2ci', 'he-2022-hl-deferred-sc-q2cii',
  'he-2022-hl-deferred-sc-q3ai', 'he-2022-hl-deferred-sc-q3aii', 'he-2022-hl-deferred-sc-q3aiii',
  'he-2022-hl-deferred-sc-q3bi', 'he-2022-hl-deferred-sc-q3bii', 'he-2022-hl-deferred-sc-q3ci',
  'he-2022-hl-deferred-sc-q3cii', 'he-2022-hl-deferred-sc-q4ai', 'he-2022-hl-deferred-sc-q4aii',
  'he-2022-hl-deferred-sc-q4aiii', 'he-2022-hl-deferred-sc-q4bi', 'he-2022-hl-deferred-sc-q4bii',
  'he-2022-hl-deferred-sc-q4ci', 'he-2022-hl-deferred-sc-q4cii',
  'he-2022-hl-deferred-sb-q1a', 'he-2022-hl-deferred-sb-q1b', 'he-2022-hl-deferred-sb-q1c',
  'he-2022-hl-deferred-sb-q1d', 'he-2022-hl-deferred-sb-q2a', 'he-2022-hl-deferred-sb-q2b',
  'he-2022-hl-deferred-sb-q2c', 'he-2022-hl-deferred-sb-q3a', 'he-2022-hl-deferred-sb-q3b',
  'he-2022-hl-deferred-sb-q3c', 'he-2022-hl-deferred-sb-q4a', 'he-2022-hl-deferred-sb-q4b',
  'he-2022-hl-deferred-sb-q4c', 'he-2022-hl-deferred-sb-q5a', 'he-2022-hl-deferred-sb-q5b',
  'he-2022-hl-deferred-sb-q5c',
  'he-2022-hl-deferred-sa-q1', 'he-2022-hl-deferred-sa-q1-mycoprotein', 'he-2022-hl-deferred-sa-q2',
  'he-2022-hl-deferred-sa-q3', 'he-2022-hl-deferred-sa-q3-factors', 'he-2022-hl-deferred-sa-q4',
  'he-2022-hl-deferred-sa-q5', 'he-2022-hl-deferred-sa-q6', 'he-2022-hl-deferred-sa-q6-meal-factors',
  'he-2022-hl-deferred-sa-q7', 'he-2022-hl-deferred-sa-q8', 'he-2022-hl-deferred-sa-q8-effects',
  'he-2022-hl-deferred-sa-q9', 'he-2022-hl-deferred-sa-q10', 'he-2022-hl-deferred-sa-q10-components',
  'he-2022-hl-deferred-sa-q11', 'he-2022-hl-deferred-sa-q12', 'he-2022-hl-deferred-sa-q13',
  'he-2022-hl-deferred-sa-q14',
  'he-2023-hl-sb-q2b', 'he-2023-hl-sb-q3b', 'he-2023-hl-sc-q2cii',
  'he-2023-hl-sa-q4-factors', 'he-2023-hl-sa-q8-uses',
  'he-2023-ol-sa-q14', 'he-2023-ol-sb-q1a', 'he-2023-ol-sb-q2a', 'he-2023-ol-sb-q2b',
  'he-2023-ol-sa-q4-source', 'he-2023-ol-sb-q5bii',
  'he-2023-hl-deferred-sa-q1', 'he-2023-hl-deferred-sa-q1-example',
  'he-2023-hl-deferred-sa-q2', 'he-2023-hl-deferred-sa-q3', 'he-2023-hl-deferred-sa-q4',
  'he-2023-hl-deferred-sa-q5', 'he-2023-hl-deferred-sa-q6', 'he-2023-hl-deferred-sa-q7',
  'he-2023-hl-deferred-sa-q8', 'he-2023-hl-deferred-sa-q9', 'he-2023-hl-deferred-sa-q10',
  'he-2023-hl-deferred-sa-q11', 'he-2023-hl-deferred-sa-q12', 'he-2023-hl-deferred-sa-q13',
  'he-2023-hl-deferred-sa-q14',
  'he-2023-hl-deferred-sb-q1a', 'he-2023-hl-deferred-sb-q1b', 'he-2023-hl-deferred-sb-q1c',
  'he-2023-hl-deferred-sb-q1d', 'he-2023-hl-deferred-sb-q1e',
  'he-2023-hl-deferred-sb-q2a', 'he-2023-hl-deferred-sb-q2b', 'he-2023-hl-deferred-sb-q2c',
  'he-2023-hl-deferred-sb-q3a', 'he-2023-hl-deferred-sb-q3b', 'he-2023-hl-deferred-sb-q3c',
  'he-2023-hl-deferred-sb-q4a', 'he-2023-hl-deferred-sb-q4b', 'he-2023-hl-deferred-sb-q4c',
  'he-2023-hl-deferred-sb-q5a', 'he-2023-hl-deferred-sb-q5b', 'he-2023-hl-deferred-sb-q5c',
  'he-2023-hl-deferred-sc-q1ai', 'he-2023-hl-deferred-sc-q1aii', 'he-2023-hl-deferred-sc-q1aiii',
  'he-2023-hl-deferred-sc-q1bi', 'he-2023-hl-deferred-sc-q1bii', 'he-2023-hl-deferred-sc-q1ci',
  'he-2023-hl-deferred-sc-q1cii', 'he-2023-hl-deferred-sc-q2ai', 'he-2023-hl-deferred-sc-q2aii',
  'he-2023-hl-deferred-sc-q2b', 'he-2023-hl-deferred-sc-q2ci', 'he-2023-hl-deferred-sc-q2cii',
  'he-2023-hl-deferred-sc-q3ai', 'he-2023-hl-deferred-sc-q3aii', 'he-2023-hl-deferred-sc-q3aiii',
  'he-2023-hl-deferred-sc-q3bi', 'he-2023-hl-deferred-sc-q3bii', 'he-2023-hl-deferred-sc-q3ci',
  'he-2023-hl-deferred-sc-q3cii', 'he-2023-hl-deferred-sc-q4ai', 'he-2023-hl-deferred-sc-q4aii',
  'he-2023-hl-deferred-sc-q4aiii', 'he-2023-hl-deferred-sc-q4bi', 'he-2023-hl-deferred-sc-q4bii',
  'he-2023-hl-deferred-sc-q4ci', 'he-2023-hl-deferred-sc-q4cii',
]);
// 2026 adds 130 tasks. 2025 Higher adds 40 new task identities and corrects
// 29 existing ones, consolidating 42 legacy fragments onto seven complete tasks.
// Original 600 identity counts/hashes stay frozen, including explicit alias keys.
const japaneseLiteralIds = new Set(['higher', 'ordinary'].flatMap(level =>
  [...readFileSync(resolve(__dirname, `../components/MarkBank/cards/japanese/${level}.ts`), 'utf8').matchAll(/^ {4}id: "([^"]+)"/gm)].map(match => match[1])));
const japaneseAliasIds = Object.keys(japaneseAliases);
// 2024 Higher: 72 full tasks, 20 retained IDs, 52 additions and 44 original
// fragments explicitly aliased to seven complete pools; frozen 600 unchanged.
// 2024 Ordinary: 59 full tasks, 19 retained IDs, 40 additions, 40 fragment
// aliases across six complete tasks. No frozen original identity is removed.
// 2023 Higher: 67 whole tasks, 25 retained IDs, 42 additions and 43 original
// fragments resolving to seven independently source-reviewed whole tasks.
// 2023 Ordinary: 58 whole tasks, 17 retained IDs, 41 additions and 34
// original fragments resolving to five complete source-reviewed pools.
// 2022 Higher: 66 whole tasks, 24 retained IDs, 42 additions and 43
// original fragments bound to seven complete source-reviewed tasks.
// 2022 Ordinary: 58 whole tasks, 18 retained IDs, 40 additions and 41
// original fragments bound to six complete source-reviewed tasks.
// 2021 Higher: 58 whole tasks, 26 retained IDs, 32 additions and 43
// original fragments bound to seven complete source-reviewed pools.
// 2021 Ordinary: 57 whole tasks, 18 retained IDs, 39 additions and 39
// original fragments bound to six complete source-reviewed tasks.
// 2015 Ordinary adds all 51 independently censused tasks; all frozen identities and aliases remain unchanged.
// 2015 Higher adds all 60 independently censused tasks, including one unpriced confidence-review task; original 600 hashes and 391 aliases stay frozen.
// 2014 Higher/Ordinary add 57/52 independently censused whole tasks; no frozen identity or alias is changed.
// 2013 Higher adds all 40 independently censused tasks; frozen600 identities and391 aliases remain unchanged.
// 2013 Ordinary adds all 51 independently censused tasks; every original identity/hash and all391 aliases remain unchanged.
// 2012 Higher adds all 62 independently censused tasks; frozen600 identities/hashes and391 aliases stay fixed.
// 2011 Higher adds56 independently censused whole tasks; every frozen identity/hash and all391 aliases remain unchanged.
// 2010 Higher adds66 independently censused whole tasks; all600 original IDs/hashes and391 aliases remain frozen.
// 2010 Ordinary adds61 independently censused whole tasks; original600 identities/hashes and391 aliases stay frozen.
const japaneseAdditionIds = new Set([japanese2010OrdinaryCensus, japanese2010HigherCensus, japanese2011OrdinaryCensus, japanese2011HigherCensus, japanese2012OrdinaryCensus, japanese2012HigherCensus, japanese2013OrdinaryCensus, japanese2013HigherCensus, japanese2014OrdinaryCensus, japanese2014HigherCensus, japanese2015OrdinaryCensus, japanese2015HigherCensus, japanese2016OrdinaryCensus, japanese2016HigherCensus, japanese2017OrdinaryCensus, japanese2017HigherCensus, japanese2018OrdinaryCensus, japanese2018HigherCensus, japanese2019OrdinaryCensus, japanese2019HigherCensus, japanese2020HigherCensus, japanese2021OrdinaryCensus, japanese2021HigherCensus, japanese2022OrdinaryCensus, japanese2022HigherCensus, japanese2026HigherCensus, japanese2026OrdinaryCensus, japanese2025HigherCensus, japanese2025OrdinaryCensus, japanese2024HigherCensus, japanese2024OrdinaryCensus, japanese2023HigherCensus, japanese2023OrdinaryCensus].flatMap(census => census.tasks.map(task =>
  `ja-${census.year}-${census.level}-${task.key.filter(part => part !== null).join('-').toLowerCase()}`)).filter(id => !japaneseLiteralIds.has(id)));
const lcvpAdditionIds = new Set<string>([...LCVP_OLDER_ADDED_IDS, ...LCVP_2014_ADDED_IDS, ...LCVP_2015_ADDED_IDS, ...LCVP_2016_ADDED_IDS, ...LCVP_2017_ADDED_IDS, ...LCVP_2018_ADDED_IDS, ...LCVP_2019_ADDED_IDS, ...LCVP_2020_ADDED_IDS, ...LCVP_2021_ADDED_IDS, ...LCVP_2022_ADDED_IDS, ...LCVP_2023_ADDED_IDS, ...LCVP_2024_ADDED_IDS, ...LCVP_2025_ADDED_IDS, ...LCVP_2026_ADDED_IDS, ...LCVP_APPROVED_ADDED_IDS, ...LCVP_DEFERRED_ADDED_IDS, ...LCVP_BATCH4_ADDED_IDS, ...LCVP_BATCH5_ADDED_IDS, ...LCVP_BATCH6_ADDED_IDS]);
/* Review pack 1 prototypes (treatments lane, 18 Nov 2026), counted on top of
 * the frozen bank as the History essays are: Latin 2023 Higher Q2's four
 * unseen passages, carded with the translation panel, and the 21 asks of
 * Ancient Greek 2022 Ordinary, a paper the SEC published no marking scheme
 * for. Every card frozen before them keeps its id. */
const latinHigherAdditions = new Set([
  'lat-2023-hl-a-q1', 'lat-2023-hl-a-q3-i', 'lat-2023-hl-b-q3-i', 'lat-2023-hl-q4-ii',
  'lat-2023-hl-q4-iii', 'lat-2024-hl-a-q1', 'lat-2024-hl-a-q2-i', 'lat-2024-hl-a-q2-ii',
  'lat-2024-hl-a-q3-i', 'lat-2024-hl-b-q2-i', 'lat-2024-hl-b-q2-ii', 'lat-2024-hl-b-q3-i',
  'lat-2024-hl-q4-ii', 'lat-2024-hl-q4-iii', 'lat-2025-hl-a-q1', 'lat-2025-hl-a-q2-i',
  'lat-2025-hl-a-q2-ii', 'lat-2025-hl-a-q3-i', 'lat-2025-hl-b-q2-i', 'lat-2025-hl-b-q2-ii',
  'lat-2025-hl-b-q3-i', 'lat-2025-hl-q4-ii', 'lat-2025-hl-q4-iii', 'lat-2026-hl-a-q1',
  'lat-2026-hl-a-q2-i', 'lat-2026-hl-a-q2-ii', 'lat-2026-hl-a-q3-i', 'lat-2026-hl-a-q3-iia',
  'lat-2026-hl-a-q3-iib', 'lat-2026-hl-a-q3-iic', 'lat-2026-hl-a-q3-iid', 'lat-2026-hl-a-q3-iie',
  'lat-2026-hl-b-q1-i', 'lat-2026-hl-b-q1-ii', 'lat-2026-hl-b-q1-iii', 'lat-2026-hl-b-q1-iv',
  'lat-2026-hl-b-q1-ix', 'lat-2026-hl-b-q1-v', 'lat-2026-hl-b-q1-vi', 'lat-2026-hl-b-q1-vii',
  'lat-2026-hl-b-q1-viii', 'lat-2026-hl-b-q1-x', 'lat-2026-hl-b-q1-xi', 'lat-2026-hl-b-q1-xii',
  'lat-2026-hl-b-q2-i', 'lat-2026-hl-b-q2-ii', 'lat-2026-hl-b-q3-i', 'lat-2026-hl-b-q3-iia',
  'lat-2026-hl-b-q3-iib', 'lat-2026-hl-b-q3-iic', 'lat-2026-hl-b-q3-iid', 'lat-2026-hl-b-q3-iie',
  'lat-2026-hl-q4-ia', 'lat-2026-hl-q4-ib', 'lat-2026-hl-q4-ii', 'lat-2026-hl-q4-iii',
  'lat-2026-hl-q5-i', 'lat-2026-hl-q5-ii', 'lat-2026-hl-q5-iii', 'lat-2026-hl-q5-iv',
  'lat-2026-hl-q5-v', 'lat-2026-hl-q5-via-c',
]);
const treatmentAdditionIds = new Set([...LATIN_HIGHER.filter(card => card.year === 2023 && card.section === 'Q2'), ...AGREEK_ORDINARY.filter(card => card.year === 2022)]
  .filter(card => (card.kind === 'rubric' && card.rubric.system === 'translation')
    || ((card.kind === 'question' || card.kind === 'diagram') && card.noScheme === true))
  .map(card => card.id));
// Original2022 scheme separately prices scansion6 and metre4; old IDs remain.
const ancientGreekCompletionIds = new Set([
  ...AGREEK_HIGHER.slice(370), ...AGREEK_ORDINARY.slice(35),
].map(card => card.id));
const ancientGreekAuditAdditionIds = new Set(['agr-2022-hl-b-q3-ii-g-metre']);
// Keep the previous309 Higher and377 Ordinary identities frozen; pin all
// independently reviewed additions separately. Authorized content repairs retain IDs.
const classicalReviewedAdditionIds = new Set([
  'clas-2011-hl-t1ia', 'clas-2011-hl-t1ib', 'clas-2011-hl-t1iii', 'clas-2011-hl-t1iv',
  'clas-2011-hl-t1iia', 'clas-2011-hl-t1iib',
  'clas-2011-hl-t2i', 'clas-2011-hl-t2iia', 'clas-2011-hl-t2iib', 'clas-2011-hl-t2iiia',
  'clas-2011-hl-t2iiib', 'clas-2011-hl-t2iva', 'clas-2011-hl-t2ivb', 'clas-2011-hl-t3ia',
  'clas-2011-hl-t3ib', 'clas-2011-hl-t3iiia', 'clas-2011-hl-t3iiib', 'clas-2011-hl-t3iiic',
  'clas-2011-hl-t3iv', 'clas-2011-hl-t4ib', 'clas-2011-hl-t4iiib', 'clas-2011-hl-t5ib',
  'clas-2011-hl-t5iii', 'clas-2011-hl-t6ia', 'clas-2011-hl-t6ib', 'clas-2011-hl-t6iia',
  'clas-2011-hl-t9ia', 'clas-2011-hl-t9ib', 'clas-2011-hl-t9ic', 'clas-2011-hl-t9iiia',
  'clas-2011-hl-t9iiib', 'clas-2011-hl-t9iiic', 'clas-2011-hl-t9iva', 'clas-2011-hl-t9ivb',
  'clas-2023-ol-q1b', 'clas-2023-ol-q1d', 'clas-2023-ol-q4b', 'clas-2023-ol-q4d',
  'clas-2023-ol-q5b', 'clas-2023-ol-q7c', 'clas-2023-ol-q8b', 'clas-2023-ol-q8c',
  'clas-2023-ol-q9b', 'clas-2023-ol-q10b', 'clas-2023-ol-q15',
  'clas-2023-ol-q11ai', 'clas-2023-ol-q11aii',
  'clas-2023-ol-q11b', 'clas-2023-ol-q12', 'clas-2023-ol-q13', 'clas-2023-ol-q14', 'clas-2023-ol-q16',
  'clas-2023-hl-q11b',
  'clas-2023-hl-q12',
  'clas-2023-hl-q15',
  'clas-2024-ol-q10b-alexander',
  'clas-2024-ol-q10b-caesar',
  'clas-2024-hl-q11b',
  'clas-2024-hl-q12',
  'clas-2024-hl-q13',
  'clas-2024-hl-q15',
  'clas-2025-hl-q11b',
  'clas-2025-hl-q13',
  'clas-2025-hl-q14',
  'clas-2025-hl-q15',
  'clas-2025-hl-q16',
  'clas-2024-ol-q13',
  'clas-2026-hl-q11b',
  'clas-2026-hl-q12',
  'clas-2026-hl-q13',
  'clas-2026-hl-q14',
  'clas-2026-hl-q16',
  'clas-2023-hl-q13',
  'clas-2023-hl-q14',
  'clas-2023-hl-q16',
  'clas-2024-hl-q14',
  'clas-2024-hl-q16',
  'clas-2025-hl-q12',
  'clas-2026-hl-q15',
  // 2020 Higher and 2019 both levels: all 267 printed parts, reviewed against the papers.
  'clas-2020-hl-t1ia', 'clas-2020-hl-t1ib', 'clas-2020-hl-t1ic', 'clas-2020-hl-t1iia',
  'clas-2020-hl-t1iib', 'clas-2020-hl-t1iii', 'clas-2020-hl-t1iva', 'clas-2020-hl-t1ivb',
  'clas-2020-hl-t2ia', 'clas-2020-hl-t2ib', 'clas-2020-hl-t2ic', 'clas-2020-hl-t2iia',
  'clas-2020-hl-t2iib', 'clas-2020-hl-t2iic', 'clas-2020-hl-t2iiia', 'clas-2020-hl-t2iiib',
  'clas-2020-hl-t2iiic', 'clas-2020-hl-t2iv', 'clas-2020-hl-t3ia', 'clas-2020-hl-t3ib',
  'clas-2020-hl-t3ic', 'clas-2020-hl-t3ii', 'clas-2020-hl-t3iiia', 'clas-2020-hl-t3iiib',
  'clas-2020-hl-t3iva', 'clas-2020-hl-t3ivb', 'clas-2020-hl-t4ia', 'clas-2020-hl-t4ib',
  'clas-2020-hl-t4iia', 'clas-2020-hl-t4iib', 'clas-2020-hl-t4iiia', 'clas-2020-hl-t4iiib',
  'clas-2020-hl-t4iv', 'clas-2020-hl-t5ia', 'clas-2020-hl-t5ib', 'clas-2020-hl-t5ii',
  'clas-2020-hl-t5iiia', 'clas-2020-hl-t5iiib', 'clas-2020-hl-t5iv', 'clas-2020-hl-t6ia',
  'clas-2020-hl-t6ib', 'clas-2020-hl-t6ii', 'clas-2020-hl-t6iiia', 'clas-2020-hl-t6iiib',
  'clas-2020-hl-t6iv', 'clas-2020-hl-t7ia', 'clas-2020-hl-t7ib', 'clas-2020-hl-t7ii',
  'clas-2020-hl-t7iii', 'clas-2020-hl-t7iva', 'clas-2020-hl-t7ivb', 'clas-2020-hl-t8ia',
  'clas-2020-hl-t8ib', 'clas-2020-hl-t8ic', 'clas-2020-hl-t8iia', 'clas-2020-hl-t8iib',
  'clas-2020-hl-t8iic', 'clas-2020-hl-t8iiia', 'clas-2020-hl-t8iiib', 'clas-2020-hl-t8iiic',
  'clas-2020-hl-t8iiid', 'clas-2020-hl-t8iva', 'clas-2020-hl-t8ivb', 'clas-2020-hl-t8ivc',
  'clas-2020-hl-t8ivd', 'clas-2020-hl-t9ia', 'clas-2020-hl-t9ib', 'clas-2020-hl-t9ii',
  'clas-2020-hl-t9iiia', 'clas-2020-hl-t9iiib', 'clas-2020-hl-t9iiic', 'clas-2020-hl-t9iva',
  'clas-2020-hl-t9ivb', 'clas-2020-hl-t9ivc', 'clas-2020-hl-t10ia', 'clas-2020-hl-t10ib',
  'clas-2020-hl-t10ic', 'clas-2020-hl-t10iia', 'clas-2020-hl-t10iib', 'clas-2020-hl-t10iic',
  'clas-2020-hl-t10iid', 'clas-2020-hl-t10iiia', 'clas-2020-hl-t10iiib', 'clas-2020-hl-t10iiic',
  'clas-2020-hl-t10iva', 'clas-2020-hl-t10ivb', 'clas-2020-hl-t10ivc', 'clas-2019-hl-t1ia',
  'clas-2019-hl-t1ib', 'clas-2019-hl-t1iia', 'clas-2019-hl-t1iib', 'clas-2019-hl-t1iiia',
  'clas-2019-hl-t1iiib', 'clas-2019-hl-t1iiic', 'clas-2019-hl-t1iv', 'clas-2019-hl-t2ia',
  'clas-2019-hl-t2ib', 'clas-2019-hl-t2iia', 'clas-2019-hl-t2iib', 'clas-2019-hl-t2iic',
  'clas-2019-hl-t2iiia', 'clas-2019-hl-t2iiib', 'clas-2019-hl-t2iv', 'clas-2019-hl-t3ia',
  'clas-2019-hl-t3ib', 'clas-2019-hl-t3ii', 'clas-2019-hl-t3iii', 'clas-2019-hl-t3iva',
  'clas-2019-hl-t3ivb', 'clas-2019-hl-t4i', 'clas-2019-hl-t4iia', 'clas-2019-hl-t4iib',
  'clas-2019-hl-t4iii', 'clas-2019-hl-t4iv', 'clas-2019-hl-t5i', 'clas-2019-hl-t5ii',
  'clas-2019-hl-t5iiia', 'clas-2019-hl-t5iiib', 'clas-2019-hl-t5iva', 'clas-2019-hl-t5ivb',
  'clas-2019-hl-t6ia', 'clas-2019-hl-t6ib', 'clas-2019-hl-t6ii', 'clas-2019-hl-t6iiia',
  'clas-2019-hl-t6iiib', 'clas-2019-hl-t6iv', 'clas-2019-hl-t7ia', 'clas-2019-hl-t7ib',
  'clas-2019-hl-t7ii', 'clas-2019-hl-t7iiia', 'clas-2019-hl-t7iiib', 'clas-2019-hl-t7iiic',
  'clas-2019-hl-t7iva', 'clas-2019-hl-t7ivb', 'clas-2019-hl-t8ia', 'clas-2019-hl-t8ib',
  'clas-2019-hl-t8ic', 'clas-2019-hl-t8id', 'clas-2019-hl-t8iia', 'clas-2019-hl-t8iib',
  'clas-2019-hl-t8iic', 'clas-2019-hl-t8iid', 'clas-2019-hl-t8iiia', 'clas-2019-hl-t8iiib',
  'clas-2019-hl-t8iiic', 'clas-2019-hl-t8iiid', 'clas-2019-hl-t8iva', 'clas-2019-hl-t8ivb',
  'clas-2019-hl-t8ivc', 'clas-2019-hl-t8ivd', 'clas-2019-hl-t9ia', 'clas-2019-hl-t9ib',
  'clas-2019-hl-t9ic', 'clas-2019-hl-t9iia', 'clas-2019-hl-t9iib', 'clas-2019-hl-t9iiia',
  'clas-2019-hl-t9iiib', 'clas-2019-hl-t9iiic', 'clas-2019-hl-t9iva', 'clas-2019-hl-t9ivb',
  'clas-2019-hl-t10ia', 'clas-2019-hl-t10ib', 'clas-2019-hl-t10ic', 'clas-2019-hl-t10id',
  'clas-2019-hl-t10iia', 'clas-2019-hl-t10iib', 'clas-2019-hl-t10iic', 'clas-2019-hl-t10iiia',
  'clas-2019-hl-t10iiib', 'clas-2019-hl-t10iva', 'clas-2019-hl-t10ivb', 'clas-2019-hl-t10ivc',
  'clas-2019-ol-t1ia', 'clas-2019-ol-t1ib', 'clas-2019-ol-t1ic', 'clas-2019-ol-t1iia',
  'clas-2019-ol-t1iib', 'clas-2019-ol-t1iiia', 'clas-2019-ol-t1iiib', 'clas-2019-ol-t1iv',
  'clas-2019-ol-t2i', 'clas-2019-ol-t2iia', 'clas-2019-ol-t2iib', 'clas-2019-ol-t2iiia',
  'clas-2019-ol-t2iiib', 'clas-2019-ol-t2iva', 'clas-2019-ol-t2ivb', 'clas-2019-ol-t3ia',
  'clas-2019-ol-t3ib', 'clas-2019-ol-t3iia', 'clas-2019-ol-t3iib', 'clas-2019-ol-t3iiia',
  'clas-2019-ol-t3iiib', 'clas-2019-ol-t3iva', 'clas-2019-ol-t3ivb', 'clas-2019-ol-t4ia',
  'clas-2019-ol-t4ib', 'clas-2019-ol-t4ii', 'clas-2019-ol-t4iiia', 'clas-2019-ol-t4iiib',
  'clas-2019-ol-t4iva', 'clas-2019-ol-t4ivb', 'clas-2019-ol-t5ia', 'clas-2019-ol-t5ib',
  'clas-2019-ol-t5ic', 'clas-2019-ol-t5iia', 'clas-2019-ol-t5iib', 'clas-2019-ol-t5iic',
  'clas-2019-ol-t5iiia', 'clas-2019-ol-t5iiib', 'clas-2019-ol-t5iva', 'clas-2019-ol-t5ivb',
  'clas-2019-ol-t5ivc', 'clas-2019-ol-t6ia', 'clas-2019-ol-t6ib', 'clas-2019-ol-t6ic',
  'clas-2019-ol-t6iia', 'clas-2019-ol-t6iib', 'clas-2019-ol-t6iic', 'clas-2019-ol-t6iiia',
  'clas-2019-ol-t6iiib', 'clas-2019-ol-t6iva', 'clas-2019-ol-t6ivb', 'clas-2019-ol-t6ivc',
  'clas-2019-ol-t7ia', 'clas-2019-ol-t7ib', 'clas-2019-ol-t7iia', 'clas-2019-ol-t7iib',
  'clas-2019-ol-t7iiia', 'clas-2019-ol-t7iiib', 'clas-2019-ol-t7iva', 'clas-2019-ol-t7ivb',
  'clas-2019-ol-t8ia', 'clas-2019-ol-t8ib', 'clas-2019-ol-t8ic', 'clas-2019-ol-t8iia',
  'clas-2019-ol-t8iib', 'clas-2019-ol-t8iic', 'clas-2019-ol-t8iid', 'clas-2019-ol-t8iiia',
  'clas-2019-ol-t8iiib', 'clas-2019-ol-t8iiic', 'clas-2019-ol-t8iva', 'clas-2019-ol-t8ivb',
  'clas-2019-ol-t8ivc', 'clas-2019-ol-t9ia', 'clas-2019-ol-t9ib', 'clas-2019-ol-t9iia',
  'clas-2019-ol-t9iib', 'clas-2019-ol-t9iiia', 'clas-2019-ol-t9iiib', 'clas-2019-ol-t9iva',
  'clas-2019-ol-t9ivb', 'clas-2019-ol-t9ivc', 'clas-2019-ol-t10ia', 'clas-2019-ol-t10ib',
  'clas-2019-ol-t10ic', 'clas-2019-ol-t10iia', 'clas-2019-ol-t10iib', 'clas-2019-ol-t10iic',
  'clas-2019-ol-t10iid', 'clas-2019-ol-t10iiia', 'clas-2019-ol-t10iiib', 'clas-2019-ol-t10iva',
  'clas-2019-ol-t10ivb', 'clas-2019-ol-t10ivc', 'clas-2019-ol-t10ivd',
]);
const frozenIds = (name: string, cards: readonly { id: string }[]) => {
  const ids = cards.map(card => card.id);
  if (name.startsWith('classical-studies:')) return ids.filter(id => !classicalReviewedAdditionIds.has(id));
  if (name.startsWith('ancient-greek:')) return ids.filter(id =>
    !ancientGreekAuditAdditionIds.has(id) && !treatmentAdditionIds.has(id) && !ancientGreekCompletionIds.has(id));
  if (name === 'latin:higher') return ids.filter(id => !latinHigherAdditions.has(id) && !treatmentAdditionIds.has(id));
  if (name.startsWith('history:')) return ids.filter(id => !historyEssayIds.has(id));
  if (name === 'lcvp:common') return ids.filter(id => !lcvpAdditionIds.has(id));
  if (name.startsWith('russian:')) {
    const published = new Set(ids);
    return russianOriginalCardIds[name.endsWith(':higher') ? 'higher' : 'ordinary']
      .filter(id => published.has(id) || published.has(CARD_ID_ALIASES[id]));
  }
  if (name.startsWith('maths:')) {
    const published = new Set(ids);
    return mathsLaunchBaseline[name.endsWith(':higher') ? 'higher' : 'ordinary']
      .filter(id => published.has(id) || published.has(CARD_ID_ALIASES[id]));
  }
  if (name === 'technology:higher') {
    // The reviewed split of 2024 Higher B3(d) replaces its one old card with
    // two independently priced tasks. Keep the old progress identity in the
    // frozen set through its alias; the two child IDs are additions.
    const splitIds = new Set(['tech-2024-hl-b3d-i', 'tech-2024-hl-b3d-ii']);
    return [...ids.filter(id => !splitIds.has(id) && !isTechnologyAdded(id)), 'tech-2024-hl-b3d'];
  }
  if (name === 'technology:ordinary') return ids.filter(id => !isTechnologyAdded(id));
  if (name.startsWith('business:')) return ids.filter(id => !businessAdditionIds.has(id));
  if (name.startsWith('accounting:')) return ids.filter(id => !isAccountingDeferred(id));
  if (name.startsWith('applied-maths:')) return ids.filter(id => !isAppliedMathsDeferred(id));
  if (name.startsWith('dcg:')) return ids.filter(id => !isDcgAdded(id));
  if (name.startsWith('italian:')) return ids.filter(id => !isItalianAdded(id));
  if (name.startsWith('arabic:')) return ids.filter(id => !isArabicAdded(id));
  if (name.startsWith('home-economics:')) return [...ids.filter(id => !homeEconomicsAdditionIds.has(id)), ...homeEconomicsAliasIds.filter(id => id.includes(name.endsWith(':higher') ? '-hl-' : '-ol-'))];
  if (name.startsWith('economics:')) {
    const level = name.endsWith(':higher') ? '-hl-' : '-ol-';
    return [
      ...ids.filter(id => !economicsAdditionIds.has(id)),
      ...economicsAliasIds.filter(id => id.includes(level)),
    ];
  }
  if (name.startsWith('japanese:')) return [...ids.filter(id => !japaneseAdditionIds.has(id)), ...japaneseAliasIds.filter(id => id.includes(name.endsWith(':higher') ? '-hl-' : '-ol-'))];
  if (name.startsWith('french:')) return ids.filter(id => !frenchAdditionIds.has(id));
  if (name.startsWith('spanish:')) return ids.filter(id => !isSpanishAdded(id));
  if (name.startsWith('german:')) return ids.filter(id => !isGermanAdded(id));
  if (name.split(':')[0] in smallLanguageAdditions) return ids.filter(id => !smallLanguageAddedIds.has(id));
  if (name.startsWith('polish:')) return ids.filter(id => !isPolishAdded(id));
  if (name.startsWith('portuguese:')) return ids.filter(id => !isPortugueseAdded(id));
  if (name.startsWith('lithuanian:')) return ids.filter(id => !isLithuanianAdded(id));
  if (name.startsWith('engineering:')) return ids.filter(id => !engineeringAdditionIds.has(id));
  if (name.startsWith('biology:')) {
    const level = name.endsWith(':higher') ? '-hl-' : '-ol-';
    return [...ids.filter(id => !isBiologyAdded(id)), ...biologyAliasIds.filter(id => id.includes(level))];
  }
  if (name.startsWith('agricultural-science:')) {
    const level = name.endsWith(':higher') ? '-hl-' : '-ol-';
    return [...ids.filter(id => !agriAdditionIds.has(id)), ...agriAliasIds.filter(id => id.includes(level))];
  }
  if (name.startsWith('physics:')) {
    const level = name.endsWith(':higher') ? '-hl-' : '-ol-';
    return [...ids.filter(id => !isPhysicsAdded(id)), ...physicsAliasIds.filter(id => id.includes(level))];
  }
  if (name.startsWith('construction-studies:')) {
    const level = name.endsWith(':higher') ? '-hl-' : '-ol-';
    return [
      ...ids.filter(id => !constructionAdditionIds.has(id)),
      ...constructionAliasIds.filter(id => id.includes(level)),
    ];
  }
  if (name.startsWith('geography:')) {
    const level = name.endsWith(':higher') ? '-hl-' : '-ol-';
    return [
      ...ids.filter(id => !geographyAdditionIds.has(id)),
      ...geographyAliasedIds.filter(id => id.includes(level)),
    ];
  }
  if (name.startsWith('english:')) {
    const level = name.endsWith(':higher') ? '-hl-' : '-ol-';
    return [
      ...ids.filter(id => !englishAdditionIds.has(id)),
      ...englishAliasIds.filter(id => id.includes(level)),
    ];
  }
  if (name.startsWith('chemistry:')) {
    return chemistryFrozenView(cards, name.endsWith(':higher') ? 'hl' : 'ol').map(card => card.id);
  }
  const level = name.endsWith(':higher') ? '-hl-' : '-ol-';
  if (name.startsWith('art:')) {
    return [...ids.filter(id => !isArtAdded(id)), ...artAliasIds.filter(id => id.includes(level))];
  }
  if (name.startsWith('physical-education:')) {
    return [...ids.filter(id => peFrozen.has(id)), ...peAliasIds.filter(id => id.includes(level))];
  }
  return ids;
};
const liveFrozenCount = (name: string, cards: readonly { id: string }[]) =>
  name === 'lcvp:common' ? cards.filter(card => !lcvpAdditionIds.has(card.id)).length
    : name.startsWith('classical-studies:') ? cards.filter(card => !classicalReviewedAdditionIds.has(card.id)).length
    : name.startsWith('russian:') ? cards.filter(card => russianFrozen.has(card.id)).length
    : name.startsWith('maths:') ? cards.filter(card => mathsFrozen.has(card.id)).length
    : name.startsWith('japanese:') ? cards.filter(card => !japaneseAdditionIds.has(card.id)).length
    : name.startsWith('home-economics:') ? cards.filter(card => !homeEconomicsAdditionIds.has(card.id)).length
    : name.startsWith('economics:') ? cards.filter(card => !economicsAdditionIds.has(card.id)).length
    : name.startsWith('agricultural-science:') ? cards.filter(card => !agriAdditionIds.has(card.id)).length
    : name.startsWith('construction-studies:') ? cards.filter(card => !constructionAdditionIds.has(card.id)).length
    : name.startsWith('geography:') ? cards.filter(card => !geographyAdditionIds.has(card.id)).length
    : name.startsWith('english:') ? cards.filter(card => !englishAdditionIds.has(card.id)).length
    : name.startsWith('biology:') ? cards.filter(card => !isBiologyAdded(card.id)).length
    : name.startsWith('physics:') ? cards.filter(card => !isPhysicsAdded(card.id)).length
    : name.startsWith('chemistry:') ? cards.filter(card => !chemistryAdded.has(card.id)).length
    : cards.length;
const technologyAdditions = {
  higher: [TECHNOLOGY_HIGHER, 651, 'ce17746e8c42370352bcd6cbc13f9c8cf09b69c1f62e3f5e91144b243f964563'],
  ordinary: [TECHNOLOGY_ORDINARY, 600, '08bec3e9d34162f043903934b63c8ba8a91a25c57ebe1f76264e3c4b79054a9b'],
} as const;
const italianAdditions = {
  higher: [ITALIAN_HIGHER, 973, 'f120fad8b5c9e3f0aa1b0c5ecad3628a93b8b4f54be3e90ed8accf4f6fb07452'],
  ordinary: [ITALIAN_ORDINARY, 858, '4a2020f09110a27759f86c3ed29234e369a879fb0411a57ff67bd7f98dfd46ea'],
} as const;
const arabicAdditions = {
  higher: [ARABIC_HIGHER, 267, '8c4bd29e2ce8f5cbfd985ea8f33074ba0674f30c4687744fda69a3f4bbce6844'],
  ordinary: [ARABIC_ORDINARY, 233, '4424653afa094102c3032a520288f2d47456aa7f0b7ebe14fba3054d252be29a'],
} as const;
const dcgAdditions = {
  higher: [DCG_HIGHER, 460, 'f3f80dccc2dbf842c64db715d43b83169290d4cb7315d9eb2087ad8b29c0a4c1'],
  ordinary: [DCG_ORDINARY, 279, '3c74ae028f53f1678bd4ba6792c99a55c47f0e34116f4e99401a73d377d1a18a'],
} as const;
const peAdditions = {
  higher: [PE_HIGHER, 257, 'b66f69f293e90b2913862dbb646bc161bbff8eda4ea41ba78d88fbb66acd23bf'],
  ordinary: [PE_ORDINARY, 294, '097f2e5140a024bf28633d1aa17898f041acbdb6ab658a5afd65eb8ba5681ac2'],
} as const;

describe('Mark Bank card preservation', () => {
  it('pins all reviewed additions beside all686 previous Classical identities', () => {
    expect([...CLAS_HIGHER, ...CLAS_ORDINARY].filter(card => classicalReviewedAdditionIds.has(card.id)).map(card => card.id).sort())
      .toEqual([...classicalReviewedAdditionIds].sort());
    expect(CLAS_HIGHER).toHaveLength(539);
    expect(CLAS_ORDINARY).toHaveLength(493);
  });
  it('retains the exact reviewed LCVP union beside the original 314 identities', () => {
    const added = LCVP_COMMON.filter(card => lcvpAdditionIds.has(card.id));
    expect(added.map(card => card.id).sort()).toEqual([...lcvpAdditionIds].sort());
    expect(lcvpAdditionIds.size).toBe(591);
    expect(LCVP_COMMON).toHaveLength(905);
  });
  it('retains reviewed Russian additions beside the original frozen identities', () => {
    const additions = [...RUSSIAN_HIGHER, ...RUSSIAN_ORDINARY].filter(card => !russianFrozen.has(card.id));
    expect(additions.map(card => card.id).sort()).toEqual([...russianAdditionIds].sort());
  });
  it('retains the reviewed Home Economics additions beside the frozen set', () => {
    const added = [...HOME_EC_HIGHER, ...HOME_EC_ORDINARY].filter(card => homeEconomicsAdditionIds.has(card.id));
    expect(added.map(card => card.id).sort()).toEqual([...homeEconomicsAdditionIds].sort());
    expect(HOME_EC_HIGHER).toHaveLength(1026);
    expect(HOME_EC_ORDINARY).toHaveLength(927);
  });
  it.each(decks)('%s retains its complete stable card set', (name, cards, count, hash) => {
    const frozen = frozenIds(name, cards);
    expect(frozen.length, `${name}: card count changed`).toBe(count);
    expect(new Set(frozen).size, `${name}: duplicate frozen card IDs`).toBe(count);
    expect(new Set(cards.map((card) => card.id)).size, `${name}: duplicate card IDs`).toBe(cards.length);
    expect(idHash(frozen), `${name}: a card ID was removed or replaced`).toBe(hash);
  });

  it.each(Object.entries(technologyAdditions))('pins the Technology %s 2010-2019 additions beside the frozen set', (_, [cards, count, hash]) => {
    // Added sitting by sitting, each a card per printed ask the census reads
    // (reconcile.py technology): 2019 Higher 84, 2019 Ordinary 83, 2018 Higher 85
    // (83 cards: Q8 is a printed choice, one card for its three terms), 2018 Ordinary 82,
    // 2017 Higher 86, 2017 Ordinary 82 (79 cards: Q2, Q5 and Q8 print tariffs
    // that are not one term per roman, so each is one card), 2016 Higher 88
    // (87 cards: Q3's "(2+2+2)" over two romans is one card).
    const additions = cards.map(card => card.id).filter(isTechnologyAdded);
    expect(additions).toHaveLength(count);
    expect(additions.filter(id => id in CARD_ID_ALIASES)).toEqual([]);
    expect(idHash(additions)).toBe(hash);
  });

  it('pins the Engineering lane additions beside the frozen set', () => {
    // One line per sitting, as each lands (eng_residue/<sitting>.py says why
    // every card exists; rebuilt cards keep their ids and are not listed).
    //   2021 HL: +9 (554 -> 563); q2-d-ii, q3-b-iii, q5-b-i, q5-b-iii, q7-c-i rebuilt in place
    //   2021 OL: +18 (563 -> 581); q1-i, q3-d, q3-d-i, q3-d-ii, q7-a-i, q7-c-ii rebuilt in place
    //   2022 HL: +10 (581 -> 591); q3-b-i rebuilt in place
    //   2022 OL: +17 (591 -> 608; two more than its 15 open asks: Q3(d)'s OR branch carded per roman); q3-d, q3-d-i rebuilt in place
    //   2023 HL: +12 (608 -> 620); q3-b-i, q3-b-ii, q3-b-iii rebuilt in place
    //   2023 OL: +9 (620 -> 629); q2-c-ii, q3-d-i, q3-d-ii, q5-a-ii, q6-c-i, q7-b-i, q7-b-iv rebuilt in place
    //   2024 HL: +9 (629 -> 638); q7-a-iii, q9-b-ii rebuilt in place
    //   2024 OL: +16 (638 -> 654; Q6(c)(ii)/(iii)'s CNC branch carded apart, priced differently); q1-k, q2-b-iii, q2-c-ii, q3-a, q5-a-ii, q6-a, q6-b, q6-c-ii, q6-c-iii, q7-a-i, q7-b, q7-b-iv rebuilt in place
    //   2025 HL: +10 (654 -> 664; Q3(b)(i) and (ii) on one card, one graph answering both); q3-b-iii rebuilt in place
    //   2025 OL: +24 (664 -> 688); eng-2025-ol-q2-c-i stays withdrawn, its successor is q2-c-i-v2; q1-l, q2-c-ii, q3-a, q4-c-i, q4-c-iv, q5-a-i, q5-d, q6-c-i, q6-c-iii rebuilt in place
    //   2026 HL: +89 (688 -> 777; the sitting's first cards; Q6(c)'s robotic-arm branch carded apart, priced differently)
    //   2026 OL: +60 (777 -> 837; the sitting's first cards; Q7(c)'s PCB branch carded apart, priced differently)
    //   2020 HL: +78 (837 -> 915; the sitting's first cards; Q1 Section B (n)-(r) newly in the census; Q7(c)'s CNC branch carded apart, priced differently)
    //   2019 HL: +75 (915 -> 990)
    //   2019 OL: +53 (990 -> 1043)
    //   2018 HL: +76 (1043 -> 1119)
    //   2018 OL: +54 (1119 -> 1173)
    //   2017 HL: +76 (1173 -> 1249)
    //   2017 OL: +50 (1249 -> 1299)
    //   2016 HL: +73 (1299 -> 1372)
    //   2016 OL: +48 (1372 -> 1420)
    //   2015 HL: +66
    //   2015 OL: +49
    //   2014 HL: +70
    //   2014 OL: +46
    //   2013 HL: +72
    //   2013 OL: +46
    //   2012 HL: +72
    //   2012 OL: +45
    //   2011 HL: +70
    //   2011 OL: +46
    //   2010 HL: +69
    //   2010 OL: +42
    //   2022 HL deferred: +74
    //   2023 HL deferred: +82
    const live = new Set([...ENGINEERING_HIGHER, ...ENGINEERING_ORDINARY].map(card => card.id));
    for (const id of engineeringAdditionIds) expect(live.has(id), `missing Engineering addition ${id}`).toBe(true);
    expect(engineeringAdditionIds.size).toBe(ENGINEERING_ADDITIONS[0]);
    expect(idHash([...engineeringAdditionIds])).toBe(ENGINEERING_ADDITIONS[1]);
  });

  it('pins the History additions beside the frozen set', () => {
    // Re-pinned at every History sitting (lane batch 2): the counts and hashes
    // are the additions as shipped, so a regeneration that drops or renames
    // one fails here.
    const higher = HISTORY_HIGHER.map(card => card.id).filter(id => historyEssayIds.has(id));
    const ordinary = HISTORY_ORDINARY.map(card => card.id).filter(id => historyEssayIds.has(id));
    expect([higher.length, ordinary.length]).toEqual(HISTORY_ADDITIONS.counts);
    expect([idHash(higher), idHash(ordinary)]).toEqual(HISTORY_ADDITIONS.hashes);
    for (const id of [...higher, ...ordinary]) expect(id in CARD_ID_ALIASES, `${id}: addition reuses an alias key`).toBe(false);
  });

  it.each(Object.entries(italianAdditions))('pins the Italian %s additions beside the frozen set', (_, [cards, count, hash]) => {
    // Added sitting by sitting, newest first, one card per printed ask the
    // census reads (reconcile.py italian), a printed choice one card:
    // 2026 Higher 67 cards for its 71 asks (Section C Q1's five prompts, of
    // which a candidate answers three, are one card); 2026 Ordinary 64 for its
    // 70 (the matching task's eight items are two cards of four); 2025 Higher
    // 33 for the 37 asks its 33 live reading cards left out (listening 24,
    // writing 8 asks on 4 cards, essays 4, and A Q3(b) on its printed scale);
    // 2025 Ordinary 28 for the 28 its 34 live reading cards left out
    // (listening 24, writing 4); 2024 Higher 33 for the 37 its 35 live cards
    // left out (B2B Q1(a), 'Any two of the following' over a bare 5 marks, is
    // carded on its printed total); 2024 Ordinary 28 for the 34 its 35 live
    // cards left out (listening 24 - Dialogue 1 Q4, which the scheme reader
    // loses at a page foot, carded from the scheme's own line - and writing 4);
    // 2023 Higher 33 for the 37 its 34 live cards left out (listening 24,
    // writing 4 on 8 asks, essays 4, and A Q4(b), whose answers the scheme
    // prints as one line of slash-cut alternatives at two marks each); 2023
    // Ordinary 28 for the 28 its 36 live cards left out (listening 24 -
    // Dialogue 3 Q5 carded from the scheme's own line - and writing 4); 2022
    // Higher 33 for the 37 its 35 live cards left out (A Q5's 'Three of
    // (5+5+5+5)' carded on its printed total, both conflicting lines quoted);
    // 2022 Ordinary 28 for the 28 its 36 live cards left out (listening 24 -
    // Dialogue 3 Q1 carded from the scheme's own line - and writing 4); 2021
    // Higher 33 for the 37 its 35 live cards left out (A Q5 on its printed
    // total, its count and split disagreeing); 2021 Ordinary 28 for the 28
    // its 37 live cards left out (listening 24 and writing 4); 2020 Higher
    // added whole, 68 cards for its 68 asks (no live cards; its LB1 Q1 and LB3
    // Q1 trace through the split-only scheme form); 2019 Higher added whole,
    // 68 cards for its 68 asks; 2019 Ordinary added whole, 65 cards for its
    // 71 asks (the matching task's eight items are two cards of four); 2018
    // Higher added whole, 68 cards for its 68 asks; 2018 Ordinary added whole,
    // 63 cards for its 69 asks; 2017 Higher added whole, 68 cards for its 68
    // asks; 2017 Ordinary added whole, 65 cards for its 71 asks; 2016
    // Ordinary added whole, 68 cards for its 68 asks; 2016 Higher added whole,
    // 68 cards for its 68 asks; 2015 Higher added whole, 68 cards for its 68
    // asks; 2015 Ordinary added whole, 62 cards for its 62 asks; 2014 Higher
    // added whole, 68 cards for its 68 asks.
    const additions = cards.map(card => card.id).filter(isItalianAdded);
    expect(additions).toHaveLength(count);
    expect(additions.filter(id => id in CARD_ID_ALIASES)).toEqual([]);
    expect(idHash(additions)).toBe(hash);
  });

  it.each(Object.entries(arabicAdditions))('pins the Arabic %s additions beside the frozen set', (_, [cards, count, hash]) => {
    // Added sitting by sitting, newest first, one card per printed ask the census
    // reads (reconcile.py arabic), a printed choice one card: 2026 Higher added
    // whole, 37 cards for its 37 asks (the composition's six titles are one card);
    // 2026 Ordinary added whole, 37 cards for its 37 asks; 2025 Higher 12 cards for
    // the 12 grid asks its 25 live cards left out (Q5, Q6, Q7-9's nine alternatives, Q15);
    // 2025 Ordinary 12 cards for the 12 its 25 live cards left out; 2024 Higher 12 for
    // the 12 its 25 live cards left out; 2024 Ordinary adds its twelve recovered grid drafts;
    // 2023 Higher 12 for the 12 its 25 live cards left out (Q7(c) held, then named by a reviewed
    // repair), 2023 Ordinary 11 of its 12 (Q7(a) held: a glyph neither the font nor the corpus
    // names, in the Qur'an verse; since carded, the verse shown as print); 2022 Higher
    // 12 for the 12 its 25 live cards left out; 2022 Ordinary 11 of its 12 (Q6 held, then named by a
    // reviewed repair; Q7(a) held, the same unnamed-glyph reason, in the Qur'an verse; since carded,
    // the verse shown as print); 2021 Higher 12
    // for the 12 its 25 live cards left out. 2020 Higher, the first sitting of the older paper, added: 25 cards
    // for 25 of its 34 asks (Q7-Q9's six held, its scheme labels them by the 2019 numbering, "Seven" to
    // "Nine د"; five of them since carded by a pairing read from both, Q8(a) held for an unnamed glyph;
    // Q13(e) held, its scheme page prints an empty box for
    // the answer's last letter; Q10(b) prints no tariff the reader finds; Q14's parsing table does not
    // read). 2019 Higher added: 26 cards for 26 of its 34 asks (Q9(b) held, a 4-point speck welded to
    // its "6 marks"; Q10(b) no tariff; Q12's five held, its scheme prints two answers lettered (ب); Q14).
    // 2019 Ordinary added: 24 cards for 24 of its 34 asks (Q7 held for review, its quoted verse comes apart
    // in the text layer, since carded with the verse shown as print; Q10's five held, their choices differ only in ending vowels the text layer drops;
    // Q9(b)-(d) held, their scheme renames or recases a grid row; Q14's parsing table does not read).
    // 2018 Higher added: 29 cards for 29 of its 34 asks (Q6 held, its scheme prints "Communication and
    // Content" twice; Q7 and Q8 held, the Allah ligature unnamed in a list line; Q10(e) no tariff; Q14).
    // 2018 Ordinary added: 24 cards for 24 of its 34 asks (Q10's five held, their choices differ only in
    // ending vowels the text layer drops; Q9(b)-(d) and Q15 held, their grid does not read; Q14).
    // 2017 Higher added: 28 cards for 28 of its 34 asks, after the reader learnt the older papers' tags
    // (a hamza drawn as its own glyph, a lam-alif tagged "ل", a kashida tagged as a space) and their
    // "Page N of 12" footer (Q8 and Q9(a)-(c) held, the scheme's grid for them is not found; Q9(d) held,
    // a glyph no font or corpus names; Q14's parsing table does not give one mark per word).
    // 2017 Ordinary added: 17 cards for 17 of its 34 asks (Q7 held, a glyph no font or corpus names;
    // Q9(b)-(d) held, the scheme's grid for them is not found; Q10(b) and Q10(e) held, their three
    // choices differ only in ending vowels the text layer drops; Q11 held, the scheme's side note
    // reads as two more answers; Q12 held, the scheme prints each word and its reason on two lines;
    // Q14's parsing table does not give one mark per word).
    // The twelve Ordinary Q10 asks held for choices that differ only in their endings (2018 OL Q10,
    // 2019 OL Q10, 2017 OL Q10(b)/(e)) added on Alex's "Yes" of 8 Dec 2026 to showing them with a
    // picture of the printed line (ara_crops.CHOICE_LINES); their typed words leave the choices out.
    // The three Qur'an verses (2019 OL Q7, 2022 OL Q7(a), 2023 OL Q7(a)) added on Alex's ruling of
    // 8 Dec 2026, "Show the three arabic Qur'an verses as a picture of the printed paper": each card
    // shows the SEC's print of its question (ara_crops.PRINTED_QUESTIONS) in place of its words.
    const additions = cards.map(card => card.id).filter(isArabicAdded);
    expect(additions).toHaveLength(count);
    expect(additions.filter(id => id in CARD_ID_ALIASES)).toEqual([]);
    expect(idHash(additions)).toBe(hash);
  });

  it.each(Object.entries(dcgAdditions))('pins the DCG %s 2010-2018 and deferred additions beside the frozen set', (_, [cards, count, hash]) => {
    // Added sitting by sitting, each a card per priced unit of the scheme
    // against the census's printed asks (reconcile.py dcg): 2018 Higher 48
    // cards for its 39 asks (B-1(a), C-1(a) and C-5(a) are priced in named
    // groups, a card each), 2018 Ordinary 34 for its 30 (C-5 in six groups);
    // 2017 Higher 46 for its 36 (B-3(a) under three printed heads, C-1(a) in
    // four earthworks sections, C-5(a) in eight named groups); 2017 Ordinary
    // 33 for its 29 (C-5 in five named groups); 2016 Higher 43 for its 35
    // (C-1(a) in three earthworks pieces, C-5(a) in eight named groups);
    // 2016 Ordinary 32 for its 26 (A-2 in two printed heads, C-5 in six
    // named groups); 2015 Higher 45 for its 33 (B-1(a) under three printed
    // heads, B-2(c) two, C-1(a) four earthworks sections, C-5(a) eight);
    // 2015 Ordinary 35 for its 28 (A-3 under two heads, C-5 in seven);
    // 2014 Higher 47 for its 34 (B-2(b) under two heads, C-1(a) in five
    // earthworks pieces, C-5(a) in nine named groups); 2014 Ordinary 29 for
    // its 25 (A-4 under two heads, C-5 in four named groups); 2013 Higher 44
    // for its 37 (B-2(b) under two heads, C-1(a) in four earthworks pieces,
    // C-5(a) in nine named groups; C-1(a)(i)-(ii) one unit); 2013 Ordinary
    // 29 for its 24 (A-3 priced with no head, one card; C-5 in six groups);
    // 2012 Higher 42 for its 33 (A-3 priced with no head, one card; A-4 and
    // B-2(c) under printed heads, C-1(a) in four pieces, C-5(a) in eight);
    // 2012 Ordinary 29 for its 23 (A-4 priced with no head, one card; C-5 in
    // seven named groups); 2011 Higher 40 for its 34 (A-3 priced with no head,
    // one card; B-1(c) under three heads, C-1(a) in four pieces, C-5(a) in
    // six named groups); 2011 Ordinary 28 for its 23 (C-5 in six groups);
    // 2010 Higher 41 for its 31 (B-1(b) under three heads, C-1(a) in four
    // pieces, C-5(a) in seven named groups); 2010 Ordinary 30 for its 23
    // (B-1 under two heads, C-4(a) under two, C-5 in six named groups).
    // The deferred sittings, Higher only: 2022 32 cards for its 30 asks
    // (B-3 priced whole, one card for (a) and (b); C-5 in seven named groups);
    // 2023 32 for its 32 (C-1(a) in four earthworks pieces; C-4(a)(i)-(ii)
    // one unit, C-1(b)(i)-(iii) one unit).
    const additions = cards.map(card => card.id).filter(isDcgAdded);
    expect(additions).toHaveLength(count);
    expect(additions.filter(id => id in CARD_ID_ALIASES)).toEqual([]);
    expect(idHash(additions)).toBe(hash);
  });

  it.each(Object.entries(peAdditions))('pins the reviewed Physical Education %s additions beside the frozen set', (_, [cards, count, hash]) => {
    // 2026-10-12: 652 -> 551 additions (443/430 -> 382/390 cards). Each printed
    // choice is one card; the 101 per-option and per-pair route cards were
    // branch-only and are withdrawn rather than aliased.
    const additions = cards.map(card => card.id).filter(id => !peFrozen.has(id) && !isPeDeferred(id));
    expect(additions).toHaveLength(count);
    expect(additions.filter(id => peAliasIds.includes(id))).toEqual([]);
    expect(idHash(additions)).toBe(hash);
  });

  it('adds the Physical Education deferred sittings beside the pinned June additions', () => {
    const deferred = [...PE_HIGHER, ...PE_ORDINARY].filter(card => isPeDeferred(card.id));
    expect([deferred.filter(card => card.level === 'higher').length, deferred.filter(card => card.level === 'ordinary').length])
      .toEqual([PE_DEFERRED_ADDED.higher, PE_DEFERRED_ADDED.ordinary]);
    expect(deferred.every(card => card.questionRef.endsWith(' — Deferred sitting') && card.paperFileid === 'LC225ALP000EV-deferred')).toBe(true);
  });

  it('collapses each Art printed choice to one card and resolves every withdrawn ID', () => {
    const higher = new Map(ART_HIGHER.map(card => [card.id, card]));
    const ordinary = new Map(ART_ORDINARY.map(card => [card.id, card]));
    expect(artAliasIds).toHaveLength(68);
    for (const oldId of artAliasIds) {
      const canonical = CARD_ID_ALIASES[oldId];
      const deck = oldId.includes('-hl-') ? higher : ordinary;
      expect(higher.has(oldId) || ordinary.has(oldId), `${oldId} should be withdrawn`).toBe(false);
      expect(deck.has(canonical), `${oldId} -> ${canonical} must be live at the same level`).toBe(true);
      expect(canonical in CARD_ID_ALIASES, `${oldId} must resolve in one step`).toBe(false);
      expect(canonical.slice(0, 12), `${oldId} must stay in its year and level`).toBe(oldId.slice(0, 12));
    }
    const aliased = (level: string) => artAliasIds.filter(id => id.includes(level)).length;
    expect([aliased('-hl-'), aliased('-ol-')]).toEqual([20, 48]);
    expect(ART_HIGHER).toHaveLength(222 - aliased('-hl-') + artAdded('higher'));
    expect(ART_ORDINARY).toHaveLength(240 - aliased('-ol-') + artAdded('ordinary'));
  });

  it('adds the Applied Mathematics deferred sittings on top of the frozen decks', () => {
    const deferred = [...APPLIED_MATHS_HIGHER, ...APPLIED_MATHS_ORDINARY].filter(card => isAppliedMathsDeferred(card.id));
    expect([deferred.filter(card => card.level === 'higher').length, deferred.filter(card => card.level === 'ordinary').length])
      .toEqual([APPLIED_MATHS_DEFERRED_ADDED.higher, APPLIED_MATHS_DEFERRED_ADDED.ordinary]);
    expect(deferred.every(card => card.questionRef.endsWith(' — Deferred sitting') && card.paperFileid.endsWith('-deferred'))).toBe(true);
  });

  it('adds the Accounting deferred sittings on top of the frozen decks', () => {
    const deferred = [...ACCOUNTING_HIGHER, ...ACCOUNTING_ORDINARY].filter(card => isAccountingDeferred(card.id));
    expect([deferred.filter(card => card.level === 'higher').length, deferred.filter(card => card.level === 'ordinary').length])
      .toEqual([ACCOUNTING_DEFERRED_ADDED.higher, ACCOUNTING_DEFERRED_ADDED.ordinary]);
    expect(deferred.every(card => card.questionRef.endsWith(' — Deferred sitting') && card.paperFileid.endsWith('-deferred'))).toBe(true);
  });

  it('adds each further Art year on top of the frozen 2021–2025 identity', () => {
    // No added id was ever aliased or frozen; each is a new card for a printed task.
    const cards = [...ART_HIGHER, ...ART_ORDINARY];
    expect([cards.filter(card => isArtDeferred(card.id) && card.level === 'higher').length,
      cards.filter(card => isArtDeferred(card.id) && card.level === 'ordinary').length])
      .toEqual([ART_DEFERRED_ADDED.higher, ART_DEFERRED_ADDED.ordinary]);
    for (const [year, counts] of Object.entries(ART_ADDED)) {
      const added = cards.filter(card => card.year === Number(year) && !isArtDeferred(card.id));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
      expect(added.every(card => card.id.startsWith(`art-${year}-`))).toBe(true);
    }
    expect(artAliasIds.filter(isArtAdded)).toEqual([]);
    expect(cards.filter(card => !isArtAdded(card.id)).every(card => card.year >= 2021 && card.year <= 2025))
      .toBe(true);
  });

  it('adds each further German sitting on top of the frozen 2021-2025 identity', () => {
    const cards = [...GERMAN_HIGHER, ...GERMAN_ORDINARY];
    for (const [year, counts] of Object.entries(GERMAN_ADDED)) {
      const added = cards.filter(card => card.year === Number(year));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
      expect(added.every(card => card.id.startsWith(`de-${year}-`))).toBe(true);
    }
    for (const [year, counts] of Object.entries(GERMAN_ADDED_TO_FROZEN)) {
      const added = cards.filter(card => card.year === Number(year) && GERMAN_ADDED_TO_FROZEN_ID.test(card.id));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
    }
    for (const [year, counts] of Object.entries(GERMAN_DEFERRED)) {
      const added = cards.filter(card => card.year === Number(year) && GERMAN_DEFERRED_ID.test(card.id));
      expect(added.filter(card => card.level === 'higher'), `${year} deferred`).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), `${year} deferred`).toHaveLength(counts.ordinary);
      expect(added.every(card => card.questionRef.endsWith(' — Deferred sitting'))).toBe(true);
    }
    expect(cards.filter(card => !isGermanAdded(card.id)).every(card => card.year >= 2021 && card.year <= 2025))
      .toBe(true);
  });

  it('adds each further Polish sitting on top of the frozen 2021-2025 identity', () => {
    const cards = [...POLISH_HIGHER, ...POLISH_ORDINARY];
    for (const [year, counts] of Object.entries(POLISH_ADDED)) {
      const added = cards.filter(card => card.year === Number(year));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
      expect(added.every(card => card.id.startsWith(`pl-${year}-`))).toBe(true);
    }
    for (const [year, counts] of Object.entries(POLISH_ADDED_TO_FROZEN)) {
      const added = cards.filter(card => card.year === Number(year) && isPolishAdded(card.id));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
    }
    expect(cards.filter(card => !isPolishAdded(card.id)).every(card => card.year >= 2021 && card.year <= 2025))
      .toBe(true);
  });

  it('pins every card the small-languages lane adds, sitting by sitting', () => {
    // [subject, year, cards, sha256 of the sorted ids]. One row per sitting,
    // added in the commit that cards it; a row never changes once added.
    const SMALL_LANGUAGE_SITTINGS: Array<[string, number, number, string]> = [
      ['dutch', 2010, 13, '3a68196d10246f17ffe2c2693bf6398820bed450dc655cb515ad450ed31ecaef'],
      ['dutch', 2011, 13, '5a92235acf051a9e4f36c945f37769a69a8527ec10816712f3c39ae4a31b8524'],
      ['dutch', 2012, 13, '06b2559861d2da72d2e5ecc3d4bf65fe990a5a322ce09da458c8703f026a1402'],
      ['dutch', 2013, 13, 'a378638b30d1f6be020056854e8039fe3d14fbf407485e1eb422237e4345f987'],
      ['dutch', 2014, 13, '408f512f6afa78afc50d6ca21526f68acc9b2acdfcfc5ca355f1a14ed472b21a'],
      ['dutch', 2015, 13, '22c9d7a17c0c0053dd8b0efc4113235d51c5afea5d6148dea52fc2fd9108b2cb'],
      ['dutch', 2016, 13, '86342775d756ed3aa3853e3ab8031e85a55fa350abe324a3646e648966554a34'],
      ['dutch', 2017, 13, 'c793fc39cc9381a4dfad0c103535abafaf02c30277e55cc8dc4beeb35e17c190'],
      ['dutch', 2018, 13, '0757dbf969812da401e67bedfb41bd5400b6395de16feffc49320a53f45613cd'],
      ['dutch', 2019, 13, 'bdea504288d0524e7ceef6810591f728e8fc70cb9fc728095abfcf46f80affef'],
      ['dutch', 2020, 13, 'e333d7476c467ae58f3aec8edbe6f2517500e8e56377e3c984c6bb2c4bcbe050'],
      ['dutch', 2026, 13, '8d422d1df08c3f3ed6148b3968847c640148ab8eaa3ceba58091bb95575f1e4c'],
      ['dutch', 2021, 3, 'db001b028c6873d58554d410a85bff20ae222a1780d2ce52bfdae777b60066c1'],
      ['dutch', 2022, 3, '9396985d5841bd534a5648316b8abf7d545bebd735ed71c41f9d8b0bed21cc9d'],
      ['dutch', 2023, 7, 'ae0bf4986a45a2d9c988e595e3ecedf962ff9b0b6d5f2682fad9c74f553d5be1'],
      ['dutch', 2024, 5, 'ee49790d05585d81a93a01b480d71f872e910db7099f2f017a103974d4bdfcd2'],
      ['dutch', 2025, 3, 'c4631a98cf05cccc437075552640f2bfbe77a3878eabc45c2a4ecbc8b60c7c56'],
      ['romanian', 2010, 13, 'b388cedfdd59e269acfdb1a84469f59d9784ef19b1bac733ec88066561039322'],
      ['romanian', 2011, 13, 'd8bfba521906869e46792a3ca77b504684822d0dc142ab65ac115957871e5299'],
      ['romanian', 2012, 9, '0c957a48104e3bc625edbd087a8cdfd1f1479759433f214cb283c96a4ba34036'],
      ['romanian', 2014, 9, '22180f3a9dd576d09b3ff2b40060bf6292444139f74fb791aa88a69e325748e2'],
      ['romanian', 2016, 9, '86e3dc3638613ed4a4022a661ecfa5d6df98d83acdb40a056412facad4783854'],
      ['romanian', 2013, 9, 'f00de84d0599be29ea1a4c9aa5c333037ad9c71419366e1c19304dccca1580b3'],
      ['romanian', 2015, 9, '35d8156afacb48b2d0b1ac48e678f585d60c0478f9a1ebc59733a445de6a01e4'],
      ['romanian', 2017, 9, '0179a8a8fdd25b4aef2252aa5bb8a1f6381b6bd310fa16678bf03ddf702559c3'],
      ['romanian', 2018, 9, 'fdd90c79b9584893886511e60c989dc68a1f103ea70132c1ace6414d49d29e69'],
      ['romanian', 2019, 13, '28a8dcc3fadd7530aefcbdecdf03a6ee1e4d049e89dcf9b8bd80ef9839dc3746'],
      ['romanian', 2020, 9, '6c0fe26e2151364b80feb57a52cea48cb84234337e08de6d2337977661bd7749'],
      ['romanian', 2026, 13, '4bbeb67251b021c1fe80c19ba03ecb3c72bbb63cbdea80b4f595411b95476a25'],
      ['romanian', 2021, 2, '384ca0376d7ec379740b82017bbef065945a039f011e6010faeaafec012fc747'],
      ['romanian', 2022, 2, '0a42c13cefc4f3cbd2bed0a7a0a4ca9962b67052a28a03353922ad816d88e783'],
      ['romanian', 2023, 3, '670bc19087ba638f329e553a93cd29b51eb0bf8d78d6b1871ce0fd34740faa1f'],
      ['romanian', 2024, 3, 'ef4d720529b9e031b1002284203c34e28d40916e0d5fbbbc02284064bd1b6a2d'],
      ['romanian', 2025, 3, '7d5c07acaf944f948c9a19f86940a02dd414c1bb69add61e0a1480ad0e3cabab'],
      ['maltese', 2018, 10, '92a2ec8e7c757c140730d3c23482d00f3ed8baed96a350ba56be860c02e34c5a'],
      ['maltese', 2019, 8, '04dfe5fd23a28a583dd0d1f92a763d5d200d70d57ae73f8567e3d29d5848a3e7'],
      ['maltese', 2022, 12, '4d04a303b1502f9e31a68ed05e8fcf0f64c4505adc6a4701275c421848e989f9'],
      ['maltese', 2023, 6, 'bc2f7d0beaea922a15cbdc470ecf3de1b410e67bbaf16605695cbb64e9651c02'],
      ['maltese', 2024, 8, 'c26537548d009f342ab802d90797794fc028b4d499a74a2b15893d8a47183931'],
      ['maltese', 2025, 4, '1142c628c9dbe6d8aa2eaf9c60bd32131d8d47ee75a20128ffcb99b595f09250'],
      ['bulgarian', 2010, 4, '928b2ab4521f122c39eae9a3b20b1a91e61fef5306faa5ed287fe37b42034fef'],
      ['bulgarian', 2011, 8, '32d353de67a2ff47521b791ee843a8cf6b5cf7395f0e523156f5858b00f9d60e'],
      ['bulgarian', 2012, 3, 'fecd812b31b875670fcaf10ad8df30a69d9037b29ab8da2a014ec726693708b6'],
      ['bulgarian', 2013, 4, 'e8841e7f5948dd37bc38288d3b1c8b28c109a300ecc97fb874418d025db2ad61'],
      ['bulgarian', 2014, 3, 'e627329d9626be175f171546ad990142229f2104a0ea6f7c99aa61fd11420acd'],
      ['bulgarian', 2016, 3, 'e9068c626a05814366e33bf1ab695f415770b0630ffc91420faf3a89882a8e60'],
      ['bulgarian', 2017, 3, 'aee4f7c6082388db4f481f9b1275739af9682f7497583606eeca1f4dbb7e7ef7'],
      ['bulgarian', 2018, 3, 'f2317cf63f2ce399d96e83ffbc451d15f85c8f64b8397494be2a6a760c5e6939'],
      ['bulgarian', 2019, 3, 'c38b6d835156f95bcc7188ff5bb740f8ae0b5ad540d095de3ba29bc4415eb448'],
      ['bulgarian', 2020, 3, 'e3f912d521793f715edec27bdac7575b289642e5d7d01931d4fe848adf8aa35b'],
      ['bulgarian', 2021, 5, '1eb68c9dc267206bfa7f8e56101e37f1d6a99fa1b54127ce91749db87fecbde8'],
      ['bulgarian', 2022, 4, '433b991a07ef43009f95c2f6abf16bc7979de14953ce93f1b6a3f0e8edd96cc5'],
      ['bulgarian', 2023, 4, '87286bb431aa05d2639e572a2b566bdb5ccfd1f1b3850b92d805f9127f1e3189'],
      ['bulgarian', 2024, 3, 'beb8befbc95b807e73edf25d676eda54f6d1ffb646293cd185093c13a387ebb1'],
      ['bulgarian', 2025, 7, '679c5faf23c7dd127f1138a364d6aeb19186222dd14d406eeec8f09bf9c6810a'],
      ['bulgarian', 2026, 5, 'fe86a1edaccce3e76ec911e69086c435e3f38d02a38c3f62e0bca60f107a6e3b'],
      ['bulgarian', 2015, 13, '1ac76298c0ba6f4f9097839fad638e3dc4580d3307641e716bb734ace63e7906'],
      ['croatian', 2016, 3, 'b77a266fec23cfaf5aead152c6a4ad19a578bdf26a7f1a01b67c01c4523fb622'],
      ['croatian', 2017, 4, 'f7a6292ef7e7f9397c2a98b6be3ffcdec083d1f666e9525ad993963e6e5973a2'],
      ['croatian', 2018, 3, 'f1a69b6f5ef50dd22e3e0f6935a6c0e20a0215ae38096c2da637624d6a7bed36'],
      ['croatian', 2019, 3, '7bdeba9ff6a1338bedd9b6a4685f66b2595a80b3d9bd41fa3df05c909d5e3d03'],
      ['croatian', 2020, 4, '6bd6d235988c0c7bb2086e855e62aae195bffea4635885d6e418e5894ea94907'],
      ['croatian', 2021, 2, '20de920a7663db60725c735efec9968cf95ee9cc6a23690f35c17fc7e363f109'],
      ['croatian', 2022, 7, '1f42287f04c2eec4ef51c3c9cec80d1ff36ddf6a230f89763cab4eef39f8f9dc'],
      ['croatian', 2023, 9, '392e4c288eaee5f088672f89133bf7715c9b74c20aa5aa469b3341b18f811798'],
      ['croatian', 2024, 3, '6394abf732f5f9ec21814d4b12e1bf78824057740cc27504f40b8c5d8b29dcce'],
      ['croatian', 2025, 3, 'a9e21d41069f79e6c3a5c742f743fcd4aa563cf004ef0c2a76d30463156e681c'],
      ['croatian', 2026, 3, 'afe2d3b44ee6b2ba2420ffacf213435fa8b607195e6813191e0050610a4913e1'],
      ['czech', 2010, 8, '88198a288dc58acc3ff42e31bc47d2dd42e596ed497267eb1ba5673d1c847529'],
      ['czech', 2011, 8, '114c4458ed57928380b48bacbe25d683412b34cc0e811706ddb80d37bf44db4d'],
      ['czech', 2012, 8, '9119cea467ebdd7a9655e86bfb5142d7c8ba0f638a01ea81e5f159294da81e37'],
      ['czech', 2013, 8, '392e490b1a61d00a0f7e3acf0efe65d92ba43405dcd75383b3ecf1cb8c1125eb'],
      ['czech', 2014, 8, '0a4baec6ef96620bb66c6d9d93c113212cb6c50bac40a4f99c4616c16c58ecac'],
      ['czech', 2015, 9, '79756d749050e8025a2a77282a4b8c1573b2c40b9082910036cbe54801c367cf'],
      ['czech', 2016, 8, '7de738cea7451f519dd16e807e43b349deed54e7ef61a6a38c9ad32606afa167'],
      ['czech', 2017, 8, '05ad67c04c045c1402d1779e720c827c8689a1fa3ae63a06bdec81d274157263'],
      ['danish', 2010, 8, 'b6f0df3ef27f819184832b7928708e47d480ce272065031a50be665be031112f'],
      ['croatian', 2015, 4, '14f5846108a194e854fde43f418b3be587d7a38483bfc56c0bad064b0717aeaf'],
      ['czech', 2018, 8, '95d2036c691dcb66f8f8fbc2f98b10e770471fe0f083849c4a5ed05ff52a414c'],
      ['czech', 2019, 8, 'b733c7b5ea8723ac94980908c9a9c8c6a247dd26be0dad5109d02040fa589184'],
      ['czech', 2020, 8, '45a2859655f21a89b18d4e123cebcc5c54440e2dfbb4201627f537c4761c6ba3'],
      ['czech', 2021, 7, '4ac8b9fa777060a1e8dd1e2b681e1af90d01332a35c7ff47d7e10e8ab136dd9f'],
      ['czech', 2022, 7, '3f4d1c42d3c7b9a7cb69e6bbe31b14fceacbd0fb635f6a682c5295db1fc5b4bc'],
      ['czech', 2023, 8, '1b8232db3bd285d8503a2f7c686dc2e0b5478df8251b444ac259bb29b8103916'],
      ['czech', 2024, 8, '56a4e99d63ac6a5dd0c3046aec7b79b7e2a830516eb8b1d3cfcc04f687f9931f'],
      ['czech', 2025, 13, 'f77538174533cd3c1396760a0bcfcf15f52336992778b9aace6e3993f23ea633'],
      ['czech', 2026, 8, 'cb9b5c27bd7ca76bfe2f949d4051076d735c45abf26c8a5367e4797be3481ccb'],
      ['croatian', 2014, 3, 'f6e5c2ff697cb4c7139dc4320c9ad0237554c43403c0fad5799eded962ac1d0c'],
      ['danish', 2011, 2, '02682a4b94d40eeb313b9187a10a6d1ccb24a320559d49ab768dfbb685cd443a'],
      ['danish', 2012, 2, 'ad1a2d02a4dbc498b935f7da14aa6f1f6bc280d042e6f3e1c313849b06069b73'],
      ['danish', 2014, 3, 'ffcc8cab2a0285b033a7816c8c9e9213727b920a75e9d13773a9d1b1b4becbf0'],
      ['danish', 2015, 3, '19fd08d381cebb8dc61086fff9c2625207a7eff65064a0bfc13f745e65eda588'],
      ['danish', 2016, 2, '1dc9249791e19f5038bb497fc2e9bce620a394f07fdf251abc8e05e55452b160'],
      ['danish', 2017, 5, '133897b0881689ea35d33c75d1c5becb554c759f47833695b758f4e4876da163'],
      ['ukrainian', 2025, 3, 'a12b4f8731aa40a20cf367805fd511714a16a6a5a9af125b2e1d573c61fab3c4'],
      ['ukrainian', 2026, 3, 'ba5dbedd11ad95a80ea50a14517f6fd4cbd2d2a7b4e6e35c6eba27f844155cb1'],
      ['hungarian', 2010, 3, '7fa091ad965ba4753f958ec39506874ac58915ec14d3fd6b36de8c1a7fe61300'],
      ['danish', 2018, 6, '3fb422a3c0d91eda710f3b8744f1ab17bcd90f11bdf8d0c70506b2e46c540838'],
      ['danish', 2019, 3, '79721568db70f216174eeeb6ee804301e9a3c6dd61de7190245291c0e45646c1'],
      ['danish', 2022, 2, 'e2beee27088556185bdd8eea82db9ba90cbb0bb8e60ac68759e0bcf05ccdfed7'],
      ['danish', 2023, 2, '7ec7da4fdd7f50b30b5b72a98fc7cb1dda7df7bab12d84ae4735d665487a5426'],
      ['danish', 2024, 6, '87a1312bf18f2d5df87d94da3c5697b27958c6f31a651b9c1ac30db2a385ed36'],
      ['danish', 2025, 3, '21d08eabf580a47848f3f0cca76d539b8f0008343cfb2e9d5aa39d7783c6facb'],
      ['estonian', 2010, 4, '451765ede16a53fb2e0547bd9f7b76daaa3192cfa980eb6f1215e11978d8b043'],
      ['estonian', 2011, 3, '2b3d8b3de979508326a9f0b9be421b50f3445fecfae508a0231420de31818287'],
      ['estonian', 2012, 5, 'cf8816c6e01ce6d05ed443fa121bdd2d8e34434c10974f2ae4ab349fb6df9a99'],
      ['estonian', 2013, 2, 'ecb227d3e1ae8f73680a08ea7eb70bd77c71b2b302f5dbaf76bf9115df404ca7'],
      ['estonian', 2014, 3, '005df67de49b2014c4b361700bda13f4bc02e52ad1f4d9a973520cbd1f342183'],
      ['estonian', 2015, 3, '595dfa2ed38be4389a2ebf3e4bf9b17e7b6e1d48898eaa3ab7436dfb52aeb4c9'],
      ['estonian', 2016, 3, '649889cc7e472cf3a177341732315bf039eb882387bf6e1447e7b73f03c6a67b'],
      ['estonian', 2017, 3, '40eaa740846edce294bfe2c41f31d53e40bd4318c410d55eb7e68659c5f1f3ea'],
      ['estonian', 2018, 5, '1fd60df8e10b40715fd842d5717cb7fbe21dcc0df31b3b1f6f5f6fb0f21df220'],
      ['estonian', 2019, 4, 'f9956be791740a7206d72ab1e94713e34d675c348c5483a1f85166dff44790a1'],
      ['estonian', 2021, 3, '65ee6f5ea7c862d47ee4bce0eec5d4e3ffdc8edc752e4e89e221b80a10b85f60'],
      ['estonian', 2022, 4, '06df54d43e8bd0364805117b2110f040b9c773e46d69c2689c508f2787438caf'],
      ['estonian', 2023, 4, '9505643795e2a3a57c64ffabf9c06d5b12e1c99112f617603b86a093a1d603ff'],
      ['estonian', 2024, 9, 'dc3483c8e5fb586739efdf24a599e26e56b31fd38c9f7a503f89e1aae80f201e'],
      ['estonian', 2025, 10, '9c15eaa8f0b8a4a6e061f3ef7704d82590a196c67a417a22b287eff97151c8f3'],
      ['finnish', 2010, 13, 'f640c706471316d2256408afd91e20910e151b86611b8299f56574d1631146fe'],
      ['finnish', 2011, 3, '614719242f29ca4fccfa442ddc9a8f06e8d932ea448ce8248ae5039b7791738e'],
      ['finnish', 2012, 3, 'a8dc612592b1f3afcefe664341d7f0a13469559d7fba0e6ccf26d4c868850fef'],
      ['finnish', 2013, 3, '0e817bbd1e908ebe2656ccb3b687e39311cd512d63aa5f79fb8df008c0c069a5'],
      ['finnish', 2014, 7, 'dffcd2e7473677d0e3e480c62c6ee5acec7a40fb1c1d4fb30fd3ef58bfc7d5b6'],
      ['finnish', 2015, 5, '4236101dbfa1edd1d655038a72f62db963e2437e172a33008859980bd75baf92'],
      ['finnish', 2016, 3, '19c2a7fdaf694737d592657ff359eb419b903673b813ba3994eb7ada98817780'],
      ['finnish', 2018, 6, 'a71e8be2d69707c08322d3795ba61d4de97a3e834ed43f15a54ee3b9aab103a8'],
      ['finnish', 2019, 5, 'dfdfbebdaa8418e50cccfb19fc83f42d208a0bc17939ae6dc1d0e80b5dd4dfef'],
      ['finnish', 2022, 6, '8275f06c6a03b6f17faa008b1b4bd438d7d859c588f155cff83836f2fccbb5fe'],
      ['finnish', 2023, 13, '35e8972394f39a8a0c8a2ea407c37c0af0d51fe075f10066bc92c3bbe672e2cc'],
      ['finnish', 2024, 8, '0425b625f2ae73e0580f51779048b397223ad5289e949439a50fa3c2ae82544c'],
      ['finnish', 2025, 3, '4796ebcd01cf26f292a4bab2cfcf65a2bd9d39e5a7206b0f302b788a0b03165a'],
      ['hungarian', 2011, 4, '796ba06d2ed5e1274d48b669f15a8ac3d3591c138b2bdfc7e23e1986bf7fe136'],
      ['hungarian', 2012, 3, '923259d2f4945a2ede43034f15b27aaa1906b72d9c539ea14f7927d5ff72875c'],
      ['hungarian', 2013, 3, 'bf260646fa5055ff7a31a59b9b5ebee02ad75d4ff9fed0829946bb03a598d11c'],
      ['hungarian', 2014, 3, '7592f63a089ab37f82dd7ece37da24437a4283b1f41dbe676be425b28fb7fdcf'],
      ['hungarian', 2015, 3, 'f0af396c34a0b88181a239c3bf3a0c1362301ec435bf89ceb8d84c13cacf7553'],
      ['hungarian', 2016, 3, '6a2290df46a30ea5177486526e02ce3dd4728371f51f59e7c3809f7c9ad24eb9'],
      ['hungarian', 2017, 3, '8c389ac8db8ef27fd2ec8aa165e5b1cb85a058e6fffbcb349249a0f85472069d'],
      ['hungarian', 2018, 3, 'a0e2ff9ffc1f86ea1508a8d01f1f17dc547499af629f60b9fd1ff19217877e5b'],
      ['hungarian', 2019, 3, '2d2e144739e2759c57496bfd29617948177a01f20bda342c7ff1154004fbd393'],
      ['hungarian', 2020, 3, '896271d7cd3ecc547909b29bb659f800c60b29a5b678aa7cfce133e0db841c4e'],
      ['hungarian', 2021, 2, '69965980ea267d95a2f49dd44ab4e0811b5af9bb0d2d453dedf3aaff7ecac72b'],
      ['hungarian', 2022, 2, '08e65ce2432dd72fabad889abafa801fcbd24f97cc2547ea5babf5eb5d3b3452'],
      ['hungarian', 2023, 3, '853812aaf3e822facd97422bd871fa9f4aaba76ef17cb184bc01a519a15be644'],
      ['hungarian', 2024, 3, '07d88275a11f326edac9c3255bcb316999188be185e8b7b10ea939ab45eaa843'],
      ['hungarian', 2025, 4, '11ccaca66e737575b5a29705f787c190b7defb633ab85eb11f3464af15c791f0'],
      ['hungarian', 2026, 3, '3acbb2bd22721710cfa07e784bb40623c6b43e09a3b934bd257ef3916abcb1c5'],
      ['latvian', 2010, 8, '238a0b5ea37698e64abb9d86dc72e8de85a91beb24df500f4de4f3e17c06245f'],
      ['latvian', 2011, 8, '30559a22af97dffe4d5f8258d24bcf1bd881f0cf9f9b9ec4da821ab83af37ed1'],
      ['latvian', 2012, 8, '2e221c7a75f3af9824871d07674aaf4cf737fc7f05a172079223c214d4a329c1'],
      ['latvian', 2013, 8, '7cf5918c7bd54fda63219017b2253099a86991f37360153a2738ec654b9ad08e'],
      ['latvian', 2014, 8, '5e447137253b9b048119ff47ba50e4b84ca8833539e1c762601f3793775c5d6b'],
      ['latvian', 2015, 8, '3cb8f54e8adb5dcb0125874844dc3e3fa458190823a25c65b93e58a06f7aed65'],
      ['latvian', 2016, 8, '1fd3f3fa5ec32fa25d3fe49062358b03e1bdb104531293f68065ed75de90d95a'],
      ['latvian', 2017, 8, 'ba43e595bd841078c26c98691b4ec4c1d73c06955c95a541bdf418c85b5e9ce8'],
      ['latvian', 2018, 8, '111b060fa234584dd6a6261074e41cc42b7fa398302f7ac17dad0d682e042696'],
      ['latvian', 2019, 8, '3c0851b78a6e254943146bf41579b856e31dcc22d8e4bb0f9b064f204cd97285'],
      ['latvian', 2020, 9, '6f2f59da6f4065d636e903d0da330698129904848d8c79b36d5c7763cdee3c47'],
      ['latvian', 2021, 12, '3ed173ce190803357b8f4bddeb5a09fe6c59b6681b305064e27aa2c5ac0de421'],
      ['latvian', 2022, 7, '7cb90847c72f371ce47a5b87a7e2b0692eacee60a6ceca0783649bb597688768'],
      ['latvian', 2023, 9, '99fd1549fef08312493a3997b7cdc5741ce1ef49ca29a6172d5e7110d1593af9'],
      ['latvian', 2024, 9, '7b908d5d15d2a01eadc596b847527aa5adda4c1352eccd1606a87afbb397d32d'],
      ['latvian', 2025, 13, 'eb061f23bd972b0bbd71e88837a09712f2f1f48036a476e8721a4950f146f12c'],
      ['latvian', 2026, 8, '4f8b68667539ecd034a4695daa6e13ee252c3daaaba12359aa5bdf70067f45b2'],
      ['modern-greek', 2010, 3, '12f6bcc07387cb051cf5d2344dd1827e4a65f42372e65a06fce3093c705aae9c'],
      ['modern-greek', 2011, 3, '5b0addde91ba9278c435b9e086d6ba6cabc002fbe837205bf1c7aba356b97d18'],
      ['modern-greek', 2012, 3, 'f0017d1b12c43f80741c1b57476be8162d600b9edd4aa48d4c7191cbfbc14c8f'],
      ['modern-greek', 2013, 3, '7c702e0e66df3f580e90ba793c5390189cd7b4777d6f012c06edc28d3f911eeb'],
      ['modern-greek', 2014, 8, '576eb477fb1714473d2339f32c915d805072c3f8bdd52e3049151ca5795323e4'],
      ['modern-greek', 2015, 9, '3bcf23d3d4170d69cfe9b4ddff5babcf9228239aff53bcbf499a569a4d82e7b5'],
      ['modern-greek', 2016, 9, '6624fa2010d4d0c88fa51a26dfcea4b9169929b1e41307b95f369924dfdc00ab'],
      ['modern-greek', 2017, 3, '01a9d52af0c07238fc28fc799293edd9aa9a701d8ca62fc6c902fc9d6fb95ed8'],
      ['modern-greek', 2018, 3, '4d9bab95b9c5ddd84708e8f5e35948d0e548125d2c6f551e93a7037a182186d1'],
      ['modern-greek', 2019, 3, '4c0c557afcb98adebe8beea4343e6356a20ad5ca0eb5dc128a27ce1531a9d212'],
      ['modern-greek', 2021, 2, 'ec8166cc4dd00df0c628f9fd3915ba177bbace61290ace30d79aa390428d72ca'],
      ['modern-greek', 2022, 2, '57ddae59828392e482616d18acb7b8546e5261d12f82bd047b415d3cbfaeb0ee'],
      ['modern-greek', 2023, 3, 'c841560506f3967f6a339f5d1081dac24e423c143a2abf4c7b717efd8f914dce'],
      ['modern-greek', 2024, 3, 'fae556a2171ab244985819a42767e28daae1681ca4d91b28a1686ffcae47f8db'],
      ['modern-greek', 2025, 3, 'ea22dbf075441da3f9bc47c425bf4918c9a76bb598ceb294c0c6be735a3b2723'],
      ['modern-greek', 2026, 3, '8899772976a49ae3f4b677b5d94aa3e6917ea587cee9a4edd2fb7854d861cf90'],
      ['slovakian', 2010, 3, '442fa52adbcf98baa7ba3933bea7922844272d4edb8b7f236ad793ac67c33205'],
      ['slovakian', 2011, 3, '8adb0af10c7f1847c7bde614b16fbfe408afcbb29b8992373b72cb147d9f8b5e'],
      ['slovakian', 2012, 3, '503d1b08c17916756ef66597541446171cd4dcd1d834da0c519595a20d01e093'],
      ['slovakian', 2013, 4, 'abb4fe35a343ab6667582aa7437a202c919d57641d37bdca5af66ea0c08e96de'],
      ['slovakian', 2014, 3, '36fb2b9de523bf0fb697e7189b38ccc5a9e9db678e59d766f0ee92253923b7de'],
      ['slovakian', 2015, 3, '01f250053cf73ac05f6d9a577e0bf4093c7b171799790d0fa5f00f0ef05aa0bc'],
      ['slovakian', 2016, 3, '510e28c1547d5e12d3b7a16d211c2b7962c0eb3e1c386007e09e8208b480d88e'],
      ['slovakian', 2017, 4, '5f5d0dfda6d7034930f434c2ac930ffc4bc359478beb7d7a83204b3449036760'],
      ['slovakian', 2018, 8, 'ef7de7e4db92111d5ab5e6f845b2589dea882bc27eadca7243a8d2c718f75532'],
      ['slovakian', 2019, 8, '7cfce4ae38f858850914d50fec2ea7e8f858ce8fb2241ab71de21412ee42598e'],
      ['slovakian', 2021, 2, 'df90159d49cbb633bdcfb9b3c9bd1d726cdae5282f87b9b7bb69719cf6f8b059'],
      ['slovakian', 2022, 2, '99885279ab236ee57e136fcc23749140aa1a5b413286576542e774d22b827026'],
      ['slovakian', 2023, 7, 'b549c57382b7b66990b18241ae3ac665769613515ee0c04bbc1d9a44d1922501'],
      ['slovakian', 2024, 7, '5a058034b357e163f87a9e8ec1d8f747e6450a3871a87936e63b5d144b94ae43'],
      ['slovakian', 2025, 3, '9e2396154ee0cb21c62fa128861d495d1755528a98f79be3fea24d145da4330e'],
      ['slovakian', 2026, 3, '4536d3ef5cdb1ba4fcf17fc241f1d9c72ad2fad81fd284a06be30ca7809a6d07'],
      ['slovenian', 2018, 4, '3850be5d7cd3b0120ef3e7c4a018a04edbeb487a227c89a5065285d3f58a85b9'],
      ['slovenian', 2019, 13, 'bbd5c2f7033d9c23a06eebf593a805f234e406090ee2d9f37df412cbf6b697ce'],
      ['slovenian', 2022, 12, '65398d6342fa94d31cd199bebdf5cc2d48a89a3745f8260b0e8a386fad56b4bb'],
      ['slovenian', 2023, 4, '8bf039c0c66946e1568e8a7ecd42da9673741809726e044c2c01af7e27c478e8'],
      ['slovenian', 2024, 4, 'b0e55764c0de4c8c11ee5d52269d15b3a01c3f94afe3435cdee1e0abf69d7b3e'],
      ['swedish', 2010, 9, '9b360561ace66d02cf9567ec5c1d1d80cb905487ece7795e5652a2d45ca0c68c'],
      ['swedish', 2011, 4, '2300e507514868ac6c7229cf2bfcd9a5956e600aeb2af3a7307a734568c6c132'],
      ['swedish', 2012, 3, '900f33f2cf77caf48b5be965850bb46b95d92f77c67c44882df61330e2186e74'],
      ['swedish', 2013, 8, 'c423e6e423e7cbdf16670838b4d719bddf9bc42d5d73478e681c8c3199440808'],
      ['swedish', 2014, 3, '4917063c6d50cadac07ea4192afc471f1e8689ac83ec20abde3ed8f07f0ef768'],
      ['swedish', 2015, 3, 'a87ad3de436ea2377e996160a7115c970e56d28293e9cf91610a5ff7949c6f22'],
      ['swedish', 2016, 10, '559f67456e5c4d7db3cbe0bb413d537faef8542ecc349e6e945d5ac083cf02fe'],
      ['swedish', 2017, 3, 'a14cf9b1e8d72bd0d474b539cd28aa465d89e9a02586e13fe6bcaf8c907fdf75'],
      ['swedish', 2018, 8, 'e4e2e59eddf4bfb9c172fec86d398329dd7d33e5b594b1c74f0f702e88ca9890'],
      ['swedish', 2019, 3, 'dfabebd7e282a53156b7da399a89342eaf39b3208f6cf41b128a0eadd264b5e0'],
      ['swedish', 2021, 2, 'c2b4ec1b2b8500683ce7b7458598ee1c44d505415c5499dddc8977798f1c8486'],
      ['swedish', 2022, 2, 'c8e35718f81e94fcd491db2d5e44ad01de8f49e48fbf5d339b735ec8e5b18b19'],
      ['swedish', 2023, 3, '2a9353b799fd7266f9ee5cda860355c9193b58dd2d163a3648da3c4497617e1b'],
      ['swedish', 2024, 3, 'b5625450f4b23333800613b588c811cc54066c587ef5b279e67b759d5566c6ae'],
      ['swedish', 2025, 3, '5fa6fbf2834a20fab08938443ff644edc7aacf3f91b540f2aa6413c7ff80a857'],
      ['swedish', 2026, 3, '2843fd18dbb15558707e742c43599f72e36659287d8e4276294b3cd24d33f96e'],
    ];
    const listed = Object.entries(smallLanguageAdditions)
      .flatMap(([subject, bySitting]) => Object.keys(bySitting).map(year => `${subject} ${year}`)).sort();
    expect(listed).toEqual(SMALL_LANGUAGE_SITTINGS.map(([subject, year]) => `${subject} ${year}`).sort());
    // Maltese is outside `decks` (never pinned before this lane; adding it there would move the bank's
    // frozen totals): its 29 cards live on 2026-11-20 are pinned here instead, and held apart the same way.
    const MALTESE_FROZEN: [number, string] = [29, '2c2e7c672b90c7a3edf05caaeeb789d39b21a59c61d9036a1fb8dad24ed22477'];
    const malteseFrozen = MALTESE_HIGHER.map(card => card.id).filter(id => !smallLanguageAddedIds.has(id));
    expect([malteseFrozen.length, idHash(malteseFrozen)]).toEqual(MALTESE_FROZEN);
    const deckIds = (subject: string) => new Set([
      ...decks.filter(([name]) => name.split(':')[0] === subject).flatMap(([, cards]) => cards.map(card => card.id)),
      ...(subject === 'maltese' ? MALTESE_HIGHER.map(card => card.id) : []),
    ]);
    for (const [subject, year, count, hash] of SMALL_LANGUAGE_SITTINGS) {
      const ids = smallLanguageAdditions[subject][String(year)];
      expect(ids, `${subject} ${year}`).toHaveLength(count);
      expect(idHash(ids), `${subject} ${year}`).toBe(hash);
      const live = deckIds(subject);
      for (const id of ids) {
        expect(live.has(id), `${id}: not in the ${subject} deck`).toBe(true);
        expect(id in CARD_ID_ALIASES, `${id}: addition reuses an alias key`).toBe(false);
        expect(id.includes(`-${year}-`), `${id}: filed under ${year}`).toBe(true);
      }
    }
  });

  it('adds each further Portuguese sitting on top of the frozen 2021-2025 identity', () => {
    const cards = [...PORTUGUESE_HIGHER, ...PORTUGUESE_ORDINARY];
    for (const [year, counts] of Object.entries(PORTUGUESE_ADDED)) {
      const added = cards.filter(card => card.year === Number(year));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
      expect(added.every(card => card.id.startsWith(`por-${year}-`))).toBe(true);
    }
    for (const [year, counts] of Object.entries(PORTUGUESE_ADDED_TO_FROZEN)) {
      const added = cards.filter(card => card.year === Number(year) && isPortugueseAdded(card.id));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
    }
    expect(cards.filter(card => !isPortugueseAdded(card.id)).every(card => card.year >= 2021 && card.year <= 2025))
      .toBe(true);
  });

  it('adds Lithuanian listening, reading and written cards on top of the frozen 306 cards', () => {
    const cards = [...LITHUANIAN_HIGHER, ...LITHUANIAN_ORDINARY];
    for (const [year, counts] of Object.entries(LITHUANIAN_ADDED_TO_FROZEN)) {
      const added = cards.filter(card => card.year === Number(year) && isLithuanianAdded(card.id));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
    }
    expect(cards.filter(card => !isLithuanianAdded(card.id))).toHaveLength(306);
  });

  /* A German card's conceptId is its level-independent identity, the key a
   * student's progress is carried on between Higher and Ordinary
   * (types/markBank.ts: it "cannot be retrofitted"), so it is held like the
   * card id. It is derived from the question text, and reading a question more
   * fully (2010-2026 Higher grammar, "BEISPIEL: <sentence>") would move it;
   * de_all.py keeps every shipped card on the conceptId frozen in
   * german-concept-ids.json, and this holds the deck to that file and the file
   * to its own hash, so neither can be refreshed to hide a move. */
  it('keeps every shipped German card on the conceptId it shipped with', () => {
    const pinned = JSON.parse(readFileSync(resolve(__dirname, '../scripts/markbank/authoring/german-concept-ids.json'),
      'utf8')) as Record<string, string>;
    const lines = Object.keys(pinned).sort().map(id => `${id}\t${pinned[id]}\n`).join('');
    expect(Object.keys(pinned)).toHaveLength(1776);
    expect(createHash('sha256').update(lines).digest('hex'))
      .toBe('6ea73b04aee241ee522f86aeb5d287ef7d3dbe7cf5264b271d417d56c9445bb2');
    const deck = new Map([...GERMAN_HIGHER, ...GERMAN_ORDINARY].map(card => [card.id, card.conceptId]));
    const moved = Object.entries(pinned)
      .filter(([id, conceptId]) => deck.get(id) !== conceptId)
      .map(([id, conceptId]) => `${id}: ${conceptId} -> ${deck.get(id) ?? '(gone)'}`);
    expect(moved).toEqual([]);
  });

  it('adds each further Spanish sitting on top of the frozen 2021-2025 identity', () => {
    const cards = [...SPANISH_HIGHER, ...SPANISH_ORDINARY];
    for (const [year, counts] of Object.entries(SPANISH_ADDED)) {
      const added = cards.filter(card => card.year === Number(year));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
      expect(added.every(card => card.id.startsWith(`es-${year}-`))).toBe(true);
    }
    for (const [year, counts] of Object.entries(SPANISH_ADDED_TO_FROZEN)) {
      const added = cards.filter(card => card.year === Number(year) && SPANISH_ADDED_TO_FROZEN_ID.test(card.id));
      expect(added.filter(card => card.level === 'higher'), year).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), year).toHaveLength(counts.ordinary);
    }
    for (const [year, counts] of Object.entries(SPANISH_DEFERRED)) {
      const added = cards.filter(card => card.year === Number(year) && SPANISH_DEFERRED_ID.test(card.id));
      expect(added.filter(card => card.level === 'higher'), `${year} deferred`).toHaveLength(counts.higher);
      expect(added.filter(card => card.level === 'ordinary'), `${year} deferred`).toHaveLength(counts.ordinary);
      expect(added.every(card => card.questionRef.endsWith(' — Deferred sitting'))).toBe(true);
    }
    expect(cards.filter(card => !isSpanishAdded(card.id)).every(card => card.year >= 2021 && card.year <= 2025))
      .toBe(true);
  });

  it('pins the Ancient Greek cards for the remaining 350 printed parts', () => {
    expect(ancientGreekCompletionIds.size).toBe(348);
    expect(idHash([...ancientGreekCompletionIds])).toBe('41391fa2086672a83d7594886e16c0453968fb8901e488ad5d9b0e48bf32338b');
  });

  it('pins the review pack 1 prototypes beside the frozen set', () => {
    expect(LATIN_HIGHER.filter(card => latinHigherAdditions.has(card.id)).map(card => card.id).sort())
      .toEqual([...latinHigherAdditions].sort());
    expect([...treatmentAdditionIds].sort()).toEqual([
      'agr-2022-ol-a-q1', 'agr-2022-ol-b-q1', 'agr-2022-ol-c-q1', 'agr-2022-ol-d-q1', 'agr-2022-ol-q2-i',
      'agr-2022-ol-q2-ii-a', 'agr-2022-ol-q2-ii-b', 'agr-2022-ol-q2-ii-c', 'agr-2022-ol-q2-ii-d', 'agr-2022-ol-q2-ii-e',
      'agr-2022-ol-q2-ii-f', 'agr-2022-ol-q2-ii-g', 'agr-2022-ol-q2-ii-h', 'agr-2022-ol-q3-i', 'agr-2022-ol-q3-ii',
      'agr-2022-ol-q3-iii', 'agr-2022-ol-q3-iv', 'agr-2022-ol-q3-v', 'agr-2022-ol-q3-vi', 'agr-2022-ol-q3-vii',
      'agr-2022-ol-q3-viii',
      'lat-2023-hl-a-q2-i', 'lat-2023-hl-a-q2-ii', 'lat-2023-hl-b-q2-i', 'lat-2023-hl-b-q2-ii',
    ]);
    expect([...treatmentAdditionIds].filter(id => id in CARD_ID_ALIASES)).toEqual([]);
  });

  it('pins the Music 2025 Higher prototype (review pack 1), a deck of its own', () => {
    // 46 cards for 53 printed asks: 42 listening, Composing Section A's three,
    // and one Listening elective card for its five asks (one shared band).
    // Composing Section B's three asks were carded later by the music lane,
    // on the counted grid line (MUSIC_LANE_SITTINGS below).
    const prototype = MUSIC_HIGHER.filter(card => card.year === 2025 && card.section !== 'B' && !card.id.includes('-deferred-'));
    expect(prototype).toHaveLength(46);
    expect(idHash(prototype.map(card => card.id))).toBe('2d7a41260efd6dc6e9c91822e02da297e675a9eba782445057e9c868d2dd46b2');
  });

  it('pins every card the music lane adds, sitting by sitting', () => {
    // [sitting, cards, sha256 of the sorted ids]. One row per sitting, added
    // in the commit that cards it. The deferred rows gain their 87 held listening
    // cards on 14 December 2026 after the recordings were verified and hosted;
    // every previously shipped id remains unchanged.
    const MUSIC_LANE_SITTINGS: Array<[string, number, string]> = [
      ['2025 higher', 3, 'eba1c9deac3a34ae8b9e609a168791b0d6112c4ba1db6eddda4d57516dcc0c2c'],
      ['2026 higher', 56, '7456dcb567921ed8a24c698bb99a461e7ced4159f874a83abef3f3d0df302fe2'],
      ['2026 ordinary', 48, 'a5afbcf10d02d25dd699036a151444daafb5de89e16958c5ed1d54c5a9dfa47a'],
      ['2025 ordinary', 45, '9e48dccaa817e4794a5d66be0fe64437eee127158bc9e8d728c77d07a4902cfa'],
      ['2024 higher', 41, 'ae7bcd811086917d0b01d58c13f230471592207e378e7800eccd8c86df819c13'],
      ['2023 higher', 46, '7a00f4ada5a057a1155666911d6a7790156544c2de115193ad745f8ba79a87bd'],
      ['2023 ordinary', 49, '7e98423ac2396a730531a5d062928ff20e1bc3a0c6a5c33ed9ebe9476af6af46'],
      ['2022 higher', 46, '02c9d681ec7687bbdfe6e87644143135e124436b596846592fed8fcf8e67728c'],
      ['2022 ordinary', 50, '4f11e42020c66984a50bbcfe73489369ba4b962700bb361ab8abc66e7abf2586'],
      ['2024 ordinary', 43, '071715cc041aacb54332c2fedf874795febb2ade6355650894c0beb348123cb6'],
      ['2021 higher', 49, 'ea13cfed03b3ea396d8733eabc4cfae72b1e5808dfa57cf98206964a83a60a48'],
      ['2021 ordinary', 58, '1c980af7d2f21f596c29c06f60cd59109beae576545254494c50999316d112ca'],
      ['2020 higher', 52, 'a2677fa649697b54889ea70b4452da79cef0574f41b5295411cbf87da250a9f1'],
      ['2019 higher', 55, '55322e758ec8eac8c39649a6ffb68cf7a98f0176049c727b9fdca67f7e87a743'],
      ['2019 ordinary', 52, '2ba9229ada814758708ed18ca2194860412ebfbd04596c2d6d2129c60620f41e'],
      ['2018 higher', 50, 'eba4e6f785f08467ea6ffa3662cade25d707d3655dd9199c3e798be7e4376e39'],
      ['2018 ordinary', 46, 'd0fd57d9c51117f8eec807dc680f679d559a714ebef18993fd18056e10d1a2f5'],
      ['2017 higher', 57, '044683a1337881c65289d788ce076d63f4c6f30622f46eaedb87bf895aaa20d5'],
      ['2017 ordinary', 52, '786f96da46a3ebed10203b54c31c4a968817ca9b38b5e89d32317046a03ef731'],
      ['2016 higher', 54, '10af64b857b24fdab3c24b64b85a504920d10037c792ea56c782044fa29b504d'],
      ['2016 ordinary', 48, '7315da8115ab273e6e8f5ae5790da66a3fcf7591ea43b46d3420a62160ebb696'],
      ['2015 higher', 51, '89a71fc02367f26d4d72f088359128aecd96deacbe9b2b4de02d42b5d4bdaccf'],
      ['2015 ordinary', 52, '0b3ac0058425a2a63b7bb2afc77125aac38f346b37248ee1bfe957d434ab27a2'],
      ['2014 higher', 58, '81a38a10481a0b6222b729de7aa5c3e08f814a0ec88c0224c08f0f3bb68ebba2'],
      ['2014 ordinary', 52, '42596fd6679cade7d6c3eeb3c5ca314790d4929140d4cc0e537e1cf6acf46ac3'],
      ['2013 higher', 55, '0cb69426999770514fc2f3da657f8344089c338130ec556d0f9fecbe71f79778'],
      ['2013 ordinary', 51, '339d41160ba1ae084c13bdca8937fb6029fbb660b6569f6af6eb6cc5ea8b0716'],
      ['2011 higher', 56, '5726ceeb3a351cd26b81b5fcab2ade266b549a313af8fbae44b6c2312125fcb8'],
      ['2011 ordinary', 53, 'f4031d66c14bb6f27cc05d69c215c21c072bd55e0699c6f11cef8325c888dd77'],
      ['2010 higher', 52, '32c134a41995cdd3d2e4f114d168ca032398b9727160acc1a75061ada4e043b7'],
      ['2010 ordinary', 52, '38d03c3c3eab8c66b8a23e9225cff58b2ef69df208a8a7c12f470d8cad0b31ad'],
      ['2012 higher', 55, '0a0e4c44992f3397cfaa06b522616b04181327d1366cddea39ff5b0023bbd3f2'],
      ['2012 ordinary', 53, '90cc73fbdf587827dbbc894324f3ee9a0d8d2e7ae8f0c1fd90114344c1e8d96d'],
      ['2023 higher deferred', 50, 'a01c094fb6c60b325c218dd16733b8f5c8224da94b964e71deb3dcd918e415f0'],
      ['2022 higher deferred', 59, '0381744d982a818bdf05a88fb83b159db1d841d19fe54140869dc25248d5876b'],
    ];
    const lane = new Map<string, string[]>();
    for (const card of [...MUSIC_HIGHER, ...MUSIC_ORDINARY]) {
      const deferred = card.id.includes('-deferred-');
      if (card.year === 2025 && card.level === 'higher' && card.section !== 'B' && !deferred) continue;
      const key = `${card.year} ${card.level}${deferred ? ' deferred' : ''}`;
      lane.set(key, [...(lane.get(key) ?? []), card.id]);
    }
    expect([...lane.keys()].sort()).toEqual(MUSIC_LANE_SITTINGS.map(([key]) => key).sort());
    for (const [key, count, hash] of MUSIC_LANE_SITTINGS) {
      expect(lane.get(key), key).toHaveLength(count);
      expect(idHash(lane.get(key)!), key).toBe(hash);
    }
  });

  it('protects the complete current bank', () => {
    // 10,495 before this session, plus sixteen subjects carded in six waves:
    // Religious Education 288, LCVP 314, Technology 716, History 749,
    // French 260, Applied Maths 275, German 264, Spanish 347, Italian 350,
    // Russian 199, Japanese 600, Classical Studies 516, Latin 227,
    // Portuguese 173, Romanian 50 and Dutch 42.
    // 18,345 before Design & Communication Graphics, plus its 545 (307 Higher
    // and 238 Ordinary). Nothing removed.
    // Politics adds 1,086 tasks; all previous subjects retain their IDs.
    // Politics then folds its branch-only choice routes into their printed
    // tasks, 1,086 -> 622 (2026-10-12): 23,539 - 464.
    // Physical Education folds its 101 branch-only route cards into their
    // printed tasks (2026-10-12): 23,075 - 101; Accounting folds 2022 HL
    // Q6(c)'s six pair cards into one: - 5; Politics 2021 OL Q1(f) becomes one
    // card per syllabus topic: + 1.
    // Business and French keep their original card sets frozen (checked per
    // deck above); their reviewed additions are counted on top of the bank.
    // Business: 2010-2026 source-reviewed additions (2026-10-14), 1,382.
    // Economics keeps its 697 pre-review IDs frozen the same way; its frozen
    // form is its live cards less its reviewed additions plus its
    // consolidated halves, each now an alias key.
    // Art (2026-10-14): its 462 frozen 2021-2025 cards become one card per
    // printed task (68 per-option IDs withdrawn onto aliases) and 2010-2020
    // and 2026 are added on top: - 68 + 1,362.
    // Agricultural Science (2026-10-15): its 869 frozen cards gain 1,604
    // source-reviewed tasks and withdraw 9 per-item cards onto aliases: + 1,595.
    // English (2026-10-23): its 650 frozen cards gain 2,160 reviewed tasks and
    // withdraw 125 bridged legacy cards onto aliases: + 2,035.
    // Biology (merged 2026-10-24): its 1,359 frozen cards gain the paper-by-paper
    // review's additions (2010-2020 and 2026 carded for the first time, and the
    // tasks the reviewed 2021-2025 sittings had bundled or missed) and withdraw
    // two onto aliases: + biologyAdditionIds - 2.
    // Chemistry (the paper-by-paper audit, merged after Biology): its 876 frozen
    // pre-audit cards (496 Higher, 380 Ordinary) gain the audit's additions
    // (chemistry-audit-ledger.json "added": 2010-2020 and 2026 carded for the
    // first time, and the parts the 2021-2025 sittings had joined or missed)
    // and withdraw 34 shipped ids onto aliases: + chemistryAdded - 34.
    // Technology (2026-10-28, the every-printed-ask lane): its 716 frozen
    // cards gain 99 -- 2026 Higher carded part by part (83 asks, 83 cards)
    // and 16 in-window parts that had been refused for a missing picture or
    // a drawn answer -- and withdraw none: 22,970 + 99 = 23,069. Then 2026
    // Ordinary, 84 asks, 84 cards: 23,153. Then the in-window residue of
    // 2021-2025 (every open or excluded ask carded, 101 cards): 23,254.
    // Then 2020 Higher (87 asks, 87 cards; no 2020 Ordinary paper was set)
    // and 2022 OL C2(d) split into (i) and (ii), the old id aliased onto (i):
    // 23,254 + 87 + 1 = 23,342. Then the whole-bank audit: 2024 HL B3(d)
    // split the same way (the scheme misprints its "(ii)" as "(iii)"): 23,343.
    // Computer Science (2026-11-05, the every-printed-ask lane): its 336 cards
    // are unchanged and each sitting's open asks are carded on top, none
    // withdrawn. 2026 Higher, 48 asks, 48 cards: 23,391. 2026 Ordinary, 41
    // asks, 41 cards: 23,432.
    // 2025 Higher residue, 15 asks, 15 cards: 23,447.
    // 2025 Ordinary residue, 8 asks, 8 cards: 23,455.
    // 2024 Higher residue, 3 asks, 3 cards: 23,458.
    // 2024 Ordinary residue, 3 asks, 3 cards: 23,461.
    // 2023 Higher residue, 10 asks, 10 cards: 23,471.
    // 2023 Ordinary residue, 10 asks, 10 cards: 23,481.
    // 2022 Higher residue, 8 asks, 8 cards: 23,489.
    // 2022 Ordinary residue, 16 asks, 16 cards: 23,505.
    // 2021 Higher residue, 9 asks, 9 cards: 23,514.
    // 2021 Ordinary residue, 4 asks, 4 cards: 23,518.
    // 2020 Higher, 47 asks, 47 cards: 23,565.
    // 2023 Ordinary Q13 split, -1 whole + 5 parts: 23,569.
    // 2025 Ordinary splits, -3 whole + 5 parts: 23,571.
    // 2022 Higher split, -1 whole + 2 parts: 23,572.
    // 2022 Ordinary Q16 split, -1 whole + 7 parts: 23,578.
    // 2024 Ordinary Q16 split, -1 whole + 6 parts: 23,583.
    // 2021 Ordinary splits, -2 whole + 8 parts: 23,589.
    // Religious Education 2026 Higher, 28 asks, 28 band-grid cards: 23,617.
    // Religious Education 2026 Ordinary, 29 asks, 29 band-grid cards: 23,646.
    // Religious Education 2025 Higher rebuilt in place, 28 ids kept: 23,646.
    // Religious Education 2025 Ordinary rebuilt in place, 33 ids kept: 23,646.
    // Religious Education 2020 Higher, 25 asks, 25 band-grid cards: 23,671.
    // Religious Education 2019 Higher, 25 asks, 24 band-grid cards (I(b)(i) held): 23,695.
    // Religious Education 2019 Ordinary, 23 asks, 23 band-grid cards: 23,718.
    // Religious Education 2018 Higher, 23 asks, 22 band-grid cards (B(a)(i) held): 23,740.
    // Religious Education 2018 Ordinary, 27 asks, 27 band-grid cards: 23,767.
    // Religious Education 2019 HL I(b)(i) and 2018 HL B(a)(i), 2 band-grid cards: 23,769.
    // Religious Education 2017 Higher, 21 asks, 21 band-grid cards: 23,790.
    // Religious Education 2017 Ordinary, 26 asks, 25 band-grid cards (1 held): 23,815.
    // Religious Education 2016 Higher, 18 asks, 18 band-grid cards: 23,833.
    // Religious Education 2016 Ordinary, 26 asks, 20 band-grid cards (6 held): 23,853.
    // Religious Education 2015 Higher, 24 asks, 23 band-grid cards (1 held): 23,876.
    // Religious Education 2015 Ordinary, 26 asks, 26 band-grid cards: 23,902.
    // Religious Education 2014 Higher, 19 asks, 19 band-grid cards: 23,921.
    // Religious Education 2014 Ordinary, 23 asks, 20 band-grid cards (3 held): 23,941.
    // Religious Education 2017 Higher re-read, 21 ids kept: 23,941.
    // Religious Education 2017 Ordinary C(a) carded: 23,942.
    // Religious Education 2016 Higher re-read, 18 ids kept: 23,942.
    // Religious Education 2016 Ordinary, six held asks carded: 23,948.
    // Religious Education 2015 Higher B(a)(ii) carded: 23,949.
    // Religious Education 2015 Ordinary re-read, 26 ids kept: 23,949.
    // Religious Education 2014 Higher re-read, 19 ids kept: 23,949.
    // Religious Education 2014 Ordinary, three held asks carded: 23,952.
    // Religious Education 2012 Higher, 20 asks, 20 band-grid cards: 23,972.
    // Religious Education 2012 Ordinary, 25 asks, 25 band-grid cards: 23,997.
    // Religious Education 2011 Higher, 20 asks, 20 band-grid cards: 24,017.
    // Religious Education 2011 Ordinary, 24 asks, 24 band-grid cards: 24,041.
    // Religious Education 2010 Higher, 19 asks, 19 band-grid cards: 24,060.
    // Religious Education 2010 Ordinary, 27 asks, 27 band-grid cards: 24,087.
    const businessAdded = (name: string, cards: readonly { id: string }[]) =>
      name.startsWith('business:') ? cards.filter(card => businessAdditionIds.has(card.id)).length
        : name.startsWith('spanish:') ? cards.filter(card => isSpanishAdded(card.id)).length
        : name.startsWith('german:') ? cards.filter(card => isGermanAdded(card.id)).length
        : name.startsWith('polish:') ? cards.filter(card => isPolishAdded(card.id)).length
        : name.startsWith('portuguese:') ? cards.filter(card => isPortugueseAdded(card.id)).length
        : name.startsWith('lithuanian:') ? cards.filter(card => isLithuanianAdded(card.id)).length
        // Technology's 2010-2019 and DCG's 2010-2018 additions count on top of the bank the same way.
        : name.startsWith('technology:') ? cards.filter(card => isTechnologyAdded(card.id)).length
        : name.startsWith('engineering:') ? cards.filter(card => engineeringAdditionIds.has(card.id)).length
        : name.startsWith('dcg:') ? cards.filter(card => isDcgAdded(card.id)).length
        : name.startsWith('ancient-greek:') ? cards.filter(card =>
          ancientGreekAuditAdditionIds.has(card.id) || treatmentAdditionIds.has(card.id) || ancientGreekCompletionIds.has(card.id)).length
        : name === 'latin:higher' ? cards.filter(card => latinHigherAdditions.has(card.id) || treatmentAdditionIds.has(card.id)).length
        : name.startsWith('italian:') ? cards.filter(card => isItalianAdded(card.id)).length
        : name.startsWith('arabic:') ? cards.filter(card => isArabicAdded(card.id)).length
        // The small languages (Claude queue 5): sl_additions.json, on top of each frozen deck.
        : name.split(':')[0] in smallLanguageAdditions ? cards.filter(card => smallLanguageAddedIds.has(card.id)).length : 0;
    const italianAddedCount = [...ITALIAN_HIGHER, ...ITALIAN_ORDINARY].filter(card => isItalianAdded(card.id)).length;
    const arabicAddedCount = [...ARABIC_HIGHER, ...ARABIC_ORDINARY].filter(card => isArabicAdded(card.id)).length;
    const technologyAddedCount = [...TECHNOLOGY_HIGHER, ...TECHNOLOGY_ORDINARY]
      .filter(card => isTechnologyAdded(card.id)).length;
    const dcgAddedCount = [...DCG_HIGHER, ...DCG_ORDINARY].filter(card => isDcgAdded(card.id)).length;
    // Construction Studies keeps its 505 pre-audit IDs frozen the same way:
    // live non-additions plus its consolidated per-item cards, each an alias key.
    // Geography (2026-10-23) keeps its 754 frozen IDs the same way: its 3,492
    // reviewed 2010-2026 parts are added on top and its 93 choose-N combination
    // cards are withdrawn onto aliases.
    const economicsFrozenDelta = (name: string, cards: readonly { id: string }[]) =>
      name.startsWith('economics:') || name.startsWith('agricultural-science:') || name.startsWith('construction-studies:')
        || name.startsWith('geography:') || name.startsWith('english:') || name.startsWith('biology:')
        || name.startsWith('chemistry:') || name.startsWith('history:')
        || name.startsWith('maths:') || name.startsWith('physics:')
        || name.startsWith('home-economics:') || name.startsWith('japanese:') || name.startsWith('lcvp:')
        || name.startsWith('classical-studies:')
        ? frozenIds(name, cards).length - cards.length : 0;
    const artNet = artAdded('higher') + artAdded('ordinary') - artAliasIds.length;
    const agriNet = agriAdditionIds.size - agriAliasIds.length;
    expect(decks.reduce((total, [name, cards]) => (
      total + cards.length - businessAdded(name, cards) + economicsFrozenDelta(name, cards)
    ), 0)).toBe(24_087 + frenchAdditionIds.size + artNet + russianAdditionIds.size + accountingDeferredTotal
      + appliedMathsDeferredTotal + peDeferredTotal + 170
      // Hebrew Studies (2026-12-08): a new subject, 144 Higher + 144 Ordinary, every card new.
      + 288
      // Mandarin Chinese (2026-12-14): 126 reviewed additions beyond the 201 original reading cards.
        + 126);
    expect(decks.reduce((total, [, cards]) => total + cards.length, 0))
      .toBe(24_087 + frenchAdditionIds.size + businessAdditionIds.size + technologyAddedCount + dcgAddedCount
        + russianAdditionIds.size + 170 + classicalReviewedAdditionIds.size
        + economicsAdditionIds.size - economicsAliasIds.length + artNet + agriNet
        + constructionAdditionIds.size - constructionAliasIds.length
        + geographyAdditionIds.size - geographyAliasedIds.length
        + englishAdditionIds.size - englishAliasIds.length
        + biologyAdditionIds.size - biologyAliasIds.length
        + chemistryAdded.size - chemistryWithdrawnShipped.length
        + engineeringAdditionIds.size
        // History (2026-11-04): its 749 frozen cards gain the essay cards: + historyEssayIds.
        + historyEssayIds.size + spanishAddedTotal + germanAddedTotal
        // Codex's reviewed Maths, Physics, Home Economics, Japanese and Link Modules (release 2026-11-18).
        + mathsNet
        + physicsAdditionIds.size - physicsAliasIds.length + homeEconomicsAdditionIds.size - homeEconomicsAliasIds.length
        + japaneseAdditionIds.size - japaneseAliasIds.length + lcvpAdditionIds.size
        // Review pack 1 prototypes: Latin 4 + Ancient Greek 21.
        + treatmentAdditionIds.size + ancientGreekAuditAdditionIds.size + ancientGreekCompletionIds.size + latinHigherAdditions.size
        // Italian (classics-italian lane): every card on top of the frozen 350.
        + italianAddedCount
        // Arabic (Arabic lane): every card on top of the frozen 250.
        + arabicAddedCount
        // Polish, Portuguese and Lithuanian additions (languages-q3 lane).
        + polishAddedTotal + portugueseAddedTotal + lithuanianAddedTotal
        // Accounting's and Applied Mathematics' carded deferred sittings (deferred lane), on top of their frozen decks.
        + accountingDeferredTotal + appliedMathsDeferredTotal
        // Physical Education's carded deferred sittings (deferred lane), beside its pinned June additions.
        + peDeferredTotal
        // The small languages (Claude queue 5), Maltese's aside: its deck is not in `decks`.
        + [...smallLanguageAddedIds].filter(id => !id.startsWith('mlt-')).length
        // Hebrew Studies (2026-12-08): a new subject, 144 Higher + 144 Ordinary, every card new.
        + 288
        // Mandarin Chinese (2026-12-14): 126 reviewed additions beyond the 201 original reading cards.
        + 126);
    // Maths adds 21 net cards; Engineering adds five and withdraws one invalid card.
    // Physical Education completion adds 652 cards to the previous 19,328.
    // Russian 199, Japanese 600, Classical Studies 516 and Latin 227.
    // Lithuanian 306, Latvian 20 and Czech 15 in a sixth wave:
    // 16,087 + 306 + 20 + 15.
    // Russian 199, Japanese 600, Classical Studies 516 and Polish 237.
    // Russian 199, Japanese 600, Classical Studies 516 and Arabic 250.
    // Polish 237, Arabic 250, Ancient Greek 383 and Modern Greek 79.
  });

  it('adds the source-reviewed Business cards on top of the frozen 606 without replacing any', () => {
    /* 2010-2026 Higher ABQs, full 2010-2026 Higher papers, full 2010-2026 Ordinary
     * papers, one card per printed choice marked alike (choice is not a route)
     * and the one differently marked 2013 route pool. Every
     * addition is a new, unique ID at its own level; none reuses an original
     * ID. */
    // + the deferred sittings: 2022 Higher 55, 2022 Ordinary 68, 2023 Higher 52.
    expect(businessAdditionIds.size).toBe(1382 + 55 + 68 + 52);
    const higher = BUSINESS_HIGHER.map(card => card.id);
    const ordinary = BUSINESS_ORDINARY.map(card => card.id);
    expect(new Set(higher).size).toBe(higher.length);
    expect(new Set(ordinary).size).toBe(ordinary.length);
    const higherAdditions = BUSINESS_HIGHER.filter(card => businessAdditionIds.has(card.id));
    const ordinaryAdditions = BUSINESS_ORDINARY.filter(card => businessAdditionIds.has(card.id));
    expect(higherAdditions).toHaveLength(605 + 55 + 52);
    expect(ordinaryAdditions).toHaveLength(777 + 68);
    expect(higherAdditions.length + ordinaryAdditions.length).toBe(businessAdditionIds.size);
    for (const id of businessAdditionIds) {
      expect(businessOriginalIds.has(id), id).toBe(false);
      expect(id.includes('-hl-') ? higher : ordinary, id).toContain(id);
    }
    expect(BUSINESS_HIGHER).toHaveLength(272 + higherAdditions.length);
    expect(BUSINESS_ORDINARY).toHaveLength(334 + ordinaryAdditions.length);
    for (const id of businessOriginalIds) {
      expect([...BUSINESS_HIGHER, ...BUSINESS_ORDINARY].some(card => card.id === id), id).toBe(true);
    }
  });

  it('adds the reviewed Economics routes on top of the frozen 697 and resolves every withdrawn ID', () => {
    const higher = new Map(ECON_HIGHER.map(card => [card.id, card]));
    const ordinary = new Map(ECON_ORDINARY.map(card => [card.id, card]));
    // 2026-11-04: + 70 for 2019 Higher, the first old-syllabus paper carded (192 -> 262);
    // + 66 for 2019 Ordinary (262 -> 328); + 75 for 2020 Higher (328 -> 403); + 72 for 2018 Higher (403 -> 475);
    // + 72 for 2018 Ordinary (475 -> 547); + 62 for 2017 Higher (547 -> 609); + 63 for 2017 Ordinary (609 -> 672);
    // + 62 for 2016 Higher (672 -> 734); + 81 for 2016 Ordinary (734 -> 815).
    // + 58 for 2015 Higher (815 -> 873).
    // + 71 for 2015 Ordinary (873 -> 944).
    // + 54 for 2014 Higher (944 -> 998).
    // + 70 for 2014 Ordinary (998 -> 1068).
    // + 57 for 2013 Higher (1068 -> 1125).
    // + 70 for 2013 Ordinary (1125 -> 1195).
    // + 60 for 2012 Higher (1195 -> 1255).
    // + 70 for 2012 Ordinary (1255 -> 1325).
    // + 51 for 2011 Higher (1325 -> 1376).
    // + 71 for 2011 Ordinary (1376 -> 1447).
    // + 54 for 2010 Higher (1447 -> 1501).
    // + 65 for 2010 Ordinary (1501 -> 1566).
    // + 70 for 2022 Higher, the deferred sitting (1566 -> 1636).
    expect(economicsAdditionIds.size).toBe(1636);
    expect(economicsAliasIds).toHaveLength(36);
    for (const id of economicsAdditionIds) {
      const deck = id.includes('-hl-') ? higher : ordinary;
      expect(deck.has(id), `${id}: addition missing from its level`).toBe(true);
      expect(id in CARD_ID_ALIASES, `${id}: addition reuses an alias key`).toBe(false);
    }
    for (const oldId of economicsAliasIds) {
      const canonical = CARD_ID_ALIASES[oldId];
      const deck = oldId.includes('-hl-') ? higher : ordinary;
      expect(higher.has(oldId) || ordinary.has(oldId), `${oldId} should be withdrawn`).toBe(false);
      expect(deck.has(canonical), `${oldId} -> ${canonical} must be live at the same level`).toBe(true);
      expect(canonical in CARD_ID_ALIASES, `${oldId} must resolve in one step`).toBe(false);
      expect(canonical.slice(0, 12), `${oldId} must stay in its year and level`).toBe(oldId.slice(0, 12));
    }
    const additions = (level: string) => [...economicsAdditionIds].filter(id => id.includes(level)).length;
    const aliased = (level: string) => economicsAliasIds.filter(id => id.includes(level)).length;
    expect([additions('-hl-'), aliased('-hl-'), additions('-ol-'), aliased('-ol-')]).toEqual([855, 24, 781, 12]);
    expect(ECON_HIGHER).toHaveLength(383 - aliased('-hl-') + additions('-hl-'));
    expect(ECON_ORDINARY).toHaveLength(314 - aliased('-ol-') + additions('-ol-'));
  });

  it('adds exactly the reviewed Agricultural Science tasks to the frozen pre-audit set', () => {
    // Frozen pre-audit set: 438 Higher + 431 Ordinary, counted and hashed above.
    // Every source-reviewed task is an explicit addition on top; each withdrawn
    // per-item card resolves through its progress alias.
    // 1,604 June additions and the 2023 Higher deferred sitting's 85 new cards (agsci-2023-hl-deferred-…).
    expect([...agriAdditionIds].filter(id => !id.startsWith('agsci-2023-hl-deferred-')).length).toBe(1604);
    expect([...agriAdditionIds].filter(id => id.startsWith('agsci-2023-hl-deferred-')).length).toBe(85);
    const live = [...AGSCI_HIGHER, ...AGSCI_ORDINARY];
    const liveIds = new Set(live.map(card => card.id));
    for (const id of agriAdditionIds) expect(liveIds.has(id), `missing reviewed addition ${id}`).toBe(true);
    expect(Object.keys(agriWithdrawn).sort()).toEqual([...agriAliasIds].sort());
    for (const [id, canonical] of Object.entries(agriWithdrawn)) {
      expect(liveIds.has(id), `${id} must be withdrawn`).toBe(false);
      expect(CARD_ID_ALIASES[id], `${id} needs a progress alias`).toBe(canonical);
    }
    expect(live).toHaveLength(438 + 431 - agriAliasIds.length + agriAdditionIds.size);
  });

  it('keeps every Agricultural Science card corrected in place, each with its SEC evidence', () => {
    // Corrected IDs are NOT additions: they stay inside the frozen 869-card
    // identity hash above. Each is listed here with the reason it changed.
    const corrected: Record<string, string> = {
      'agsci-2025-ol-q8b': 'Symbols 2 and 3 marked 3+2 as a two-option group, not an all-or-nothing tick.',
      'agsci-2025-hl-q12a': 'Q12 is one any-four-of-five 2(4)+2(1) card listing all five prompts, 10 marks; Q12(b)–(e) are withdrawn as its aliases.',
      'agsci-2025-hl-q14bi': 'Restores the published result mark: 4x4 + 1 = 17, so Question 14 totals 50.',
      'agsci-2025-hl-q15b': 'Any three of four printed plants on one card, every photograph decoded (3x1).',
      'agsci-2025-ol-q1ai': 'Any three of four printed cattle breeds on one card, every photograph decoded, word list as printed (3x2).',
      'agsci-2025-ol-q9bi-ii': 'Keeps part (i) only (3 marks); part (ii) already ships as agsci-2025-ol-q9bii.',
      'agsci-2025-ol-q9biii-iv': 'Keeps part (iii) only (3 marks); part (iv) already ships as agsci-2025-ol-q9biv.',
      'agsci-2024-hl-q2ai': 'Any two of three printed breeds on one card, every photograph decoded (2(2)).',
      'agsci-2024-hl-q2aiii': 'Drops the question wording that had been listed as an accepted answer; any two of four printed characteristics, 2(2).',
      'agsci-2024-hl-q6a': 'Any two of four printed scheme features on one card: action row 2(3) and benefit row 2(2), ref Q6(a).',
      'agsci-2024-hl-q16bi': 'Restores the truncated answer ("... with Sample 2 or Sample 3") and the paper\'s results-table lead-in and crop.',
      'agsci-2024-hl-q16bii': 'Replaces a flattened results table in the stem with the paper\'s lead-in and the table crop.',
      'agsci-2024-hl-q17a': 'Restores the published 5 (factor) + 1 (description) split instead of all-or-nothing 6.',
      'agsci-2024-hl-q17cii': 'Replaces a flattened results table in the stem with the paper\'s own lead-in.',
      'agsci-2024-hl-q17ciii': 'Replaces a flattened results table in the stem with the paper\'s own lead-in.',
      'agsci-2024-hl-q18aiii': 'Any two of six printed dominant features at 6+2, not black coat and coat pattern only.',
      'agsci-2024-ol-q2biii': 'Replaces a stem of run-together diagram labels with the paper\'s lead-in and the picture crop.',
      'agsci-2024-ol-q14cii': 'Restores the published 2 + 2 for name or description: two names and two descriptions at 2 each.',
      'agsci-2024-ol-q14d': 'Restores the published 6(2): six hay/silage cells at 2 marks each, not three paired rows.',
      'agsci-2023-hl-q1aii': 'Restores the whole published answer ("... at least 2 kinds of resources (e.g. meat, eggs, milk)").',
      'agsci-2023-hl-q2a': 'Any two of three printed growth stages on one card, Flowering included (2(3)).',
      'agsci-2023-hl-q4a': 'Any three of four printed treatments on one card, sorting into pens included (3(2)).',
      'agsci-2023-hl-q5a': 'One row lists the whole sampling pool, any two at 3 (2(3)).',
      'agsci-2023-hl-q5c': 'Restores the whole published answer sentence.',
      'agsci-2023-hl-q8c': 'Replaces chart-label soup with the paper\'s wording and accepts both published conclusions.',
      'agsci-2023-hl-q9aii': 'One row lists the whole Farmdroid benefit pool, any two at 3 (2(3)).',
      'agsci-2023-hl-q9bi': 'One row lists the whole pregnancy-scanning pool, any two at 3 (2(3)).',
      'agsci-2023-hl-q11a': 'One row lists the whole calves-per-cow pool, any two at 3 (2(3)).',
      'agsci-2023-hl-q11b': 'One row lists the whole calving-rate pool, any two at 2 (2(2)).',
      'agsci-2023-hl-q13ai': 'Factors and descriptions earn 5+5+2+2 in the order correct, not 7 per pair.',
      'agsci-2023-hl-q13aii': 'The podzol drawing is banded D = 0,3,6 plus L = 3 x 2, not five ranked rows.',
      'agsci-2023-hl-q13bii': 'Restores each soil water state\'s whole published implication.',
      'agsci-2023-hl-q13c': 'Laboratory and field methods are mutually exclusive routes, every point listed (3(4)).',
      'agsci-2023-hl-q13dii': 'Lists all nine soil moisture functions at 4+2.',
      'agsci-2023-hl-q14biii': 'Lists all six clover advantages at 5+1.',
      'agsci-2023-hl-q14biv': 'Names the underlined term the paper prints ("annual plant").',
      'agsci-2023-hl-q14ci': 'Lists all six plant-count steps, any three at 4 (3(4)).',
      'agsci-2023-hl-q14cii': 'Lists all five plant-count advantages at 5+1.',
      'agsci-2023-hl-q15a': 'Hand, sediment and sieve methods are mutually exclusive routes, every point listed (3(4)).',
      'agsci-2023-hl-q15biii': 'Lists all five liming benefits at 5+2.',
      'agsci-2023-hl-q15cii': 'Replaces chart-label soup with the paper\'s lead-in and chart; restores both whole answers.',
      'agsci-2023-hl-q16aii': 'Replaces chart-label soup with the paper\'s lead-in and chart; accepts both published reasons.',
      'agsci-2023-hl-q18bii': 'Three factors and three descriptions at 3 each (F:3(3) + D:3(3)), not 6 per pair.',
      'agsci-2023-ol-q1b': 'Replaces drawing-label debris in the stem and the scheme asterisk in the answer (6.5, exact term).',
      'agsci-2023-ol-q2a': 'Any three of five printed breeds on one card at the published 3+2+1, every photograph decoded.',
      'agsci-2023-ol-q4': 'Restores the first-correct 6+2+2 instead of 6 pinned to controlled grazing.',
      'agsci-2023-ol-q6aiii': 'Replaces diagram-label soup with the paper\'s lead-in and the diagram.',
      'agsci-2023-ol-q8a': 'Four placements at the first-correct 6+2+1+1, not one all-or-nothing 10-mark row.',
      'agsci-2023-ol-q9ai': 'Adds the paper\'s lead-in and drops the scheme asterisk from the answer (Abomasum, exact term).',
      'agsci-2023-ol-q9b-iii': 'Restores the first-correct 3+1 instead of 3 pinned to the ruminant column.',
      'agsci-2023-ol-q10b-i-iii': 'Keeps part (i) only (3 marks); (ii) already ships as agsci-2023-ol-q10bii and (iii) is its own card.',
      'agsci-2023-ol-q10bii': 'Replaces a run-together results table in the stem with the paper\'s lead-in and the table crop.',
      'agsci-2023-ol-q13aii': 'Restores the first-correct 6+3+3 instead of 6 pinned to photograph A.',
      'agsci-2023-ol-q13bii': 'Replaces chart-label soup with the paper\'s lead-in and chart; accepts both published conclusions.',
      'agsci-2023-ol-q14a-i': 'Restores both whole published definitions.',
      'agsci-2023-ol-q14bi': 'Replaces the stem "W X" with the paper\'s lead-in.',
      'agsci-2023-ol-q14bii': 'Replaces the stem "W X" with the paper\'s lead-in.',
      'agsci-2023-ol-q14b-iii': 'Replaces the stem "W X" with the paper\'s lead-in.',
      'agsci-2023-ol-q15aii': 'Replaces the diagram key in the stem with the paper\'s lead-in and the soil diagrams.',
      'agsci-2023-ol-q15b': 'Restores the first-correct 6+4 instead of 6 pinned to label A.',
      'agsci-2023-ol-q16ai': 'Resazurin and bacterial-count methods as answer routes, every published point listed (3(4)).',
      'agsci-2023-ol-q18ci': 'Restores the whole first published point.',
      'agsci-2022-hl-q2b': 'Lists every characteristic in the scheme\'s two-page table, any two at 3 (2(3)).',
      'agsci-2022-hl-q10b': 'Kale, Miscanthus and OSR planting points as answer routes, not one mixed pool.',
      'agsci-2022-hl-q10c': 'Kale, Miscanthus and OSR advantages as answer routes, not one mixed pool.',
      'agsci-2022-hl-q15ai': 'Each synchronisation protocol (ewes, three for heifers or cows, sows) as an answer route, every step listed.',
      'agsci-2022-hl-q16ci': 'Restores the published 11 marks: named system 2, drawing 6/3/0, labels 3(1).',
      'agsci-2022-hl-q17ai': 'The earthworm drawing is banded D 6, 3, 0 plus labels 3(1), not one 6-mark row.',
      'agsci-2022-hl-q17bii': 'Restores the end of the hybrid vigour definition ("to those of both parents").',
      'agsci-2022-ol-q1a': 'Machine A, its function, machine B and its function at 2 each, as the scheme prints them.',
      'agsci-2022-ol-q2ai': 'Any three of four printed breeds on one card, every photograph decoded (3(2)).',
      'agsci-2022-ol-q2aii': 'Replaces the run-together word list in the stem with the paper\'s part (ii) wording.',
      'agsci-2022-ol-q3a': 'The indicator and pH-meter methods as answer routes, not one mixed step list.',
      'agsci-2022-ol-q3b': 'Every published implication listed; implication 3 and the lime answer 1, as printed.',
      'agsci-2022-ol-q4b': 'Statements (i)-(v) on the table card at 5(2); the five per-statement cards are withdrawn as its aliases.',
      'agsci-2022-ol-q5a': 'Restores the whole published production-diet answer.',
      'agsci-2022-ol-q7aiii': 'Each of the six nutrients as an answer route with its symptom and treatment.',
      'agsci-2022-ol-q7bii': 'Every published leaf adaptation listed at the first-correct 3+1; drops diagram labels from the stem.',
      'agsci-2022-ol-q9c': 'Restores the paper\'s tick-box wording and options.',
      'agsci-2022-ol-q10c': 'Every published sampling precaution listed at the first-correct 2+1.',
      'agsci-2022-ol-q11aiii': 'Restores the whole published answer and the paper\'s wording.',
      'agsci-2022-ol-q14civ': 'Nine ways and nine reasons as published menus, 2(2+2) 1(2+1).',
      'agsci-2022-ol-q16bii': 'Nine hay-making steps listed one each at 3(4)+3.',
      'agsci-2022-ol-q17ai': 'Ten advantages listed one each at 4+2, other valid answers open.',
      'agsci-2022-ol-q17aii': 'Five reasons listed one each, as printed, at 4+2.',
      'agsci-2022-ol-q17aiii': 'Six disadvantages listed one each at 4+2.',
      'agsci-2022-ol-q18ai': 'Six traits listed one each at 3(4).',
      'agsci-2022-ol-q18bi': 'Seven seedbed steps listed one each at 3(2).',
      'agsci-2021-hl-q1b': 'The first definition earns 2, the other definition and the example 1 each (2 + 1+1); drops the part (a) answers from the stem.',
      'agsci-2021-hl-q3ai': 'Replaces the sign text run together in the stem with the paper\'s lead-in.',
      'agsci-2021-hl-q3aii': 'Replaces the sign text run together in the stem with the paper\'s instruction.',
      'agsci-2021-hl-q3aiii': 'Restores the omitted bloodless-castration advantage; every published advantage listed.',
      'agsci-2021-hl-q3bii': 'Restores the omitted wet-land advantage; every published advantage listed.',
      'agsci-2021-hl-q3biii': 'Restores the omitted soil-structure way; every published way listed.',
      'agsci-2021-hl-q4c': 'Restores the omitted first way (plant more trees or hedges); every published way listed.',
      'agsci-2021-hl-q5a': 'Kale or stubble turnips, oilseed rape and Miscanthus as answer routes, not one mixed pool.',
      'agsci-2021-hl-q5b': 'Each crop\'s pests as an answer route, not one mixed pool.',
      'agsci-2021-hl-q5c': 'Each crop\'s two growth stages as an answer route.',
      'agsci-2021-hl-q6bii': 'Restores the tillage half of the second comparison.',
      'agsci-2021-hl-q9a': 'Restores the end of the genomic selection definition.',
      'agsci-2021-hl-q9c': 'Restores the breeding step after the list of traits.',
      'agsci-2021-hl-q10a': 'Restores the end of the artisan produce definition.',
      'agsci-2021-hl-q10c': 'The paper\'s wording with the pie chart cropped from the paper.',
      'agsci-2021-hl-q11bii': 'Bloat and acidosis as answer routes, each with its own symptom, treatment and prevention.',
      'agsci-2021-hl-q14bi': 'Drops the next part\'s table debris from the stem.',
      'agsci-2021-hl-q14bii': 'Pig, poultry and horse as answer routes at 2(2+1); restores "good terminal sires".',
      'agsci-2021-hl-q14cii': 'Removes a dash the scheme does not print.',
      'agsci-2021-hl-q14ciii': 'Removes a dash the scheme does not print.',
      'agsci-2021-hl-q15ai': 'Removes a dash the scheme does not print.',
      'agsci-2021-hl-q15aii': 'Removes a dash the scheme does not print.',
      'agsci-2021-hl-q15bi': 'Replaces axis and legend debris in the stem with the paper\'s lead-in and the bar chart.',
      'agsci-2021-hl-q15biii': 'Replaces axis and legend debris in the stem with the paper\'s lead-in and the bar chart.',
      'agsci-2021-hl-q15biv': 'All five published recommendations at 3(2), with the bar chart.',
      'agsci-2021-hl-q16aiii': 'Every TBC and SCC recommendation listed at 3(3), not a fixed third row.',
      'agsci-2021-hl-q16b': 'The resazurin test and the total bacterial count as answer routes, every published step listed.',
      'agsci-2021-hl-q17bi': 'Field 2 results in the stem and the reference soil index cropped from the paper.',
      'agsci-2021-hl-q17biv': 'Names 1 each and roles 3 each (3+3+1+1), not 4 per nutrient-and-role.',
      'agsci-2021-hl-q18a-crop-preservation': 'Grain, potato and grass preservation as answer routes, not one mixed pool.',
      'agsci-2021-ol-q1a': 'Replaces tick-box debris in the stem with the paper\'s instruction.',
      'agsci-2021-ol-q3a-i': 'Restores the omitted second explanation; every published explanation listed.',
      'agsci-2021-ol-q3a-iii': 'Restores the omitted fourth disadvantage; every published disadvantage listed at 3+1.',
      'agsci-2021-ol-q3b-iii': 'Restores the omitted "less labour required"; every published advantage listed at 3+1.',
      'agsci-2021-ol-q4b': 'Replaces diagram-label debris in the stem with the paper\'s lead-in.',
      'agsci-2021-ol-q4c': 'First-correct 3+1 across every published disadvantage, not 3 pinned to poor drainage.',
      'agsci-2021-ol-q5b': 'Restores the omitted timing step; every published step listed at 3+1.',
      'agsci-2021-ol-q8a-iii': 'Restores the omitted wellington boots; every published piece listed at 2(2).',
      'agsci-2021-ol-q8a-iv': 'Restores the whole second precaution ("avoid touching the infected area on the cattle").',
      'agsci-2021-ol-q8b-ii': 'Restores the omitted "keep all children and dogs away" precaution.',
      'agsci-2021-ol-q8b-iii': 'Restores the omitted electric-wires precaution; every published precaution listed at 3+2+1.',
      'agsci-2021-ol-q9b': 'Restores "soils or soil cultivation (ploughing)" and enteric fermentation; every source listed at 3+1.',
      'agsci-2021-ol-q10b': 'One answer in the scheme\'s words, not split at oestrogen.',
      'agsci-2021-ol-q10d': 'Drops diagram labels from the stem.',
      'agsci-2021-ol-q11b-i': 'Restores the whole second reason and the plan view.',
      'agsci-2021-ol-q11b-iii': 'Restores the omitted "increased milk yield from cows".',
      'agsci-2021-ol-q12a': 'Drops photograph letters and the word list run into the question; the list is quoted.',
      'agsci-2021-ol-q12b': 'Landrace, Large White, Rhode Island Red and Irish Sport Horse as answer routes.',
      'agsci-2021-ol-q13c-iv': 'Restores the omitted "do not share equipment" practice; every practice listed at 2+2+1.',
      'agsci-2021-ol-q14b-ii': 'Every published resazurin step listed at 3(3); other milk tests open.',
      'agsci-2021-ol-q14b-iii': 'Each error paired with its own remedy as an answer route.',
      'agsci-2021-ol-q14b-iv': 'Qualitative (resazurin) and quantitative (TBC) as answer routes with their justifications.',
      'agsci-2021-ol-q15c-iii': 'Restores the end of the packing point; every published way listed at 4+2.',
      'agsci-2021-ol-q16b-ii': 'Restores the omitted soil-types step; every published step listed at 4+2.',
      'agsci-2021-ol-q16c-ii': 'Restores the omitted third piece of advice.',
      'agsci-2021-ol-q16c-v': 'Each implication paired with its own reason as an answer route.',
      'agsci-2021-ol-q16d-i': 'Restores the omitted compaction-and-erosion principle; every principle listed at 4+4.',
      'agsci-2021-ol-q17a-iii': 'Restores the omitted "volume of water"; every factor listed at 4+3.',
      'agsci-2021-ol-q17a-iv': 'Restores the whole second effect of sowing depth.',
      'agsci-2021-ol-q17b-ii': 'Restores the omitted second piece of advice.',
      'agsci-2021-ol-q18a-i-seedbed': 'Restores the 2 marks for naming the crop (9, not 7) and the potato stones point.',
      'agsci-2021-ol-q18b-i': 'Restores the second published explanation of natural selection.',
      'agsci-2021-ol-q18c-iii': 'The paper\'s wording with the lamb growth graph; restores the omitted description.',
      'agsci-2021-ol-q18d-iii': 'Restores the omitted thread-and-ruler method.',
    };
    expect([...agriculturalReview.correctedCardIds].sort()).toEqual(Object.keys(corrected).sort());
    const live = new Map(decks.flatMap(([, cards]) => cards.map(card => [card.id, card] as const)));
    for (const id of Object.keys(corrected)) {
      expect(live.has(id), id).toBe(true);
      expect(agriAdditionIds.has(id), `${id} must stay a baseline identity`).toBe(false);
    }
    const records = (agriculturalReview as { corrections: Record<string, { reason: string; originalSha256: string }> }).corrections;
    expect(Object.keys(records).sort()).toEqual(Object.keys(corrected).filter(id => id !== 'agsci-2025-ol-q8b').sort());
    for (const record of Object.values(records)) {
      expect(record.reason).toMatch(/Visually verified paper PDF page \d+/);
      expect(record.originalSha256).toMatch(/^[0-9a-f]{64}$/);
    }
    expect(live.get('agsci-2025-hl-q14bi')?.totalMarks).toBe(17);
    expect(live.get('agsci-2025-hl-q12a')?.totalMarks).toBe(10);
    for (const key of ['b', 'c', 'd', 'e']) expect(live.has(`agsci-2025-hl-q12${key}`)).toBe(false);
    // 2024 Higher corrections keep each original's ID and total.
    for (const [id, marks] of [['agsci-2024-hl-q2ai', 4], ['agsci-2024-hl-q6a', 10], ['agsci-2024-hl-q6bii', 4], ['agsci-2024-hl-q15aiii', 4],
      ['agsci-2024-hl-q17a', 6], ['agsci-2024-hl-q18aiii', 8]] as const) expect(live.get(id)?.totalMarks, id).toBe(marks);
    // 2023 Higher corrections keep each original's ID and total.
    for (const [id, marks] of [['agsci-2023-hl-q2a', 6], ['agsci-2023-hl-q4a', 6], ['agsci-2023-hl-q13ai', 14], ['agsci-2023-hl-q13aii', 12],
      ['agsci-2023-hl-q13c', 12], ['agsci-2023-hl-q15a', 12], ['agsci-2023-hl-q18bii', 18]] as const) expect(live.get(id)?.totalMarks, id).toBe(marks);
    // 2023 Ordinary corrections keep each original's ID; the fused Q10(b)(i)-(iii) keeps part (i) at 3.
    for (const [id, marks] of [['agsci-2023-ol-q2a', 6], ['agsci-2023-ol-q4', 10], ['agsci-2023-ol-q8a', 10], ['agsci-2023-ol-q10b-i-iii', 3],
      ['agsci-2023-ol-q13aii', 12], ['agsci-2023-ol-q16ai', 12]] as const) expect(live.get(id)?.totalMarks, id).toBe(marks);
    // 2022 Higher Q16(c)(i) regains its published 11 marks; the other corrections keep their totals.
    for (const [id, marks] of [['agsci-2022-hl-q16ci', 11], ['agsci-2022-hl-q2b', 6], ['agsci-2022-hl-q15ai', 6], ['agsci-2022-hl-q17ai', 9]] as const) {
      expect(live.get(id)?.totalMarks, id).toBe(marks);
    }
    // 2022 Ordinary corrections keep each original's ID and total; Q4(b) absorbs its five statement cards.
    for (const [id, marks] of [['agsci-2022-ol-q4b', 10], ['agsci-2022-ol-q14civ', 11], ['agsci-2022-ol-q16bii', 15], ['agsci-2022-ol-q18ai', 12],
      ['agsci-2022-ol-q2ai', 6], ['agsci-2022-ol-q7aiii', 4]] as const) expect(live.get(id)?.totalMarks, id).toBe(marks);
    for (const key of ['i', 'ii', 'iii', 'iv', 'v']) expect(live.has(`agsci-2022-ol-q4b${key}`)).toBe(false);
    // 2021 Higher corrections keep each original's ID and total.
    for (const [id, marks] of [['agsci-2021-hl-q1b', 4], ['agsci-2021-hl-q11bii', 6], ['agsci-2021-hl-q14bii', 6], ['agsci-2021-hl-q16b', 12],
      ['agsci-2021-hl-q17biv', 8], ['agsci-2021-hl-q18a-crop-preservation', 4]] as const) expect(live.get(id)?.totalMarks, id).toBe(marks);
    // 2021 Ordinary corrections keep each original's ID; Q18(a)(i) Seedbed preparation regains the named-crop 2 marks.
    for (const [id, marks] of [['agsci-2021-ol-q18a-i-seedbed', 9], ['agsci-2021-ol-q12b', 2], ['agsci-2021-ol-q14b-iii', 3], ['agsci-2021-ol-q16c-v', 4],
      ['agsci-2021-ol-q4c', 4], ['agsci-2021-ol-q8b-iii', 6]] as const) expect(live.get(id)?.totalMarks, id).toBe(marks);
  });

  it('adds exactly the reviewed Construction tasks to the frozen pre-audit set', () => {
    // Frozen pre-audit Construction set: 255 Higher + 250 Ordinary, counted and
    // hashed above. Every source-reviewed task is an explicit addition on top.
    const live = [...CONS_HIGHER, ...CONS_ORDINARY];
    const liveIds = new Set(live.map(card => card.id));
    for (const id of constructionAdditionIds) expect(liveIds.has(id), `missing reviewed addition ${id}`).toBe(true);
    expect(live.filter(card => !constructionAdditionIds.has(card.id))).toHaveLength(255 + 250 - constructionAliasIds.length);
    expect(live).toHaveLength(255 + 250 - constructionAliasIds.length + constructionAdditionIds.size);
    for (const id of constructionAliasIds) expect(liveIds.has(id), `${id} should be withdrawn behind its alias`).toBe(false);
  });

  it('adds the reviewed Irish internal routes alongside the frozen 215-card Higher baseline', () => {
    expect(IRISH_HIGHER.filter(card => addedIrishRoutes.has(card.id)).map(card => card.id).sort())
      .toEqual([...addedIrishRoutes].sort());
    const deferred = (cards: readonly { id: string }[]) => cards.filter(card => irishDeferredIds.has(card.id)).length;
    expect([deferred(IRISH_HIGHER), deferred(IRISH_ORDINARY)]).toEqual([364, 300]);
    expect(IRISH_HIGHER).toHaveLength(215 + addedIrishRoutes.size + deferred(IRISH_HIGHER));
    expect(IRISH_ORDINARY.filter(card => addedIrishOrdinaryRoutes.has(card.id)).map(card => card.id).sort())
      .toEqual([...addedIrishOrdinaryRoutes].sort());
    expect(IRISH_ORDINARY).toHaveLength(185 + addedIrishOrdinaryRoutes.size + deferred(IRISH_ORDINARY));
  });

  it('preserves every consolidated card identity through an explicit progress alias', () => {
    const liveIds = new Set([...decks.flatMap(([, cards]) => cards.map(card => card.id)), ...MATHS_FOUNDATION.map(card => card.id)]);
    /* 54 earlier aliases + 68 Art per-option cards (2026-10-12) + 36 Economics consolidations from the 2021-2025
     * physical review, each a frozen half of a jointly priced answer (or a
     * duplicate route) withdrawn onto the card that now carries its progress:
   *   econ-2021-hl-q12-a-ii-neg -> q12-a-ii-pos
   *   econ-2021-hl-q16-b-ii-economic -> q16-b-ii-social
   *   econ-2022-hl-sa-q6-a-i -> sa-q6-a-b
   *   econ-2022-hl-sa-q6-a-ii -> sa-q6-a-b
   *   econ-2022-hl-q11-c-iii-against -> q11-c-iii-for
   *   econ-2022-ol-q12-a-ii -> q12-a-i
   *   econ-2022-ol-sa-q3-ii -> sa-q3-i
   *   econ-2022-ol-sa-q8-ii -> sa-q8-i
   *   econ-2022-ol-q14-b-ii-water -> q14-b-i
   *   econ-2023-hl-sa-q2-c-dis -> sa-q2-c-adv
   *   econ-2023-hl-q11-a-iii-pos -> q11-a-iii-neg
   *   econ-2023-hl-q12-b-iii-dis -> q12-b-iii-adv
   *   econ-2023-hl-q16-c-i-against -> q16-c-i-for
   *   econ-2023-ol-sa-q10-social -> sa-q10-private
   *   econ-2023-ol-q14-a-ii-effect -> q14-a-ii-reason
   *   econ-2024-hl-sa-q6-b-up -> sa-q6-b-down
   *   econ-2024-hl-sa-q9-a-benefit -> sa-q9-a-cost
   *   econ-2024-hl-q13-b-iii-neg -> q13-b-iii-pos
   *   econ-2024-hl-q13-c-iii-neg -> q13-c-iii-pos
   *   econ-2024-hl-q14-c-i-debt -> q14-c-i-spending
   *   econ-2024-hl-q15-c-ii-social -> q15-c-ii-economic
   *   econ-2024-hl-q16-c-ii-benefit -> q16-c-ii-cost
   *   econ-2024-hl-q16-c-iii-disadvantage -> q16-c-iii-advantage
   *   econ-2025-hl-sa-q1-a-against -> sa-q1-a-for
   *   econ-2025-hl-sa-q4-a-bad -> sa-q4-a-good
   *   econ-2025-hl-sa-q4-b-cons -> sa-q4-b-gov
   *   econ-2025-hl-q11-b-iii-dis -> q11-b-iii-adv
   *   econ-2025-hl-q12-a-ii-gov -> q12-a-ii-tax
   *   econ-2025-hl-q12-c-i-employer -> q12-c-i-employee
   *   econ-2025-hl-q13-a-ii-challenge -> q13-a-ii-benefit
   *   econ-2025-ol-sa-q6-social -> sa-q6-private
   *   econ-2025-ol-sa-q8-ii -> seca-q8-i-ticks
   *   econ-2025-ol-q16-b-i-ind -> q16-b-i-ag
   *   econ-2024-ol-sa-q1-ii -> sa-q1-i
   *   econ-2024-ol-sa-q8-ii -> sa-q8-i
   *   econ-2024-ol-q16-b-ii-dis -> q16-b-ii-adv
     */
    // ...plus 9 Agricultural Science per-item cards consolidated into one
    // printed task (agsci- keys, the review ledger's withdrawnCardIds), and the
    // Construction Studies per-item cards consolidated into one printed choice
    // (cons- keys, counted from the alias file itself), and the 125 English
    // legacy cards withdrawn by the bridge onto a reviewed card (english- keys
    // listed in bridgedLegacyIds; the 10 earlier english- keys are in the 158).
    expect(agriAliasIds).toHaveLength(9);
    expect(constructionAliasIds).toHaveLength(58);
    // ...and Geography's 93 withdrawn choose-N combination cards (geography- keys).
    expect(geographyAliasedIds).toHaveLength(93);
    expect(englishAliasIds).toHaveLength(125);
    // ...and the 2 Biology shipped ids a paper-by-paper review withdrew (bio- keys).
    expect(biologyAliasIds).toHaveLength(2);
    // ...and the Chemistry audit's withdrawals: 54 ledger ids, 34 shipped and 20
    // never built, every one aliased onto a live card of its own sitting; two
    // (2023 Ordinary duplicates) were aliased before the audit and are in the 158.
    const chemistryAuditAliases = chemistryWithdrawn.map(([id]) => id)
      .filter(id => !['chem-2023-ol-q10-a-iii-iv-fig', 'chem-2023-ol-q6-b-i-iv'].includes(id));
    expect(chemistryWithdrawn).toHaveLength(54);
    // ...and the Physics review's withdrawals (phys- keys) of SHIPPED ids, each a
    // printed task that is now one card, aliased onto that card.
    const physicsWithdrawn = Object.values(
      (physicsReview as unknown as { sittings: Record<string, { review?: { withdrawn?: Record<string, unknown> } }> })
        .sittings).flatMap(sitting => Object.keys(sitting.review?.withdrawn ?? {}));
    // A withdrawn id that never shipped (a figure twin the build dropped) carries no
    // progress and has no alias; every alias is a withdrawn id.
    for (const id of physicsAliasIds) expect(physicsWithdrawn, id).toContain(id);
    // ...and the Technology lane's one split (tech- keys): 2022 OL C2(d), shipped
    // as a single card whose row was the truth table welded to its two asks, now
    // carded as (i) and (ii) with the old id reading its progress from (i).
    const technologyAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('tech-'));
    expect(technologyAliasIds).toEqual(['tech-2022-ol-c2d', 'tech-2024-hl-b3d']);
    // ...and the Computer Science batch 1b splits (cs- keys, coordinator 5 Nov): a
    // shipped card for a whole question beside that question's part cards is
    // withdrawn onto the question's first new part card.
    const computerScienceAliasIds = Object.keys(CARD_ID_ALIASES).filter(id => id.startsWith('cs-'));
    expect(computerScienceAliasIds).toEqual(['cs-2021-ol-q15', 'cs-2021-ol-q16', 'cs-2022-hl-q14', 'cs-2022-ol-q16', 'cs-2023-ol-q13', 'cs-2024-ol-q16', 'cs-2025-ol-q13', 'cs-2025-ol-q14', 'cs-2025-ol-q15']);
    expect(Object.keys(CARD_ID_ALIASES)).toHaveLength(158 + agriAliasIds.length + constructionAliasIds.length
      + geographyAliasedIds.length + englishAliasIds.length + biologyAliasIds.length
      + chemistryAuditAliases.length + technologyAliasIds.length + computerScienceAliasIds.length
      + mathsNewAliases.size + physicsAliasIds.length + homeEconomicsAliasIds.length + japaneseAliasIds.length);
    for (const [oldId, canonicalId] of Object.entries(CARD_ID_ALIASES)) {
      expect(liveIds.has(oldId), `${oldId} should be withdrawn, not scheduled twice`).toBe(false);
      expect(liveIds.has(canonicalId), `${oldId} aliases missing canonical ${canonicalId}`).toBe(true);
    }
    const preNewSubjectCards = decks
      .filter(([name]) => !name.startsWith('computer-science:')
        && !name.startsWith('engineering:')
        && !name.startsWith('religious-education:')
        && !name.startsWith('lcvp:')
        && !name.startsWith('technology:')
        && !name.startsWith('history:')
        && !name.startsWith('french:')
        && !name.startsWith('applied-maths:')
        && !name.startsWith('german:')
        && !name.startsWith('spanish:')
        && !name.startsWith('italian:')
        && !name.startsWith('russian:')
        && !name.startsWith('japanese:')
        && !name.startsWith('classical-studies:')
        && !name.startsWith('latin:')
        && !name.startsWith('polish:')
        && !name.startsWith('arabic:')
        && !name.startsWith('hebrew-studies:')
        && !name.startsWith('portuguese:')
        && !name.startsWith('romanian:')
        && !name.startsWith('dutch:')
        && !name.startsWith('lithuanian:')
        && !name.startsWith('latvian:')
        && !name.startsWith('czech:')
        && !name.startsWith('ancient-greek:')
        && !name.startsWith('modern-greek:')
        && !name.startsWith('bulgarian:')
        && !name.startsWith('croatian:')
        && !name.startsWith('danish:')
        && !name.startsWith('estonian:')
        && !name.startsWith('finnish:')
        && !name.startsWith('hungarian:')
        && !name.startsWith('mandarin-chinese:')
        && !name.startsWith('slovakian:')
        && !name.startsWith('slovenian:')
        && !name.startsWith('swedish:')
        && !name.startsWith('ukrainian:')
        && !name.startsWith('dcg:')
        && !name.startsWith('physical-education:')
        && !name.startsWith('politics-and-society:') && !name.startsWith('accounting:'))
      // Business counts its frozen set; Economics (and Agricultural Science,
      // Construction, English, Biology and Chemistry) its live frozen cards, its withdrawn halves
      // counted once, as the alias keys below; Art counts
      // its original cards (its added years are new cards, not part of this
      // earlier bank).
      .reduce((total, [name, cards]) => total + (name.startsWith('business:')
        ? frozenIds(name, cards).length
        : name.startsWith('art:') ? cards.filter(card => !isArtAdded(card.id)).length
          : liveFrozenCount(name, cards)), 0);
    // Chemistry counts its live frozen cards (876 less the 34 shipped ids it
    // withdrew, now alias keys: net 0), and its audit aliased eighteen
    // pre-audit ids the base build never shipped (+18).
    // Technology is a new subject, outside this tally; its alias key is not
    // one of these cards. Nor are Computer Science's (a new subject too), or
    // Japanese's and the new Maths review aliases.
    expect(preNewSubjectCards + Object.keys(CARD_ID_ALIASES)
      .filter(id => !id.startsWith('ja-') && (!mathsNewAliases.has(id) || mathsFrozen.has(id))).length
      - technologyAliasIds.length - computerScienceAliasIds.length).toBe(9_768 + 18);
  });

  it('adds reviewed English papers without replacing any legacy card id or alias', () => {
    const published = new Set([...publishedEnglishHigher.cards, ...publishedEnglishOrdinary.cards]
      .map(card => card.id));
    // 2,685 June cards; the deferred sittings (from 2026-11-19, "english-<year>-<lv>-deferred-…") are new ids
    // on top, never a June id.
    expect([...published].filter(id => !id.includes('-deferred-'))).toHaveLength(2_685);
    expect([...published].filter(id => id.includes('-deferred-'))
      .every(id => /^english-20(?:22|23|24|25)-(?:hl|ol)-deferred-p[12]-/.test(id))).toBe(true);
    // No route card is published: a printed choice marked identically is one card.
    expect([...published].some(id => id.includes('-route-'))).toBe(false);
    // Legacy ids of bridged papers (2025 HL) are no longer served as legacy
    // cards: each is kept by its reviewed published card or is a progress alias.
    const bridged = [...publishedEnglishHigher.bridgedLegacyIds, ...publishedEnglishOrdinary.bridgedLegacyIds];
    const bridgeAliases: Record<string, string> = {
      ...publishedEnglishHigher.bridgeAliases, ...publishedEnglishOrdinary.bridgeAliases };
    expect(bridged).toHaveLength(650);
    for (const id of bridged) {
      const kept = published.has(id) && !(id in bridgeAliases);
      const aliased = CARD_ID_ALIASES[id] === bridgeAliases[id] && published.has(bridgeAliases[id]);
      expect(kept || aliased, `${id} must be kept or aliased`).toBe(true);
    }
    // The legacy 2021-2025 decks keep exactly their previous frozen identities:
    // the still-legacy cards plus the bridged ids reproduce the frozen hashes.
    const legacyIds = (cards: readonly { id: string }[], level: 'hl' | 'ol') => [
      ...cards.filter(card => !published.has(card.id)),
      ...bridged.filter(id => /^english-\d{4}-(hl|ol)-/.exec(id)?.[1] === level).map(id => ({ id })),
    ];
    expect(idHash(legacyIds(ENGLISH_HIGHER, 'hl').map(card => card.id)))
      .toBe('231477c3f869811a39610398ed61ff14a4f3e5f087ebaa053a5d1b8daabc3df0');
    expect(idHash(legacyIds(ENGLISH_ORDINARY, 'ol').map(card => card.id)))
      .toBe('9e667c2b7181e951fcb7b875ab7a0fb009f5db1389d75d89131dacebbc90994f');
    for (const [oldId, canonicalId] of Object.entries(CARD_ID_ALIASES)) {
      expect(published.has(oldId), `${oldId} is a withdrawn alias`).toBe(false);
      if (oldId.startsWith('english-')) expect(published.has(canonicalId)).toBe(bridgeAliases[oldId] === canonicalId);
    }
    const papers = [...publishedEnglishHigher.papers, ...publishedEnglishOrdinary.papers].map(paper => paper.paperId);
    expect([...published].every(id => papers.some(paper => id.startsWith(`${paper}-`)))).toBe(true);
    // Reviewed additions on top of the frozen 650: 548 Higher + 1,612 Ordinary June cards,
    // none reusing a frozen ID or an alias key; and, from 2026-11-19, the deferred sittings' new ids
    // (2025 Higher 44, 2024 Higher 44, 2024 Ordinary 121, 2023 Higher 45).
    const added = (level: string) => [...englishAdditionIds].filter(id => id.includes(level) && !id.includes('-deferred-')).length;
    const aliased = (level: string) => englishAliasIds.filter(id => id.includes(level)).length;
    expect([added('-hl-'), aliased('-hl-'), added('-ol-'), aliased('-ol-')]).toEqual([548, 20, 1612, 105]);
    const deferredAdded = (level: string) => [...englishAdditionIds]
      .filter(id => id.includes(`${level}deferred-`)).length;
    expect([deferredAdded('-hl-'), deferredAdded('-ol-')]).toEqual([179, 241]);
    for (const id of englishAdditionIds) expect(id in CARD_ID_ALIASES, `${id}: addition reuses an alias key`).toBe(false);
    expect(ENGLISH_HIGHER).toHaveLength(210 - aliased('-hl-') + added('-hl-') + deferredAdded('-hl-'));
    expect(ENGLISH_ORDINARY).toHaveLength(440 - aliased('-ol-') + added('-ol-') + deferredAdded('-ol-'));
  });

  it('adds the reviewed Biology sittings on top of the frozen 2021-2025 set without replacing an id', () => {
    // Every card id names its own sitting, which is what isBiologyAdded reads.
    expect(BIO_HIGHER.every(card => card.id.startsWith(`bio-${card.year}-hl-`))).toBe(true);
    const june = (cards: readonly { id: string }[]) => cards.filter(card => !BIOLOGY_DEFERRED_ID.test(card.id));
    const deferred = (cards: readonly { id: string }[]) => cards.filter(card => BIOLOGY_DEFERRED_ID.test(card.id));
    expect(BIO_ORDINARY.every(card => card.id.startsWith(`bio-${card.year}-ol-`))).toBe(true);
    // A shipped id a review withdraws survives as a progress alias; restored,
    // the 2021-2025 set is exactly the one pinned before the reviews (above).
    expect(biologyAliasIds.filter(id => id.includes('-hl-'))).toEqual(['bio-2024-hl-q8-b2']);
    expect(biologyAliasIds.filter(id => id.includes('-ol-'))).toEqual(['bio-2025-ol-q16-ciii-fig']);
    for (const id of biologyAdditionIds) expect(id in CARD_ID_ALIASES, `${id}: addition reuses an alias key`).toBe(false);
    // The live decks, pinned whole (their history is beside the frozen pins).
    expect(june(BIO_HIGHER)).toHaveLength(2705);
    expect(idHash(june(BIO_HIGHER).map(card => card.id))).toBe('ddd10144ca8fa3f688428f95265c9ec22b34845cb958e688bda87cbe1fe5cf39');
    expect(june(BIO_ORDINARY)).toHaveLength(2835);
    expect(idHash(june(BIO_ORDINARY).map(card => card.id))).toBe('4f0b15fd23902b4da3b0f8948e85519be7c02b8e567f42aeea5cb6aed366d95e');
    // The deferred sittings, carded one by one: [Higher, Ordinary].
    expect([deferred(BIO_HIGHER).length, deferred(BIO_ORDINARY).length]).toEqual([182 + 179 + 165 + 161, 182 + 188]);
    expect(biologyAdditionIds.size).toBe(2705 + 2835 - (673 - 1) - (686 - 1)
      + deferred(BIO_HIGHER).length + deferred(BIO_ORDINARY).length);
    // The sittings before 2021 had no Biology cards: everything they carry is new.
    expect(BIO_HIGHER.filter(card => card.year <= 2020)).toHaveLength(1627);
    expect(BIO_ORDINARY.filter(card => card.year <= 2020)).toHaveLength(1742);
    expect(BIO_HIGHER.filter(card => card.year === 2026)).toHaveLength(188);
    expect(BIO_ORDINARY.filter(card => card.year === 2026)).toHaveLength(188);
  });

  it('adds the reviewed Physics sittings on top of the frozen 2021-2025 set without replacing an id', () => {
    // Every card id names its own sitting, which is what isPhysicsAdded reads.
    expect(PHYS_HIGHER.every(card => card.id.startsWith(`phys-${card.year}-hl-`))).toBe(true);
    expect(PHYS_ORDINARY.every(card => card.id.startsWith(`phys-${card.year}-ol-`))).toBe(true);
    for (const id of physicsAdditionIds) expect(id in CARD_ID_ALIASES, `${id}: addition reuses an alias key`).toBe(false);
    // The live decks, pinned whole (re-pinned as each reviewed sitting is written).
    expect(PHYS_HIGHER).toHaveLength(2189);
    expect(idHash(PHYS_HIGHER.map(card => card.id))).toBe('df204c985f1823c6c7080443f4ea60207e1d94db01eeb8e860d682c54c910670');
    expect(PHYS_ORDINARY).toHaveLength(1870);
    expect(idHash(PHYS_ORDINARY.map(card => card.id))).toBe('db39ff637b225bf8ce6e9e7aa3c952759a9f1b945863ce090076ffd508c36130');
    expect(physicsAdditionIds.size).toBe(2189 + 1870 - 570 - 563 + physicsAliasIds.length);
  });

  it('adds 2026 Geography and the Q6C routes without replacing a prior card id', () => {
    // The nine Q6C combination routes, added on top of the first frozen set,
    // are now withdrawn into the one Q6C card (choice is not a route).
    const addedHigherRoutes = new Set(geographyAliasedIds
      .filter(id => id.startsWith('geography-2021-hl-p2-q6c-')));
    expect(addedHigherRoutes.size).toBe(9);
    const yearOf = (id: string) => Number(id.split('-')[1]);
    expect(idHash(frozenIds('geography:higher', GEOGRAPHY_HIGHER).filter(id =>
      yearOf(id) <= 2025 && !addedHigherRoutes.has(id))))
      .toBe('db478deb519637edeacce1fd96db3cf50e893e7cf1e8a72cc28c40694b0281ea');
    expect(idHash(frozenIds('geography:ordinary', GEOGRAPHY_ORDINARY).filter(id => yearOf(id) <= 2025)))
      .toBe('2f6f346262b91ac1385b55c194b7940d927c207403fa00c0ada08e087fd227a9');
  });

  it('audits Chemistry without losing a card id or a student\'s progress', () => {
    const live = new Map([...CHEM_HIGHER, ...CHEM_ORDINARY].map(card => [card.id, card]));
    const count = (paper: string, status: string) => Object.values(chemistryLedger.papers[paper])
      .filter(record => record.status === status).length;
    // Every audited sitting's additions and withdrawals, pinned. A deferred sitting's record is its own
    // ("2022 HL deferred"): all its cards are new (chem-<year>-<lvl>-deferred-...), none withdrawn.
    expect(Object.keys(chemistryLedger.papers).sort())
      .toEqual(['2010 HL', '2010 OL', '2011 HL', '2011 OL', '2012 HL', '2012 OL', '2013 HL',
        '2013 OL', '2014 HL', '2014 OL', '2015 HL', '2015 OL', '2016 HL', '2016 OL', '2017 HL',
        '2017 OL', '2018 HL', '2018 OL', '2019 HL', '2019 OL', '2020 HL', '2020 OL', '2021 HL',
        '2021 OL', '2022 HL', '2022 HL deferred', '2022 OL', '2022 OL deferred', '2023 HL', '2023 HL deferred', '2023 OL', '2024 HL', '2024 OL', '2025 HL',
        '2025 OL', '2026 HL', '2026 OL']);
    expect([count('2022 HL deferred', 'added'), Object.keys(chemistryLedger.papers['2022 HL deferred']).length])
      .toEqual([89, 89]);
    expect([count('2022 OL deferred', 'added'), Object.keys(chemistryLedger.papers['2022 OL deferred']).length])
      .toEqual([65, 65]);
    expect([count('2023 HL deferred', 'added'), Object.keys(chemistryLedger.papers['2023 HL deferred']).length])
      .toEqual([132, 132]);
    expect([count('2026 HL', 'added'), count('2026 OL', 'added'), count('2025 HL', 'added'),
      count('2025 OL', 'added'), count('2024 HL', 'added'), count('2024 OL', 'added'),
      count('2023 HL', 'added'), count('2023 OL', 'added'), count('2022 HL', 'added'),
      count('2022 OL', 'added'), count('2021 HL', 'added'), count('2021 OL', 'added'),
      count('2020 HL', 'added'), count('2020 OL', 'added'), count('2019 OL', 'added'),
      count('2019 HL', 'added'), count('2018 OL', 'added'), count('2018 HL', 'added'),
      count('2017 OL', 'added'), count('2017 HL', 'added'), count('2016 OL', 'added'),
      count('2016 HL', 'added'), count('2015 OL', 'added'), count('2015 HL', 'added'),
      count('2014 OL', 'added'), count('2014 HL', 'added'), count('2013 OL', 'added'),
      count('2012 OL', 'added'), count('2013 HL', 'added'), count('2011 OL', 'added'),
      count('2012 HL', 'added'), count('2010 OL', 'added'), count('2011 HL', 'added'),
      count('2010 HL', 'added')])
      .toEqual([125, 83, 41, 18, 29, 22, 23, 27, 49, 21, 21, 11, 116, 98, 105, 101, 94, 113, 100, 96, 88, 97, 86, 96, 78, 96, 81, 81, 91, 82, 90, 77, 96, 95]);
    expect([count('2025 HL', 'corrected') + count('2025 HL', 'unchanged'),
      count('2025 HL', 'withdrawn')]).toEqual([103, 1]);
    expect([count('2025 OL', 'corrected') + count('2025 OL', 'unchanged'),
      count('2025 OL', 'withdrawn')]).toEqual([58, 9]);
    expect([count('2024 HL', 'corrected') + count('2024 HL', 'unchanged'),
      count('2024 HL', 'withdrawn')]).toEqual([99, 4]);
    expect([count('2024 OL', 'corrected') + count('2024 OL', 'unchanged'),
      count('2024 OL', 'withdrawn')]).toEqual([63, 1]);
    expect([count('2023 HL', 'corrected') + count('2023 HL', 'unchanged'),
      count('2023 HL', 'withdrawn')]).toEqual([108, 3]);
    expect([count('2023 OL', 'corrected') + count('2023 OL', 'unchanged'),
      count('2023 OL', 'withdrawn')]).toEqual([70, 14]);
    expect([count('2022 HL', 'corrected') + count('2022 HL', 'unchanged'),
      count('2022 HL', 'withdrawn')]).toEqual([75, 7]);
    expect([count('2022 OL', 'corrected') + count('2022 OL', 'unchanged'),
      count('2022 OL', 'withdrawn')]).toEqual([69, 2]);
    expect([count('2021 HL', 'corrected') + count('2021 HL', 'unchanged'),
      count('2021 HL', 'withdrawn')]).toEqual([102, 4]);
    expect([count('2021 OL', 'corrected') + count('2021 OL', 'unchanged'),
      count('2021 OL', 'withdrawn')]).toEqual([95, 9]);
    expect([count('2020 HL', 'corrected') + count('2020 HL', 'unchanged'),
      count('2020 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2020 OL', 'corrected') + count('2020 OL', 'unchanged'),
      count('2020 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2019 OL', 'corrected') + count('2019 OL', 'unchanged'),
      count('2019 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2019 HL', 'corrected') + count('2019 HL', 'unchanged'),
      count('2019 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2018 OL', 'corrected') + count('2018 OL', 'unchanged'),
      count('2018 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2018 HL', 'corrected') + count('2018 HL', 'unchanged'),
      count('2018 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2017 OL', 'corrected') + count('2017 OL', 'unchanged'),
      count('2017 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2017 HL', 'corrected') + count('2017 HL', 'unchanged'),
      count('2017 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2016 OL', 'corrected') + count('2016 OL', 'unchanged'),
      count('2016 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2016 HL', 'corrected') + count('2016 HL', 'unchanged'),
      count('2016 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2015 OL', 'corrected') + count('2015 OL', 'unchanged'),
      count('2015 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2015 HL', 'corrected') + count('2015 HL', 'unchanged'),
      count('2015 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2014 OL', 'corrected') + count('2014 OL', 'unchanged'),
      count('2014 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2014 HL', 'corrected') + count('2014 HL', 'unchanged'),
      count('2014 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2013 OL', 'corrected') + count('2013 OL', 'unchanged'),
      count('2013 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2012 OL', 'corrected') + count('2012 OL', 'unchanged'),
      count('2012 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2013 HL', 'corrected') + count('2013 HL', 'unchanged'),
      count('2013 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2011 OL', 'corrected') + count('2011 OL', 'unchanged'),
      count('2011 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2012 HL', 'corrected') + count('2012 HL', 'unchanged'),
      count('2012 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2010 OL', 'corrected') + count('2010 OL', 'unchanged'),
      count('2010 OL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2011 HL', 'corrected') + count('2011 HL', 'unchanged'),
      count('2011 HL', 'withdrawn')]).toEqual([0, 0]);
    expect([count('2010 HL', 'corrected') + count('2010 HL', 'unchanged'),
      count('2010 HL', 'withdrawn')]).toEqual([0, 0]);
    // Every id the ledger keeps or adds is live, under its sitting's prefix.
    for (const [paper, records] of Object.entries(chemistryLedger.papers)) {
      const [year, level] = paper.split(' ');
      for (const [id, record] of Object.entries(records)) {
        expect(id.startsWith(`chem-${year}-${level.toLowerCase()}-`), id).toBe(true);
        if (record.status === 'withdrawn') {
          // Withdrawn: gone from the deck, its progress read by a live card
          // of the same sitting through a one-step alias.
          expect(live.has(id), `${id} is withdrawn but still built`).toBe(false);
          expect(CARD_ID_ALIASES[id], `${id} has no progress alias`).toBe(record.replacementId);
          const target = live.get(record.replacementId ?? '');
          expect(target?.year, `${id} aliases a card of another year`).toBe(Number(year));
          expect(target?.level, `${id} aliases a card of another level`)
            .toBe(level === 'HL' ? 'higher' : 'ordinary');
        } else {
          expect(live.has(id), `${id} is ${record.status} but not built`).toBe(true);
        }
      }
    }
  });

  it('adds the reviewed Geography parts on top of the frozen 754 without replacing any', () => {
    /* 2026-10-11/12: 2026 Higher (+53), 2026 Ordinary (+78), 2025 Higher
     * (+63), 2025 Ordinary (+79), 2024 Higher (+61), 2024 Ordinary (+93),
     * 2023 Higher (+68), 2023 Ordinary (+80), 2022 Higher (+67), 2022
     * Ordinary (+89), 2021 Higher (+65), 2021 Ordinary (+87), 2020 Higher
     * (+125), 2020 Ordinary (+126; no 2020 card shipped before), 2019
     * Higher (+121), 2019 Ordinary (+138), 2018 Higher (+130), 2018
     * Ordinary (+131), 2017 Higher (+125), 2017 Ordinary (+130), 2016
     * Higher (+108), 2016 Ordinary (+128), 2015 Higher (+113), 2015
     * Ordinary (+107), 2014 Higher (+110), 2014 Ordinary (+125), 2013
     * Higher (+111), 2013 Ordinary (+102), 2012 Higher (+110), 2012
     * Ordinary (+115), 2011 Higher (+101), 2011 Ordinary (+133), 2010
     * Higher (+106) and 2010 Ordinary (+114; none shipped before any of
     * these), the 2010-2025 sittings
     * including the tasks whose map/legend/aerial companions are now wired,
     * each reviewed page by page against its scheme. Every addition is a new, unique ID that never reuses an
     * original ID; every reviewed sitting's shipped IDs are still present,
     * live or (a choose-N combination card) through a progress alias. */
    // + the carded deferred sittings, all new ids (2022 Higher 120, 2023 Higher 124, 2024 Higher 124,
    // 2025 Higher 120).
    expect(geographyAdditionIds.size).toBe(3492 + 120 + 124 + 124 + 120);
    const all = [...GEOGRAPHY_HIGHER, ...GEOGRAPHY_ORDINARY];
    const ids = all.map(card => card.id);
    expect(new Set(ids).size).toBe(ids.length);
    const flat = geographyReview.reviewedSittings.flatMap(sitting => sitting.addedIds);
    expect(flat).toHaveLength(geographyAdditionIds.size);
    for (const id of geographyAdditionIds) {
      expect(ids, id).toContain(id);
      expect(geographyLegacyIds.has(id), id).toBe(false);
    }
    for (const id of geographyLegacyIds) {
      expect(ids.includes(id) || ids.includes(CARD_ID_ALIASES[id] ?? ''), id).toBe(true);
    }
    const aliasedAt = (level: string) => geographyAliasedIds.filter(id => id.includes(level)).length;
    expect(GEOGRAPHY_HIGHER).toHaveLength(445 - aliasedAt('-hl-') + GEOGRAPHY_HIGHER
      .filter(card => geographyAdditionIds.has(card.id)).length);
    expect(GEOGRAPHY_ORDINARY).toHaveLength(309 - aliasedAt('-ol-') + GEOGRAPHY_ORDINARY
      .filter(card => geographyAdditionIds.has(card.id)).length);
  });

  it('added the Art choose-two routes without replacing an id, and withdrew them onto Q4(a)', () => {
    // The nine heading-pair routes were added on top of the original Ordinary
    // identity; one card per printed task now withdraws them onto
    // art-2025-ol-q4-a, so they live on as alias keys of the frozen set.
    const frozen = frozenIds('art:ordinary', ART_ORDINARY);
    const routes = new Set(frozen.filter(id => id.startsWith('art-2025-ol-q4-a-')));
    expect(routes.size).toBe(9);
    for (const id of routes) expect(CARD_ID_ALIASES[id]).toBe('art-2025-ol-q4-a');
    expect(idHash(frozen.filter(id => !routes.has(id))))
      .toBe('e5403f6e685e0133ad94ef321f97a77f96127c2ee3570395e00662d7719ddbd5');
  });
});


describe('Maths launch integration preservation', () => {
  const live = [...MATHS_HIGHER, ...MATHS_ORDINARY, ...MATHS_FOUNDATION];
  const ids = new Set(live.map(c => c.id));
  it('retains every launched identity or its directly reviewed successor', () => {
    for (const id of mathsFrozen) expect(ids.has(id) || ids.has(CARD_ID_ALIASES[id]), id).toBe(true);
    expect(mathsFrozen.size).toBe(854);
  });
  it('consolidates only the 218 recorded choice duplicates and preserves their progress', () => {
    expect(Object.keys(mathsLaunchReview.choiceAliases)).toHaveLength(218);
    for (const g of mathsChoicePolicy.groups) {
      expect(g.legacyIds.filter(id => ids.has(id))).toEqual([g.canonicalId]);
      for (const id of g.legacyIds.filter(id => id !== g.canonicalId)) expect(CARD_ID_ALIASES[id]).toBe(g.canonicalId);
    }
    for (const id of mathsNewAliases) expect(ids.has(CARD_ID_ALIASES[id]), id).toBe(true);
    expect(MATHS_FOUNDATION).toHaveLength(1137);
  });
});
