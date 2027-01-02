/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — deck structure and SAMPLE content.
 *
 * These five cards are a SAMPLE SLICE, not full coverage — but they are real.
 * Every question, every marking point and every mark value is transcribed from
 * `examiner-reports/biology/2025-hl-marking-scheme.md`, and both figures are real
 * crops from the 2025 Higher Level paper, opened and checked by eye before being
 * bound (the Biology corpus has four known duplicate-crop pairs, and the alveolus
 * file is one of them — it holds the Rhizopus crop, so it is not used here).
 * Nothing is drawn, approximated or invented. Topics without cards report
 * themselves as not built yet rather than being padded.
 *
 * The taxonomy IS real: these are the twelve units of the redeveloped Leaving
 * Certificate Biology specification (NCCA, introduced September 2025, first
 * examined June 2027), extracted from the specification PDF itself. The old
 * Unit One / Two / Three syllabus was examined for the last time in June 2026,
 * so there is no cohort left for whom the old taxonomy is correct.
 */

import { MARK_BANK_LEVEL_LABELS, type MarkBankLevel, type SecCard, type SecDiagramCard } from '../../types/markBank';
import { loadPictureCuts, withPictureCuts } from './pictureCuts';
import { LCA_SUBJECTS } from '../subjectData';
import { CURRICULUM } from '../../curriculum';
import biologySource from '../../data/curriculum/studyTopics/biology.json';
import { strandHeading } from '../../data/curriculum/studyTopics';
import DECK_SIZES from './cards/sizes.json';
import { JUNIOR_DECKS } from './cards/juniorDecks';
import { JUNIOR_RELEASED_SUBJECT_IDS } from './juniorRelease';


export interface TopicRef {
  id: string;
  code: string;
  title: string;
}

export interface StrandRef {
  id: string;
  label: string;
  title: string;
  topics: TopicRef[];
  /** Mathematics at Higher and Ordinary: the paper this row gathers ("Paper 1"), its topics holding only the
   *  questions that paper printed (curriculumMenu.ts). A topic inside it is labelled by the paper. */
  paper?: 1 | 2;
}

/**
 * English still uses the outgoing syllabus taxonomy through the 2028 exam.
 * Adapt the canonical curriculum data instead of maintaining a second English
 * list in Mark Bank. `curriculumRegistry.ts` currently imports this catalogue
 * to build redeveloped specifications, so importing the registry here would be
 * a cycle; `curriculum.ts` is its canonical legacy adapter and the one safe
 * dependency at this boundary.
 */
const englishCurriculum = CURRICULUM.find(subject => subject.id === 'english');
if (!englishCurriculum) throw new Error('Canonical English curriculum is missing');
const irishCurriculum = CURRICULUM.find(subject => subject.id === 'irish');
if (!irishCurriculum) throw new Error('Canonical Irish curriculum is missing');
const artCurriculum = CURRICULUM.find(subject => subject.id === 'art');
if (!artCurriculum) throw new Error('Canonical Art curriculum is missing');
const geographyCurriculum = CURRICULUM.find(subject => subject.id === 'geography');
if (!geographyCurriculum) throw new Error('Canonical Geography curriculum is missing');
const lcvpCurriculum = CURRICULUM.find(subject => subject.id === 'lcvp-link-modules');
if (!lcvpCurriculum) throw new Error('Canonical LCVP Link Modules curriculum is missing');
const frenchCurriculum = CURRICULUM.find(subject => subject.id === 'french');
if (!frenchCurriculum) throw new Error('Canonical French curriculum is missing');
const germanCurriculum = CURRICULUM.find(subject => subject.id === 'german');
if (!germanCurriculum) throw new Error('Canonical German curriculum is missing');
const italianCurriculum = CURRICULUM.find(subject => subject.id === 'italian');
if (!italianCurriculum) throw new Error('Canonical Italian curriculum is missing');
const appliedMathsCurriculum = CURRICULUM.find(subject => subject.id === 'applied-mathematics');
if (!appliedMathsCurriculum) throw new Error('Canonical Applied Mathematics curriculum is missing');
const dcgCurriculum = CURRICULUM.find(subject => subject.id === 'design-and-communication-graphics');
if (!dcgCurriculum) throw new Error('Canonical Design and Communication Graphics curriculum is missing');
const spanishCurriculum = CURRICULUM.find(subject => subject.id === 'spanish');
if (!spanishCurriculum) throw new Error('Canonical Spanish curriculum is missing');
const russianCurriculum = CURRICULUM.find(subject => subject.id === 'russian');
if (!russianCurriculum) throw new Error('Canonical Russian curriculum is missing');
const japaneseCurriculum = CURRICULUM.find(subject => subject.id === 'japanese');
if (!japaneseCurriculum) throw new Error('Canonical Japanese curriculum is missing');
const polishCurriculum = CURRICULUM.find(subject => subject.id === 'polish');
if (!polishCurriculum) throw new Error('Canonical Polish curriculum is missing');
const portugueseCurriculum = CURRICULUM.find(subject => subject.id === 'portuguese');
if (!portugueseCurriculum) throw new Error('Canonical Portuguese curriculum is missing');
const romanianCurriculum = CURRICULUM.find(subject => subject.id === 'romanian');
if (!romanianCurriculum) throw new Error('Canonical Romanian curriculum is missing');
const dutchCurriculum = CURRICULUM.find(subject => subject.id === 'dutch');
if (!dutchCurriculum) throw new Error('Canonical Dutch curriculum is missing');
const hungarianCurriculum = CURRICULUM.find(subject => subject.id === 'hungarian');
if (!hungarianCurriculum) throw new Error('Canonical Hungarian curriculum is missing');
const bulgarianCurriculum = CURRICULUM.find(subject => subject.id === 'bulgarian');
if (!bulgarianCurriculum) throw new Error('Canonical Bulgarian curriculum is missing');
const slovakianCurriculum = CURRICULUM.find(subject => subject.id === 'slovakian');
if (!slovakianCurriculum) throw new Error('Canonical Slovakian curriculum is missing');
const swedishCurriculum = CURRICULUM.find(subject => subject.id === 'swedish');
if (!swedishCurriculum) throw new Error('Canonical Swedish curriculum is missing');
const malteseCurriculum = CURRICULUM.find(subject => subject.id === 'maltese');
if (!malteseCurriculum) throw new Error('Canonical Maltese curriculum is missing');
const estonianCurriculum = CURRICULUM.find(subject => subject.id === 'estonian');
if (!estonianCurriculum) throw new Error('Canonical Estonian curriculum is missing');
const finnishCurriculum = CURRICULUM.find(subject => subject.id === 'finnish');
if (!finnishCurriculum) throw new Error('Canonical Finnish curriculum is missing');
const croatianCurriculum = CURRICULUM.find(subject => subject.id === 'croatian');
if (!croatianCurriculum) throw new Error('Canonical Croatian curriculum is missing');
const danishCurriculum = CURRICULUM.find(subject => subject.id === 'danish');
if (!danishCurriculum) throw new Error('Canonical Danish curriculum is missing');
const slovenianCurriculum = CURRICULUM.find(subject => subject.id === 'slovenian');
if (!slovenianCurriculum) throw new Error('Canonical Slovenian curriculum is missing');
const lithuanianCurriculum = CURRICULUM.find(subject => subject.id === 'lithuanian');
if (!lithuanianCurriculum) throw new Error('Canonical Lithuanian curriculum is missing');
const latvianCurriculum = CURRICULUM.find(subject => subject.id === 'latvian');
if (!latvianCurriculum) throw new Error('Canonical Latvian curriculum is missing');
const czechCurriculum = CURRICULUM.find(subject => subject.id === 'czech');
if (!czechCurriculum) throw new Error('Canonical Czech curriculum is missing');
const classicalStudiesCurriculum = CURRICULUM.find(subject => subject.id === 'classical-studies');
if (!classicalStudiesCurriculum) throw new Error('Canonical Classical Studies curriculum is missing');
const latinCurriculum = CURRICULUM.find(subject => subject.id === 'latin');
if (!latinCurriculum) throw new Error('Canonical Latin curriculum is missing');
const arabicCurriculum = CURRICULUM.find(subject => subject.id === 'arabic');
if (!arabicCurriculum) throw new Error('Canonical Arabic curriculum is missing');
const hebrewStudiesCurriculum = CURRICULUM.find(subject => subject.id === 'hebrew-studies');
if (!hebrewStudiesCurriculum) throw new Error('Canonical Hebrew Studies curriculum is missing');
const ancientGreekCurriculum = CURRICULUM.find(subject => subject.id === 'ancient-greek');
if (!ancientGreekCurriculum) throw new Error('Canonical Ancient Greek curriculum is missing');
const modernGreekCurriculum = CURRICULUM.find(subject => subject.id === 'modern-greek');
const ukrainianCurriculum = CURRICULUM.find(subject => subject.id === 'ukrainian');
const mandarinChineseCurriculum = CURRICULUM.find(subject => subject.id === 'mandarin-chinese');
const physicalEducationCurriculum = CURRICULUM.find(subject => subject.id === 'physical-education');
if (!physicalEducationCurriculum) throw new Error('Canonical Physical Education curriculum is missing');
if (!modernGreekCurriculum) throw new Error('Canonical Modern Greek curriculum is missing');
const accountingCurriculum = CURRICULUM.find(subject => subject.id === 'accounting');
if (!accountingCurriculum) throw new Error('Canonical Accounting curriculum is missing');

// As for English above, this catalogue is an input to curriculumRegistry.
// Cards resolve the specification by examination year in their lazy factory.
export const ACCOUNTING_STRANDS: StrandRef[] = accountingCurriculum.strands.map(strand => ({
  id: strand.id, label: 'Accounting', title: strand.name,
  topics: strand.subtopics.filter(topic => Boolean(topic.id)).map(topic => ({
    id: topic.id!, code: topic.id!.replace(/^accounting-/, '').replaceAll('-', '.'), title: topic.name,
  })),
}));

// Put the live Paper 1 areas first. The canonical curriculum starts with the
// much larger Paper 2 catalogue, which otherwise buries all 19 available
// cards below nearly one hundred disabled topic rows on a phone.
const englishDisplayPriority = new Map([
  ['english-10', 0], // Comprehending — Section I
  ['english-9', 1],  // Composing — Section II
]);

export const ENGLISH_STRANDS: StrandRef[] = [...englishCurriculum.strands]
  .sort((a, b) =>
    (englishDisplayPriority.get(a.id) ?? 2) - (englishDisplayPriority.get(b.id) ?? 2))
  .map(strand => ({
  id: strand.id,
  label: strand.id === 'english-9' || strand.id === 'english-10' ? 'Paper 1' : 'Paper 2',
  title: strand.name,
  topics: strand.subtopics
    .filter((topic): topic is { id: string; name: string } => Boolean(topic.id))
    .map(topic => ({
      id: topic.id,
      code: topic.id.replace(/^english-(\d+)-/, '$1.'),
      title: topic.name,
    })),
  }));

/**
 * Keep the canonical Gaeilge names and taxonomy. The board shows authored
 * topics for the selected level; a hidden empty row makes no claim that the
 * historical archive is complete.
 */
export const IRISH_STRANDS: StrandRef[] = irishCurriculum.strands.map(strand => ({
  id: strand.id,
  label: strand.id === 'irish-1' || strand.id === 'irish-2' ? 'Páipéar 1' :
    strand.id === 'irish-0' ? 'Béaltriail' : strand.id === 'irish-9' ? 'Bonnleibhéal' : 'Páipéar 2',
  title: strand.name,
  topics: strand.subtopics
    .filter((topic): topic is { id: string; name: string } => Boolean(topic.id))
    .map(topic => ({
      id: topic.id,
      code: topic.id.replace(/^irish-(\d+)-/, '$1.'),
      title: topic.name,
    })),
}));

/**
 * The written Art paper examines the three Visual Studies content areas. Keep
 * their canonical curriculum ids while omitting Research/Create/Respond rows,
 * which belong to coursework and the practical examination rather than this
 * complete written-paper deck. `art-6-4` is the registry's catch-all filing
 * bucket, not another examinable content area; every 2021–2026 question has a
 * more specific home, so showing it as “Being built” would falsely make this
 * complete corpus look unfinished.
 */
const artSection = new Map([
  ['art-6', { order: 0, label: 'Section A', title: "Today's World" }],
  ['art-4', { order: 1, label: 'Section B', title: 'Europe and the Wider World' }],
  ['art-5', { order: 2, label: 'Section C', title: 'Ireland and the Wider World' }],
]);

export const ART_STRANDS: StrandRef[] = artCurriculum.strands
  .filter(strand => artSection.has(strand.id))
  .sort((a, b) => artSection.get(a.id)!.order - artSection.get(b.id)!.order)
  .map(strand => ({
    id: strand.id,
    label: artSection.get(strand.id)!.label,
    title: artSection.get(strand.id)!.title,
    topics: strand.subtopics
      .filter((topic): topic is { id: string; name: string } =>
        Boolean(topic.id) && topic.id !== 'art-6-4')
      .map(topic => ({
        id: topic.id,
        code: topic.id.replace(/^art-(\d+)-/, '$1.'),
        title: topic.name,
      })),
  }));

/** The 2021–2025 papers use the outgoing nine-unit Geography syllabus. */
export const GEOGRAPHY_STRANDS: StrandRef[] = geographyCurriculum.strands.map(strand => ({
  id: strand.id,
  label: strand.name.startsWith('Optional') ? 'Optional unit'
    : strand.name.startsWith('Elective') ? 'Elective unit' : 'Core unit',
  title: strand.name.replace(/^(?:Core|Elective|Optional) Unit \d+:\s*/, ''),
  topics: strand.subtopics
    .filter((topic): topic is { id: string; name: string } => Boolean(topic.id))
    .map(topic => ({
      id: topic.id,
      code: topic.id.replace(/^geography-(\d+)-/, '$1.'),
      title: topic.name,
    })),
}));

/** Canonical legacy adapter at the registry/deck cycle boundary; the lazy
 * card factory resolves and validates the specification for every exam year. */
const politicsCurriculum = CURRICULUM.find(subject => subject.id === 'politics-and-society');
if (!politicsCurriculum) throw new Error('Canonical Politics curriculum is missing');
export const POLITICS_STRANDS: StrandRef[] = politicsCurriculum.strands.map((strand, index) => ({
  id: strand.id, label: `Strand ${index + 1}`, title: strand.name,
  topics: strand.subtopics.filter((topic): topic is { id: string; name: string } => Boolean(topic.id))
    .map(topic => ({ id: topic.id, code: topic.id.replace('politics-and-society-', ''), title: topic.name })),
}));

/** The redeveloped specification's own structure, verbatim from the spec. */
export const STRANDS: StrandRef[] = biologySource.groups.map(group => ({
  id: group.id, ...strandHeading(group.title),
  topics: group.topics.map(({ id, code, title }) => ({ id, code, title })),
}));

/** The redeveloped Leaving Certificate Chemistry specification (NCCA, introduced
 *  September 2025, first examined June 2027), read from the specification PDF.
 *  Five strands, twenty units. Note the spec numbers its units with a trailing
 *  dot ("1.1.") — the codes here drop it for display consistency with Biology. */
export const CHEMISTRY_STRANDS: StrandRef[] = [
  {
    id: 'cu', label: 'Unifying strand', title: 'The Nature of Science',
    topics: [
      { id: 'chem-u1', code: 'U1', title: 'Understanding about chemistry' },
      { id: 'chem-u2', code: 'U2', title: 'Investigating in chemistry' },
      { id: 'chem-u3', code: 'U3', title: 'Chemistry in society' },
      { id: 'chem-u4', code: 'U4', title: 'Abstraction to representation' },
    ],
  },
  {
    id: 'cs1', label: 'Strand 1', title: 'Nature of Matter',
    topics: [
      { id: 'chem-1-1', code: '1.1', title: 'Matter' },
      { id: 'chem-1-2', code: '1.2', title: 'Atomic structure' },
      { id: 'chem-1-3', code: '1.3', title: 'The periodic table' },
      { id: 'chem-1-4', code: '1.4', title: 'Quantifying matter' },
    ],
  },
  {
    id: 'cs2', label: 'Strand 2', title: 'Behaviour of Matter',
    topics: [
      { id: 'chem-2-1', code: '2.1', title: 'Chemical bonding' },
      { id: 'chem-2-2', code: '2.2', title: 'Intermolecular forces and molecular shapes' },
      { id: 'chem-2-3', code: '2.3', title: 'Behaviour of gases' },
      { id: 'chem-2-4', code: '2.4', title: 'Hydrocarbons' },
    ],
  },
  {
    id: 'cs3', label: 'Strand 3', title: 'Interactions of Matter',
    topics: [
      { id: 'chem-3-1', code: '3.1', title: 'Thermochemistry' },
      { id: 'chem-3-2', code: '3.2', title: 'Rates of reaction' },
      { id: 'chem-3-3', code: '3.3', title: 'Chemical equilibrium' },
      { id: 'chem-3-4', code: '3.4', title: 'Acid-base systems' },
      { id: 'chem-3-5', code: '3.5', title: 'Electrochemistry' },
    ],
  },
  {
    id: 'cs4', label: 'Strand 4', title: 'Matter in our World',
    topics: [
      { id: 'chem-4-1', code: '4.1', title: 'Volumetric analysis' },
      { id: 'chem-4-2', code: '4.2', title: 'Reactivity of organic compounds' },
      { id: 'chem-4-3', code: '4.3', title: 'Our chemical environment' },
    ],
  },
];


/** The redeveloped Leaving Certificate Physics specification (NCCA, introduced
 *  September 2025, first examined June 2027), read from the specification PDF.
 *  Five strands, thirty units.
 *
 *  ONE DEPARTURE FROM THE DOCUMENT, and it is the document's error, not a
 *  reading of it: the spec prints "U4." twice — once for Modelling in Physics
 *  and again for Unit analysis — and contains no U5 anywhere. They are plainly
 *  separate units, with their own learning outcomes (generating and verifying
 *  models; dimensional analysis and order-of-magnitude estimates), so the second
 *  is numbered U5 here. Anything citing the printed code should expect U4. */
export const PHYSICS_STRANDS: StrandRef[] = [
  {
    id: 'pu', label: 'Unifying strand', title: 'The Nature of Science',
    topics: [
      { id: 'phys-u1', code: 'U1', title: 'Scientific knowledge' },
      { id: 'phys-u2', code: 'U2', title: 'Investigating in science' },
      { id: 'phys-u3', code: 'U3', title: 'Science in society' },
      { id: 'phys-u4', code: 'U4', title: 'Modelling in Physics' },
      { id: 'phys-u5', code: 'U5', title: 'Unit analysis' },
    ],
  },
  {
    id: 'ps1', label: 'Strand 1', title: 'Forces and Motion: Kinematics and Dynamics',
    topics: [
      { id: 'phys-1-1', code: '1.1', title: 'Particle motion in a straight line' },
      { id: 'phys-1-2', code: '1.2', title: 'Forces acting on a particle' },
      { id: 'phys-1-3', code: '1.3', title: 'Stretching and compressing objects' },
      { id: 'phys-1-4', code: '1.4', title: 'A work-energy model for analysing particle motion' },
      { id: 'phys-1-5', code: '1.5', title: 'Forces acting in a gravitational field' },
      { id: 'phys-1-6', code: '1.6', title: 'Uniform circular motion' },
    ],
  },
  {
    id: 'ps2', label: 'Strand 2', title: 'Wave Motion and Energy Transfer',
    topics: [
      { id: 'phys-2-1', code: '2.1', title: 'The transfer of heat energy and temperature change' },
      { id: 'phys-2-2', code: '2.2', title: 'Travelling waves as models of disturbances' },
      { id: 'phys-2-3', code: '2.3', title: 'Wave behaviour caused by interaction with the environment' },
      { id: 'phys-2-4', code: '2.4', title: 'Electromagnetic energy' },
      { id: 'phys-2-5', code: '2.5', title: 'Sound energy' },
      { id: 'phys-2-6', code: '2.6', title: 'Principle of superposition of waves' },
      { id: 'phys-2-7', code: '2.7', title: 'Wave effects' },
    ],
  },
  {
    id: 'ps3', label: 'Strand 3', title: 'Electric and Magnetic Fields and their Interactions',
    topics: [
      { id: 'phys-3-1', code: '3.1', title: 'Charge interactions' },
      { id: 'phys-3-2', code: '3.2', title: 'Modelling electric fields' },
      { id: 'phys-3-3', code: '3.3', title: 'Electric circuits' },
      { id: 'phys-3-4', code: '3.4', title: 'Magnetic fields around permanent and temporary magnets' },
      { id: 'phys-3-5', code: '3.5', title: 'The force on a current-carrying conductor in a magnetic field' },
      { id: 'phys-3-6', code: '3.6', title: 'Induced potential difference and the generator effect' },
    ],
  },
  {
    id: 'ps4', label: 'Strand 4', title: 'Modern Physics: Atomic and Nuclear',
    topics: [
      { id: 'phys-4-1', code: '4.1', title: 'The electron' },
      { id: 'phys-4-2', code: '4.2', title: 'Photoelectric emission and X-ray production' },
      { id: 'phys-4-3', code: '4.3', title: 'Early models of the atom' },
      { id: 'phys-4-4', code: '4.4', title: 'Radioactivity' },
      { id: 'phys-4-5', code: '4.5', title: 'Mass-energy equivalence' },
      { id: 'phys-4-6', code: '4.6', title: 'Harnessing energy from nuclear processes' },
    ],
  },
];

/** Agricultural Science, from the NCCA specification (the 2019 document, first
 *  examined 2021 — so every paper in the corpus sits on this one spec, with no
 *  syllabus change to straddle).
 *
 *  Four strands: a unifying Scientific practices strand whose outcomes permeate
 *  the other three, then Soils, Crops and Animals. Strands 2-4 each carry one
 *  topic that the spec itself subdivides a level deeper — Soil properties into
 *  chemical/physical/biological, and Production into its three stages — and
 *  those subdivisions are kept, because they are how the papers actually
 *  examine: a soil question is a chemistry question or a biology question, and
 *  filing both under "Properties" would hide the distinction the student needs.
 *
 *  The Individual Investigative Study is deliberately absent. It is 100 of the
 *  subject's 400 marks, but it is coursework marked on banded descriptors with
 *  no named answer, so it can never become a card. The deck covers the 300-mark
 *  written paper and the UI should not imply otherwise. */
export const AGRICULTURAL_SCIENCE_STRANDS: StrandRef[] = [
  {
    id: 'as1', label: 'Strand 1', title: 'Scientific practices',
    topics: [
      { id: 'agsci-1-1', code: '1.1', title: 'Hypothesising' },
      { id: 'agsci-1-2', code: '1.2', title: 'Experimenting' },
      { id: 'agsci-1-3', code: '1.3', title: 'Evaluating evidence' },
      { id: 'agsci-1-4', code: '1.4', title: 'Communicating' },
      { id: 'agsci-1-5', code: '1.5', title: 'Working safely' },
    ],
  },
  {
    id: 'as2', label: 'Strand 2', title: 'Soils',
    topics: [
      { id: 'agsci-2-1', code: '2.1', title: 'Formation and classification' },
      { id: 'agsci-2-2-1', code: '2.2.1', title: 'Properties — chemical' },
      { id: 'agsci-2-2-2', code: '2.2.2', title: 'Properties — physical' },
      { id: 'agsci-2-2-3', code: '2.2.3', title: 'Properties — biological' },
      { id: 'agsci-2-3', code: '2.3', title: 'Management' },
    ],
  },
  {
    id: 'as3', label: 'Strand 3', title: 'Crops',
    topics: [
      { id: 'agsci-3-1', code: '3.1', title: 'Plant physiology' },
      { id: 'agsci-3-2', code: '3.2', title: 'Classification/identification' },
      { id: 'agsci-3-3-1', code: '3.3.1', title: 'Production — establishment' },
      { id: 'agsci-3-3-2', code: '3.3.2', title: 'Production — management' },
      { id: 'agsci-3-3-3', code: '3.3.3', title: 'Production — harvesting' },
    ],
  },
  {
    id: 'as4', label: 'Strand 4', title: 'Animals',
    topics: [
      { id: 'agsci-4-1', code: '4.1', title: 'Animal physiology' },
      { id: 'agsci-4-2', code: '4.2', title: 'Classification/identification' },
      { id: 'agsci-4-3-1', code: '4.3.1', title: 'Production — system/enterprise' },
      { id: 'agsci-4-3-2', code: '4.3.2', title: 'Production — management' },
      { id: 'agsci-4-3-3', code: '4.3.3', title: 'Production — animal husbandry' },
    ],
  },
];

/** Every subject the deck covers, with the strand structure of its own
 *  specification. Card topicIds are namespaced by subject, so a card can only
 *  ever be filed under a unit of the subject it belongs to. */
/**
 * Leaving Certificate Business, the 1999 syllabus, as its seven units.
 *
 * Topic codes are the numbered taxonomy already carried in curriculum.ts rather
 * than an invented one, so a card's topicId resolves against the same headings
 * the rest of the app uses.
 *
 * ABQ cards carry their case study and are filed under the relevant syllabus
 * topic. Source-reviewed rubric cards preserve the published response
 * allocations and provide access to the official scheme after reveal.
 */
export const BUSINESS_STRANDS: StrandRef[] = [
  {
    id: 'bus1', label: 'Unit 1', title: 'People in Business',
    topics: [
      { id: 'business-0-12', code: '1.1', title: 'People in business & contract law' },
      { id: 'business-0-13', code: '1.2', title: 'Conflict resolution — the consumer' },
      { id: 'business-0-14', code: '1.3', title: 'Conflict resolution — industrial relations' },
    ],
  },
  {
    id: 'bus2', label: 'Unit 2', title: 'Enterprise',
    topics: [
      { id: 'business-1-5', code: '2.1', title: 'Enterprise' },
    ],
  },
  {
    id: 'bus3', label: 'Unit 3', title: 'Managing 1',
    topics: [
      { id: 'business-2-11', code: '3.1', title: 'Management skills — leading & motivating' },
      { id: 'business-2-12', code: '3.2', title: 'Management skills — communication & ICT' },
      { id: 'business-2-13', code: '3.3', title: 'Management activities — planning, organising, controlling' },
    ],
  },
  {
    id: 'bus4', label: 'Unit 4', title: 'Managing 2',
    topics: [
      { id: 'business-3-16', code: '4.1', title: 'Finance & cash-flow management' },
      { id: 'business-3-17', code: '4.2', title: 'Insurance' },
      { id: 'business-3-18', code: '4.3', title: 'Taxation' },
      { id: 'business-3-19', code: '4.4', title: 'Ratio analysis & monitoring the business' },
      { id: 'business-3-20', code: '4.5', title: 'Human resource management' },
      { id: 'business-3-21', code: '4.6', title: 'Managing change & TQM' },
    ],
  },
  {
    id: 'bus5', label: 'Unit 5', title: 'Business in Action',
    topics: [
      { id: 'business-4-14', code: '5.1', title: 'Identifying opportunities & new product development' },
      { id: 'business-4-15', code: '5.2', title: 'Getting started in business' },
      { id: 'business-4-16', code: '5.3', title: 'Marketing — research & segmentation' },
      { id: 'business-4-17', code: '5.4', title: 'Marketing — the 4 Ps' },
      { id: 'business-4-18', code: '5.5', title: 'Business expansion' },
      { id: 'business-4-19', code: 'ABQ', title: 'Applied Business Question' },
    ],
  },
  {
    id: 'bus6', label: 'Unit 6', title: 'Domestic Environment',
    topics: [
      { id: 'business-5-13', code: '6.1', title: 'Categories of industry' },
      { id: 'business-5-14', code: '6.2', title: 'Ownership structures' },
      { id: 'business-5-15', code: '6.3', title: 'Business, government & the economy' },
      { id: 'business-5-16', code: '6.4', title: 'Community development' },
      { id: 'business-5-17', code: '6.5', title: 'Business ethics & social responsibility' },
    ],
  },
  {
    id: 'bus7', label: 'Unit 7', title: 'International Environment',
    topics: [
      { id: 'business-6-13', code: '7.1', title: 'International trade' },
      { id: 'business-6-14', code: '7.2', title: 'The European Union' },
      { id: 'business-6-15', code: '7.3', title: 'Global business' },
    ],
  },
];

/**
 * Leaving Certificate Home Economics — Scientific and Social.
 *
 * Three core areas and three electives, named as the marking scheme names them:
 * "Elective 1 - Home Design and Management", "Elective 2 - Textiles, Fashion and
 * Design", "Elective 3 - Social Studies". A candidate answers ONE elective, which
 * is why Section C carries 291 of the deck's 569 cards across all three.
 *
 * The ids and the topic TITLES are the ones curriculum.ts already publishes for
 * this subject, so the deck and the curriculum registry name the same node the
 * same way rather than drifting into two vocabularies for one syllabus. What
 * differs is the grouping: curriculum.ts files all three electives under one
 * "Electives" strand, and the paper does not — a candidate answers ONE elective,
 * which the marking scheme heads "Elective 1 - Home Design and Management" and
 * so on. Splitting them that way is why "Elective N:" is dropped from the topic
 * titles; the strand carries it.
 *
 * 3-0 to 3-2 are absent because they are the elective headings themselves, and
 * no card was ever filed on a heading.
 */
export const HOME_ECONOMICS_STRANDS: StrandRef[] = [
  {
    id: 'he-core1', label: 'Core 1', title: 'Food Studies',
    topics: [
      { id: 'home-economics-0-1', code: '1.1', title: 'Diet & Health' },
      { id: 'home-economics-0-2', code: '1.2', title: 'Food Science & Properties of Food' },
      { id: 'home-economics-0-3', code: '1.3', title: 'Culinary Skills & Food Preparation' },
      { id: 'home-economics-0-4', code: '1.4', title: 'Food Spoilage, Safety & Hygiene' },
      { id: 'home-economics-0-5', code: '1.5', title: 'Nutrition: Protein' },
      { id: 'home-economics-0-6', code: '1.6', title: 'Nutrition: Carbohydrates' },
      { id: 'home-economics-0-7', code: '1.7', title: 'Nutrition: Lipids (Fats)' },
      { id: 'home-economics-0-8', code: '1.8', title: 'Nutrition: Vitamins, Minerals & Water' },
      { id: 'home-economics-0-9', code: '1.9', title: 'Food Commodities' },
      { id: 'home-economics-0-10', code: '1.10', title: 'Meal Planning & Preparation' },
      { id: 'home-economics-0-11', code: '1.11', title: 'The Food Industry & Packaging' },
    ],
  },
  {
    id: 'he-core2', label: 'Core 2', title: 'Resource Management and Consumer Studies',
    topics: [
      { id: 'home-economics-1-0', code: '2.1', title: 'Family Resource Management' },
      { id: 'home-economics-1-1', code: '2.2', title: 'Household Financial Management' },
      { id: 'home-economics-1-2', code: '2.3', title: 'Consumer Studies' },
      { id: 'home-economics-1-3', code: '2.4', title: 'Household Technology & Energy' },
      { id: 'home-economics-1-4', code: '2.5', title: 'Household Textiles' },
      { id: 'home-economics-1-5', code: '2.6', title: 'The Environment & Sustainable Living' },
    ],
  },
  {
    id: 'he-core3', label: 'Core 3', title: 'Social Studies',
    topics: [
      { id: 'home-economics-2-0', code: '3.1', title: 'The Family in Society' },
      { id: 'home-economics-2-1', code: '3.2', title: 'Marriage & the Family Life Cycle' },
      { id: 'home-economics-2-2', code: '3.3', title: 'Education, Work & Leisure in Society' },
      { id: 'home-economics-2-3', code: '3.4', title: 'Older People & the Family' },
    ],
  },
  {
    id: 'he-e1', label: 'Elective 1', title: 'Home Design and Management',
    topics: [
      { id: 'home-economics-3-3', code: 'E1.1', title: 'Housing Provision & Planning' },
      { id: 'home-economics-3-4', code: 'E1.2', title: 'Interior Design' },
      { id: 'home-economics-3-5', code: 'E1.3', title: 'Household Services (Heating, Water, Lighting)' },
      { id: 'home-economics-3-6', code: 'E1.4', title: 'Energy & Emissions' },
    ],
  },
  {
    id: 'he-e2', label: 'Elective 2', title: 'Textiles, Fashion and Design',
    topics: [
      { id: 'home-economics-3-7', code: 'E2.1', title: 'Fabrics & Fibres' },
      { id: 'home-economics-3-8', code: 'E2.2', title: 'Patterns & Fashion' },
    ],
  },
  {
    id: 'he-e3', label: 'Elective 3', title: 'Social Studies (elective)',
    topics: [
      { id: 'home-economics-3-9', code: 'E3.1', title: 'Unemployment & Poverty' },
      { id: 'home-economics-3-10', code: 'E3.2', title: 'Education in Ireland' },
      { id: 'home-economics-3-11', code: 'E3.3', title: 'Family Life & Leisure' },
    ],
  },
];

/**
 * Leaving Certificate Economics, NCCA specification of 2019.
 *
 * The first subject here whose whole corpus sits on the specification it is
 * filed against: this one was first examined in 2021, so 2021-2025 straddles
 * nothing. The five strands and their topic names are curriculum.ts's, so the
 * deck and the curriculum registry name the same node the same way.
 */
export const ECONOMICS_STRANDS: StrandRef[] = [
  {
    id: 'econ1', label: 'Strand 1', title: 'What Is Economics About?',
    topics: [
      { id: 'economics-0-0', code: '1.1', title: 'Economics as a Way of Thinking' },
      { id: 'economics-0-1', code: '1.2', title: 'Scarcity & Choice' },
      { id: 'economics-0-2', code: '1.3', title: 'Sustainability' },
    ],
  },
  {
    id: 'econ2', label: 'Strand 2', title: 'How Are Economic Decisions Made?',
    topics: [
      { id: 'economics-1-0', code: '2.1', title: 'The Market Economy' },
      { id: 'economics-1-1', code: '2.2', title: 'The Consumer (Demand)' },
      { id: 'economics-1-2', code: '2.3', title: 'The Firm (Supply)' },
      { id: 'economics-1-3', code: '2.4', title: 'Government Intervention' },
      { id: 'economics-1-4', code: '2.5', title: 'Elasticity (PED, PES, Income & Cross)' },
      { id: 'economics-1-5', code: '2.6', title: 'Costs of Production, Revenue & Profit' },
    ],
  },
  {
    id: 'econ3', label: 'Strand 3', title: 'What Can Markets Do?',
    topics: [
      { id: 'economics-2-0', code: '3.1', title: 'Market Structures' },
      { id: 'economics-2-1', code: '3.2', title: 'The Labour Market' },
      { id: 'economics-2-2', code: '3.3', title: 'Market Failure' },
    ],
  },
  {
    id: 'econ4', label: 'Strand 4', title: 'Policy and Economic Performance',
    topics: [
      { id: 'economics-3-0', code: '4.1', title: 'National Income' },
      { id: 'economics-3-1', code: '4.2', title: 'Fiscal Policy & the Budget' },
      { id: 'economics-3-2', code: '4.3', title: 'Employment & Unemployment' },
      { id: 'economics-3-3', code: '4.4', title: 'Monetary Policy & Inflation' },
      { id: 'economics-3-4', code: '4.5', title: 'Financial Sector' },
      { id: 'economics-3-5', code: '4.6', title: 'Economic Growth' },
    ],
  },
  {
    id: 'econ5', label: 'Strand 5', title: 'International Economics',
    topics: [
      { id: 'economics-4-0', code: '5.1', title: 'Growth & Development' },
      { id: 'economics-4-1', code: '5.2', title: 'Globalisation' },
      { id: 'economics-4-2', code: '5.3', title: 'International Trade & Competitiveness' },
    ],
  },
];

/**
 * `spec` is what the strands above ACTUALLY are, and the picker prints it.
 *
 * It is not the same claim for every subject. Biology, Chemistry and Physics
 * are filed against their redeveloped specifications so a student studying
 * those can find a 2021-2025 question under the unit they are learning.
 * Business remains on the seven-unit 1999 syllabus actually sat by every card
 * in this bank; its replacement is first examined in 2027. Agricultural
 * Science's redeveloped specification has been the examined one since 2021.
 * Home Economics has no redeveloped specification to file against —
 * the NCCA schedule introduces its replacement in 2027 for first examination in
 * 2029 — so its strands are the syllabus being sat, and saying "redeveloped
 * specification" over them, as the hard-coded label did, was simply untrue.
 */
/**
 * Construction Studies has no redeveloped specification to file against yet.
 * Its replacement, Construction Technology, is first examined in 2028
 * (curriculumRegistry.ts holds it under that name), so every paper this bank
 * carries — 2021 to 2025 — was sat under the syllabus below and that is what a
 * student revising them is studying.
 *
 * Source: Leaving Certificate Construction Studies, Ordinary Level and Higher
 * Level Courses, published by the Department of Education
 * (curriculumonline.ie/getmedia/01cd4efc-abf5-4adb-b3da-2b85b4be3611/
 * SCSEC11_Construction_syllabus_Eng.pdf). The syllabus is a scanned document
 * with no text layer and sets its content as prose paragraphs under named
 * headings rather than as a numbered topic list. The STRANDS here are its
 * headings verbatim; the TOPICS are its own paragraphs, one topic per distinct
 * area named in the prose. The codes are ours — the syllabus prints none.
 *
 * Part II's Tools and Processes are included because the written paper examines
 * them: the joinery question is on every Higher paper in this corpus.
 * Part III (Course Work and Projects) is not, being coursework only.
 */
export const CONSTRUCTION_STUDIES_STRANDS: StrandRef[] = [
  {
    id: 'cs1', label: 'General', title: 'General',
    topics: [
      { id: 'cons-1-1', code: '1.1', title: 'Historical development and appearance of buildings' },
      { id: 'cons-1-2', code: '1.2', title: 'The built environment and controls over it' },
      { id: 'cons-1-3', code: '1.3', title: 'Planning permission, choosing a site, house purchase' },
      { id: 'cons-1-4', code: '1.4', title: 'The construction industry and occupations in it' },
      { id: 'cons-1-5', code: '1.5', title: 'Drawings, documents, scales, symbols and notation' },
      { id: 'cons-1-6', code: '1.6', title: 'Site investigation and site accommodation' },
      { id: 'cons-1-7', code: '1.7', title: 'Structural principles and exposure to the elements' },
      { id: 'cons-1-8', code: '1.8', title: 'Safety precautions on site' },
      { id: 'cons-1-9', code: '1.9', title: 'Building regulations and fire tests on materials' },
    ],
  },
  {
    id: 'cs2', label: 'Substructure', title: 'Substructure',
    topics: [
      { id: 'cons-2-1', code: '2.1', title: 'Excavation, vegetable soil and water in excavations' },
      { id: 'cons-2-2', code: '2.2', title: 'Functions of a foundation and choice of foundation' },
      { id: 'cons-2-3', code: '2.3', title: 'Subsoil movement and foundation materials' },
      { id: 'cons-2-4', code: '2.4', title: 'Strip, slab, short bored pile and pad foundations' },
      { id: 'cons-2-5', code: '2.5', title: 'Steel reinforcement in foundations' },
      { id: 'cons-2-6', code: '2.6', title: 'Concrete materials, storage and batching' },
      { id: 'cons-2-7', code: '2.7', title: 'Water/cement ratio, mixing, site and ready mixed concrete' },
    ],
  },
  {
    id: 'cs3', label: 'Superstructure', title: 'Superstructure',
    topics: [
      { id: 'cons-3-1', code: '3.1', title: 'Structural forms and the relationship to substructure' },
      { id: 'cons-3-2', code: '3.2', title: 'The external envelope and its primary functions' },
      { id: 'cons-3-3', code: '3.3', title: 'External walls, bonding, piers and parapet walls' },
      { id: 'cons-3-4', code: '3.4', title: 'Damp proof courses and membranes, lintels and arches' },
      { id: 'cons-3-5', code: '3.5', title: 'Windows: types, components, ironmongery and choice' },
      { id: 'cons-3-6', code: '3.6', title: 'Window details at head, sill and jamb; glass and glazing' },
      { id: 'cons-3-7', code: '3.7', title: 'Doors: types, schedules, sizes and details' },
      { id: 'cons-3-8', code: '3.8', title: 'Roof forms, trusses and trussed rafters' },
      { id: 'cons-3-9', code: '3.9', title: 'Roof coverings, sarking and thermal insulation' },
      { id: 'cons-3-10', code: '3.10', title: 'Flat roofs, finishes, eaves, verges and abutments' },
    ],
  },
  {
    id: 'cs4', label: 'Internal Construction', title: 'Internal Construction',
    topics: [
      { id: 'cons-4-1', code: '4.1', title: 'Internal walls, openings and wall finishes' },
      { id: 'cons-4-2', code: '4.2', title: 'Ground floors: solid and timber, and their junctions' },
      { id: 'cons-4-3', code: '4.3', title: 'Suspended timber floors, upper floors and strutting' },
      { id: 'cons-4-4', code: '4.4', title: 'Stairs: rise, going, handrail, height and headroom' },
      { id: 'cons-4-5', code: '4.5', title: 'Stud partitions, internal doors and second fixing' },
      { id: 'cons-4-6', code: '4.6', title: 'Dry lining, plastering, painting and defects in finishes' },
    ],
  },
  {
    id: 'cs5', label: 'Services and External Works', title: 'Services and External Works',
    topics: [
      { id: 'cons-5-1', code: '5.1', title: 'Service entry, materials and protection of installations' },
      { id: 'cons-5-2', code: '5.2', title: 'Hot and cold water systems, cisterns and cylinders' },
      { id: 'cons-5-3', code: '5.3', title: 'Heating systems, temperature control and heat conservation' },
      { id: 'cons-5-4', code: '5.4', title: 'Surface water, eaves gutters and rainwater pipes' },
      { id: 'cons-5-5', code: '5.5', title: 'Underground drainage, septic tanks and laying drains' },
      { id: 'cons-5-6', code: '5.6', title: 'Sanitary fitments and the single stack system' },
      { id: 'cons-5-7', code: '5.7', title: 'Fireplaces and flues to domestic fireplaces' },
      { id: 'cons-5-8', code: '5.8', title: 'Domestic electrical installation, circuits and protection' },
    ],
  },
  {
    id: 'cs6', label: 'Heat and Thermal Effects', title: 'Heat and Thermal Effects in Buildings',
    topics: [
      { id: 'cons-6-1', code: '6.1', title: 'Thermal resistance, conductivity and transmittance' },
      { id: 'cons-6-2', code: '6.2', title: 'Thermal bridges and insulating materials' },
      { id: 'cons-6-3', code: '6.3', title: 'Heat loss calculations and running costs' },
      { id: 'cons-6-4', code: '6.4', title: 'Solar heat gain and sources of heat gain' },
      { id: 'cons-6-5', code: '6.5', title: 'Human comfort, humidity and ventilation rates' },
      { id: 'cons-6-6', code: '6.6', title: 'Surface condensation and vapour barriers' },
    ],
  },
  {
    id: 'cs7', label: 'Illumination', title: 'Illumination in Buildings',
    topics: [
      { id: 'cons-7-1', code: '7.1', title: 'The way we see, and the nature of light' },
      { id: 'cons-7-2', code: '7.2', title: 'Units of illumination and the daylight factor' },
      { id: 'cons-7-3', code: '7.3', title: 'Glare, the glare index and control of glare' },
      { id: 'cons-7-4', code: '7.4', title: 'Conditions necessary for good illumination' },
    ],
  },
  {
    id: 'cs8', label: 'Sound', title: 'Sound in Buildings',
    topics: [
      { id: 'cons-8-1', code: '8.1', title: 'The way we hear, and the nature of sound' },
      { id: 'cons-8-2', code: '8.2', title: 'The decibel, reverberation and reverberation time' },
      { id: 'cons-8-3', code: '8.3', title: 'Airborne and impact sound insulation' },
      { id: 'cons-8-4', code: '8.4', title: 'Hearing loss, noise levels and protection devices' },
    ],
  },
  {
    id: 'cs9', label: 'Tools', title: 'Tools',
    topics: [
      { id: 'cons-9-1', code: '9.1', title: 'Maintenance and care in the use of tools' },
      { id: 'cons-9-2', code: '9.2', title: 'Woodworking tools, their uses and mechanical principles' },
      { id: 'cons-9-3', code: '9.3', title: 'Grinding, sharpening and workshop equipment' },
      { id: 'cons-9-4', code: '9.4', title: 'Safety with edged tools and electricity' },
    ],
  },
  {
    id: 'cs10', label: 'Processes', title: 'Processes',
    topics: [
      { id: 'cons-10-1', code: '10.1', title: 'Joints in partitions, floors, stairs, roofs, doors and windows' },
      { id: 'cons-10-2', code: '10.2', title: 'Box and carcase construction and simple fitments' },
      { id: 'cons-10-3', code: '10.3', title: 'Jointing boards and the use of manufactured boards' },
      { id: 'cons-10-4', code: '10.4', title: 'Choice of joint for strength, assembly and decorative effect' },
      { id: 'cons-10-5', code: '10.5', title: 'Cutting lists and the setting-out rod' },
      { id: 'cons-10-6', code: '10.6', title: 'Glues, adhesives, holding work and jigs' },
      { id: 'cons-10-7', code: '10.7', title: 'Measuring for accuracy, surface preparation and finishing' },
    ],
  },
];

/**
 * The Leaving Certificate Mathematics syllabus for examination from 2015 —
 * five strands, read off the syllabus itself
 * (curriculumonline.ie/getmedia/f6f2e822-2b0c-461e-bcd4-dfcde6decc0c/
 * SCSEC25_Maths_syllabus_examination-2015_English.pdf). The strand and topic
 * numbering is the syllabus's own; the titles are its own too, including where
 * they are terser than the usual name for the area — it writes "Complex", not
 * "Complex numbers", and "Expressions", not "Algebraic expressions".
 *
 * Higher and Ordinary sit TWO papers and both number their questions from 1,
 * so a Maths citation names the paper: "2025 HL Paper 1 Q3(c)".
 */
export const MATHS_STRANDS: StrandRef[] = [
  {
    id: 'ms1', label: 'Strand 1', title: 'Statistics and Probability',
    topics: [
      { id: 'maths-1-1', code: '1.1', title: 'Counting' },
      { id: 'maths-1-2', code: '1.2', title: 'Concepts of probability' },
      { id: 'maths-1-3', code: '1.3', title: 'Outcomes of simple random processes' },
      { id: 'maths-1-4', code: '1.4', title: 'Statistical reasoning with an aim' },
      { id: 'maths-1-5', code: '1.5', title: 'Finding, collecting and organising data' },
      { id: 'maths-1-6', code: '1.6', title: 'Representing data graphically and numerically' },
      { id: 'maths-1-7', code: '1.7', title: 'Analysing, interpreting and drawing conclusions from data' },
    ],
  },
  {
    id: 'ms2', label: 'Strand 2', title: 'Geometry and Trigonometry',
    topics: [
      { id: 'maths-2-1', code: '2.1', title: 'Synthetic geometry' },
      { id: 'maths-2-2', code: '2.2', title: 'Co-ordinate geometry' },
      { id: 'maths-2-3', code: '2.3', title: 'Trigonometry' },
      { id: 'maths-2-4', code: '2.4', title: 'Transformation geometry, enlargements' },
    ],
  },
  {
    id: 'ms3', label: 'Strand 3', title: 'Number',
    topics: [
      { id: 'maths-3-1', code: '3.1', title: 'Number systems' },
      { id: 'maths-3-2', code: '3.2', title: 'Indices' },
      { id: 'maths-3-3', code: '3.3', title: 'Arithmetic' },
      { id: 'maths-3-4', code: '3.4', title: 'Length, area and volume' },
    ],
  },
  {
    id: 'ms4', label: 'Strand 4', title: 'Algebra',
    topics: [
      { id: 'maths-4-1', code: '4.1', title: 'Expressions' },
      { id: 'maths-4-2', code: '4.2', title: 'Solving equations' },
      { id: 'maths-4-3', code: '4.3', title: 'Inequalities' },
      { id: 'maths-4-4', code: '4.4', title: 'Complex' },
    ],
  },
  {
    id: 'ms5', label: 'Strand 5', title: 'Functions',
    topics: [
      { id: 'maths-5-1', code: '5.1', title: 'Functions' },
      { id: 'maths-5-2', code: '5.2', title: 'Calculus' },
    ],
  },
];

/**
 * The Computer Science specification examined from 2020: three strands — the
 * practices and principles, the five core concepts, and the four applied
 * learning tasks. Topic codes follow the specification's own structure; card
 * assignments were validated against the questions actually filed under each
 * (the winning/losing-position puzzles under computational thinking, the
 * foreign-key question under interactive information systems, and so on).
 */
export const COMPUTER_SCIENCE_STRANDS: StrandRef[] = [
  {
    id: 'comp1', label: 'Strand 1', title: 'Practices and Principles',
    topics: [
      { id: 'cs-1-1', code: '1.1', title: 'Computational thinking' },
      { id: 'cs-1-2', code: '1.2', title: 'Computers and society' },
      { id: 'cs-1-3', code: '1.3', title: 'Design and development' },
    ],
  },
  {
    id: 'comp2', label: 'Strand 2', title: 'Core Concepts',
    topics: [
      { id: 'cs-2-1', code: '2.1', title: 'Abstraction' },
      { id: 'cs-2-2', code: '2.2', title: 'Algorithms' },
      { id: 'cs-2-3', code: '2.3', title: 'Computer systems' },
      { id: 'cs-2-4', code: '2.4', title: 'Data' },
      { id: 'cs-2-5', code: '2.5', title: 'Evaluation and testing' },
    ],
  },
  {
    id: 'comp3', label: 'Strand 3', title: 'Computer Science in Practice',
    topics: [
      { id: 'cs-3-1', code: '3.1', title: 'Interactive information systems' },
      { id: 'cs-3-2', code: '3.2', title: 'Analytics' },
      { id: 'cs-3-3', code: '3.3', title: 'Modelling and simulation' },
      { id: 'cs-3-4', code: '3.4', title: 'Embedded systems' },
    ],
  },
];

/**
 * The Engineering written paper examines the syllabus's section 2, Materials
 * and Technology, plus the mechanisms heading of section 1. The syllabus PDF
 * on disk is a textless scan, so these topic titles are named from the cards
 * actually filed under each heading (equilibrium-diagram questions under
 * alloys, UCT/LCT under heat treatment, sacrificial protection under
 * corrosion), grouped as the authoring pass grouped them: what things are
 * made of, how they are shaped and joined, and how they behave in service.
 */
export const ENGINEERING_STRANDS: StrandRef[] = [
  {
    id: 'eng1', label: 'Materials', title: 'Engineering Materials',
    topics: [
      { id: 'eng-1-2', code: 'M2', title: 'Metals and their production' },
      { id: 'eng-1-3', code: 'M3', title: 'Alloys and equilibrium diagrams' },
      { id: 'eng-1-4', code: 'M4', title: 'Iron, steel and cast irons' },
      { id: 'eng-1-5', code: 'M5', title: 'Non-ferrous metals' },
      { id: 'eng-1-9', code: 'M9', title: 'Plastics and polymer processing' },
    ],
  },
  {
    id: 'eng2', label: 'Processes', title: 'Processes and Systems',
    topics: [
      { id: 'eng-2-6', code: 'P6', title: 'Heat treatment of steel' },
      { id: 'eng-2-10', code: 'P10', title: 'Welding and joining' },
      { id: 'eng-2-11', code: 'P11', title: 'Machining and the lathe' },
      { id: 'eng-2-13', code: 'P13', title: 'Manufacturing systems' },
      { id: 'eng-2-15', code: 'P15', title: 'Mechanisms and pneumatics' },
      { id: 'eng-2-16', code: 'P16', title: 'Electricity and electronics' },
    ],
  },
  {
    id: 'eng3', label: 'In service', title: 'Materials in Service and Society',
    topics: [
      { id: 'eng-3-1', code: 'S1', title: 'Safety in the workshop' },
      { id: 'eng-3-7', code: 'S7', title: 'Corrosion and protection' },
      { id: 'eng-3-8', code: 'S8', title: 'Properties and testing of materials' },
      { id: 'eng-3-12', code: 'S12', title: 'Limits, fits and precision measurement' },
      { id: 'eng-3-14', code: 'S14', title: 'Technology and society' },
    ],
  },
];


/**
 * Religious Education's own ten sections, A to J, which are what the paper
 * prints over every ask and what the syllabus calls its content areas.
 *
 * The grouping into three is the syllabus's and the paper's: Section A is
 * compulsory, two of B-D are answered, and one or two of E-J. The strand
 * TITLES avoid the words the retired Biology syllabus used for its units, but
 * the structure here is the live one — Religious Education is still examined
 * on the 2003 syllabus and there is nothing redeveloped to tag against.
 */
export const RELIGIOUS_EDUCATION_STRANDS: StrandRef[] = [
  {
    id: 're1', label: 'Part 1', title: 'The Search — compulsory section',
    topics: [
      { id: 're-a', code: 'A', title: 'The Search for Meaning and Values' },
    ],
  },
  {
    id: 're2', label: 'Part 2', title: 'Foundations — answer two of three',
    topics: [
      { id: 're-b', code: 'B', title: 'Christianity: Origins and Contemporary Expressions' },
      { id: 're-c', code: 'C', title: 'World Religions' },
      { id: 're-d', code: 'D', title: 'Moral Decision-Making' },
    ],
  },
  {
    id: 're3', label: 'Part 3', title: 'Religion in context — answer one or two',
    topics: [
      { id: 're-e', code: 'E', title: 'Religion and Gender' },
      { id: 're-f', code: 'F', title: 'Issues of Justice and Peace' },
      { id: 're-g', code: 'G', title: 'Worship, Prayer and Ritual' },
      { id: 're-h', code: 'H', title: 'The Bible: Literature and Sacred Text' },
      { id: 're-i', code: 'I', title: 'Religion: The Irish Experience' },
      { id: 're-j', code: 'J', title: 'Religion and Science' },
    ],
  },
];
/**
 * The LCVP Link Modules programme statement: two link modules of five units
 * each. Adapted from the canonical curriculum rather than retyped here, for
 * the reason the English, Irish, Art and Geography strands are — a second
 * copy of a taxonomy drifts, and a card filed against a topic id the registry
 * does not hold resolves into a specification that contains no such topic.
 *
 * The codes are the SEC's own way of naming a unit inside its module: "1.2"
 * is Link Module 1, Unit 2.
 */
export const LCVP_STRANDS: StrandRef[] = lcvpCurriculum.strands.map((strand, moduleIndex) => ({
  id: strand.id,
  label: `Module ${moduleIndex + 1}`,
  title: strand.name,
  topics: strand.subtopics
    .filter((topic): topic is { id: string; name: string } => Boolean(topic.id))
    .map((topic, unitIndex) => ({
      id: topic.id,
      code: `${moduleIndex + 1}.${unitIndex + 1}`,
      title: topic.name.replace(/^Unit \d+: /, ''),
    })),
}));
/**
 * The Leaving Certificate Technology syllabus, as the written paper examines
 * it. Seven core areas carry Sections A and B; the five options are Section
 * C, where the paper prints one 40-mark question per option and the candidate
 * answers one. The paper names the options itself -- "Option 3 - Information
 * and Communications Technology" -- and does so identically in all ten
 * sittings, so an option card's heading is read off the page rather than
 * inferred. See curriculumRegistry.ts, specification "technology:current".
 */
/**
 * The Leaving Certificate French syllabus, adapted from the canonical
 * curriculum rather than retyped, for the reason the English, Irish, Art,
 * Geography and LCVP strands are: a second copy of a taxonomy drifts, and a
 * card filed against a topic id the registry does not hold resolves into a
 * specification that contains no such topic.
 *
 * Mark Bank cards reach only two of these strands — Reading Comprehension and
 * the written-production tasks — because the rest of the examination is the
 * oral, the aural and the essay, none of which the written scheme answers with
 * liftable content. The whole taxonomy still ships: a student browsing French
 * should see the shape of their course, not only the part that is carded.
 */
export const FRENCH_STRANDS: StrandRef[] = frenchCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
/**
 * The Leaving Certificate Spanish syllabus, adapted from the canonical
 * curriculum rather than retyped, for the reason the English, Irish, Art,
 * Geography, LCVP and French strands are: a second copy of a taxonomy drifts,
 * and a card filed against a topic id the registry does not hold resolves into
 * a specification that contains no such topic.
 *
 * Mark Bank cards reach three of these strands — the reading-comprehension
 * task types, the prescribed literature and, through them, the written texts
 * the paper sets — because the rest of the examination is the oral, the aural
 * and the written production, none of which the scheme answers with liftable
 * content. The whole taxonomy still ships: a student browsing Spanish should
 * see the shape of their course, not only the part that is carded.
 */
export const SPANISH_STRANDS: StrandRef[] = spanishCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/**
 * The Leaving Certificate German syllabus, adapted from the canonical
 * curriculum rather than retyped, for the reason the French strands are: a
 * second copy of a taxonomy drifts, and a card filed against a topic id the
 * registry does not hold resolves into a specification that contains no such
 * topic.
 *
 * Mark Bank cards reach three of these topics — the two reading-comprehension
 * task types and Angewandte Grammatik — because the rest of the examination is
 * the oral, the aural and the two written-production tasks, none of which the
 * written scheme answers with liftable content: it prices them with a content
 * and expression GRID. The whole taxonomy still ships: a student browsing
 * German should see the shape of their course, not only the part that is
 * carded.
 */
export const GERMAN_STRANDS: StrandRef[] = germanCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/**
 * Italian's own published taxonomy, read from the canonical curriculum rather
 * than restated here. Its Reading Comprehension strand names the five task
 * types this paper actually sets — a journalistic passage and an unseen
 * literary one at Higher, a prescribed text, short passages and publicity
 * pieces at Ordinary — which is exactly how the paper divides its sections,
 * so a card is filed by the section it was printed in.
 */
/**
 * Russian's own published taxonomy, read from the canonical curriculum rather
 * than restated here. Its fourth strand, "Written Paper — Task Types", names
 * the paper's own questions one for one — comprehension, summary in English,
 * language awareness, structuring discourse, information retrieval, mix and
 * match, short answers, grammar, short essay, guided writing — which is why a
 * card is filed by the question it was printed under.
 *
 * Mark Bank cards reach four of those task types, because the rest of the
 * examination is the oral, the aural and the written production: the scheme
 * prices the essay and the guided writing with a content-and-expression GRID,
 * and the listening asks can only be answered from the recording. The whole
 * taxonomy still ships: a student browsing Russian should see the shape of
 * their course, not only the part that is carded.
 */
export const RUSSIAN_STRANDS: StrandRef[] = russianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/**
 * Polish — a NON-CURRICULAR EU LANGUAGE, which is a different kind of subject
 * to the six modern languages already in the bank: there is no Leaving
 * Certificate syllabus for it, and the SEC sets it against the language
 * itself. Its fourth strand, "Written Paper — Task Types", names the paper's
 * own two eras one for one, and a card is filed by the task it was printed as.
 *
 * Mark Bank cards reach two of those four, because the rest of the examination
 * is the written production and the aural: the scheme prices the essay and the
 * Section B tasks with a content-and-expression GRID, and the listening asks
 * can only be answered from the recording. The whole taxonomy still ships — a
 * student browsing Polish should see the shape of their examination, not only
 * the part that is carded.
 */
export const POLISH_STRANDS: StrandRef[] = polishCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/**
 * Portuguese — the second NON-CURRICULAR EU LANGUAGE in the bank, and the one
 * that shows what the family looks like across a syllabus change. Its third
 * strand, "Written Paper — Task Types", names both examinations one for one:
 * the CLASSIC paper sat to 2021 (one text, six open questions, one commentary)
 * and the paper it was rebuilt into in 2022 (Part A Reading, Part B Written
 * Production, and a Listening Comprehension Test in its own booklet).
 *
 * Mark Bank cards reach the two reading topics only, because the rest of the
 * examination is written production and listening: the scheme answers those
 * with a content-and-language band grid and with a recording no card can
 * carry. The whole taxonomy still ships — a student browsing Portuguese should
 * see the shape of their examination, not only the part that is carded.
 */
export const PORTUGUESE_STRANDS: StrandRef[] = portugueseCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/* Lithuanian's whole taxonomy ships, not only the part that is carded.
 * Its third strand names the paper's own task types and two of them take
 * cards — the open questions of I Dalis and the new format's reading tasks.
 * The commentary, the essay and the written production are answered by a
 * model paragraph and a marking grid, and the listening asks can only be
 * answered from the recording. A student browsing Lithuanian should see the
 * shape of their examination, not only the part that is carded. */
export const LITHUANIAN_STRANDS: StrandRef[] = lithuanianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/**
 * Romanian and Dutch — the two NON-CURRICULAR EU LANGUAGES whose examination
 * never changed. Both are sat as ONE booklet at ONE level in every year of the
 * corpus, with no Listening Comprehension Test, and both published taxonomies
 * name that paper's parts one for one: a vocabulary question and a set of
 * comprehension questions in Part I, and the written production after it.
 *
 * Mark Bank cards reach the reading topics only: the scheme prices the written
 * parts by percentages of qualities (Romanian) or prints nothing under them at
 * all (Dutch). The whole taxonomy still ships — a student browsing either
 * should see the shape of their examination, not only the part that is carded.
 */
export const ROMANIAN_STRANDS: StrandRef[] = romanianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
/* Latvian and Czech print the OLD examination in every year of the corpus —
 * an article, six questions on it, a commentary and an essay, at one level —
 * so their taxonomy is two strands rather than Lithuanian's three. Only the
 * vocabulary subtopic takes cards: the scheme answers everything else with a
 * model paragraph or a description of a good essay. The whole taxonomy still
 * ships, so a student sees the shape of their examination. */
export const LATVIAN_STRANDS: StrandRef[] = latvianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

export const DUTCH_STRANDS: StrandRef[] = dutchCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const HUNGARIAN_STRANDS: StrandRef[] = hungarianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const BULGARIAN_STRANDS: StrandRef[] = bulgarianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const SLOVAKIAN_STRANDS: StrandRef[] = slovakianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const SWEDISH_STRANDS: StrandRef[] = swedishCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const MALTESE_STRANDS: StrandRef[] = malteseCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const ESTONIAN_STRANDS: StrandRef[] = estonianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const FINNISH_STRANDS: StrandRef[] = finnishCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const CROATIAN_STRANDS: StrandRef[] = croatianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const DANISH_STRANDS: StrandRef[] = danishCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const SLOVENIAN_STRANDS: StrandRef[] = slovenianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
export const CZECH_STRANDS: StrandRef[] = czechCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

export const ITALIAN_STRANDS: StrandRef[] = italianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
/**
 * Arabic ships its whole published taxonomy, and the deck cards two corners of
 * it: the reading comprehension's multiple choice and the whole of Part 3,
 * Use of Language. The rest of the paper — the two directed-writing asks, the
 * nine literature alternatives and the composition — is marked by a
 * Communication-and-Content grid over a list the scheme states is not
 * exhaustive, which is the same written-production exclusion the other six
 * modern languages carry. A student browsing Arabic should still see the shape
 * of their course, not only the part that is carded.
 */
export const ARABIC_STRANDS: StrandRef[] = arabicCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/**
 * Hebrew Studies: the syllabus's four sections (SCSEC19), each of two topics
 * and their prescribed Old Testament and Mishnah texts, exactly as the
 * canonical curriculum lists them. A section is named by its letter and its
 * two topics. A part (a) or (b) is filed under the texts of its passage, a
 * part (c) essay under the topic itself (scripts/markbank/authoring/heb_all.py).
 */
export const HEBREW_STUDIES_STRANDS: StrandRef[] = hebrewStudiesCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: strand.name,
  title: strand.subtopics.filter(topic => !topic.name.includes(':')).map(topic => topic.name).join(' · '),
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

export const JAPANESE_STRANDS: StrandRef[] = japaneseCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));
/**
 * Classical Studies is TWO courses, and the bank's window holds both.
 *
 * The four STRANDS come from the canonical curriculum — the specification
 * first examined in 2023, which the 2023, 2024 and 2025 papers were sat on.
 * The fifth strand is the ten TOPICS of the syllabus the 2021 and 2022 papers
 * were sat on, printed by those papers over their own questions and identical
 * in all four of those sittings. A card is filed under the course its own
 * paper was set on: filing a 2021 question about Thucydides under a 2023
 * strand would put it in front of a student revising something else, and
 * dropping it would throw away 388 of the 640 asks the papers print.
 */
/**
 * Latin's cards tag against the LEGACY written paper, and that is the whole
 * taxonomy question this subject asks.
 *
 * The canonical curriculum carries four strands: the redeveloped
 * specification's "Latin Language" and "Literature in Context", a "Capstone
 * Text and Assessment" strand describing an examination whose first sitting
 * has not happened, and "Legacy Written Paper — Task Types", whose seven task
 * types ARE the paper every sitting in the corpus was sat on:
 *
 *   Composition into Latin · Unseen Comprehension · Unseen Translation ·
 *   Prescribed Prose · Prescribed Poetry · Grammar, Accidence & Scansion ·
 *   Roman History & Civilisation
 *
 * A card is filed under the task type its own question sets. The other three
 * strands still ship, because a student browsing Latin should see the shape of
 * their course — including the capstone and the research study — and not only
 * the part the bank can card.
 */
export const LATIN_STRANDS: StrandRef[] = latinCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/**
 * Ancient Greek ships its whole published taxonomy, and the deck cards the
 * fifth strand of it: "Legacy Written Paper — Task Types", which is the paper
 * every sitting in the bank was sat on. Its Strands 1 to 3 describe the
 * redeveloped course — a capstone text and a research study — that the SEC has
 * not examined yet, and a student browsing Ancient Greek should see the shape
 * of their course and not only the part the bank can card.
 */
export const ANCIENT_GREEK_STRANDS: StrandRef[] = ancientGreekCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/**
 * Modern Greek's taxonomy is the paper's own two halves, and the deck cards the
 * first: Part I, the reading comprehension. Part II is written production —
 * a hundred-word commentary and a three-hundred-word essay — which the scheme
 * answers with one indicative composition of its own and prices nothing inside.
 */
/* Mandarin Chinese ships ONE strand of its published specification: the fourth,
 * "Written Paper — Task Types", whose six subtopics are the task types this
 * examination actually sets — notices and timetables, nursery rhymes,
 * descriptive passages, emails and messages, the Ordinary paper's
 * word-and-picture matching, and Section B's written production. The other
 * three strands describe the whole course, including the oral and the
 * portfolio, which no written card can be tagged against; they ship unused so
 * a student sees the specification they are sitting. */
export const MANDARIN_CHINESE_STRANDS: StrandRef[] = mandarinChineseCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Strand ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

/* Maltese and Ukrainian publish the same two strands Modern Greek does, and
 * for the same reason: the examination is a reading comprehension and a piece
 * of written production, and nothing else. */

export const UKRAINIAN_STRANDS: StrandRef[] = ukrainianCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Part ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

export const MODERN_GREEK_STRANDS: StrandRef[] = modernGreekCurriculum.strands.map((strand, index) => ({
  id: strand.id,
  label: `Part ${index + 1}`,
  title: strand.name,
  topics: strand.subtopics.map((topic, topicIndex) => ({
    id: topic.id,
    code: `${index + 1}.${topicIndex + 1}`,
    title: topic.name,
  })),
}));

export const CLASSICAL_STUDIES_STRANDS: StrandRef[] = [
  ...classicalStudiesCurriculum.strands.map((strand, index) => ({
    id: strand.id,
    label: `Strand ${index + 1}`,
    title: strand.name,
    topics: strand.subtopics.map((topic, topicIndex) => ({
      id: topic.id,
      code: `${index + 1}.${topicIndex + 1}`,
      title: topic.name,
    })),
  })),
  {
    id: 'classical-studies-legacy', label: 'To 2022', title: 'Ten-topic syllabus, examined to 2022',
    topics: [
      { id: 'classical-studies-legacy-1', code: 'T1', title: 'Athens at War' },
      { id: 'classical-studies-legacy-2', code: 'T2', title: 'Alexander the Great' },
      { id: 'classical-studies-legacy-3', code: 'T3', title: 'Life and Thought in the Late Roman Republic' },
      { id: 'classical-studies-legacy-4', code: 'T4', title: 'Roman Historians' },
      { id: 'classical-studies-legacy-5', code: 'T5', title: 'Greek Drama' },
      { id: 'classical-studies-legacy-6', code: 'T6', title: 'Ancient Epic' },
      { id: 'classical-studies-legacy-7', code: 'T7', title: 'Writers of the Augustan Age' },
      { id: 'classical-studies-legacy-8', code: 'T8', title: 'Art and Architecture in Greek Society' },
      { id: 'classical-studies-legacy-9', code: 'T9', title: 'The Philosopher in Society: Socrates and Plato' },
      { id: 'classical-studies-legacy-10', code: 'T10', title: 'Roman Art and Architecture' },
    ],
  },
];
export const TECHNOLOGY_STRANDS: StrandRef[] = [
  {
    id: 'tech-core', label: 'Core', title: 'Core',
    topics: [
      { id: 'tech-core-design', code: 'C1', title: 'A process of design' },
      { id: 'tech-core-project', code: 'C2', title: 'Project and quality management' },
      { id: 'tech-core-materials', code: 'C3', title: 'Materials and production' },
      { id: 'tech-core-graphics', code: 'C4', title: 'Communications and graphic media' },
      { id: 'tech-core-ict', code: 'C5', title: 'Information and communications technology' },
      { id: 'tech-core-structures', code: 'C6', title: 'Structures and mechanisms' },
      { id: 'tech-core-energy', code: 'C7', title: 'Energy, electricity and electronics' },
    ],
  },
  {
    id: 'tech-options', label: 'Options', title: 'Options',
    topics: [
      { id: 'tech-opt-control', code: 'O1', title: 'Applied control systems' },
      { id: 'tech-opt-electronics', code: 'O2', title: 'Electronics and control' },
      { id: 'tech-opt-ict', code: 'O3', title: 'Information and communications technology' },
      { id: 'tech-opt-manufacturing', code: 'O4', title: 'Manufacturing systems' },
      { id: 'tech-opt-materials', code: 'O5', title: 'Materials technology' },
    ],
  },
];

/**
 * History's four fields-and-areas, and the six topics each of them holds.
 *
 * A candidate sits ONE field of study — Later Modern 1815-1993 or Early Modern
 * 1492-1815 — and answers on two topics inside it. The SEC prints both fields
 * as separate papers on the same afternoon and marks them in one scheme, so
 * both are carded and a citation names which: "2021 HL Early Modern Section 2
 * Topic 3 Q1". Mirrors the canonical curriculum's four History groups
 * (curriculum.ts, history-0 .. history-3) and the topic titles the papers
 * themselves print over every question.
 */
export const HISTORY_STRANDS: StrandRef[] = [
  {
    id: 'hist-em-irl', label: 'Early Modern', title: 'Early Modern field — Ireland, 1494-1815',
    topics: [
      { id: 'hist-em-irl-1', code: 'IRL 1', title: 'Reform and Reformation in Tudor Ireland, 1494-1558' },
      { id: 'hist-em-irl-2', code: 'IRL 2', title: 'Rebellion and conquest in Elizabethan Ireland, 1558-1603' },
      { id: 'hist-em-irl-3', code: 'IRL 3', title: 'Kingdom versus colony – the struggle for mastery in Ireland, 1603-1660' },
      { id: 'hist-em-irl-4', code: 'IRL 4', title: 'Establishing a colonial ascendancy, 1660-1715' },
      { id: 'hist-em-irl-5', code: 'IRL 5', title: 'Colony versus kingdom – tensions in mid-18th century Ireland, 1715-1770' },
      { id: 'hist-em-irl-6', code: 'IRL 6', title: 'The end of the Irish kingdom and the establishment of the Union, 1770-1815' },
    ],
  },
  {
    id: 'hist-em-eur', label: 'Early Modern', title: 'Early Modern field — Europe and the wider world, 1492-1815',
    topics: [
      { id: 'hist-em-eur-1', code: 'EUR 1', title: 'Europe from Renaissance to Reformation, 1492-1567' },
      { id: 'hist-em-eur-2', code: 'EUR 2', title: 'Religion and power: politics in the later 16th century, 1567-1609' },
      { id: 'hist-em-eur-3', code: 'EUR 3', title: 'The eclipse of Old Europe, 1609-1660' },
      { id: 'hist-em-eur-4', code: 'EUR 4', title: 'Europe in the age of Louis XIV, 1660-1715' },
      { id: 'hist-em-eur-5', code: 'EUR 5', title: 'Establishing empires, 1715-1775' },
      { id: 'hist-em-eur-6', code: 'EUR 6', title: 'Empires in revolution, 1775-1815' },
    ],
  },
  {
    id: 'hist-lm-irl', label: 'Later Modern', title: 'Later Modern field — Ireland, 1815-1993',
    topics: [
      { id: 'hist-lm-irl-1', code: 'IRL 1', title: 'Ireland and the Union, 1815-1870' },
      { id: 'hist-lm-irl-2', code: 'IRL 2', title: 'Movements for political and social reform, 1870-1914' },
      { id: 'hist-lm-irl-3', code: 'IRL 3', title: 'The pursuit of sovereignty and the impact of partition, 1912-1949' },
      { id: 'hist-lm-irl-4', code: 'IRL 4', title: 'The Irish diaspora, 1840-1966' },
      { id: 'hist-lm-irl-5', code: 'IRL 5', title: 'Politics and society in Northern Ireland, 1949-1993' },
      { id: 'hist-lm-irl-6', code: 'IRL 6', title: 'Government, economy and society in the Republic of Ireland, 1949-1989' },
    ],
  },
  {
    id: 'hist-lm-eur', label: 'Later Modern', title: 'Later Modern field — Europe and the wider world, 1815-1993',
    topics: [
      { id: 'hist-lm-eur-1', code: 'EUR 1', title: 'Nationalism and state formation in Europe, 1815-1871' },
      { id: 'hist-lm-eur-2', code: 'EUR 2', title: 'Nation states and international tensions, 1871-1920' },
      { id: 'hist-lm-eur-3', code: 'EUR 3', title: 'Dictatorship and democracy in Europe, 1920-1945' },
      { id: 'hist-lm-eur-4', code: 'EUR 4', title: 'Division and realignment in Europe, 1945-1992' },
      { id: 'hist-lm-eur-5', code: 'EUR 5', title: 'European retreat from empire and the aftermath, 1945-1990' },
      { id: 'hist-lm-eur-6', code: 'EUR 6', title: 'The United States and the world, 1945-1989' },
    ],
  },
];

/**
 * Applied Mathematics: the four strands of the specification first examined in
 * 2023, adapted from the canonical curriculum rather than retyped, for the
 * reason the LCVP, English, Irish, Art and Geography strands are.
 *
 * The 2021 and 2022 papers were sat on the OUTGOING syllabus — pure mechanics —
 * and their cards file here too, because Strand 3 is where the revised
 * specification kept that course: relative velocity, projectiles, connected
 * masses, collisions, circular motion, statics, hydrostatics, moments of
 * inertia and simple harmonic motion are all named subtopics of it. One
 * taxonomy across the break is what lets a student revising the current course
 * still find the older papers' questions.
 */
export const APPLIED_MATHS_STRANDS: StrandRef[] = appliedMathsCurriculum.strands.map(
  (strand, strandIndex) => ({
    id: strand.id,
    label: `Strand ${strandIndex + 1}`,
    title: strand.name.replace(/^Strand \d+:\s*/, ''),
    topics: strand.subtopics.map((topic, topicIndex) => ({
      id: topic.id,
      code: `${strandIndex + 1}.${topicIndex + 1}`,
      title: topic.name,
    })),
  }));

/**
 * The Design & Communication Graphics syllabus's own three strands, taken from
 * the canonical curriculum rather than restated here, exactly as Applied
 * Maths' are.
 *
 * The written examination covers two of them. Strand 1, Plane and Descriptive
 * Geometry, is Sections A and B; strand 3, Applied Graphics, is Section C,
 * whose five questions ARE its five optional areas — the paper prints the
 * area's name as a banner over each one, so a Section C card's topic is
 * lifted from the page rather than inferred. Strand 2, Communication of
 * Design and Computer Graphics, is the student assignment and the CAD work:
 * it ships unused, so a student sees the whole shape of the course.
 */
export const DCG_STRANDS: StrandRef[] = dcgCurriculum.strands.map(
  (strand, strandIndex) => ({
    id: strand.id,
    label: strand.name.replace(/\s*\((Core|Optional Areas)\)\s*$/, ''),
    title: strand.name,
    topics: strand.subtopics.map((topic, topicIndex) => ({
      id: topic.id,
      code: `${strandIndex + 1}.${topicIndex + 1}`,
      title: topic.name,
    })),
  }));

/**
 * Leaving Certificate Physical Education, as the WRITTEN paper examines it.
 *
 * Two strands and the physical activity areas, adapted from the canonical
 * curriculum rather than retyped here, for the reason the LCVP, English,
 * Irish, Art and Geography strands are: a second copy of a taxonomy drifts,
 * and a card filed against a topic id the registry does not hold resolves
 * into a specification that contains no such topic.
 *
 * The codes are the specification's own way of naming a unit inside a strand
 * — "1.2" is Strand 1, Topic 1's second subtopic — and the strand's own
 * "Strand 1: " prefix is stripped from the title because the label already
 * carries it.
 */
export const PHYSICAL_EDUCATION_STRANDS: StrandRef[] = physicalEducationCurriculum.strands.map(
  (strand, strandIndex) => ({
    id: strand.id,
    label: `Strand ${strandIndex + 1}`,
    title: strand.name.replace(/^Strand \d+:\s*/, ''),
    topics: strand.subtopics.map((topic, topicIndex) => ({
      id: topic.id,
      code: `${strandIndex + 1}.${topicIndex + 1}`,
      title: topic.name,
    })),
  }));

function legacyCatalogueStrands(subjectId: string): StrandRef[] {
  const subject = CURRICULUM.find(item => item.id === subjectId);
  if (!subject) throw new Error(`Missing curriculum catalogue: ${subjectId}`);
  return subject.strands.map((strand, index) => ({ id: strand.id, label: `Area ${index + 1}`, title: strand.name,
    topics: strand.subtopics.map((topic, topicIndex) => ({ id: topic.id, title: topic.name, code: `${index + 1}.${topicIndex + 1}` })),
  }));
}

export const SUBJECTS = [
  { id: 'accounting', title: 'Accounting', strands: ACCOUNTING_STRANDS, spec: 'outgoing Accounting syllabus' },
  { id: 'biology', title: 'Biology', strands: STRANDS, spec: 'redeveloped specification' },
  { id: 'chemistry', title: 'Chemistry', strands: CHEMISTRY_STRANDS, spec: 'redeveloped specification' },
  { id: 'physics', title: 'Physics', strands: PHYSICS_STRANDS, spec: 'redeveloped specification' },
  { id: 'agricultural-science', title: 'Agricultural Science', strands: AGRICULTURAL_SCIENCE_STRANDS, spec: 'redeveloped specification' },
  { id: 'business', title: 'Business', strands: BUSINESS_STRANDS, spec: 'outgoing 1999 syllabus' },
  { id: 'home-economics', title: 'Home Economics', strands: HOME_ECONOMICS_STRANDS, spec: 'Scientific and Social syllabus' },
  { id: 'economics', title: 'Economics', strands: ECONOMICS_STRANDS, spec: 'specification examined from 2021' },
  { id: 'construction-studies', title: 'Construction Studies', strands: CONSTRUCTION_STUDIES_STRANDS, spec: 'outgoing Construction Studies syllabus' },
  { id: 'maths', title: 'Mathematics', strands: MATHS_STRANDS, spec: 'syllabus for examination from 2015' },
  { id: 'english', title: 'English', strands: ENGLISH_STRANDS, spec: 'outgoing syllabus examined through 2028' },
  { id: 'irish', title: 'Irish', strands: IRISH_STRANDS, spec: 'outgoing Leaving Certificate syllabus' },
  { id: 'art', title: 'Art', strands: ART_STRANDS, spec: 'Visual Studies specification' },
  { id: 'geography', title: 'Geography', strands: GEOGRAPHY_STRANDS, spec: 'outgoing Leaving Certificate syllabus' },
  { id: 'politics-and-society', title: 'Politics and Society', strands: POLITICS_STRANDS, spec: 'Leaving Certificate specification' },
  { id: 'computer-science', title: 'Computer Science', strands: COMPUTER_SCIENCE_STRANDS, spec: 'specification examined from 2020' },
  { id: 'engineering', title: 'Engineering', strands: ENGINEERING_STRANDS, spec: 'Materials and Technology syllabus' },
  { id: 'religious-education', title: 'Religious Education', strands: RELIGIOUS_EDUCATION_STRANDS, spec: 'syllabus examined since 2003' },
  { id: 'lcvp', title: 'Link Modules', strands: LCVP_STRANDS, spec: 'LCVP programme statement, examined to 2027' },
  { id: 'technology', title: 'Technology', strands: TECHNOLOGY_STRANDS, spec: 'Leaving Certificate Technology syllabus' },
  { id: 'physical-education', title: 'Physical Education', strands: PHYSICAL_EDUCATION_STRANDS, spec: 'LCPE specification, written paper' },
  { id: 'history', title: 'History', strands: HISTORY_STRANDS, spec: 'Leaving Certificate History syllabus' },
  { id: 'french', title: 'French', strands: FRENCH_STRANDS, spec: 'Leaving Certificate French syllabus' },
  { id: 'german', title: 'German', strands: GERMAN_STRANDS, spec: 'Leaving Certificate German syllabus' },
  { id: 'applied-maths', title: 'Applied Maths', strands: APPLIED_MATHS_STRANDS, spec: 'specification examined from 2023' },
  { id: 'spanish', title: 'Spanish', strands: SPANISH_STRANDS, spec: 'Leaving Certificate Spanish syllabus' },
  { id: 'italian', title: 'Italian', strands: ITALIAN_STRANDS, spec: 'Leaving Certificate Italian syllabus' },
  { id: 'russian', title: 'Russian', strands: RUSSIAN_STRANDS, spec: 'Leaving Certificate Russian syllabus' },
  { id: 'japanese', title: 'Japanese', strands: JAPANESE_STRANDS, spec: 'Leaving Certificate Japanese syllabus' },
  { id: 'polish', title: 'Polish', strands: POLISH_STRANDS, spec: 'Leaving Certificate Polish, a non-curricular EU language' },
  { id: 'portuguese', title: 'Portuguese', strands: PORTUGUESE_STRANDS, spec: 'Leaving Certificate Portuguese, a non-curricular EU language' },
  { id: 'romanian', title: 'Romanian', strands: ROMANIAN_STRANDS, spec: 'Leaving Certificate Romanian, a non-curricular EU language' },
  { id: 'dutch', title: 'Dutch', strands: DUTCH_STRANDS, spec: 'Leaving Certificate Dutch, a non-curricular EU language' },
  { id: 'lithuanian', title: 'Lithuanian', strands: LITHUANIAN_STRANDS, spec: 'Leaving Certificate Lithuanian, a non-curricular EU language' },
  { id: 'latvian', title: 'Latvian', strands: LATVIAN_STRANDS, spec: 'Leaving Certificate Latvian, a non-curricular EU language' },
  { id: 'czech', title: 'Czech', strands: CZECH_STRANDS, spec: 'Leaving Certificate Czech, a non-curricular EU language' },
  { id: 'classical-studies', title: 'Classical Studies', strands: CLASSICAL_STUDIES_STRANDS, spec: 'specification examined from 2023, and the ten-topic syllabus examined to 2022' },
  { id: 'latin', title: 'Latin', strands: LATIN_STRANDS, spec: 'Leaving Certificate Latin syllabus — the legacy written paper' },
  { id: 'arabic', title: 'Arabic', strands: ARABIC_STRANDS, spec: 'Leaving Certificate Arabic syllabus examined to June 2026' },
  { id: 'hebrew-studies', title: 'Hebrew Studies', strands: HEBREW_STUDIES_STRANDS, spec: 'Leaving Certificate Hebrew Studies syllabus' },
  { id: 'ancient-greek', title: 'Ancient Greek', strands: ANCIENT_GREEK_STRANDS, spec: 'Leaving Certificate Ancient Greek syllabus — the legacy written paper' },
  { id: 'modern-greek', title: 'Modern Greek', strands: MODERN_GREEK_STRANDS, spec: 'Leaving Certificate Modern Greek, a non-curricular EU language' },
  { id: 'hungarian', title: 'Hungarian', strands: HUNGARIAN_STRANDS, spec: 'Leaving Certificate Hungarian, a non-curricular EU language' },
  { id: 'bulgarian', title: 'Bulgarian', strands: BULGARIAN_STRANDS, spec: 'Leaving Certificate Bulgarian, a non-curricular EU language' },
  { id: 'slovakian', title: 'Slovakian', strands: SLOVAKIAN_STRANDS, spec: 'Leaving Certificate Slovakian, a non-curricular EU language' },
  { id: 'swedish', title: 'Swedish', strands: SWEDISH_STRANDS, spec: 'Leaving Certificate Swedish, a non-curricular EU language' },
  { id: 'maltese', title: 'Maltese', strands: MALTESE_STRANDS, spec: 'Leaving Certificate Maltese, a non-curricular EU language' },
  { id: 'estonian', title: 'Estonian', strands: ESTONIAN_STRANDS, spec: 'Leaving Certificate Estonian, a non-curricular EU language' },
  { id: 'finnish', title: 'Finnish', strands: FINNISH_STRANDS, spec: 'Leaving Certificate Finnish, a non-curricular EU language' },
  { id: 'croatian', title: 'Croatian', strands: CROATIAN_STRANDS, spec: 'Leaving Certificate Croatian, a non-curricular EU language' },
  { id: 'danish', title: 'Danish', strands: DANISH_STRANDS, spec: 'Leaving Certificate Danish, a non-curricular EU language' },
  { id: 'slovenian', title: 'Slovenian', strands: SLOVENIAN_STRANDS, spec: 'Leaving Certificate Slovenian, a non-curricular EU language' },
  { id: 'mandarin-chinese', title: 'Mandarin Chinese', strands: MANDARIN_CHINESE_STRANDS, spec: 'Leaving Certificate Mandarin Chinese specification, first examined 2022' },
  { id: 'ukrainian', title: 'Ukrainian', strands: UKRAINIAN_STRANDS, spec: 'Leaving Certificate Ukrainian, a non-curricular EU language, first examined 2025' },
  { id: 'dcg', title: 'Design and Communication Graphics', strands: DCG_STRANDS, spec: 'Leaving Certificate Design and Communication Graphics syllabus' },
  { id: 'music', title: 'Music', strands: legacyCatalogueStrands('music'), spec: 'Leaving Certificate Music syllabus' },
  { id: 'physics-and-chemistry', title: 'Physics and Chemistry', strands: legacyCatalogueStrands('physics-and-chemistry'), spec: 'Leaving Certificate Physics and Chemistry syllabus' },
] as const;

export type SubjectId = (typeof SUBJECTS)[number]['id'];

/**
 * Junior Cycle subjects with a Mark Bank deck (jc/JC-LANE.md, 15 Dec 2026).
 *
 * Kept OUT of SUBJECTS on purpose: SUBJECTS is the Leaving Certificate list a
 * senior student's subject button, the landing page, the study quiz and the
 * curriculum registry read, and "Mathematics" and "English" name a subject in
 * both cycles. A junior student is offered these, and only these, once the
 * subject is on JUNIOR_RELEASED_SUBJECT_IDS (markBankSubjectsForCycle).
 * Each id is the Paper Trail and curriculum id; its topics are the subject's
 * curriculum.ts strands. Decks load through cards/juniorDecks.ts, which the
 * deck build writes.
 */
export const JUNIOR_SUBJECTS = [
  { id: 'jc-mathematics', title: 'Mathematics', strands: legacyCatalogueStrands('jc-mathematics'), spec: 'Junior Cycle Mathematics specification' },
  { id: 'jc-english', title: 'English', strands: legacyCatalogueStrands('jc-english'), spec: 'Junior Cycle English specification' },
  { id: 'jc-irish', title: 'Irish', strands: legacyCatalogueStrands('jc-irish'), spec: 'Junior Cycle Irish specification' },
  { id: 'jc-irish-t1', title: 'Irish T1', strands: legacyCatalogueStrands('jc-irish-t1'), spec: 'Junior Cycle Irish T1 specification' },
  { id: 'jc-german', title: 'German', strands: legacyCatalogueStrands('jc-german'), spec: 'Junior Cycle German specification' },
  { id: 'jc-history', title: 'History', strands: legacyCatalogueStrands('jc-history'), spec: 'Junior Cycle History specification' },
  { id: 'jc-french', title: 'French', strands: legacyCatalogueStrands('jc-french'), spec: 'Junior Cycle French specification' },
  { id: 'jc-spanish', title: 'Spanish', strands: legacyCatalogueStrands('jc-spanish'), spec: 'Junior Cycle Spanish specification' },
  { id: 'jc-italian', title: 'Italian', strands: legacyCatalogueStrands('jc-italian'), spec: 'Junior Cycle Italian specification' },
  { id: 'jc-music', title: 'Music', strands: legacyCatalogueStrands('jc-music'), spec: 'Junior Cycle Music specification' },
  { id: 'jc-home-economics', title: 'Home Economics', strands: legacyCatalogueStrands('jc-home-economics'), spec: 'Junior Cycle Home Economics specification' },
  { id: 'jc-classics', title: 'Classics', strands: legacyCatalogueStrands('jc-classics'), spec: 'Junior Cycle Classics specification' },
  { id: 'jc-engineering', title: 'Engineering', strands: legacyCatalogueStrands('jc-engineering'), spec: 'Junior Cycle Engineering specification' },
  { id: 'jc-applied-technology', title: 'Applied Technology', strands: legacyCatalogueStrands('jc-applied-technology'), spec: 'Junior Cycle Applied Technology specification' },
  { id: 'jc-religious-education', title: 'Religious Education', strands: legacyCatalogueStrands('jc-religious-education'), spec: 'Junior Cycle Religious Education specification' },
  { id: 'jc-jewish-studies', title: 'Jewish Studies', strands: legacyCatalogueStrands('jc-jewish-studies'), spec: 'Junior Cycle Jewish Studies specification' },
  { id: 'jc-science', title: 'Science', strands: legacyCatalogueStrands('jc-science'), spec: 'Junior Cycle Science specification' },
  { id: 'jc-business-studies', title: 'Business Studies', strands: legacyCatalogueStrands('jc-business-studies'), spec: 'Junior Cycle Business Studies specification' },
  { id: 'jc-geography', title: 'Geography', strands: legacyCatalogueStrands('jc-geography'), spec: 'Junior Cycle Geography specification' },
  { id: 'jc-graphics', title: 'Graphics', strands: legacyCatalogueStrands('jc-graphics'), spec: 'Junior Cycle Graphics specification' },
  { id: 'jc-wood-technology', title: 'Wood Technology', strands: legacyCatalogueStrands('jc-wood-technology'), spec: 'Junior Cycle Wood Technology specification' },
] as const;

/** The one released list lives in ./juniorRelease (the landing page reads it without this module). */
export { JUNIOR_RELEASED_SUBJECT_IDS, isShownDeck } from './juniorRelease';

export type MarkBankCycle = 'junior' | 'senior' | 'lca';

/** One Mark Bank subject, Leaving Certificate or Junior Cycle. */
export interface MarkBankSubject {
  readonly id: string;
  readonly title: string;
  readonly strands: readonly StrandRef[];
  readonly spec: string;
}

// The common-level LCA papers and the separately enrolled established
// courses have different questions, even when both are called French.
const appliedCourses: readonly MarkBankSubject[] = CURRICULUM.filter(s => s.id.startsWith('lca-')).map(s => ({
  id: s.id, title: s.name.replace(/ \(LCA\)$/, ''), spec: 'Leaving Certificate Applied',
  strands: legacyCatalogueStrands(s.id),
}));
const appliedSubjects: readonly MarkBankSubject[] = [
  ...appliedCourses,
  ...LCA_SUBJECTS.flatMap(course => {
    const established = SUBJECTS.find(s => s.title === course.establishedSubject);
    return established ? [{ ...established, title: course.name }] : [];
  }),
];

/** The Junior Cycle subjects on the released list, in JUNIOR_SUBJECTS order. */
export const releasedJuniorSubjects = (released: readonly string[] = JUNIOR_RELEASED_SUBJECT_IDS): readonly MarkBankSubject[] =>
  JUNIOR_SUBJECTS.filter(subject => released.includes(subject.id));

/**
 * The Mark Bank subjects a student of this cycle is offered. A junior student
 * is offered the released Junior Cycle subjects and nothing else, so a profile's
 * "Mathematics" can never open the Leaving Certificate deck. While none is
 * released the tool stays exactly as it was before Junior Cycle decks existed
 * (Junior Cycle lanes brief, 15 Dec 2026: an empty list changes nothing for juniors).
 */
export const markBankSubjectsForCycle = (
  cycle: MarkBankCycle, released: readonly string[] = JUNIOR_RELEASED_SUBJECT_IDS,
): readonly MarkBankSubject[] => {
  if (cycle === 'lca') return appliedSubjects;
  const junior = cycle === 'junior' ? releasedJuniorSubjects(released) : [];
  return junior.length ? junior : SUBJECTS;
};

export const strandsFor = (subjectId: string) =>
  SUBJECTS.find(s => s.id === subjectId)?.strands
  ?? JUNIOR_SUBJECTS.find(s => s.id === subjectId)?.strands
  ?? appliedSubjects.find(s => s.id === subjectId)?.strands ?? STRANDS;

export const ALL_TOPICS: TopicRef[] = [...SUBJECTS, ...JUNIOR_SUBJECTS, ...appliedCourses].flatMap(s => s.strands).flatMap(s => s.topics);
export const topicById = (id: string) => ALL_TOPICS.find(t => t.id === id);

/**
 * Figure files that hold the WRONG image and must never be bound to a card.
 *
 * The Biology corpus contains four byte-identical pairs. In each pair one name
 * matches its content and the other inherited its neighbour's crop, because a
 * verifying agent hand-transcribed the crop path and the apply script deduped on
 * destination filename rather than source hash. I opened all four and resolved
 * which side is which: the file named for what it actually shows is kept, its
 * twin is blocked here. The four figures those blocked names should have held
 * were never shipped at all and need re-cropping from the paper.
 */
export const BLOCKED_FIGURES: readonly string[] = [
  'biology-2025-hl-alveolus-gas-exchange', // holds the Rhizopus crop
  'biology-2025-hl-lymphocyte',            // holds the cell-division crop
  'biology-2025-hl-shoulder-joint',        // holds the circulatory-system crop
  'biology-2025-hl-neuron',                // holds the pupil-eyes crop
  'biology-2025-hl-root-longitudinal-section', // crop truncates labels the question asks for
];

const SCHEME_2025 = 'Marking points quoted from the SEC marking scheme, Biology 2025 Higher Level — © State Examinations Commission.';

const shared = {
  subjectId: 'biology',
  level: 'higher' as const,
  year: 2025,
  paperFileid: 'LC025ALP038EV',
  /* Sourced from the final old-syllabus papers. Retained because the SEC will
   * publish no marking scheme for the new specification until roughly August
   * 2027, which makes the 2010–2026 schemes the only official marking-point
   * corpus in existence. Re-tagged to the new units above. */
  specVersion: 'lc-biology-2002',
  qa: { gates: ['verbatim', 'tariff', 'figure'], humanReviewedBy: 'agent-verified', humanReviewedAt: '2026-07-30' },
};

/** Real cropped figures from the 2025 Higher Level paper, verified by eye against
 *  the paper before binding. Both were checked for the duplicate-crop defect. */
const DIGESTIVE = {
  candId: 'biology-2025-hl-digestive-system',
  src: '/exam-figures/biology/biology-2025-hl-digestive-system.png',
  srcHash: '471fe80f7312c2c5a68413fb3494428c',
  alt: 'Outline of a human torso showing the digestive tract. A leader line marks the tube running down the neck and chest; a second marks an organ below the liver. The pancreas and small intestine are named on the diagram.',
  lettersVisible: ['A', 'B'],
  attribution: 'SEC Leaving Certificate Biology 2025 Higher Level, Q6 — © State Examinations Commission',
};

const RHIZOPUS = {
  candId: 'biology-2025-hl-rhizopus',
  src: '/exam-figures/biology/biology-2025-hl-rhizopus.png',
  srcHash: 'c12e3971d83734db54a96bd67ecd3b7f',
  alt: 'Rhizopus growing on a substrate: rounded heads on upright stalks, a cluster of small spores being released at the right, and a horizontal filament running across the surface.',
  lettersVisible: ['A', 'B', 'C'],
  attribution: 'SEC Leaving Certificate Biology 2025 Higher Level, Q16 — © State Examinations Commission',
};

/** Q6(a). Scheme: "A: Oesophagus 2 / B: Stomach 2". */
const digestiveParts: SecDiagramCard = {
  ...shared, source: 'sec', kind: 'diagram',
  id: 'bio-2025-hl-q6-a', topicId: 'bio-2-6', conceptId: 'digestive-parts',
  section: 'A', questionRef: '2025 HL Q6(a)',
  questionText: 'Name the parts labelled A and B.',
  tariffModel: { kind: 'fixed' }, totalMarks: 4,
  rows: [
    { id: 'r-a', kind: 'point', verbatim: 'A — Oesophagus', marks: 2 },
    { id: 'r-b', kind: 'point', verbatim: 'B — Stomach', marks: 2 },
  ],
  figure: DIGESTIVE,
  labelKey: [
    { letter: 'A', meaning: 'Oesophagus', askedInThisQuestion: true },
    { letter: 'B', meaning: 'Stomach', askedInThisQuestion: true },
  ],
  schemeCitation: SCHEME_2025,
};

/** Q6(b)–(c). Scheme: "Name: Peristalsis 3 / Description: (involuntary) muscular
 *  contractions (that push food) 3" and "Lowers 2". */
const peristalsis: SecDiagramCard = {
  ...shared, source: 'sec', kind: 'diagram',
  id: 'bio-2025-hl-q6-bc', topicId: 'bio-2-6', conceptId: 'peristalsis',
  section: 'A', questionRef: '2025 HL Q6(b)–(c)',
  questionText: 'Name and describe briefly the method by which food travels through structure A. How does the pH of the food material change as it travels from A to B?',
  tariffModel: { kind: 'fixed' }, totalMarks: 8,
  rows: [
    { id: 'r-name', kind: 'point', verbatim: 'Name — Peristalsis', marks: 3 },
    // No dependsOn: the scheme awards the name and the description as two
    // independent marks. Gating one on the other would deny a student a mark the
    // examiner would have given them.
    { id: 'r-desc', kind: 'point', verbatim: 'Description — (involuntary) muscular contractions (that push food)', marks: 3 },
    { id: 'r-ph', kind: 'point', verbatim: 'pH — Lowers', marks: 2 },
  ],
  figure: DIGESTIVE,
  labelKey: [
    { letter: 'A', meaning: 'Oesophagus', askedInThisQuestion: true },
    { letter: 'B', meaning: 'Stomach', askedInThisQuestion: true },
  ],
  schemeCitation: SCHEME_2025,
};

/** Q16(a)(i)–(iii). Scheme: "A: *Sporangium 1 / B: *Spore 1 / C: *Stolon 1",
 *  "Spread the fungus 3", "Saprophytic or heterotrophic 3". The asterisks mean
 *  the exact term is required — they do NOT mean the row is worth nothing. */
const rhizopus: SecDiagramCard = {
  ...shared, source: 'sec', kind: 'diagram',
  id: 'bio-2025-hl-q16a-i', topicId: 'bio-3-2', conceptId: 'rhizopus-structure',
  paperFileid: 'LC025ALP040EV', section: 'C', questionRef: '2025 HL Q16(a)(i)–(iii)',
  stem: 'The diagram shows Rhizopus growing on bread.',
  questionText: 'Name the structures A, B and C. Give one function of structure C, and name the method of nutrition used by Rhizopus.',
  tariffModel: { kind: 'fixed' }, totalMarks: 9,
  rows: [
    { id: 'g-a', kind: 'gate', verbatim: 'A — Sporangium', marks: 1, exactTermRequired: true },
    { id: 'g-b', kind: 'gate', verbatim: 'B — Spore', marks: 1, exactTermRequired: true },
    { id: 'g-c', kind: 'gate', verbatim: 'C — Stolon', marks: 1, exactTermRequired: true },
    { id: 'r-fn', kind: 'point', verbatim: 'One function of C — spread the fungus', marks: 3 },
    { id: 'r-nut', kind: 'alt', verbatim: 'Method of nutrition — saprophytic', accepts: ['heterotrophic'], marks: 3 },
  ],
  figure: RHIZOPUS,
  labelKey: [
    { letter: 'A', meaning: 'Sporangium', askedInThisQuestion: true },
    { letter: 'B', meaning: 'Spore', askedInThisQuestion: true },
    { letter: 'C', meaning: 'Stolon', askedInThisQuestion: true },
  ],
  schemeCitation: SCHEME_2025,
};

/** Q16(a)(iv)2. Scheme lists nine points, "Any four 4(3)" — a bounded group. */
const rhizopusSexual: SecCard = {
  ...shared, source: 'sec', kind: 'question',
  id: 'bio-2025-hl-q16a-iv', topicId: 'bio-3-2', conceptId: 'rhizopus-sexual-reproduction',
  paperFileid: 'LC025ALP040EV', section: 'C', questionRef: '2025 HL Q16(a)(iv)',
  questionText: 'Describe the process of sexual reproduction in Rhizopus.',
  tariffModel: { kind: 'fixed' }, totalMarks: 12,
  rows: [
    {
      id: 'r-group', kind: 'anyN', verbatim: 'Any four of the following', marks: null,
      group: {
        claimMax: 4, perOption: 3,
        options: [
          '+ and − strains grow close together',
          'swellings form (opposite each other)',
          'progametangia are formed',
          'gametangium formed',
          'fertilisations of haploid nuclei occur',
          'diploid nuclei formed',
          'zygospore formed',
          'survives adverse conditions',
          'germinates by meiosis when suitable conditions are present',
        ],
      },
    },
  ],
  schemeCitation: SCHEME_2025,
};

/** Q7(a)–(c). Scheme: "Hypothesis 2", "Conducting an experiment 3",
 *  "A comparison to the experiment 3". */
const scientificMethod: SecCard = {
  ...shared, source: 'sec', kind: 'question',
  id: 'bio-2025-hl-q7-abc', topicId: 'bio-u2', conceptId: 'scientific-method',
  section: 'A', questionRef: '2025 HL Q7(a)–(c)',
  questionText: 'In the scientific method, a testable statement is known as a ______. How can this statement be tested, and what is the function of a scientific control?',
  tariffModel: { kind: 'fixed' }, totalMarks: 8,
  rows: [
    { id: 'r-hyp', kind: 'point', verbatim: 'Hypothesis', marks: 2 },
    { id: 'r-test', kind: 'point', verbatim: 'Conducting an experiment', marks: 3 },
    { id: 'r-ctrl', kind: 'point', verbatim: 'A comparison to the experiment', marks: 3 },
  ],
  schemeCitation: SCHEME_2025,
};

/** Sample deck: five real cards, every marking point and mark value transcribed
 *  from the 2025 Higher Level scheme on disk, every figure a real crop from the
 *  paper. Real authoring extends this; it does not replace its provenance. */
/**
 * The deck. The five hand-built cards below were the first, written by hand while
 * the card model was being settled; the rest are compiled from the same 2025
 * Higher Level scheme by scripts/markbank/build-deck.mjs. Cards whose question
 * reference collides with a generated one are dropped in favour of the generated
 * version, which went through independent verification.
 */
export const HAND_BUILT: SecCard[] = [
  digestiveParts, peristalsis, rhizopus, rhizopusSexual, scientificMethod,
];

/**
 * Cards for one subject at one level, loaded on demand.
 *
 * A student sits one subject at one level, so each pairing is its own module and
 * only the one in front of them is fetched. Shipping the whole deck in a single
 * chunk would make every student download decks they will never open, and that
 * cost grows with every subject and every authoring wave.
 *
 * The imports are spelled out rather than built from a template because the
 * bundler has to see each one to split it; a computed specifier either fails to
 * resolve or drags every deck into one chunk, which is the thing this avoids.
 */
const DECKS: Record<string, Partial<Record<Level, () => Promise<{ CARDS: SecCard[] }>>>> = {
  'lca-social-education': { common: () => import('./cards/lca-social-education/common') },
  'lca-hotel-catering-and-tourism': { common: () => import('./cards/lca-hotel-catering-and-tourism/common') },
  'lca-office-admin-and-customer': { common: () => import('./cards/lca-office-admin-and-customer/common') },
  'lca-agriculture-horticulture': { common: () => import('./cards/lca-agriculture-horticulture/common') },
  'lca-childcare-community-care': { common: () => import('./cards/lca-childcare-community-care/common') },
  'lca-hair-and-beauty': { common: () => import('./cards/lca-hair-and-beauty/common') },
  dcg: {
    higher: () => import('./cards/dcg/higher'),
    ordinary: () => import('./cards/dcg/ordinary'),
  },
  accounting: {
    higher: () => import('./cards/accounting/higher'),
    ordinary: () => import('./cards/accounting/ordinary'),
  },
  biology: {
    higher: () => import('./cards/biology/higher'),
    ordinary: () => import('./cards/biology/ordinary'),
  },
  chemistry: {
    higher: () => import('./cards/chemistry/higher'),
    ordinary: () => import('./cards/chemistry/ordinary'),
  },
  physics: {
    higher: () => import('./cards/physics/higher'),
    ordinary: () => import('./cards/physics/ordinary'),
  },
  'agricultural-science': {
    higher: () => import('./cards/agricultural-science/higher'),
    ordinary: () => import('./cards/agricultural-science/ordinary'),
  },
  business: {
    higher: () => import('./cards/business/higher'),
    ordinary: () => import('./cards/business/ordinary'),
  },
  'home-economics': {
    higher: () => import('./cards/home-economics/higher'),
    ordinary: () => import('./cards/home-economics/ordinary'),
  },
  economics: {
    higher: () => import('./cards/economics/higher'),
    ordinary: () => import('./cards/economics/ordinary'),
  },
  // A subject is READY on DECK_SIZES, which the build writes, but its cards are
  // LOADED from here, which is hand-maintained. A subject in one and not the
  // other shows in the picker, says it is ready, and then has nothing in it.
  // Construction Studies shipped that way until it was opened in a browser.
  'construction-studies': {
    higher: () => import('./cards/construction-studies/higher'),
    ordinary: () => import('./cards/construction-studies/ordinary'),
  },
  maths: {
    higher: () => import('./cards/maths/higher'),
    ordinary: () => import('./cards/maths/ordinary'),
    foundation: () => import('./cards/maths/foundation'),
  },
  english: {
    higher: () => import('./cards/english/higher'),
    ordinary: () => import('./cards/english/ordinary'),
  },
  irish: {
    higher: () => import('./cards/irish/higher'),
    ordinary: () => import('./cards/irish/ordinary'),
    foundation: () => import('./cards/irish/foundation'),
  },
  art: {
    higher: () => import('./cards/art/higher'),
    ordinary: () => import('./cards/art/ordinary'),
  },
  geography: {
    higher: () => import('./cards/geography/higher'),
    ordinary: () => import('./cards/geography/ordinary'),
  },
  'politics-and-society': {
    higher: () => import('./cards/politics-and-society/higher'),
    ordinary: () => import('./cards/politics-and-society/ordinary'),
  },
  'computer-science': {
    higher: () => import('./cards/computer-science/higher'),
    ordinary: () => import('./cards/computer-science/ordinary'),
  },
  engineering: {
    higher: () => import('./cards/engineering/higher'),
    ordinary: () => import('./cards/engineering/ordinary'),
  },
  'religious-education': {
    higher: () => import('./cards/religious-education/higher'),
    ordinary: () => import('./cards/religious-education/ordinary'),
  },
  // LCVP is sat at ONE level, so it has one module and no Higher/Ordinary
  // pair. Writing it empty higher.ts and ordinary.ts files would have put two
  // dead decks in the picker; the map is Partial for exactly this.
  lcvp: {
    common: () => import('./cards/lcvp/common'),
  },
  french: {
    higher: () => import('./cards/french/higher'),
    ordinary: () => import('./cards/french/ordinary'),
  },
  german: {
    higher: () => import('./cards/german/higher'),
    ordinary: () => import('./cards/german/ordinary'),
  },
  italian: {
    higher: () => import('./cards/italian/higher'),
    ordinary: () => import('./cards/italian/ordinary'),
  },
  russian: {
    higher: () => import('./cards/russian/higher'),
    ordinary: () => import('./cards/russian/ordinary'),
  },
  japanese: {
    higher: () => import('./cards/japanese/higher'),
    ordinary: () => import('./cards/japanese/ordinary'),
  },
  polish: {
    higher: () => import('./cards/polish/higher'),
    ordinary: () => import('./cards/polish/ordinary'),
  },
  portuguese: {
    higher: () => import('./cards/portuguese/higher'),
    ordinary: () => import('./cards/portuguese/ordinary'),
  },
  romanian: {
    higher: () => import('./cards/romanian/higher'),
  },
  dutch: {
    higher: () => import('./cards/dutch/higher'),
  },
  lithuanian: {
    higher: () => import('./cards/lithuanian/higher'),
    ordinary: () => import('./cards/lithuanian/ordinary'),
  },
  // Latvian and Czech are sat at ONE level. The SEC's file letter is 'A' and
  // the cover says "Higher Level", so there is no ordinary deck to import.
  latvian: {
    higher: () => import('./cards/latvian/higher'),
  },
  czech: {
    higher: () => import('./cards/czech/higher'),
  },
  // The nine remaining non-curricular EU languages are sat at ONE level in
  // every year of the corpus: the SEC's file letter is 'A' and the cover says
  // "Higher Level", so there is no ordinary deck to import for any of them.
  hungarian: {
    higher: () => import('./cards/hungarian/higher'),
  },
  bulgarian: {
    higher: () => import('./cards/bulgarian/higher'),
  },
  slovakian: {
    higher: () => import('./cards/slovakian/higher'),
  },
  swedish: {
    higher: () => import('./cards/swedish/higher'),
  },
  maltese: {
    higher: () => import('./cards/maltese/higher'),
  },
  estonian: {
    higher: () => import('./cards/estonian/higher'),
  },
  finnish: {
    higher: () => import('./cards/finnish/higher'),
  },
  croatian: {
    higher: () => import('./cards/croatian/higher'),
  },
  danish: {
    higher: () => import('./cards/danish/higher'),
  },
  slovenian: {
    higher: () => import('./cards/slovenian/higher'),
  },
  arabic: {
    higher: () => import('./cards/arabic/higher'),
    ordinary: () => import('./cards/arabic/ordinary'),
  },
  'hebrew-studies': {
    higher: () => import('./cards/hebrew-studies/higher'),
    ordinary: () => import('./cards/hebrew-studies/ordinary'),
  },
  // Physics and Chemistry (LC023): its own deck, never the Physics or Chemistry
  // cards (PLAN-2026-11-18, section 4).
  'physics-and-chemistry': {
    higher: () => import('./cards/physics-and-chemistry/higher'),
    ordinary: () => import('./cards/physics-and-chemistry/ordinary'),
  },
  'physical-education': {
    higher: () => import('./cards/physical-education/higher'),
    ordinary: () => import('./cards/physical-education/ordinary'),
  },
  technology: {
    higher: () => import('./cards/technology/higher'),
    ordinary: () => import('./cards/technology/ordinary'),
  },
  history: {
    higher: () => import('./cards/history/higher'),
    ordinary: () => import('./cards/history/ordinary'),
  },
  'applied-maths': {
    higher: () => import('./cards/applied-maths/higher'),
    ordinary: () => import('./cards/applied-maths/ordinary'),
  },
  spanish: {
    higher: () => import('./cards/spanish/higher'),
    ordinary: () => import('./cards/spanish/ordinary'),
  },
  'classical-studies': {
    higher: () => import('./cards/classical-studies/higher'),
    ordinary: () => import('./cards/classical-studies/ordinary'),
  },
  latin: {
    higher: () => import('./cards/latin/higher'),
    ordinary: () => import('./cards/latin/ordinary'),
  },
  'ancient-greek': {
    higher: () => import('./cards/ancient-greek/higher'),
    ordinary: () => import('./cards/ancient-greek/ordinary'),
  },
  // Higher only: the SEC's file letter for every Modern Greek paper on disk is
  // 'A' and every cover says Higher Level. There is no Ordinary paper to card.
  'mandarin-chinese': {
    higher: () => import('./cards/mandarin-chinese/higher'),
    ordinary: () => import('./cards/mandarin-chinese/ordinary'),
  },
  ukrainian: {
    higher: () => import('./cards/ukrainian/higher'),
  },
  // Music lane (from 19 Nov 2026): every sitting, both levels.
  music: {
    higher: () => import('./cards/music/higher'),
    ordinary: () => import('./cards/music/ordinary'),
  },
  'modern-greek': {
    higher: () => import('./cards/modern-greek/higher'),
  },
};

/**
 * 'common' is a level the SEC actually prints, not a third difficulty: a
 * handful of subjects — LCVP's Link Modules among them — are examined at one
 * level by everyone. `levelsFor` below is what the picker must use, so a
 * common-level subject never offers a Higher/Ordinary choice it does not have.
 */
export type Level = MarkBankLevel;
/** Picker order. 'foundation' is the third level of a subject that sets one
 *  (Irish); like 'common' it is offered only where a deck is built. */
export const LEVELS: Level[] = ['higher', 'ordinary', 'foundation', 'common'];
export const LEVEL_LABEL: Record<Level, string> = MARK_BANK_LEVEL_LABELS;

/**
 * How many cards each deck holds, written by the build script.
 *
 * Read eagerly, unlike the decks themselves, because the tool has to say which
 * decks are ready BEFORE a student taps one — and answering that by downloading
 * every deck would defeat the splitting above. A subject absent here has nothing
 * built yet.
 */
export const deckSize = (subjectId: string, level: Level): number =>
  (DECK_SIZES as Record<string, Partial<Record<Level, number>>>)[subjectId]?.[level] ?? 0;

/**
 * The levels this subject is actually examined at, read from what has been
 * built rather than assumed. A subject with nothing built yet still offers the
 * Higher/Ordinary pair, because that is what the picker has to show before a
 * deck exists; a subject built at one level offers only that one.
 */
export const levelsFor = (subjectId: string): Level[] => {
  const built = LEVELS.filter(l => deckSize(subjectId, l) > 0);
  return built.length ? built : subjectId.startsWith('lca-') ? ['common'] : ['higher', 'ordinary'];
};

/** Decks with cards in them, as "Biology Higher"-style labels; a Junior Cycle
 *  deck reads "Junior Cycle Mathematics Higher", whether released or not. */
export const builtDecks = (): { subjectId: string; level: Level; label: string }[] =>
  [...SUBJECTS.map(s => ({ id: s.id, title: s.title as string })),
    ...JUNIOR_SUBJECTS.map(s => ({ id: s.id, title: `Junior Cycle ${s.title}` })),
    ...appliedCourses.map(s => ({ id: s.id, title: `Leaving Certificate Applied ${s.title}` }))].flatMap(s => LEVELS
    .filter(l => deckSize(s.id, l) > 0)
    .map(l => ({ subjectId: s.id, level: l, label: `${s.title} ${LEVEL_LABEL[l]}` })));

/** A printed course is browsable before it has a practice deck. */
export const hasPapersOnly = (subjectId: string, level: Level) =>
  subjectId.startsWith('lca-') && level === 'common' && !deckSize(subjectId, level);

/** The deck with each card's measured picture cut applied (pictureCuts.ts): what the app shows. */
export async function loadCards(subjectId: string, level: Level): Promise<SecCard[]> {
  const [cards, cuts] = await Promise.all([loadAuthoredCards(subjectId, level), loadPictureCuts(subjectId)]);
  return withPictureCuts(cards, cuts);
}

/** The deck as its subject authored it, before picture cuts. The picture tools measure from this. */
export async function loadAuthoredCards(subjectId: string, level: Level): Promise<SecCard[]> {
  const load = DECKS[subjectId]?.[level] ?? (level === 'foundation' ? undefined : JUNIOR_DECKS[subjectId]?.[level]);
  if (!load) return [];
  const mod = await load();
  if (subjectId !== 'biology') return mod.CARDS;
  // The five hand-built Biology cards predate the build script. A generated card
  // for the same question supersedes one, because that one went through
  // independent verification and these were written while the model was settling.
  const refs = new Set(mod.CARDS.map(c => c.questionRef));
  return [...mod.CARDS, ...HAND_BUILT.filter(c => c.level === level && !refs.has(c.questionRef))];
}

export const cardsForTopic = (topicId: string, cards: SecCard[]) =>
  cards.filter(c => c.topicId === topicId || c.additionalTopicIds?.includes(topicId));

/** Total marks available in a topic — the denominator for "marks secure". */
export const topicMarks = (topicId: string, cards: SecCard[]) =>
  cardsForTopic(topicId, cards).reduce((n, c) => n + c.totalMarks, 0);
