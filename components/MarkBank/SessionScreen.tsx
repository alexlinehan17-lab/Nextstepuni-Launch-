/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — the review session. The flagship screen.
 *
 * A real SEC question in the examiner's wording, then the actual marking scheme
 * revealed as the discrete points the examiner awards marks for, which the
 * student ticks off against what they wrote. The ticks suggest a grade; the
 * student always decides.
 *
 * Three interaction decisions are load-bearing and deliberate:
 *
 *  - **The reveal is not a flip.** The scheme unrolls *beneath* the question and
 *    the question stays on screen. A flip hides the prompt at the exact moment
 *    the student judges themselves against the answer, which is the foresight
 *    bias that inflates self-assessment — we would be building the overconfidence
 *    problem into the interaction.
 *
 *  - **Rows default to not-claimed.** Overconfidence then requires an action
 *    rather than an omission. This matters because the lowest-attaining students
 *    are the most overconfident self-assessors, and they are who this is for.
 *
 *  - **The suggested grade is a suggestion, not a verdict.** All three buttons
 *    stay live and the suggestion is expressed physically — the button sits
 *    proud — never chromatically, because orange must never come to mean
 *    "correct".
 *
 * Colour containment: the environment colour appears only OUTSIDE cards and the
 * state colours only INSIDE them, so a deep green background can never be
 * compared against the success green that means "you had this mark". They never
 * share a surface. `test/markBankSession.test.tsx` asserts it.
 */

import { archiveSubjectId, atlasLinkForCard } from '../PaperTrail/atlasModel';
import { isPublishedAllocationRow, publishedAllocationLabel, publishedAllocationInstruction } from '../../utils/markBankPublishedAllocations.mjs';
import { changeConditionalRequirement, conditionalPermittedMarks, conditionalRequirementId, conditionalRequirementsMet, conditionalUnitLimit } from '../../utils/markBankConditionalMarks.mjs';
import React, { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import ActionButton from '../ui/ActionButton';
import { Bookmark, LogOut, Maximize2, Minimize2 } from 'lucide-react';
import KobraScope from '../approved-ui-runtime';
import { TopBar } from '../ui/Bars';
import { Arrow, Button as UiButton, Glyph, IconButton, TextButton } from '../ui/Button';
import { OverScreen } from '../ui/OverScreen';
import { inPlaceLinkProps, useOpenInPlace } from '../launchpad/openInPlace';
import { SelectionMark } from '../ui/Choice';
import { MarkTick, marksLabel } from './ClaimRows';
import './mark-bank-session-paper.css';
import './practice-card.css';
import { useMobileAppDesign } from '../../hooks/useMobileAppDesign';
import { quietFocus } from '../../hooks/useModal';
import { emphasisSegments } from './questionEmphasis';
import { createPortal } from 'react-dom';
import { AnimatePresence, MotionDiv, useReducedMotion } from '../Motion';
import {
  optionGroupMarks,
  ladderGroupMarks,
  menuSubsets,
  withinSubsets,
  MARK_BANK_LEVEL_LABELS,
  MARK_BANK_LEVEL_SHORT_LABELS,
  groupMarks,
  isNoSchemeCard,
  isNoAwardCard,
  isConfidenceReviewCard,
  isNoticeRow,
  isPointCard,
  isRubricCard,
  isUnpricedSectionCard,
  NO_SCHEME_PUBLISHED,
  unpricedSectionChip,
  unpricedSectionLine,
  pclmCapRule,
  rowId,
  type ArtRubric,
  type CardAudioMaterial,
  type CardSourceMaterial,
  type GeographyCriterion,
  type GeographyRubric,
  type IrishCriterion,
  type LabelKey,
  type MarkRow,
  type MarkRowPart,
  type PclmCapRule,
  type PclmCriterionId,
  type PclmRubric,
  type SecCard,
  type SecPointCard,
  type SecRubricCard,
  UNPRINTED_ANSWER,
} from '../../types/markBank';
import type { MarkBankGrade } from './scheduler';
import { figureUrl } from '../../utils/figureUrl';
import { getSubjectHex } from '../../utils/subjectColors';
import { anyNHeading, marksWord, menuLabel, unclaimedName, descendingSplit } from './sessionText';
import RouteHeading from './RouteHeading';
import FigureZoom from './FigureZoom';
import { cardRoutes, routeDisplayOrder, routeHeadAt, routeSelection } from './routes';
import WaysInPanel, {
  WaysInAttemptReview,
  emptyWaysInWork,
  type WaysInWork,
} from './WaysInPanel';
import SourceMaterialReader from './SourceMaterialReader';
import PoliticsRubricPanel, { politicsMarks, type PoliticsScoreId } from './PoliticsRubricPanel';
import { politicsPlacementComplete } from './politicsScoring';
import PhysicalEducationRubricPanel from './PhysicalEducationRubricPanel';
import ArtRubricPanel from './ArtRubricPanel';
import { artMarks, artScoreId, type ArtScoreId } from './artScoring';
import GeographyAllocationPanel from './GeographyAllocationPanel';
import GeographyChoicePanel from './GeographyChoicePanel';
import { geographyMarks, geographyScoreId, type GeographyScoreId } from './geographyScoring';
import IrishAllocationPanel from './IrishAllocationPanel';
import ListeningPromptOptions, { listeningPromptParts } from './ListeningPromptOptions';
import { irishCriterionMarks } from './irishScoring';
import { physicalEducationMarks, type PhysicalEducationScoreId } from './physicalEducationScoring';
import AppliedMathematicsRubricPanel, {
  appliedMathematicsMarks,
  type AppliedMathematicsScoreId,
} from './AppliedMathematicsRubricPanel';
import MathematicsScalePanel, { mathematicsScaleMarks, type MathematicsScaleCard } from './MathematicsScalePanel';
import AudioSourcePlayer from './AudioSourcePlayer';
import VideoSourcePlayer from './VideoSourcePlayer';
import { audioPlaybackUrl } from './audioStorage';
import type { MediaAvailability } from './useMediaAvailability';
import AccountingAssessment, { accountingMarks, accountingScoreId } from './AccountingAssessment';
import type { AccountingScoreId } from './AccountingAssessment';
import BusinessRubricPanel from './BusinessRubricPanel';
import { businessMarks, type BusinessScoreId } from './businessRubric';
import FrenchRubricPanel from './FrenchRubricPanel';
import LanguageRubricPanel from './LanguageRubricPanel';
import { languageMarks, languageCreditAriaLabel, languageCreditCondition, type LanguageScoreId } from './languageScoring';
import ReligiousEducationRubricPanel, { religiousEducationMarks, type ReligiousEducationScoreId } from './ReligiousEducationRubricPanel';
import FrenchQuestionChoices from './FrenchQuestionChoices';
import PartQuestionChoices from './PartQuestionChoices';
import { sourcesBeforeParts } from './partChoices';
import { frenchMarks, rubricLanguage, type FrenchScoreId } from './frenchRubric';
import HistoryEssayPanel from './HistoryEssayPanel';
import { historyEssayMarks, historyEssayPlacementComplete, type HistoryEssayScoreId } from './historyEssayScoring';
import TranslationPanel from './TranslationPanel';
import { translationMarks, translationPlacementComplete, type TranslationScoreId } from './translationScoring';
import { listeningExerciseKey, listeningScoredAlone, visibleSessionExercises } from './sessionPlanning';
import { questionParts } from './questionParts';
import { stemKeepsPrintedBreaks, stemWithListBreaks, stemWithPrintedBreaks } from './stemText';
import { COLORS } from '../../design/tokens';

const EASE = [0.16, 1, 0.3, 1] as number[];

const INK = 'var(--mb-ink)';
const INK_2 = 'var(--mb-ink-2)';
const MUTED = 'var(--mb-muted)';
const LABEL = 'var(--mb-label)';
const MUTED_BORDER = 'var(--mb-border)';
const SUCCESS_TINT = 'var(--mb-success-tint)';
const SUCCESS_TEXT = 'var(--mb-success-text)';
/** Accent means "this is the action / you are here". Never "correct". */
const ACCENT = COLORS.accent;
/** How far the frame layers sit off the card, and the stroke's weight. */
const FRAME_OFFSET = 8;
const STROKE = 2;
/** A flat accent bar. The registration frame is four of these rather than a
 *  bordered box: the design guard forbids coloured left borders in this file,
 *  and separate bars also let each arm terminate exactly where it should. */
const ACCENT_BAR: React.CSSProperties = {
  position: 'absolute', background: ACCENT, pointerEvents: 'none',
};

/**
 * Which frame the question card wears. 'stack' is two tinted sibling sheets on
 * opposite diagonals; 'registration' pairs the down-right tinted sheet with a
 * crisp full-accent stroke up-left, closer to the founder's reference. One
 * word to flip between them while the choice is being made.
 */
type Frame = 'stack' | 'registration';
const FRAME = 'registration' as Frame;
const PAPER = 'var(--mb-canvas)';
/** A rule, not a fill: enough to bound a figure without adding a surface. */
const HAIRLINE_2 = 'var(--mb-border)';
/** One work surface for the whole tool: 620 question + 32 gutter + 440 scheme. */
const SURFACE = 1092;
const QUESTION_W = 620;
const SCHEME_W = 440;
/**
 * The single-column width between the phone layout and the split.
 *
 * The whole design rests on ~60 characters per line, and an uncapped column
 * blows straight past it: at 1100px the question was setting 110 characters,
 * wider than the 80 WCAG caps at and wider than the SEC's own printed paper.
 * One column, same measure, at every width.
 */
const COLUMN = 664;

const SERIF = "'Source Serif 4', Georgia, serif";
const SANS = "'DM Sans', system-ui, sans-serif";
const MONO = "'Roboto Mono', ui-monospace, monospace";

/** How the student answered one row. */
type RowClaim = 'no' | 'yes' | 'synonym' | number;

/** A row absent from the claims map has not been claimed. Defaulting the other
 *  way silently credits every row a caller forgot to mention. */
const isClaimed = (claims: Record<string, RowClaim>, id: string) => {
  const claim = claims[id] ?? 'no';
  return typeof claim === 'number' ? Number.isFinite(claim) && claim > 0 : claim !== 'no';
};

// Only rows explicitly linked by the examiner have a prerequisite. It is
// always a point on the same card. An absent or zero claim earns nothing.
const prerequisiteMet = (row: MarkRow, claims: Record<string, RowClaim>) =>
  !row.dependsOn || isClaimed(claims, row.dependsOn);

// Drop dependent ticks, numeric awards and menu selections together. They
// must not come back if the student later reselects the prerequisite.
function clearDependentAwards<T>(
  card: SecPointCard, values: Record<string, T>, clear: (parent: string) => boolean,
): Record<string, T> {
  let result = values;
  card.rows.forEach((row, i) => {
    if (!row.dependsOn || !clear(row.dependsOn)) return;
    const id = rowId(row, i);
    if (!(id in values)) return;
    if (result === values) result = { ...values };
    delete result[id];
  });
  return result;
}

/** Numeric claims are accepted only at explicitly published criterion steps. */
export const criterionMarksClaimed = (row: MarkRow, claim: RowClaim) => {
  if (!row.permittedMarks) return 0;
  if (claim === 'yes') return row.marks ?? 0;
  return typeof claim === 'number' && row.permittedMarks.includes(claim) ? claim : 0;
};

/** A part's claim lives under its row's id, so a row's claims travel together. */
export const partClaimId = (rowId: string, partId: string) => `${rowId}:${partId}`;
/** A source-defined language adjustment travels with the answer, separately
 * from its original tariff or selected mark. Option indices stay stable when
 * another selected option is removed from a descending allocation. */
export const answerLanguageClaimId = (id: string, optionIndex?: number) =>
  `language:other-language:point:${JSON.stringify([id, optionIndex ?? null])}`;
export const extraneousMaterialClaimId = 'answer:extraneous-material:response';
/** 1 for every card without a published answer-language or extraneous-material
 *  rule, so their marks are exactly what they were before these rules existed. */
const answerCreditMultiplier = (card: SecCard, claims: Record<string, RowClaim>, id: string, optionIndex?: number) => {
  const language = card.answerLanguageRule && claims[answerLanguageClaimId(id, optionIndex)] === 1
    ? card.answerLanguageRule.otherLanguageMultiplier : 1;
  const extraneous = card.extraneousMaterialRule && claims[extraneousMaterialClaimId] === 1
    ? card.extraneousMaterialRule.multiplier : 1;
  // Either published condition earns half credit. The source does not award
  // quarter credit when both occur; an explicit zero rule still earns zero.
  return Math.min(language, extraneous);
};
const partMarksClaimed = (part: MarkRowPart, claim: RowClaim) => {
  if (claim === 'yes') return part.marks;
  return typeof claim === 'number' && part.permittedMarks.includes(claim) ? claim : 0;
};
/** A row priced in named components scores what was placed on each part, never above the row. */
export const partsMarksClaimed = (row: MarkRow, id: string, claims: Record<string, RowClaim>) =>
  Math.min(row.marks ?? 0, (row.parts ?? []).reduce((sum, part) => sum + partMarksClaimed(part, claims[partClaimId(id, part.id)] ?? 'no'), 0));

/**
 * What "Select all" claims on a point card: every row, or, given a route,
 * every row of that route and every row outside all routes with the other
 * routes cleared (routeSelection); menus fill to their cap.
 *
 * A row priced in named components scores its parts, never its own claim
 * (partsMarksClaimed), so each part is set to its printed maximum, the value
 * pressing its top mark sets, and a part on a route not taken is cleared.
 * Setting only the row's claim left Link Modules 2018 A6 ("2 responses at 2
 * marks (1+1)") at 0 of 4 after "Select all".
 */
export function selectAllClaims(card: SecPointCard, route?: string): {
  claims: Record<string, RowClaim>;
  picks: Record<string, number[]>;
} {
  const claims: Record<string, RowClaim> = {};
  const picks: Record<string, number[]> = {};
  if (route !== undefined) {
    const chosen = routeSelection(card.rows, route);
    Object.assign(claims, chosen.claims);
    Object.assign(picks, chosen.picks);
  } else {
    card.rows.forEach((r, i) => {
      const id = rowId(r, i);
      claims[id] = 'yes';
      if (r.kind === 'anyN' && r.group) {
        picks[id] = Array.from({ length: r.group.claimMax }, (_, k) => k);
      }
    });
  }
  card.rows.forEach((r, i) => {
    const id = rowId(r, i);
    // A notice is information, never ticked (isNoticeRow).
    if (isNoticeRow(r, card.rows)) claims[id] = 'no';
    for (const part of r.parts ?? []) claims[partClaimId(id, part.id)] = claims[id] === 'yes' ? part.marks : 'no';
  });
  if (card.questionBonus) claims[card.questionBonus.id] = 'yes';
  return { claims, picks };
}

export interface SessionCardResult {
  cardId: string;
  grade: MarkBankGrade;
  marksClaimed: number;
  marksAvailable: number;
}

/** One embedded card's running result: what a commit would record for it now,
 *  and whether the student has touched its scheme yet. */
export interface EmbeddedAssessment extends SessionCardResult {
  touched: boolean;
  /** An unfinished placement is not a deliberately assessed zero or an unpriced task. */
  assessmentPending: boolean;
}

/** In-memory work retained while checking the post-study recap. */
export interface SessionResponse {
  claims: Record<string, RowClaim>;
  picks: Record<string, number[]>;
  rubricScores: RubricScores;
  draft: string;
  requirementChecks: Record<number, boolean>;
  answerVariantId: string | null;
  waysInWork: WaysInWork;
}

export interface SessionScreenProps {
  /** Approved compact paper surface with a state-preserving full-screen view. */
  paperLayout?: boolean;
  /** A link on the card opened another tool in place: the run stays mounted, out of sight, exactly as it
   *  is, until Back returns to it (openInPlace.ts). Default false. */
  away?: boolean;
  /** Saving a question (the agreed boards' bookmark at the right of the practice bar): is this card
   *  saved, and save or unsave it (MarkBank/savedQuestions.ts). Without them the bar has no bookmark. */
  isSaved?: (cardId: string) => boolean;
  onToggleSaved?: (cardId: string) => void;
  /** A finite post-study check using this same question and scoring surface. */
  studyReview?: {
    banner: React.ReactNode;
    /** The practice bar's small line over the subject, in place of "Mark Bank" and of the
     *  banner row (a starting-point check), so the screen keeps one bar. */
    barOver?: string;
    topicTitle: (card: SecCard) => string;
    onCue: (cue: 'tap' | 'swipe' | 'skip' | 'complete') => void;
    onResponse: (cardId: string, response: SessionResponse) => void;
    responses?: Record<string, SessionResponse>;
    revisit?: boolean;
    /** Starting-point checks need an attempt before exposing an answer. */
    requireAttempt?: boolean;
  };
  /** Resolved queue for this sitting. Snapshotted by the caller so it cannot
   *  shrink underneath the student mid-session. */
  cards: SecCard[];
  subjectLabel: string;
  /** Full inventory behind this sitting, whether it came from a topic or the
   *  whole subject. This keeps a short scheduled review from masquerading as
   *  the complete bank. */
  reviewPoolTotal?: number;
  reviewPoolLabel?: string;
  /**
   * Called on every graded card. Grades commit per card, never batched, so
   * leaving mid-session is always safe.
   *
   * The caller owns the scheduler, so it may return the words for when this card
   * comes back ("in about 5 days") and the screen will whisper exactly that
   * rather than a generic reassurance.
   */
  onGrade: (result: SessionCardResult) => string | void;
  /** A short line added to the note after grading, e.g. the card's points. */
  gradeNote?: (cardId: string) => string | undefined;
  /** When each graded card came on screen and when its answer was shown (Journey Points'
   *  think time), told just before onGrade for that card. */
  onCardTiming?: (cardId: string, timing: { shownAt: number; revealedAt: number }) => void;
  onExit: () => void;
  onFinish: (results: SessionCardResult[]) => void;
  /**
   * Marking only, drawn in place. Listening Studio sits several cards on one
   * sheet and marks each against its own scheme, so it mounts this screen once
   * per card with this set: no takeover, header, question pane or grade rail,
   * just the card's scheme with the same controls and the same arithmetic as a
   * review. The card's running result is reported upward; the host saves it,
   * and `locked` freezes the controls once it has.
   */
  embedded?: {
    onAssessment: (assessment: EmbeddedAssessment) => void;
    locked?: boolean;
  };
}

/**
 * "Open original paper": Paper Trail, open at the card's own booklet. The
 * subject is the one the archive files the paper under (archiveSubjectId), not
 * the deck id: with the deck id, Home Economics (home-economics-s-and-s), Link
 * Modules (link-modules), Maths, Applied Maths, DCG and Early Modern History
 * cards opened Paper Trail's front page instead of the paper. The edition is the
 * booklet's own: Paper Trail files an Irish-version booklet (…IV) as `iv` and
 * every other one (…EV, and the bilingual …BV) as `ev`, so an Irish card asking
 * for `ev` opened the Irish paper list instead of its paper.
 */
export const originalPaperHref = (card: Pick<SecCard, 'subjectId' | 'questionRef' | 'year' | 'level' | 'paperFileid'>): string | undefined => {
  if (!card.paperFileid) return undefined;
  const paper = card.paperFileid.endsWith('.pdf') ? card.paperFileid : `${card.paperFileid}.pdf`;
  const subject = archiveSubjectId(card.subjectId, { questionRef: card.questionRef });
  const lang = /IV(?:-deferred)?\.pdf$/i.test(paper) ? 'iv' : 'ev';
  return `/?view=innovation-zone&tool=paper-trail&subject=${encodeURIComponent(subject)}&year=${card.year}&level=${card.level}&lang=${lang}&paper=${encodeURIComponent(paper)}`;
};

/* ------------------------------------------------------------- mark logic ---- */

/** The question as printed, without the tick-box options printed under it: the
 *  trailing lines that are the card's own `questionChoices`. A Junior Cycle
 *  question can run over several lines before its options (English 2026 OL
 *  Q7(a) quotes two lines of the poem; Irish prints "Cuir tic" on a line of its
 *  own), so the first line alone is not enough. */
export function textBeforeChoices(text: string, choices: string[]): string {
  const options = new Set(choices.map(choice => choice.trim()));
  const lines = text.split('\n');
  let end = lines.length;
  while (end > 1 && options.has(lines[end - 1].trim())) end -= 1;
  return lines.slice(0, end).join('\n');
}

/** The total a result may report. Where the scheme leaves per-row values
 *  undefined no marks are scored, so no total is reported either: otherwise a
 *  close screen reads "0 of 20 marks" for an answer that may have been perfect. */
export const reportableTotal = (card: SecCard): number =>
  isRubricCard(card) || (isPointCard(card) && card.mathematicsScale) || showsRowMarks(card)
    ? claimableTotal(card)
    : 0;

/** Marks a row is worth when claimed. `anyN` groups count their claimable max. */
export function rowMarks(row: MarkRow): number {
  if (row.kind === 'anyN' && row.group) return groupMarks(row.group);
  return row.marks ?? 0;
}

/** What the first `n` options claimed are worth, honouring a descending tariff. */
function claimedMarks(g: NonNullable<MarkRow['group']>, n: number): number {
  if (!g.perOptionSteps) return n * g.perOption;
  return g.perOptionSteps.slice(0, n).reduce((sum, m) => sum + m, 0);
}

/**
 * Total marks a student can claim on this card. Falls back to the printed tariff
 * when the scheme leaves per-row values undefined.
 *
 * Mutually exclusive routes are counted ONCE. A question the scheme answers two
 * ways with a // offers both routes' rows, but a student may only take one, so
 * summing every row states a total nobody can reach — and then tells a student
 * who answered a full route perfectly that they left half the marks behind.
 */
export function claimableTotal(card: SecCard): number {
  if (isNoAwardCard(card)) return 0;
  if (isRubricCard(card)) return card.totalMarks;
  if (card.mathematicsScale) return card.totalMarks;
  if (card.tariffModel.kind === 'orderedSplit') return card.totalMarks;
  // The scheme prices the question, not its parts, so the rows carry no marks
  // of their own — the question's own total is the only number that exists.
  if (card.tariffModel.kind === 'questionTotal') return card.totalMarks;
  if (card.tariffModel.kind === 'bestNofParts') {
    return card.tariffModel.answer * card.tariffModel.perPart;
  }
  const byRoute = new Map<string, number>();
  let common = 0;
  for (const r of card.rows) {
    // A row outside every route is claimable whichever route is taken.
    if (!r.route) common += rowMarks(r);
    else byRoute.set(r.route, (byRoute.get(r.route) ?? 0) + rowMarks(r));
  }
  return common + Math.max(0, ...byRoute.values()) + (card.questionBonus?.marks ?? 0);
}

/** Only a `fixed` tariff may show per-row mark chips: for the other conventions
 *  a per-row number would be arithmetically wrong, so we show none. */
export const showsRowMarks = (card: SecCard) =>
  isPointCard(card) && !card.mathematicsScale && card.tariffModel.kind === 'fixed';

/** A menu's saved picks that still name distinct, published options, at most
 *  the number the examiner marks. A duplicated or stale saved index never
 *  counts twice or manufactures credit. */
// Negative indices are explicit other-answer slots, never an extension of
// the scheme's example list. Differently priced named options require their
// own reviewed award; openList alone cannot invent a price for those.
const otherAnswerSlots = (row?: MarkRow): number => row?.kind === 'anyN' && row.openList
  && !row.exactTermRequired && row.group && !row.group.optionMarks && !row.group.optionOf
  ? (row.group.otherBySubset
    ? row.group.subsets!.reduce((sum, set) => sum + set.claimMax, 0)
    : row.group.claimMax) : 0;
// Past a set's own limit inside the menu ("(e) Any three", group.subsets) a
// further option of that set counts for nothing (withinSubsets).
const validOptionIndices = (group: NonNullable<MarkRow['group']>, picks: number[] = [], row?: MarkRow) =>
  withinSubsets(group, [...new Set(picks)].filter(option => Number.isInteger(option)
    && ((option >= 0 && option < group.options.length)
      || (option < 0 && option >= -otherAnswerSlots(row)))));
const selectedOptionIndices = (group: NonNullable<MarkRow['group']>, picks: number[] = [], row?: MarkRow) =>
  validOptionIndices(group, picks, row).slice(0, group.claimMax);

/** How many of a menu row's options the student has picked; 0 for any other row. */
const menuPicks = (row: MarkRow, picks: Record<string, number[]>, id: string) =>
  row.kind === 'anyN' && row.group ? selectedOptionIndices(row.group, picks[id], row).length : 0;

/**
 * Which mutually exclusive answer route the student has committed to, if any.
 * The SEC's double solidus separates routes that may not be mixed.
 *
 * A pick in a menu commits its route as a tick does. It used to commit
 * nothing, so on Engineering 2015 HL Q7(c)(i) a student could pick in route
 * B's menu and then tick route A, and the picks were silently dropped from
 * the score; picked after a route A tick, they were accepted and scored
 * nothing.
 */
export function committedRoute(
  card: SecCard,
  claims: Record<string, RowClaim>,
  picks: Record<string, number[]> = {},
): string | null {
  if (!isPointCard(card)) return null;
  // A ticked point commits first, so reopened work keeps the route its ticks
  // were scored on; a menu pick commits only where nothing is ticked.
  for (let i = 0; i < card.rows.length; i++) {
    const r = card.rows[i];
    if (r.route && prerequisiteMet(r, claims) && !r.parts?.length && isClaimed(claims, rowId(r, i))) return r.route;
  }
  // Component controls store their awards under the part IDs, not the row.
  // Positive credit commits that route; clearing every part to zero releases it.
  for (let i = 0; i < card.rows.length; i++) {
    const r = card.rows[i];
    if (r.route && prerequisiteMet(r, claims) && partsMarksClaimed(r, rowId(r, i), claims) > 0) return r.route;
  }
  for (let i = 0; i < card.rows.length; i++) {
    const r = card.rows[i];
    const id = rowId(r, i);
    if (r.route && prerequisiteMet(r, claims) && menuPicks(r, picks, id) > 0) return r.route;
  }
  return null;
}

/** Numeric controls need an explicit valid award, including a deliberate zero.
 * Unchecked points and unchosen menu options retain their existing meaning. */
export function numericPlacementComplete(
  card: SecPointCard,
  claims: Record<string, RowClaim>,
  picks: Record<string, number[]> = {},
): boolean {
  if (!showsRowMarks(card)) return true;
  const awarded = (id: string, permitted: number[]) => claims[id] === 'yes'
    || (typeof claims[id] === 'number' && permitted.includes(claims[id] as number));
  const numeric = (row: MarkRow) => Boolean(row.parts?.length || row.permittedMarks?.length);
  const complete = (row: MarkRow, id: string) => {
    // A published dependency can make this control unavailable and worth zero.
    if (!prerequisiteMet(row, claims)) return true;
    if (row.parts?.length) return row.parts.every(part => awarded(partClaimId(id, part.id), part.permittedMarks));
    const permitted = conditionalPermittedMarks(card, row, claims);
    if (claims[id] === 'yes' && permitted && !permitted.includes(row.marks ?? 0)) return false;
    return !permitted || awarded(id, permitted);
  };
  const rows = card.rows.map((row, i) => ({ row, id: rowId(row, i) }))
    .filter(({ row }) => !isNoticeRow(row, card.rows) && numeric(row));
  if (!rows.filter(({ row }) => !row.route).every(({ row, id }) => complete(row, id))) return false;
  if (card.questionBonus && numeric(card.questionBonus)
    && !complete(card.questionBonus, card.questionBonus.id)) return false;
  const routed = rows.filter(({ row }) => row.route);
  if (!routed.length) return true;
  const route = committedRoute(card, claims, picks);
  if (route) return routed.filter(({ row }) => row.route === route).every(({ row, id }) => complete(row, id));
  // A completely assessed zero-credit route has no positive claim to commit it.
  // It is still assessed; untouched alternative routes need no invented zero.
  return [...new Set(routed.map(({ row }) => row.route))].some(candidate =>
    routed.filter(({ row }) => row.route === candidate).every(({ row, id }) => complete(row, id)));
}

export function marksClaimed(
  card: SecCard,
  claims: Record<string, RowClaim>,
  picks: Record<string, number[]> = {},
): number {
  if (isNoAwardCard(card)) return 0;
  if (!isPointCard(card)) return 0;
  if (!showsRowMarks(card)) return 0;
  const route = committedRoute(card, claims, picks);
  const bonus = card.questionBonus;
  return card.rows.reduce((n, r, i) => {
    const id = rowId(r, i);
    // A notice adds nothing, whatever a saved claim says (isNoticeRow).
    if (isNoticeRow(r, card.rows) || !prerequisiteMet(r, claims)) return n;
    // Points from an abandoned route earn nothing: the scheme forbids taking a
    // partial answer from one side of a // together with one from the other.
    if (r.route && route && r.route !== route) return n;
    // A bounded "Any four 4(3)" group is scored by how many the student actually
    // had, not as one all-or-nothing block worth twelve marks.
    if (r.kind === 'anyN' && r.group) {
      // A descending tariff pays its steps in falling order, each claimed answer
      // capped at its own price where it carries one (ladderGroupMarks): a
      // "1 mark only" option in a "3 + 1" menu earns 1 alone, and 3 + 1 with a
      // full answer. Without option prices it is the first steps, as before.
      const selected = selectedOptionIndices(r.group, picks[id], r);
      // A published answer-language or extraneous-material rule adjusts each
      // chosen answer on its own (Japanese, Russian), at its step in the
      // allocation. Cards without one score exactly as before.
      if (card.answerLanguageRule || card.extraneousMaterialRule) {
        const group = r.group;
        return n + selected.reduce((sum, option, position) => sum
          + (group.perOptionSteps?.[position] ?? group.perOption)
            * answerCreditMultiplier(card, claims, id, option), 0);
      }
      if (r.group.perOptionSteps) {
        return n + ladderGroupMarks({ ...r.group, perOptionSteps: r.group.perOptionSteps }, validOptionIndices(r.group, picks[id], r));
      }
      // Options priced one by one: every answer once, at the best of it claimed.
      const optionMarks = r.group.optionMarks;
      if (optionMarks) return n + optionGroupMarks({ ...r.group, optionMarks }, validOptionIndices(r.group, picks[id], r));
      // Distinct published options only: a duplicated saved index never pays twice.
      return n + claimedMarks(r.group, selected.length);
    }
    if (r.parts) {
      if (!card.answerLanguageRule && !card.extraneousMaterialRule) return n + partsMarksClaimed(r, id, claims);
      return n + Math.min(r.marks ?? 0, r.parts.reduce((sum, part) => {
        const partId = partClaimId(id, part.id);
        return sum + partMarksClaimed(part, claims[partId] ?? 'no') * answerCreditMultiplier(card, claims, partId);
      }, 0));
    }
    const multiplier = answerCreditMultiplier(card, claims, id);
    if (r.permittedMarks) {
      const permitted = conditionalPermittedMarks(card, r, claims)!;
      const raw = claims[id] === 'yes' ? r.marks ?? 0 : claims[id];
      return n + (typeof raw === 'number' && permitted.includes(raw) ? raw : 0) * multiplier;
    }
    return isClaimed(claims, id) ? n + rowMarks(r) * multiplier : n;
  }, 0) + (bonus ? criterionMarksClaimed(bonus, claims[bonus.id] ?? 'no') * answerCreditMultiplier(card, claims, bonus.id) : 0);
}

/**
 * The SEC's asterisk marks a row where only the exact scientific term scores, and
 * where adding a wrong answer alongside it cancels THAT row's mark. It does not
 * zero the rest of the question — each asterisked item stands or falls alone.
 */
export const needsExactTerm = (row: MarkRow) => row.kind === 'gate' || !!row.exactTermRequired;

/**
 * Which grade the ticks point at. It follows the marks and nothing else — a
 * student who claimed every mark is told it looks like Got it.
 *
 * There is no first-encounter override here. One used to force Shaky on a card's
 * first showing, on the theory that a single self-graded pass should not buy a
 * long interval; but FSRS already guarantees that through its learning steps, so
 * the override bought nothing and produced the absurdity of "you claimed 12 of 12
 * marks — that looks like Shaky".
 */
export function suggestGrade(
  card: SecCard,
  claims: Record<string, RowClaim>,
  picks: Record<string, number[]> = {},
): MarkBankGrade {
  if (!isPointCard(card)) return 'shaky';
  if (card.answerPresentation === 'reference') return 'shaky';
  const total = claimableTotal(card);
  const got = marksClaimed(card, claims, picks);
  if (!showsRowMarks(card)) {
    // A card the scheme prices only as a whole has no marks to add, so the
    // suggestion reads how much of the answer was there. A menu counts by its
    // picks, full at its cap: counting ticks alone told a student who picked
    // both effects on Economics 2010 OL Section A Q9 "That looks like Missed
    // it". Only the chosen route counts, so a branch answered in full is not
    // marked down for the branch the paper offered instead.
    const route = committedRoute(card, claims, picks);
    // A notice is not part of the answer (isNoticeRow): ticking it used to
    // turn Shaky into Got it on a whole-response card, and leaving it unticked
    // kept a complete answer from reading as complete.
    const state = card.rows.map((r, i) => {
      const id = rowId(r, i);
      if (isNoticeRow(r, card.rows)) return 'notice';
      if (!prerequisiteMet(r, claims)) return 'none';
      if (r.kind === 'anyN' && r.group) {
        const n = menuPicks(r, picks, id);
        return n === 0 ? 'none' : n >= Math.min(r.group.claimMax, r.group.options.length) ? 'full' : 'part';
      }
      return isClaimed(claims, id) ? 'full' : 'none';
    });
    if (state.every(st => st === 'none' || st === 'notice')) return 'missed';
    const routed = card.rows.some(r => r.route);
    const complete = (!routed || route !== null)
      && card.rows.every((r, i) => (r.route && r.route !== route) || state[i] === 'full' || state[i] === 'notice');
    return complete ? 'got' : 'shaky';
  }
  if (got <= 0) return 'missed';
  return got >= total ? 'got' : 'shaky';
}

/** The student's self-placement on an English PCLM grid. */
export type PclmScoreId =
  | PclmCriterionId
  | 'combined'
  | `component:${string}`
  | `component:${string}:${PclmCriterionId}`;
export type PclmScores = Partial<Record<PclmScoreId, number>>;
export type IrishScoreId = `irish:${string}`;
export type { GeographyScoreId } from './geographyScoring';
export { artMarks, artScoreId };
export type { ArtScoreId };
export type RubricScoreId = PclmScoreId | IrishScoreId | ArtScoreId | GeographyScoreId | PoliticsScoreId | PhysicalEducationScoreId | AppliedMathematicsScoreId | AccountingScoreId | FrenchScoreId | BusinessScoreId | ReligiousEducationScoreId | HistoryEssayScoreId | LanguageScoreId | TranslationScoreId | 'mathematics' | `mathematics:${string}`;
export type RubricScores = Partial<Record<RubricScoreId, number>>;

const componentCombinedId = (componentId: string) =>
  `component:${componentId}` as const;

const componentCriterionId = (componentId: string, criterionId: PclmCriterionId) =>
  `component:${componentId}:${criterionId}` as const;

/**
 * The highest mark a criterion may take under the year's printed cap rule, or
 * undefined when nothing caps it. Mechanics is never capped.
 * - purpose-primacy: C and L cannot exceed P.
 * - language-at-d-band (2010–2015 OL): only when BOTH P and C are below the D
 *   band is L limited, to the top of its D band.
 */
export function pclmCriterionCap(
  rule: PclmCapRule,
  criterionId: PclmCriterionId,
  purpose: number,
  coherence: number,
): number | undefined {
  if (rule.kind === 'purpose-primacy') {
    return criterionId === 'coherence' || criterionId === 'language' ? purpose : undefined;
  }
  if (rule.kind === 'language-at-d-band' && criterionId === 'language') {
    return purpose < rule.purposeBelow && coherence < rule.coherenceBelow ? rule.languageMax : undefined;
  }
  return undefined;
}

/**
 * Apply the cap rule the card's own year prints (by default the modern
 * primacy of Purpose). The UI also prevents an over-cap choice, but scoring
 * enforces it independently so persisted or test data can never exceed it.
 */
export function effectivePclmScores(card: SecRubricCard, scores: PclmScores): PclmScores {
  if (card.rubric.system !== 'pclm') return {};
  const assessment = card.rubric.assessment;
  if (assessment.mode === 'combined') {
    return { combined: scores.combined ?? 0 };
  }
  const capped = (
    rule: PclmCapRule,
    criterionId: PclmCriterionId,
    value: number,
    purpose: number,
    coherence: number,
  ) => {
    const cap = pclmCriterionCap(rule, criterionId, purpose, coherence);
    return cap === undefined ? value : Math.min(value, cap);
  };
  if (assessment.mode === 'composite') {
    const effective: PclmScores = {};
    for (const component of assessment.components) {
      if (component.mode === 'combined') {
        const id = componentCombinedId(component.id);
        effective[id] = scores[id] ?? 0;
        continue;
      }
      const rule = pclmCapRule(component);
      const purposeId = componentCriterionId(component.id, 'purpose');
      const purpose = scores[purposeId] ?? 0;
      const coherence = scores[componentCriterionId(component.id, 'coherence')] ?? 0;
      effective[purposeId] = purpose;
      for (const criterion of component.criteria) {
        if (criterion.id === 'purpose') continue;
        const id = componentCriterionId(component.id, criterion.id);
        effective[id] = capped(rule, criterion.id, scores[id] ?? 0, purpose, coherence);
      }
    }
    return effective;
  }
  const rule = pclmCapRule(assessment);
  const purpose = scores.purpose ?? 0;
  const coherence = scores.coherence ?? 0;
  return {
    purpose,
    coherence: capped(rule, 'coherence', coherence, purpose, coherence),
    language: capped(rule, 'language', scores.language ?? 0, purpose, coherence),
    mechanics: scores.mechanics ?? 0,
  };
}

/** What the panel says and disables for one criterion under the printed rule. */
export function pclmCriterionControl(
  rule: PclmCapRule,
  criterionId: PclmCriterionId,
  purpose: number | undefined,
  coherence: number | undefined,
): { waiting: string | null; maxSelectable?: number; note: string | null } {
  if (rule.kind === 'purpose-primacy' && (criterionId === 'coherence' || criterionId === 'language')) {
    return purpose === undefined
      ? { waiting: 'Set Purpose first — it caps this criterion.', note: null }
      : { waiting: null, maxSelectable: purpose, note: null };
  }
  if (rule.kind === 'language-at-d-band' && criterionId === 'language') {
    const note = `This year's scheme: if Purpose and Coherence are both below D (under ${rule.purposeBelow} and ${rule.coherenceBelow}), Language can reach at most ${rule.languageMax}, the top of its D band.`;
    if (purpose === undefined || coherence === undefined) return { waiting: null, note };
    const cap = pclmCriterionCap(rule, 'language', purpose, coherence);
    return cap === undefined ? { waiting: null, note } : { waiting: null, maxSelectable: cap, note };
  }
  return { waiting: null, note: null };
}

export function pclmMarks(card: SecRubricCard, scores: PclmScores): number {
  if (card.rubric.system !== 'pclm') return 0;
  const effective = effectivePclmScores(card, scores);
  const assessment = card.rubric.assessment;
  if (assessment.mode === 'combined') return effective.combined ?? 0;
  if (assessment.mode === 'composite') {
    return assessment.components.reduce((sum, component) => {
      if (component.mode === 'combined') {
        return sum + (effective[componentCombinedId(component.id)] ?? 0);
      }
      return sum + component.criteria.reduce(
        (componentTotal, criterion) => componentTotal
          + (effective[componentCriterionId(component.id, criterion.id)] ?? 0),
        0,
      );
    }, 0);
  }
  return assessment.criteria.reduce(
    (sum, criterion) => sum + (effective[criterion.id] ?? 0), 0,
  );
}

/** Translate the official mark placement into the scheduler's three memories. */
export function suggestPclmGrade(card: SecRubricCard, scores: PclmScores): MarkBankGrade {
  const ratio = pclmMarks(card, scores) / card.totalMarks;
  if (ratio >= 0.7) return 'got';
  if (ratio >= 0.4) return 'shaky';
  return 'missed';
}

export const irishScoreId = (criterionId: string) =>
  `irish:${criterionId}` as const;

/** Awards add to the Irish mark; the scheme's explicit language penalties
 *  subtract. A criterion cut into rows (cards/irish/answers.ts) is worth its
 *  claimed rows; any other is worth the mark placed on it. */
export function irishMarks(card: SecRubricCard, scores: RubricScores): number {
  if (card.rubric.system !== 'irish') return 0;
  const criteria = card.rubric.criteria;
  const total = criteria.reduce((sum, criterion) => {
    const value = irishCriterionMarks(criterion, scores);
    // A published penalty that names its award reduces that award only, never below 0.
    if (criterion.kind === 'deduction' && criterion.deductFrom) return sum;
    if (criterion.kind === 'award') {
      const penalty = criteria.filter(item => item.kind === 'deduction' && item.deductFrom === criterion.id)
        .reduce((amount, item) => amount + irishCriterionMarks(item, scores), 0);
      return sum + Math.max(0, value - penalty);
    }
    return criterion.kind === 'deduction' ? sum - value : sum + value;
  }, 0);
  return Math.max(0, Math.min(card.totalMarks, total));
}

/** Geography: row-by-row where the scheme is cut into rows, one placement
 *  otherwise. Indicative SRPs are counted, never ticked. */
export { geographyMarks, geographyScoreId } from './geographyScoring';

export function rubricMarks(card: SecRubricCard, scores: RubricScores): number {
  if (card.rubric.system === 'physical-education') return physicalEducationMarks(card, scores);
  if (card.rubric.system === 'applied-mathematics') return appliedMathematicsMarks(card, scores);
  if (card.rubric.system === 'accounting') return accountingMarks(card as SecRubricCard & { rubric: Extract<SecRubricCard['rubric'], { system: 'accounting' }> }, scores);
  if (card.rubric.system === 'business') return businessMarks(card, scores);
  if (card.rubric.system === 'french') return frenchMarks(card, scores);
  if (card.rubric.system === 'language-writing' || card.rubric.system === 'language-points') return languageMarks(card, scores);
  if (card.rubric.system === 'irish') return irishMarks(card, scores);
  if (card.rubric.system === 'art') return artMarks(card, scores);
  if (card.rubric.system === 'geography') return geographyMarks(card, scores);
  if (card.rubric.system === 'politics') return politicsMarks(card, scores);
  if (card.rubric.system === 'religious-education') return religiousEducationMarks(card, scores);
  if (card.rubric.system === 'history-essay') return historyEssayMarks(card, scores);
  if (card.rubric.system === 'translation') return translationMarks(card, scores);
  return pclmMarks(card, scores as PclmScores);
}

/** Translate either published rubric into the scheduler's three memories. */
export function suggestRubricGrade(card: SecRubricCard, scores: RubricScores): MarkBankGrade {
  const ratio = rubricMarks(card, scores) / card.totalMarks;
  if (ratio >= 0.7) return 'got';
  if (ratio >= 0.4) return 'shaky';
  return 'missed';
}

/* ------------------------------------------------------------- small bits ---- */

/** A number that counts to its new value. Marks count DOWN — the mistake-first
 *  reading is what a student should feel: marks leaving the table. */
const Tally: React.FC<{ value: number; reduced: boolean }> = ({ value, reduced }) => {
  const [shown, setShown] = useState(value);
  const raf = useRef<number | undefined>(undefined);
  const shownRef = useRef(value);
  shownRef.current = shown;

  useEffect(() => {
    if (reduced) { setShown(value); return; }
    const from = shownRef.current;
    if (from === value) return;

    // The clock must come from the frame itself. Seeding `start` from
    // performance.now() assumes it shares an epoch with the timestamp rAF hands
    // back; where it does not, elapsed goes negative, the eased term inverts and
    // the number overshoots — a 9-mark card rendered "11 marks left behind".
    let start: number | undefined;
    const tick = (t: number) => {
      if (start === undefined) start = t;
      const p = Math.min(1, Math.max(0, (t - start) / 260));
      const precision = Number.isInteger(from) && Number.isInteger(value) ? 1 : 2;
      setShown(Math.round((from + (value - from) * (1 - Math.pow(1 - p, 3))) * precision) / precision);
      if (p < 1) raf.current = requestAnimationFrame(tick);
      else setShown(value);
    };
    raf.current = requestAnimationFrame(tick);
    return () => { if (raf.current) cancelAnimationFrame(raf.current); };
  }, [value, reduced]);
  return <span style={{ fontVariantNumeric: 'tabular-nums' }}>{shown}</span>;
};

/**
 * Where you are in the session — three states, never two.
 *
 * Done / not-done alone reads as a score creeping up. Marking the CURRENT card
 * makes it read as position instead: this one, these behind me, those ahead. And
 * no segment is ever tinted by the GRADE it earned — that turns the rail into a
 * running scoreboard, which is the ego-involving feedback that cancels the value
 * of everything beside it.
 */
const ProgressRail: React.FC<{ total: number; done: number; current: number }> = ({ total, done, current }) => (
  <div style={{ display: 'flex', gap: 4, width: '100%', padding: '0 16px 10px', maxWidth: SURFACE, margin: '0 auto' }} aria-hidden="true">
    {Array.from({ length: total }, (_, i) => (
      <div
        key={i}
        style={{
          height: 4, flex: 1, borderRadius: 999,
          background: i < done ? INK : i === current ? ACCENT : '#d6d2cc',
          transition: 'background 240ms',
        }}
      />
    ))}
  </div>
);

/* ---------------------------------------------------------------- the row ---- */

/** Keeps a line break the scheme printed inside answer or note text, which
 *  plain white-space collapses: Economics 2021 HL Q16(a)(i) printed its trend
 *  as two paragraphs and showed one. Text with no break is left as it was. */
const printedLines = (text?: string) => (text?.includes('\n') ? 'pre-line' as const : undefined);

/** A row the scheme printed as a bulleted list, lifted with its bullets inline
 *  ("Low melting point • Allows for easy moulding • …"), goes back to one
 *  bullet a line. Only the space before each bullet changes. */
const bulletLines = (text: string) => text.replace(/ • /g, '\n• ');

const MarkRowView: React.FC<{
  row: MarkRow;
  id: string;
  index: number;
  claim: RowClaim;
  showMarks: boolean;
  blocked: boolean;
  /** Why the row is locked; '' when the lock is stated elsewhere (a route's heading). */
  blockedReason?: string;
  reduced: boolean;
  picks: number[];
  onClaim: (id: string, next: RowClaim) => void;
  onPick: (id: string, optionIndex: number) => void;
  /** Options already claimed in a SIBLING menu on this card. */
  takenElsewhere?: ReadonlySet<string>;
  wholeResponse?: boolean;
  /** The claims on a row's parts, by part id; only a row with parts has them. */
  partClaims?: Record<string, RowClaim>;
  /** Keep the printed line breaks inside a row's text (History: a verdict on
   *  its own line above its first reason). */
  keepLines?: boolean;
  /** A published rule that pays an answer in the wrong language at a fraction
   *  (Japanese, Russian): a control per answer records the condition. */
  answerLanguageRule?: SecCard['answerLanguageRule'];
  languageClaims?: Record<string, RowClaim>;
}> = ({ row, id, index, claim, showMarks, blocked, blockedReason, reduced, picks, onClaim, onPick, takenElsewhere, wholeResponse, partClaims, keepLines, answerLanguageRule, languageClaims }) => {
  const claimed = claim !== 'no';
  const marks = rowMarks(row);
  const canSynonym = !row.exactTermRequired && (row.openList || row.kind === 'alt');
  const languageControl = (target: string, label: string, disabled: boolean) => showMarks && answerLanguageRule && (
    <label className="mb-language-flag" style={{ margin: '6px 0 8px', font: `400 12px/1.45 ${SANS}`, color: INK_2 }}>
      <input type="checkbox" aria-label={languageCreditAriaLabel(answerLanguageRule, label)}
        disabled={blocked || disabled} checked={languageClaims?.[target] === 1}
        onChange={event => onClaim(target, event.currentTarget.checked ? 1 : 0)} />
      <span>{languageCreditCondition(answerLanguageRule)} · {answerLanguageRule.otherLanguageMultiplier === 0 ? 'no credit' : 'half credit'}</span>
    </label>
  );

  if (row.permittedMarks && row.parts) {
    // "Design feature 1 (2 for point, 4 for discussion)": each named component
    // is placed on its own marks and the row scores their sum.
    const allocations = isPublishedAllocationRow(row);
    const placed = row.parts.reduce((sum, part) => sum + partMarksClaimed(part, partClaims?.[part.id] ?? 'no'), 0);
    const hasPlacement = row.parts.some(part => {
      const raw = partClaims?.[part.id];
      return raw === 'yes' || (typeof raw === 'number' && part.permittedMarks.includes(raw));
    });
    return (
      <section aria-label={`Marking criterion ${index + 1}`} className="mb-criterion">
        <div className="mb-scheme-group-head">
          <strong className="mb-criterion-name" style={{ whiteSpace: allocations || keepLines ? 'pre-line' : printedLines(row.verbatim) }}>{row.verbatim}</strong>
          <span className="mb-claim-count" data-on={placed > 0}>{hasPlacement ? `${placed}m of ${row.marks}m` : `${row.marks}m available`}</span>
        </div>
        {row.contextNote ? <p className="mb-scheme-sub" style={{ whiteSpace: printedLines(row.contextNote) }}>{row.contextNote}</p> : null}
        {allocations ? <p className="mb-scheme-sub">
          {publishedAllocationInstruction(row)}
        </p> : null}
        <div className="mb-step-rows">
          {row.parts.map((part, partIndex) => {
            const label = allocations ? publishedAllocationLabel(partIndex) : part.verbatim;
            const raw = partClaims?.[part.id];
            const selected = raw === 'yes' ? part.marks
              : typeof raw === 'number' && part.permittedMarks.includes(raw) ? raw : undefined;
            return (
              <div key={part.id} className="mb-step-row">
                <span className="mb-step-part" data-on={(selected ?? 0) > 0}>{label}</span>
                <div role="group" aria-label={`Marks for ${label} · ${row.verbatim}`} className="mb-mark-buttons">
                  {part.permittedMarks.map(mark => (
                    <button key={mark} type="button" className="mb-step mb-mark-btn" disabled={blocked} aria-pressed={selected === mark}
                      aria-label={`Award ${mark} marks for ${label} · ${row.verbatim}`}
                      onClick={() => onClaim(partClaimId(id, part.id), mark)}>
                      {selected === mark && <MarkTick />}{mark}
                    </button>
                  ))}
                </div>
                {languageControl(answerLanguageClaimId(partClaimId(id, part.id)), `${label} · ${row.verbatim}`, !selected)}
              </div>
            );
          })}
        </div>
        {blocked && blockedReason ? <p>{blockedReason}</p> : null}
      </section>
    );
  }

  if (row.permittedMarks) {
    const selected = claim === 'yes' ? row.marks ?? 0
      : typeof claim === 'number' && row.permittedMarks.includes(claim) ? claim : undefined;
    return (
      <section aria-label={`Marking criterion ${index + 1}`} className="mb-criterion">
        <strong className="mb-criterion-name" style={{ whiteSpace: keepLines ? 'pre-line' : printedLines(row.verbatim) }}>{row.verbatim}</strong>
        {row.accepts?.length ? <p className="mb-scheme-sub">{row.accepts.join(' · ')}</p> : null}
        {row.contextNote ? <p className="mb-scheme-sub" style={{ whiteSpace: printedLines(row.contextNote) }}>{row.contextNote}</p> : null}
        <div role="group" aria-label={`Marks for ${row.verbatim}`} className="mb-mark-buttons">
          {row.permittedMarks.map(mark => (
            <button key={mark} type="button" className="mb-step mb-mark-btn" disabled={blocked} aria-pressed={selected === mark}
              aria-label={`Award ${mark} marks for ${row.verbatim}`}
              onClick={() => onClaim(id, mark)}>
              {selected === mark && <MarkTick />}{mark}
            </button>
          ))}
        </div>
        {languageControl(answerLanguageClaimId(id), row.verbatim, !selected)}
        {blocked && blockedReason ? <p>{blockedReason}</p> : null}
      </section>
    );
  }

  // A bounded "Any four 4(3)" group. The scheme lets a student bank any four of
  // nine, so each option is claimed on its own: treating the whole group as one
  // tick makes a twelve-mark row all-or-nothing and gives a student who had two
  // of them no way to say so.
  if (row.kind === 'anyN' && row.group) {
    const g = row.group;
    const others = otherAnswerSlots(row);
    const sets = menuSubsets(g);
    const options = g.otherBySubset && sets ? sets.flatMap(set => set.options.map((optionIndex, position) => ({
      text: optionIndex >= 0 ? g.options[optionIndex]
        : `Other valid answer · ${set.label}${set.claimMax > 1 ? ` (${position - set.options.length + set.claimMax + 1})` : ''}`,
      optionIndex,
    }))) : [
      ...g.options.map((text, optionIndex) => ({ text, optionIndex })),
      ...Array.from({ length: others }, (_, index) => ({ text: `${g.responseSlotsOnly ? 'Valid point' : 'Other valid answer'} ${index + 1}`, optionIndex: -index - 1 })),
    ];
    const selected = selectedOptionIndices(g, picks, row);
    const chosen = selected.length;
    const atCap = chosen >= g.claimMax;
    const requiresAll = !others && g.claimMax === g.options.length;
    const label = menuLabel(row);
    return (
      <MotionDiv
        /* The rows arrive one after another, and the stagger IS the message:
           these are discrete, countable things and you are going to work down
           them one at a time. They RISE rather than slide in from the side —
           a slide says "this was hidden from you". Capped at eight steps so a
           long list never drags. */
        initial={reduced ? false : { opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.14, ease: EASE, delay: reduced ? 0 : Math.min(index, 8) * 0.024 }}
        className="mb-anyn"
      >
        {/* The row's own label ("For — any one"), as the card prints it, so
            two menus on one card can be told apart (sessionText.menuLabel). */}
        {label && (
          <p dir="auto" className="mb-anyn-label" style={{ whiteSpace: label.includes('\n') ? 'pre-line' : undefined }}>
            {label}
          </p>
        )}
        <div className="mb-scheme-group-head mb-anyn-head">
          <span className="mb-anyn-heading">
            {/* A descending tariff is stated as it is paid. Saying "5 marks
                each" of a 6-then-4 split is wrong for both halves. A menu the
                scheme prices only as a whole (an orderedSplit or questionTotal
                card) has no value per option, and printed "undefined marks
                each" on 34 shipped cards; it states the choice alone and the
                card's footnote says how the marks are given. */}
            {anyNHeading(others ? { ...g, options: options.map(option => option.text) } : g)}
          </span>
          {showMarks && (
            <span className="mb-claim-count">{chosen} of {g.claimMax}</span>
          )}
        </div>
        <div className="mb-anyn-options">
          {options.map(({ text: option, optionIndex: oi }) => {
            const on = picks.includes(oi);
            // A question marked "7 + 7 + 6" for three answers is carried as one
            // menu per ANSWER POSITION, each listing everything the examiner
            // allows — the split follows the order you answered in, not which
            // item you picked. Nothing stopped the same item being ticked in
            // two of those menus, which banked one answer twice and told the
            // student they had scored marks the examiner never gave.
            const usedAlready = oi >= 0 && !on && takenElsewhere?.has(option);
            // A set limited inside the menu ("(e) Any three") locks the rest of
            // itself once that many are claimed: a further one scores nothing.
            const set = sets?.find(subset => subset.options.includes(oi));
            const setFull = Boolean(set && !on && !withinSubsets(g, [...selected, oi]).includes(oi));
            // A menu on a route the student did not take is locked like a
            // row is: its picks would score nothing (routes.ts).
            const disabled = blocked || (!on && (atCap || setFull || Boolean(usedAlready)));
            return (
              <React.Fragment key={oi}>
              {set && set.options[0] === oi && <p dir="auto" className="t-meta mb-anyn-subset" style={{ margin: '8px 0 4px' }}>
                {set.label}
              </p>}
              {set?.examples && set.options[0] === oi && <ul>
                {set.examples.map((example, i) => <li key={i}>{example}</li>)}
              </ul>}
              {oi === -1 && !g.otherBySubset && <p className="t-meta" style={{ margin: '8px 0 4px' }}>
                {g.responseSlotsOnly
                  ? 'Compare each point in your answer with the guidance above. Count each different point once.'
                  : 'The scheme also accepts other valid answers. Count each different answer once.'}
              </p>}
              <button
                type="button"
                className="ui-choice mb-claim-row mb-anyn-option"
                data-claimed={on}
                data-marks={g.optionMarks && showMarks ? 'shown' : undefined}
                onClick={() => onPick(id, oi)}
                disabled={disabled}
                aria-pressed={on}
              >
                <SelectionMark on={on} shape="square" />
                <span className="mb-claim-text">
                  {/* A Maths credit band lists the ALTERNATIVE ways to reach
                      that rung, one per line. Rendered as one run-on string
                      they read as a single sentence and say something the
                      scheme never said, so each stays on its own line. */}
                  {option.includes('\n')
                    ? option.split('\n').map((line, li) => (
                        <span key={li} style={{ display: 'grid', gridTemplateColumns: '10px 1fr', gap: 6, marginTop: li ? 3 : 0 }}>
                          <span aria-hidden="true" className="mb-claim-alt">&middot;</span>
                          <span>{line}</span>
                        </span>
                      ))
                    : option}
                  {usedAlready && (
                    <em className="mb-claim-note">
                      Already claimed above — one answer earns marks once.
                    </em>
                  )}
                </span>
                {g.optionMarks && showMarks && (
                  <span className="mb-claim-chip">{marksLabel(g.optionMarks[oi])}</span>
                )}
              </button>
              {languageControl(answerLanguageClaimId(id, oi), option, !on)}
              </React.Fragment>
            );
          })}
        </div>
        {/* This branch returns before the ordinary row body, so a contextNote on
            an anyN row used to reach nobody — and an author with scheme detail
            that would not fit an option put it here, believing it showed. Silent
            loss of marking content is worse than a crowded card. */}
        {row.contextNote && (
          <p className="mb-anyn-note" style={{ whiteSpace: printedLines(row.contextNote) }}>
            {row.contextNote}
          </p>
        )}
        {blocked && blockedReason !== '' && (
          <p className="mb-anyn-note">
            {blockedReason ?? 'This mark only counts if the point above was right.'}
          </p>
        )}
        {atCap && (
          <p className="mb-anyn-note">
            {requiresAll
              ? `All ${g.claimMax} published parts are accounted for.`
              : <>That&rsquo;s the {g.claimMax} the examiner marks — any more score nothing.</>}
          </p>
        )}
      </MotionDiv>
    );
  }

  const shownVerbatim = wholeResponse ? row.verbatim.replace(/ • /g, '\n\n')
    : keepLines ? row.verbatim : bulletLines(row.verbatim);
  return (
    <MotionDiv
      /* The rows arrive one after another, and the stagger IS the message:
         these are discrete, countable things and you are going to work down
         them one at a time. They RISE rather than slide in from the side —
         a slide says "this was hidden from you". Capped at eight steps so a
         long list never drags. */
      initial={reduced ? false : { opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.14, ease: EASE, delay: reduced ? 0 : Math.min(index, 8) * 0.024 }}
      style={{ marginBottom: 8 }}
    >
      <button
        type="button"
        className="ui-choice mb-claim-row mb-pt"
        data-claimed={claimed}
        onClick={() => !blocked && onClaim(id, claimed ? 'no' : 'yes')}
        disabled={blocked}
        aria-pressed={claimed}
      >
        {/* A circle is a RADIO — one of many. Every marking point here is
            claimed independently, so the control is a checkbox: rounded
            square, not round. The tick is drawn, never typed (no emoji). */}
        <SelectionMark on={claimed} shape="square" />

        <span className="mb-claim-text mb-pt-text">
          {wholeResponse && row.contextNote && (
            <span className="mb-claim-note" style={{ display: 'block', marginBottom: 10, whiteSpace: printedLines(row.contextNote) }}>
              {row.contextNote}
            </span>
          )}
          {/* A marking point takes its direction from its own text, so an
              Arabic answer reads and aligns the way the scheme printed it.
              Printed line breaks are kept for every subject; History's rows
              keep exactly the text and pre-line they always had. */}
          <span dir="auto" style={{ whiteSpace: wholeResponse || keepLines ? 'pre-line' : printedLines(shownVerbatim) }}>
            {shownVerbatim}
            {/* The scheme's own alternatives, shown in full: a student who wrote
                "heterotrophic" earned the mark and must be able to see that. */}
            {row.accepts?.length ? (
              <span className="mb-claim-alt">
                {' or '}{row.accepts.join(' or ')}
              </span>
            ) : null}
          </span>
          {!wholeResponse && row.contextNote && (
            <span className="mb-claim-note" style={{ display: 'block', whiteSpace: printedLines(row.contextNote) }}>
              {row.contextNote}
            </span>
          )}
        </span>

        {showMarks && (
          /* An unclaimed point is UNCLAIMED, not wrong. This chip used to open
             in the accent tint, and `claims` starts empty — so revealing a card
             greeted the student with a column of orange before they had touched
             anything. That is both an accusation and a misuse of the token:
             orange means "this is the action", never "you got this wrong". */
          <span className="mb-claim-chip mb-pt-marks">{marksLabel(marks)}</span>
        )}
      </button>

      {languageControl(answerLanguageClaimId(id), row.verbatim, !claimed)}

      {blocked && blockedReason !== '' && (
        <span className="mb-pt-aside">
          {blockedReason ?? 'This mark only counts if the point above was right.'}
        </span>
      )}
      {/* Not on a locked row: claiming it would switch the card to the route it belongs to. */}
      {canSynonym && !claimed && !blocked && (
        <button
          type="button"
          className="mb-pt-synonym"
          onClick={() => onClaim(id, 'synonym')}
        >
          I had something like this
        </button>
      )}
      {claim === 'synonym' && (
        <span className="mb-pt-aside">
          The examiner accepts synonyms here.
        </span>
      )}
    </MotionDiv>
  );
};

/**
 * A notice row (isNoticeRow): the fixed line and what the scheme prints
 * instead, laid on the page under a hairline with a small label, as a notice
 * is. No box and no checkbox: it adds no marks and the card completes without
 * it. It used to be a checkbox row with a "0m" chip that a student could tick.
 */
const SchemeNotice: React.FC<{ row: MarkRow }> = ({ row }) => (
  <section aria-label="Scheme notice" data-testid="mark-bank-scheme-notice"
    style={{ margin: '12px 0 8px', padding: '10px 0 0', borderTop: `1px solid ${HAIRLINE_2}` }}>
    <span style={{ font: `700 9.5px/1.5 ${SANS}`, letterSpacing: '.12em', textTransform: 'uppercase', color: LABEL }}>
      Scheme notice · no marks added here
    </span>
    <p style={{ margin: '4px 0 0', font: `600 13px/1.45 ${SANS}`, color: INK }}>{UNPRINTED_ANSWER}</p>
    {row.contextNote ? (
      <p style={{ margin: '4px 0 0', font: `400 12px/1.5 ${SANS}`, color: MUTED, whiteSpace: printedLines(row.contextNote) }}>
        {row.contextNote}
      </p>
    ) : null}
  </section>
);

/* ---------------------------------------------------------- PCLM rubric ---- */

const PclmRubricPanel: React.FC<{
  card: SecRubricCard & { rubric: PclmRubric };
  scores: PclmScores;
  requirementChecks: Record<number, boolean>;
  onScore: (id: PclmScoreId, marks: number) => void;
  onRequirement: (index: number) => void;
}> = ({ card, scores, requirementChecks, onScore, onRequirement }) => {
  const { rubric } = card;
  const assessment = rubric.assessment;
  const total = pclmMarks(card, scores);
  const purpose = scores.purpose;

  const scoreButton = (
    id: PclmScoreId, marks: number, disabled = false,
  ) => {
    const selected = scores[id] === marks;
    return (
      <button
        key={`${id}-${marks}`}
        type="button"
        className="mb-mark-btn"
        aria-pressed={selected}
        disabled={disabled}
        onClick={() => onScore(id, marks)}
      >
        {selected && <MarkTick />}{marks}
      </button>
    );
  };

  return (
    <div>
      {rubric.unprintedAnswer && (
        // A task the scheme sets out no block for (deferred schemes): the fixed line, then the
        // general criteria and grid it is marked on. Even neutral border, no accent.
        <div className="mb-scheme-unprinted">
          <p>{UNPRINTED_ANSWER}</p>
          <p className="mb-scheme-sub">{rubric.unprintedAnswer.citation}</p>
        </div>
      )}
      <div style={{ margin: '0 0 16px', padding: '0 0 15px', borderBottom: `1px solid ${HAIRLINE_2}` }}>
        <span className="mb-scheme-label">
          Task check · no marks added here
        </span>
        <p className="mb-scheme-title">
          Did your answer do what was asked?
        </p>
        <div style={{ display: 'grid', gap: 7 }}>
          {rubric.taskRequirements.map((requirement, index) => {
            const checked = !!requirementChecks[index];
            return (
              <button
                key={requirement}
                type="button"
                className="ui-choice mb-claim-row"
                data-claimed={checked}
                aria-pressed={checked}
                onClick={() => onRequirement(index)}
              >
                <SelectionMark on={checked} shape="square" />
                <span className="mb-claim-text"><span>{requirement}</span></span>
              </button>
            );
          })}
        </div>
      </div>

      <div style={{ marginBottom: 16 }}>
        <span className="mb-scheme-label">
          SEC grade grid
        </span>
        <p className="mb-scheme-title">
          Place the response on the real PCLM scale.
        </p>
        <p className="mb-scheme-sub">
          This is an honest self-assessment, not an automatic examiner mark.
          {assessment.mode !== 'composite' && assessment.printedGrid && (
            <> The grid and cap rule are the ones the {assessment.printedGrid.sitting.split('-')[0]} scheme
            printed (marking scheme {assessment.printedGrid.schemePages.length > 1 ? 'pp.' : 'p.'}
            {assessment.printedGrid.schemePages
              .map((page, index, pages) => (index === 0 ? '' : page === pages[index - 1] + 1 ? '–' : ', ') + page)
              .join('')}).</>
          )}
        </p>

        {assessment.mode === 'combined' ? (
          <>
            <div className="mb-scheme-bands">
              {assessment.bands.map(band => (
                <div key={band.grade} className="mb-scheme-band">
                  <strong>{band.grade}</strong>
                  <div className="mb-mark-buttons">
                    {band.marks.map(mark => scoreButton('combined', mark))}
                  </div>
                </div>
              ))}
            </div>
            <div className="mb-scheme-aside">
              <strong>
                The combined judgement considers
              </strong>
              <ul>
                {assessment.criteria.map(criterion => <li key={criterion}>{criterion}</li>)}
              </ul>
            </div>
          </>
        ) : assessment.mode === 'composite' ? (
          <div className="mb-scheme-groups">
            {assessment.components.map(component => {
              if (component.mode === 'combined') {
                const scoreId = componentCombinedId(component.id);
                return (
                  <section key={component.id} className="mb-scheme-group">
                    <div className="mb-scheme-group-head">
                      <strong className="mb-scheme-group-name">
                        {component.label}
                      </strong>
                      <span className="mb-claim-count">/ {component.totalMarks}</span>
                    </div>
                    <p className="mb-scheme-sub">
                      This part receives its own combined PCLM mark.
                    </p>
                    <div className="mb-scheme-bands">
                      {component.bands.map(band => (
                        <div key={band.grade} className="mb-scheme-band">
                          <strong>{band.grade}</strong>
                          <div className="mb-mark-buttons">
                            {band.marks.map(mark => scoreButton(scoreId, mark))}
                          </div>
                        </div>
                      ))}
                    </div>
                  </section>
                );
              }

              const purposeId = componentCriterionId(component.id, 'purpose');
              const componentPurpose = scores[purposeId];
              return (
                <section key={component.id} className="mb-scheme-group">
                  <div className="mb-scheme-group-head">
                    <strong className="mb-scheme-group-name">
                      {component.label}
                    </strong>
                    <span className="mb-claim-count">/ {component.totalMarks}</span>
                  </div>
                  <p className="mb-scheme-sub">
                    This part receives separate Purpose, Coherence, Language and Mechanics marks.
                  </p>
                  <div className="mb-scheme-sub-groups">
                    {component.criteria.map(criterion => {
                      const scoreId = componentCriterionId(component.id, criterion.id);
                      const control = pclmCriterionControl(
                        pclmCapRule(component), criterion.id, componentPurpose,
                        scores[componentCriterionId(component.id, 'coherence')],
                      );
                      return (
                        <div key={criterion.id} className="mb-scheme-sub-group">
                          <div className="mb-scheme-group-head">
                            <strong className="mb-scheme-group-name">
                              {criterion.label}
                            </strong>
                            <span className="mb-claim-count">/ {criterion.maxMarks}</span>
                          </div>
                          <ul className="mb-scheme-notes">
                            {criterion.guidance.map(note => <li key={note}>{note}</li>)}
                          </ul>
                          {(control.waiting ?? control.note) && (
                            <p className="mb-scheme-sub">
                              {control.waiting ?? control.note}
                            </p>
                          )}
                          <div className="mb-mark-buttons">
                            {criterion.permittedMarks.map(mark => scoreButton(
                              scoreId,
                              mark,
                              control.waiting !== null
                                || (control.maxSelectable !== undefined && mark > control.maxSelectable),
                            ))}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </section>
              );
            })}
            {(() => {
              const combined = assessment.components.find(component => component.mode === 'combined');
              if (!combined || combined.mode !== 'combined') return null;
              return (
                <div className="mb-scheme-aside">
                  <strong>
                    Each short combined part considers
                  </strong>
                  <ul>
                    {combined.criteria.map(criterion => <li key={criterion}>{criterion}</li>)}
                  </ul>
                </div>
              );
            })()}
          </div>
        ) : (
          <div className="mb-scheme-groups">
            {assessment.criteria.map(criterion => {
              const control = pclmCriterionControl(pclmCapRule(assessment), criterion.id, purpose, scores.coherence);
              return (
                <section key={criterion.id} className="mb-scheme-group">
                  <div className="mb-scheme-group-head">
                    <strong className="mb-scheme-group-name">
                      {criterion.label}
                    </strong>
                    <span className="mb-claim-count">/ {criterion.maxMarks}</span>
                  </div>
                  <ul className="mb-scheme-notes">
                    {criterion.guidance.map(note => <li key={note}>{note}</li>)}
                  </ul>
                  {(control.waiting ?? control.note) && (
                    <p className="mb-scheme-sub">
                      {control.waiting ?? control.note}
                    </p>
                  )}
                  <div className="mb-mark-buttons">
                    {criterion.permittedMarks.map(mark => scoreButton(
                      criterion.id,
                      mark,
                      control.waiting !== null
                        || (control.maxSelectable !== undefined && mark > control.maxSelectable),
                    ))}
                  </div>
                </section>
              );
            })}
          </div>
        )}

        <div className="mb-scheme-total">
          <span>Your placement</span>
          <strong>
            {total} / {card.totalMarks}
          </strong>
        </div>
      </div>

      <aside className="mb-scheme-aside">
        <strong>
          Possible directions — never a checklist
        </strong>
        <p>
          {rubric.indicativeMaterialNote}
        </p>
        {rubric.indicativeMaterial?.length ? (
          <ul>
            {rubric.indicativeMaterial.map(item => <li key={item}>{item}</li>)}
          </ul>
        ) : (
          <p>
            The published scheme prescribes no set content for this response.
          </p>
        )}
      </aside>
    </div>
  );
};

/* --------------------------------------------------------- Irish rubric ---- */

const IrishRubricPanel: React.FC<{
  card: SecRubricCard & { rubric: Extract<SecRubricCard['rubric'], { system: 'irish' }> };
  scores: RubricScores;
  requirementChecks: Record<number, boolean>;
  onScore: (id: RubricScoreId, marks: number) => void;
  onRequirement: (index: number) => void;
}> = ({ card, scores, requirementChecks, onScore, onRequirement }) => {
  const { rubric } = card;
  const total = irishMarks(card, scores);

  const guidanceLabel = (criterion: IrishCriterion) => {
    if (criterion.tariffOnly) return 'Tariff';
    if (criterion.guidanceKind === 'exact') return 'Official answers and tariff';
    if (criterion.guidanceKind === 'quality') return 'Published quality description';
    return 'Possible directions — not a checklist';
  };
  // A listening sheet namespaces each card's criteria ("<card>/<criterion>") and labels them "<extract> · <box>":
  // one run per extract, so the 2026 one-question cards of an announcement share its chip too.
  const chipRun = (criterion: IrishCriterion) => (criterion.id.includes('/')
    ? criterion.label.split(/\s+·\s+/).slice(0, -1).join(' · ') : '');

  const scoreControl = (criterion: IrishCriterion) => {
    const id = irishScoreId(criterion.id);
    const selected = scores[id] ?? 0;
    const prefix = criterion.kind === 'deduction' ? '−' : '';

    if (criterion.permittedMarks.length <= 11) {
      return (
        <div className="mb-mark-buttons">
          {criterion.permittedMarks.map(mark => {
            const active = scores[id] === mark;
            return (
              <button
                key={mark}
                type="button"
                aria-pressed={active}
                aria-label={`Set ${criterion.label} to ${mark} marks`}
                onClick={() => onScore(id, mark)}
                className="mb-mark-btn"
              >
                {active && <MarkTick />}{prefix}{mark}
              </button>
            );
          })}
        </div>
      );
    }

    const anchors = [...new Set([0, .25, .5, .75, 1]
      .map(ratio => Math.round(criterion.maxMarks * ratio)))]
      .filter(mark => criterion.permittedMarks.includes(mark));
    return (
      <div>
        <div className="mb-mark-readout">
          <span>
            {criterion.kind === 'deduction' ? 'Deduction selected' : 'Mark selected'}
          </span>
          <strong>
            {prefix}{selected}
          </strong>
        </div>
        <input
          type="range"
          min={0}
          max={criterion.maxMarks}
          step={1}
          value={selected}
          aria-label={`${criterion.label} mark`}
          onChange={event => onScore(id, Number(event.currentTarget.value))}
          className="mb-mark-range"
        />
        <div className="mb-mark-ends">
          {anchors.map(mark => (
            <button
              key={mark}
              type="button"
              onClick={() => onScore(id, mark)}
              aria-label={`Set ${criterion.label} to ${mark} marks`}
            >
              {prefix}{mark}
            </button>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div>
      <div style={{ margin: '0 0 16px', padding: '0 0 15px', borderBottom: `1px solid ${HAIRLINE_2}` }}>
        <span className="mb-scheme-label">
          Task check · no marks added here
        </span>
        <p className="mb-scheme-title">
          Ar fhreagair tú an cheist a cuireadh?
        </p>
        <div style={{ display: 'grid', gap: 7 }}>
          {rubric.taskRequirements.map((requirement, index) => {
            const checked = !!requirementChecks[index];
            return (
              <button
                key={requirement}
                type="button"
                className="ui-choice mb-claim-row"
                data-claimed={checked}
                aria-pressed={checked}
                onClick={() => onRequirement(index)}
              >
                <SelectionMark on={checked} shape="square" />
                <span className="mb-claim-text"><span>{requirement}</span></span>
              </button>
            );
          })}
        </div>
      </div>

      <div>
        <span className="mb-scheme-label">
          Scéim mharcála an CSS
        </span>
        <p className="mb-scheme-title">
          Place your answer on the published Irish scale.
        </p>
        <p className="mb-scheme-sub">
          Award Eolas/Ábhar and Gaeilge separately where the SEC does; a deduction is never shown as an award.
        </p>

        <div className="mb-scheme-groups">
          {rubric.criteria.map((criterion, index) => (
            <section key={criterion.id} className="mb-scheme-group">
              <div className="mb-scheme-group-head">
                <strong className="mb-scheme-group-name">
                  {criterion.label}
                </strong>
                <span className="mb-claim-count">
                  {criterion.kind === 'deduction' ? '0 to −' : '/ '}{criterion.maxMarks}
                </span>
              </div>
              {/* One chip per run: an announcement's question boxes share one "Official answers" label. */}
              {(index === 0 || guidanceLabel(rubric.criteria[index - 1]) !== guidanceLabel(criterion)
                || chipRun(rubric.criteria[index - 1]) !== chipRun(criterion)) && (
                <span className="mb-claim-tag">
                  {guidanceLabel(criterion)}
                </span>
              )}
              {criterion.allocation ? (
                <div>
                  <IrishAllocationPanel
                    criterionId={criterion.id}
                    allocation={criterion.allocation}
                    scores={scores}
                    onScore={(id, marks) => onScore(id as RubricScoreId, marks)}
                  />
                </div>
              ) : (
                <>
                  {criterion.guidance.length > 0 && (
                    <ul className="mb-scheme-notes">
                      {criterion.guidance.map((note, index) => <li key={`${criterion.id}-${index}`}>{note}</li>)}
                    </ul>
                  )}
                  {scoreControl(criterion)}
                </>
              )}
            </section>
          ))}
        </div>

        <div className="mb-scheme-total">
          <span>Your placement</span>
          <strong>
            {total} / {card.totalMarks}
          </strong>
        </div>
      </div>

      <aside className="mb-scheme-aside">
        <strong>
          How to use this guide
        </strong>
        <p>
          {rubric.markingGuideNote}
        </p>
      </aside>
    </div>
  );
};

/* ----------------------------------------------------- Geography rubric ---- */

const GeographyRubricPanel: React.FC<{
  card: SecRubricCard & { rubric: GeographyRubric };
  scores: RubricScores;
  requirementChecks: Record<number, boolean>;
  onScore: (id: RubricScoreId, marks: number) => void;
  onRequirement: (index: number) => void;
}> = ({ card, scores, requirementChecks, onScore, onRequirement }) => {
  const { rubric } = card;
  if (rubric.unprintedAnswer) {
    return (
      <section className="mb-scheme-aside" aria-label="SEC Geography marking scheme">
        <span className="mb-scheme-label">SEC Geography marking scheme · {card.totalMarks} marks</span>
        {rubric.taskRequirements.map(route => <p key={route}>{route}</p>)}
        <p>{UNPRINTED_ANSWER}</p>
        <p className="mb-scheme-sub">{rubric.unprintedAnswer.citation}</p>
      </section>
    );
  }
  const total = geographyMarks(card, scores);
  const structured = rubric.criteria.some(criterion => criterion.allocation);

  const scoreControl = (criterion: GeographyCriterion) => {
    const id = geographyScoreId(criterion.id);
    const selected = scores[id] ?? 0;
    if (criterion.permittedMarks.length <= 11) {
      return (
        <div className="mb-mark-buttons">
          {criterion.permittedMarks.map(mark => {
            const active = selected === mark;
            return (
              <button
                key={mark}
                type="button"
                aria-pressed={active}
                aria-label={`Set ${criterion.label} to ${mark} marks`}
                onClick={() => onScore(id, mark)}
                className="mb-mark-btn"
              >
                {active && <MarkTick />}{mark}
              </button>
            );
          })}
        </div>
      );
    }
    // A criterion priced in whole SRPs moves in SRP steps, never to a mark
    // the scheme cannot award.
    const marks = criterion.permittedMarks;
    const step = marks.length > 1 && marks.every((mark, index) =>
      index === 0 || mark - marks[index - 1] === marks[1] - marks[0])
      ? marks[1] - marks[0]
      : 1;
    return (
      <div>
        <div className="mb-mark-readout">
          <span>Mark selected</span>
          <strong>
            {selected}
          </strong>
        </div>
        <input
          type="range"
          min={0}
          max={criterion.maxMarks}
          step={step}
          value={selected}
          aria-label={`${criterion.label} mark`}
          onChange={event => onScore(id, Number(event.currentTarget.value))}
          className="mb-mark-range"
        />
        <div className="mb-mark-ends">
          <span>0</span><span>{criterion.maxMarks}</span>
        </div>
      </div>
    );
  };

  return (
    <div>
      {rubric.taskRequirements.length > 0 && (
        <div style={{ margin: '0 0 16px', padding: '0 0 15px', borderBottom: `1px solid ${HAIRLINE_2}` }}>
          <span className="mb-scheme-label">
            Selected route · no marks added here
          </span>
          <div style={{ display: 'grid', gap: 7, marginTop: 8 }}>
            {rubric.taskRequirements.map((requirement, index) => {
              const checked = !!requirementChecks[index];
              return (
                <button
                  key={`${index}-${requirement}`}
                  type="button"
                  className="ui-choice mb-claim-row"
                  data-claimed={checked}
                  aria-pressed={checked}
                  onClick={() => onRequirement(index)}
                >
                  <SelectionMark on={checked} shape="square" />
                  <span className="mb-claim-text"><span>{requirement}</span></span>
                </button>
              );
            })}
          </div>
        </div>
      )}

      <span className="mb-scheme-label">
        SEC Geography marking scheme
      </span>
      <p className="mb-scheme-title">
        {structured ? 'Claim each answer you had, as the scheme prices it.' : 'Place your response on the published allocation.'}
      </p>
      <p className="mb-scheme-sub">
        {rubric.srpMarks
          ? `One Significant Relevant Point is worth ${rubric.srpMarks} marks on this paper. It must emerge as valid information in a coherent answer.`
          : 'Use the exact answers and allocations below; award alternatives where the published scheme permits them.'}
      </p>

      <div className="mb-scheme-groups">
        {rubric.criteria.map(criterion => (
          <section key={criterion.id} className="mb-scheme-group">
            <div className="mb-scheme-group-head">
              <strong className="mb-scheme-group-name">{criterion.label}</strong>
              <span className="mb-claim-tag" style={{ flex: 'none' }}>
                {criterion.guidanceKind === 'srp' ? 'SRP allocation' : 'Exact allocation'} · / {criterion.maxMarks}
              </span>
            </div>
            {criterion.allocation ? (
              <div>
                {criterion.allocation.choice ? (
                  <GeographyChoicePanel
                    criterion={criterion as React.ComponentProps<typeof GeographyChoicePanel>['criterion']}
                    scores={scores}
                    onScore={onScore}
                  />
                ) : (
                  <GeographyAllocationPanel
                    criterion={criterion as GeographyCriterion & { allocation: NonNullable<GeographyCriterion['allocation']> }}
                    scores={scores}
                    onScore={onScore}
                  />
                )}
              </div>
            ) : (
              <>
                <div className="mb-scheme-notes mb-scheme-notes--lines">
                  {criterion.guidance.map((note, index) => (
                    <p key={`${criterion.id}-${index}`}>
                      {note}
                    </p>
                  ))}
                </div>
                {scoreControl(criterion)}
              </>
            )}
          </section>
        ))}
      </div>

      {rubric.directions && rubric.directions.length > 0 && (
        <section className="mb-scheme-aside">
          <span className="mb-scheme-label">
            Examiner directions
          </span>
          <ul>
            {rubric.directions.map((direction, index) => (
              <li key={`direction-${index}`}>
                {direction.replace(/^•\s*/, '')}
              </li>
            ))}
          </ul>
        </section>
      )}

      <div className="mb-scheme-total">
        <span>Your placement</span>
        <strong>
          {total} / {card.totalMarks}
        </strong>
      </div>

      <aside className="mb-scheme-aside">
        <strong>
          How to use this guide
        </strong>
        <p>
          {rubric.markingGuideNote}
        </p>
      </aside>
    </div>
  );
};

const RubricPanel: React.FC<{
  card: SecRubricCard;
  scores: RubricScores;
  requirementChecks: Record<number, boolean>;
  onScore: (id: RubricScoreId, marks: number) => void;
  onRequirement: (index: number) => void;
}> = props => {
  if (props.card.rubric.system === 'politics') {
    return <PoliticsRubricPanel {...props} card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'politics' }>;
    }} />;
  }
  if (props.card.rubric.system === 'religious-education') {
    return <ReligiousEducationRubricPanel card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'religious-education' }>;
    }} scores={props.scores} onScore={props.onScore} />;
  }
  if (props.card.rubric.system === 'physical-education') {
    return <PhysicalEducationRubricPanel {...props} card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'physical-education' }>;
    }} />;
  }
  if (props.card.rubric.system === 'applied-mathematics') {
    return <AppliedMathematicsRubricPanel {...props} card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'applied-mathematics' }>;
    }} />;
  }
  if (props.card.rubric.system === 'accounting') {
    return <AccountingAssessment card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'accounting' }>;
    }} score={props.scores[accountingScoreId] ?? 0}
      onScore={marks => props.onScore(accountingScoreId, marks)}
      scores={props.scores} onClaim={(id, value) => props.onScore(id, value)} />;
  }
  if (props.card.rubric.system === 'business') {
    return <BusinessRubricPanel card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'business' }>;
    }} scores={props.scores} onScore={props.onScore} />;
  }
  if (props.card.rubric.system === 'language-writing' || props.card.rubric.system === 'language-points') {
    return <LanguageRubricPanel {...props} card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'language-writing' | 'language-points' }>;
    }} />;
  }
  if (props.card.rubric.system === 'french') {
    return <FrenchRubricPanel {...props} card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'french' }>;
    }} />;
  }
  if (props.card.rubric.system === 'irish') {
    return <IrishRubricPanel {...props} card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'irish' }>;
    }} />;
  }
  if (props.card.rubric.system === 'art') {
    return <ArtRubricPanel {...props} card={props.card as SecRubricCard & {
      rubric: ArtRubric;
    }} />;
  }
  if (props.card.rubric.system === 'geography') {
    return <GeographyRubricPanel {...props} card={props.card as SecRubricCard & {
      rubric: GeographyRubric;
    }} />;
  }
  if (props.card.rubric.system === 'history-essay') {
    return <HistoryEssayPanel card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'history-essay' }>;
    }} scores={props.scores} onScore={props.onScore} />;
  }
  if (props.card.rubric.system === 'translation') {
    return <TranslationPanel card={props.card as SecRubricCard & {
      rubric: Extract<SecRubricCard['rubric'], { system: 'translation' }>;
    }} scores={props.scores} onScore={props.onScore} />;
  }
  return (
    <PclmRubricPanel
      {...props}
      card={props.card as SecRubricCard & { rubric: PclmRubric }}
      scores={props.scores as PclmScores}
      onScore={(id, marks) => props.onScore(id, marks)}
    />
  );
};

/* ------------------------------------------------------------ label key ----- */

/**
 * What the letters on the diagram mean — for the ones this question does NOT ask
 * about.
 *
 * It used to print every letter, which on a labelling card meant the answer
 * appeared twice: "A — Oesophagus" as a marking point the student is asked to
 * self-mark, and then "A — Oesophagus" again in the panel directly beneath it.
 * The panel gave away the rows it sat under. It earns its place only where the
 * diagram carries letters the question leaves alone, and renders nothing when it
 * has nothing to add.
 */
const LabelKeyPanel: React.FC<{ keys: LabelKey[] }> = ({ keys }) => {
  const extra = keys.filter(k => !k.askedInThisQuestion);
  if (!extra.length) return null;
  return (
  <div className="mb-scheme-aside mb-label-key">
    <span className="mb-scheme-label">
      Also on the diagram
    </span>
    <div className="mb-label-key-list">
      {extra.map(k => (
        <span key={k.letter}>
          <strong>{k.letter}</strong> — {k.meaning}
        </span>
      ))}
    </div>
  </div>
  );
};


/**
 * Which emphasis the command clause carries.
 *
 * 'rule' is a weighted underline in the brand orange, sitting clear of the
 * descenders. 'marker' is a highlighter sweep that fills only the lower part of
 * the line.
 *
 * The rule is the default, and the deciding factor was the wrap. A fill has an
 * area, and the moment a clause runs onto a second line those two areas stack
 * into a block — the slab this whole file is written to avoid — so the marker
 * only ever looks right on clauses that happen to fit one line, and no clause
 * splitter can promise that at every viewport width. A rule has no area: two
 * lines of it read as two underlines, which is what an underline is supposed to
 * look like. It degrades instead of breaking.
 *
 * Orange, not yellow. The accent means "this is the instruction, this is what
 * you are being asked to do", which is exactly the job here — and it can never
 * be misread as "correct", because it is printed on the question, before the
 * student has seen a marking scheme or claimed a single mark.
 */
export type Emphasis = 'marker' | 'rule';
export const EMPHASIS: Emphasis = 'rule';

/** Warm yellow. Behind black serif it keeps contrast where orange muddies it. */
const MARKER = 'rgba(247, 201, 72, 0.55)';

const MARKER_STYLE: React.CSSProperties = {
  // An inset shadow rather than a gradient: 0.4em of ink laid along the bottom
  // of the line box, so the sweep sits under the x-height instead of boxing the
  // whole line. A gradient would do the same job, but this file is guarded
  // against gradients — a rule worth keeping, since the one place a gradient is
  // defensible is not worth the exception that lets the next one in.
  boxShadow: `inset 0 -0.4em 0 ${MARKER}`,
  // The 0.1em bleed past each end is what stops it reading as a rectangle, and
  // `clone` gives a wrapped clause a sweep per line rather than one long band.
  padding: '0 0.1em',
  boxDecorationBreak: 'clone',
  WebkitBoxDecorationBreak: 'clone',
};

const RULE_STYLE: React.CSSProperties = {
  // text-decoration, not a background gradient. A gradient on an inline box is
  // painted ONCE across all of its line fragments, so the earlier gradient rule
  // underlined a wrapped clause's first line and left the second bare. The
  // decoration is drawn per line by the text engine, at a position the font
  // itself declares — which is also why it stays right at any size.
  textDecorationLine: 'underline',
  textDecorationColor: ACCENT,
  // Heavy enough to read as drawn rather than as a hyperlink, light enough that
  // it never competes with the 20px serif above it.
  textDecorationThickness: '2.5px',
  // Below the descenders, and NOT skipping ink around them: a rule with notches
  // cut out of it for every g and y reads as an artefact. 0.28em is measured,
  // not guessed — at 0.18em the rule grazed the tails of Source Serif's g, p and
  // y, and by 0.32em it had come loose from the words it belongs to.
  textUnderlineOffset: '0.28em',
  textDecorationSkipInk: 'none',
};

/**
 * The command clause, emphasised. Everything around it — the method and the
 * scope — stays plain, which is what keeps the mark sleek on a question that
 * runs to two or three lines.
 */
const Clause: React.FC<{ text: string }> = ({ text }) => (
  <>
    {/* One mark, or one per alternative of an either/or choice (questionEmphasis). */}
    {emphasisSegments(text).map((segment, i) => (segment.marked
      ? <span key={i} style={EMPHASIS === 'rule' ? RULE_STYLE : MARKER_STYLE}>{segment.text}</span>
      : <React.Fragment key={i}>{segment.text}</React.Fragment>))}
  </>
);

const PartLabel: React.FC<{ children: React.ReactNode; nested?: boolean }> = ({ children, nested = false }) => (
  <span style={{
    minWidth: 0,
    font: `500 ${nested ? 14.5 : 15}px/1.95 ${MONO}`,
    color: MUTED,
    // "(iii)" is a little wider than its column: it stays whole, whatever the question text does.
    whiteSpace: 'nowrap',
    overflowWrap: 'normal',
  }}>
    {children}
  </span>
);

/**
 * The question, set the way the paper sets it.
 *
 * SEC papers hang their part labels — (i), (ii), (a) — in the left margin so the
 * prose of each part starts on a common line, and a student's eye can find "(ii)"
 * without reading. Run inline, as a single paragraph, the labels disappear into
 * the sentence and a two-part question reads as one long instruction.
 *
 * This splits on labels only where the paper actually printed them (see
 * ./questionParts); a question with no parts renders as one block, unchanged.
 */
const QuestionText: React.FC<{ text: string }> = ({ text }) => {
  const parts = questionParts(text);
  // No label at the head means no hanging: one block, as before.
  if (!parts) {
    return (
      <p
        data-testid="mark-bank-question-text"
        /* The paragraph takes its direction from its own first strong
           character. Arabic is the bank's first right-to-left subject and the
           browser already lays its WORDS out correctly inside a left-to-right
           block — what it cannot do is put the block's punctuation and its
           alignment on the right, so an Arabic question rendered "ltr" ends
           with its full stop on the wrong side. "auto" resolves to ltr for
           every Latin card in the bank, so nothing else moves. */
        dir="auto"
        style={{
          margin: '9px 0 0',
          font: `500 20px/1.5 ${SERIF}`,
          color: INK,
          // SEC papers use line breaks to separate compulsory parts, bullet
          // points and the standalone "and" in legacy Art questions. Keeping
          // those breaks makes the task scan like the paper instead of turning
          // it into one dense paragraph; ordinary wrapping still behaves as
          // normal because `pre-line` collapses runs of spaces.
          whiteSpace: 'pre-line',
          // A printed answer line ("________") can be wider than a phone.
          overflowWrap: 'anywhere',
        }}
      >
        <Clause text={text} />
      </p>
    );
  }
  return (
    <div data-testid="mark-bank-question-text" style={{ margin: '9px 0 0', overflowWrap: 'anywhere' }}>
      {parts.map((part, partIndex) => (
        <div
          key={`${part.label}-${partIndex}`}
          data-question-depth="0"
          style={{
            display: 'grid', gridTemplateColumns: '34px minmax(0, 1fr)',
            columnGap: 12, margin: '0 0 10px', minWidth: 0,
            font: `500 20px/1.5 ${SERIF}`, color: INK,
          }}
        >
          <PartLabel>{part.label}</PartLabel>
          <div style={{ minWidth: 0 }}>
            {part.body && <div dir="auto" style={{ whiteSpace: 'pre-line' }}><Clause text={part.body} /></div>}
            {part.children.length > 0 && (
              <div style={{ marginTop: part.body ? 8 : 0 }}>
                {part.children.map((child, childIndex) => (
                  <div
                    key={`${child.label}-${childIndex}`}
                    data-question-depth="1"
                    style={{
                      display: 'grid', gridTemplateColumns: '30px minmax(0, 1fr)',
                      columnGap: 10, margin: '0 0 8px', minWidth: 0,
                    }}
                  >
                    <PartLabel nested>{child.label}</PartLabel>
                    <div dir="auto" style={{ minWidth: 0, whiteSpace: 'pre-line' }}><Clause text={child.body} /></div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export interface ListeningPrompt {
  /** The printed address, flattened for scanning: `1`, `1(a)`, `1(b)`. */
  label: string;
  text: string;
}

export interface ListeningPromptGroup {
  /** Conversation papers repeat 1 and 2 under these two real headings. */
  label?: string;
  /** Printed instruction which applies to the whole prompt set. */
  instruction?: string;
  prompts: ListeningPrompt[];
}

const listeningNumberedPrompts = (body: string): ListeningPromptGroup => {
  const matches = [...body.matchAll(/(^|\s)(\d+)\.\s+/g)];
  if (matches.length > 0) {
    const prompts = matches.flatMap((match, index) => {
      const number = match[2];
      const text = body.slice(
        (match.index ?? 0) + match[0].length,
        matches[index + 1]?.index ?? body.length,
      ).trim();
      const parts = [...text.matchAll(/(^|\s)\(([a-h])\)\s+/gi)];
      // A bracketed letter elsewhere in prose is not a part. On SEC listening
      // papers a real lettered split begins the numbered item.
      if (!parts.length || (parts[0].index ?? 0) !== 0) {
        return [{ label: number, text }];
      }
      return parts.map((part, partIndex) => ({
        label: `${number}(${part[2].toLowerCase()})`,
        text: text.slice(
          (part.index ?? 0) + part[0].length,
          parts[partIndex + 1]?.index ?? text.length,
        ).trim(),
      }));
    });
    return { prompts };
  }

  // 2021 OL Fógra a hAon is a four-row grid rather than a numbered list.
  // Keep its printed instruction once, then give every requested field a real
  // row so none disappears inside a paragraph.
  const withInstruction = body.match(
    /^(.+?\.)\s+((?:Cén|Cé|Cad|Cá|Cár|Cathain|Conas)\b[\s\S]*)$/i,
  );
  const instruction = withInstruction?.[1].trim();
  const questionBlock = (withInstruction?.[2] ?? body).trim();
  // Each printed field ends at its "?", or at a "." where the paper prints a statement (2020 OL "Scríobh síos lá
  // amháin … gach seachtain."), before the next field's capital.
  const questions = questionBlock.split(/(?<=[?.])\s+(?=[A-ZÁÉÍÓÚ])/).map(question => question.trim()).filter(Boolean);
  return {
    instruction,
    prompts: (questions.length > 0 ? questions : [questionBlock]).map((text, index) => ({
      label: String(index + 1), text,
    })),
  };
};

/**
 * Turn one listening extract into the compact question sheet that sits under
 * its player. This changes presentation, never card boundaries: a student hears
 * the extract once with every prompt in view, then self-marks the extract as the
 * one published exercise it is.
 */
export const listeningQuestionGroups = (questionText: string): ListeningPromptGroup[] => {
  const text = questionText
    .replace(/\s+Cuid\s+I\s+An\s+Chluastuiscint\s+\d+\s+marc(?:anna)?\s*$/i, '')
    .trim();
  const headings = [...text.matchAll(/(^|\s)(An Chéad Mhír|An Dara Mír)\s+/gi)];
  if (headings.length === 0) return [listeningNumberedPrompts(text)];
  return headings.map((heading, index) => ({
    ...listeningNumberedPrompts(text.slice(
      (heading.index ?? 0) + heading[0].length,
      headings[index + 1]?.index ?? text.length,
    ).trim()),
    label: heading[2],
  }));
};

interface ListeningQuestionCard {
  id: string;
  questionText: string;
  audioMaterial: CardAudioMaterial;
}

const ListeningQuestionSet: React.FC<{ cards: ListeningQuestionCard[] }> = ({ cards }) => {
  const promptCount = cards.reduce((total, card) => total + listeningQuestionGroups(
    card.questionText,
  ).reduce((subtotal, group) => subtotal + group.prompts.length, 0), 0);

  return (
    <section
      aria-label="Questions for this listening recording"
      data-testid="mark-bank-listening-questions"
      style={{ marginTop: 16, paddingTop: 14, borderTop: `1px solid ${HAIRLINE_2}` }}
    >
      <header style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', gap: 12 }}>
        <div>
          <span style={{
            display: 'block', font: `700 9.5px/1.4 ${SANS}`, letterSpacing: '.11em',
            textTransform: 'uppercase', color: LABEL,
          }}>
            One recording · all questions in view
          </span>
          <h2 style={{ margin: '3px 0 0', font: `600 18px/1.3 ${SERIF}`, color: INK }}>
            Questions for this recording
          </h2>
        </div>
        <span style={{
          flex: '0 0 auto', font: `700 10px/1 ${MONO}`, color: MUTED,
          fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap',
        }}>
          {promptCount} {promptCount === 1 ? 'prompt' : 'prompts'}
        </span>
      </header>

      <div style={{ marginTop: 11 }}>
        {cards.map((card, cardIndex) => {
          const groups = listeningQuestionGroups(card.questionText);
          const sectionLabel = card.audioMaterial.label
            .replace(/^Cuid\s+[ABC]\s*·\s*/i, '')
            .trim();
          return (
            <section
              key={card.id}
              data-listening-section={sectionLabel}
              aria-label={sectionLabel}
              style={{
                marginTop: cardIndex === 0 ? 0 : 16,
                paddingTop: cardIndex === 0 ? 0 : 14,
                borderTop: cardIndex === 0 ? 'none' : `1.5px solid ${MUTED_BORDER}`,
              }}
            >
              {(cards.length > 1 || groups.some(group => group.label)) && (
                <h3 style={{
                  margin: '0 0 7px', font: `750 10px/1.4 ${SANS}`,
                  letterSpacing: '.1em', textTransform: 'uppercase', color: INK_2,
                }}>
                  {sectionLabel}
                </h3>
              )}
              {groups.map((group, groupIndex) => (
                <div
                  key={`${group.label ?? 'questions'}-${groupIndex}`}
                  style={{
                    marginTop: groupIndex === 0 ? 0 : 12,
                    paddingTop: groupIndex === 0 ? 0 : 11,
                    borderTop: groupIndex === 0 ? 'none' : `1px solid ${HAIRLINE_2}`,
                  }}
                >
                  {group.label && (
                    <h4 style={{
                      margin: '0 0 6px', font: `700 9.5px/1.4 ${SANS}`,
                      letterSpacing: '.08em', textTransform: 'uppercase', color: LABEL,
                    }}>
                      {group.label}
                    </h4>
                  )}
                  {group.instruction && (
                    <p style={{ margin: '0 0 8px', font: `500 12px/1.5 ${SANS}`, color: MUTED }}>
                      {group.instruction}
                    </p>
                  )}
                  <div>
                    {group.prompts.map((prompt, promptIndex) => (
                      <div
                        key={`${prompt.label}-${promptIndex}`}
                        data-listening-prompt={prompt.label}
                        style={{
                          display: 'grid', gridTemplateColumns: '42px minmax(0, 1fr)',
                          gap: 9, alignItems: 'start', minWidth: 0,
                          padding: promptIndex === 0 ? '7px 0 9px' : '10px 0 9px',
                          borderTop: promptIndex === 0 ? 'none' : `1px solid ${HAIRLINE_2}`,
                        }}
                      >
                        <span style={{
                          display: 'block', paddingTop: 2, font: `650 11px/1.5 ${MONO}`,
                          color: LABEL, fontVariantNumeric: 'tabular-nums',
                        }}>
                          {prompt.label}
                        </span>
                        <div style={{ minWidth: 0, font: `500 16.5px/1.48 ${SERIF}`, color: INK }}>
                          <Clause text={listeningPromptParts(prompt.text).question} />
                          <ListeningPromptOptions text={prompt.text} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </section>
          );
        })}
      </div>
    </section>
  );
};

type IrishListeningCard = SecRubricCard & {
  audioMaterial: CardAudioMaterial;
  rubric: Extract<SecRubricCard['rubric'], { system: 'irish' }>;
};

const isIrishListeningCard = (card: SecCard): card is IrishListeningCard =>
  Boolean(card.audioMaterial) && isRubricCard(card) && card.rubric.system === 'irish';

const listeningSectionLabel = (card: { audioMaterial: CardAudioMaterial }) =>
  card.audioMaterial.label.replace(/^Cuid\s+[ABC]\s*·\s*/i, '').trim();

const sharedListeningLabel = (labels: string[]): string => {
  if (!labels.length) return '';
  const split = labels.map(label => label.split(/\s+·\s+/));
  const common: string[] = [];
  for (let index = 0; index < split[0].length; index++) {
    const part = split[0][index];
    if (!split.every(label => label[index] === part)) break;
    common.push(part);
  }
  return common.join(' · ');
};

const listeningCriterionId = (cardId: string, criterionId: string) =>
  `${cardId}/${criterionId}`;

/**
 * Build the one assessment sheet shown for a listening section. Its criteria
 * retain the exact child-card tariffs, but receive namespaced ids so two
 * extracts which both use `eolas` can be placed independently on one screen.
 * This object is presentation-only; the commit path still writes every real id.
 */
export const combinedListeningAssessment = (cards: IrishListeningCard[]): IrishListeningCard => {
  const shownDirections = new Set<string>();
  const first = cards[0];
  const sourceDocuments = new Map<string, CardSourceMaterial>();
  for (const card of cards) {
    for (const source of [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]) {
      if (!source) continue;
      const key = source.sourceFileid ?? card.paperFileid ?? '';
      const existing = sourceDocuments.get(key);
      sourceDocuments.set(key, { ...source,
        pages: [...new Set([...(existing?.pages ?? []), ...source.pages])].sort((a, b) => a - b),
      });
    }
  }
  const sources = [...sourceDocuments.values()];
  const questionRef = sharedListeningLabel(cards.map(card => card.questionRef)) || first.questionRef;
  const audioLabel = sharedListeningLabel(cards.map(card => card.audioMaterial.label))
    || first.audioMaterial.label;
  return {
    ...first,
    sourceMaterial: sources[0] ? { ...sources[0], label: audioLabel, title: first.audioMaterial.title } : undefined,
    additionalSourceMaterials: sources.slice(1),
    questionRef,
    questionText: cards
      .map(card => `${listeningSectionLabel(card)}\n${card.questionText}`)
      .join('\n\n'),
    totalMarks: cards.reduce((sum, card) => sum + card.totalMarks, 0),
    schemeCitation: [...new Set(cards.map(card => card.schemeCitation))].join(' · '),
    audioMaterial: {
      ...first.audioMaterial,
      label: audioLabel,
      presentationNote: 'Play the official recording while keeping every question in this section in view.',
    },
    rubric: {
      system: 'irish',
      taskRequirements: [...new Set(cards.flatMap(card => card.rubric.taskRequirements))],
      criteria: cards.flatMap(card => card.rubric.criteria.map(criterion => ({
        ...criterion,
        id: listeningCriterionId(card.id, criterion.id),
        ...(criterion.deductFrom ? { deductFrom: listeningCriterionId(card.id, criterion.deductFrom) } : {}),
        label: `${listeningSectionLabel(card)} · ${criterion.label}`,
        // The scheme's general note, repeated on every one-question card, is shown once on the sheet.
        ...(criterion.allocation ? { allocation: { ...criterion.allocation,
          directions: criterion.allocation.directions.filter(note => !shownDirections.has(note) && Boolean(shownDirections.add(note))) } } : {}),
      }))),
      markingGuideNote: [...new Set(cards.map(card => card.rubric.markingGuideNote))].join(' '),
    },
  };
};

const listeningMemberScores = (
  card: IrishListeningCard,
  combinedScores: RubricScores,
): RubricScores => {
  const scores: Record<string, number> = {};
  for (const criterion of card.rubric.criteria) {
    const combined = irishScoreId(listeningCriterionId(card.id, criterion.id));
    scores[irishScoreId(criterion.id)] = combinedScores[combined] ?? 0;
    // Row claims nest under the namespaced criterion id: "irish:<card>/<criterion>:<part>:<row>".
    for (const [key, value] of Object.entries(combinedScores)) {
      if (key.startsWith(`${combined}:`) && value !== undefined) {
        scores[`${irishScoreId(criterion.id)}${key.slice(combined.length)}`] = value;
      }
    }
  }
  return scores as RubricScores;
};

/* ------------------------------------------------------------ the screen ---- */

const GRADE_COPY: Record<MarkBankGrade, string> = {
  missed: 'Missed it',
  shaky: 'Shaky',
  got: 'Got it',
};

/**
 * The two-pane threshold.
 *
 * 620 question + 32 gutter + 440 scheme + margins does not fit honestly below
 * this, and the phone layout below it is correct and shipping — so there are
 * three layouts, not a fluid one: phone, single column with a sticky question,
 * and the split. Android puts multi-pane at 1200dp for the same arithmetic.
 */
const TWO_PANE = 1200;

const useTwoPane = () => {
  const [wide, setWide] = useState(
    () => typeof window !== 'undefined' && window.matchMedia(`(min-width: ${TWO_PANE}px)`).matches,
  );
  useEffect(() => {
    const mq = window.matchMedia(`(min-width: ${TWO_PANE}px)`);
    const onChange = (e: MediaQueryListEvent) => setWide(e.matches);
    mq.addEventListener('change', onChange);
    return () => mq.removeEventListener('change', onChange);
  }, []);
  return wide;
};

/** A phone: under 768px wide, where there is no sidebar to fold away and so no Expand. */
const usePhoneWidth = () => {
  const query = '(max-width: 767px)';
  const [phone, setPhone] = useState(() => typeof window !== 'undefined' && Boolean(window.matchMedia?.(query).matches));
  useEffect(() => {
    const media = window.matchMedia?.(query);
    if (!media) return undefined;
    const update = () => setPhone(media.matches);
    media.addEventListener?.('change', update);
    return () => media.removeEventListener?.('change', update);
  }, []);
  return phone;
};

/** Where the page beside sidebar B begins (0 with no sidebar): the practice card sits there on
 *  a laptop, beside the sidebar (r5-mark-bank), and follows it when it folds or is resized. */
const useSidebarEdge = (active: boolean) => {
  const [edge, setEdge] = useState(0);
  useEffect(() => {
    if (!active || typeof document === 'undefined') return undefined;
    const measure = () => setEdge(Math.max(0, Math.round(document.querySelector('.student-sidebar-page')?.getBoundingClientRect().left ?? 0)));
    measure();
    let later = 0;
    const soon = () => { measure(); window.clearTimeout(later); later = window.setTimeout(measure, 360); };
    window.addEventListener('resize', soon);
    const shell = document.querySelector('.student-sidebar-shell');
    const watch = shell && typeof MutationObserver !== 'undefined' ? new MutationObserver(soon) : null;
    if (shell && watch) watch.observe(shell, { attributes: true, subtree: false });
    return () => { window.removeEventListener('resize', soon); watch?.disconnect(); window.clearTimeout(later); };
  }, [active]);
  return edge;
};

const SessionScreen: React.FC<SessionScreenProps> = ({
  cards, subjectLabel, reviewPoolTotal, reviewPoolLabel, onGrade, gradeNote, onCardTiming, onExit, onFinish, paperLayout = false, studyReview, embedded, away = false,
  isSaved, onToggleSaved,
}) => {
  // The card's links to the paper and the Topic Atlas open in place inside the app (openInPlace.ts).
  const openInPlace = useOpenInPlace();
  const mobileAppDesign = useMobileAppDesign();
  const [expanded, setExpanded] = useState(false);
  const advancedStudyCard = useRef<string | null>(null);
  const studyTitleRef = useRef<HTMLHeadingElement>(null);
  const [drafts, setDrafts] = useState<Record<string,string>>({});
  const [paperAttempts, setPaperAttempts] = useState<Record<string, boolean>>({});
  const reduced = useReducedMotion() ?? false;
  const wide = useTwoPane();
  /* The scroller has to reserve exactly as much room as the action rail takes,
     and the rail's height is not a constant: it carries the tariff line, and
     after the reveal a two-line prompt above three buttons, and a whisper
     stacks on top of that. A fixed 112px reserve was short of the tallest of
     those, so the foot of a tall figure — a Maths marking scheme is a full
     page of the SEC's own print — was left sitting behind the rail with no way
     to scroll to it. Measured, so it cannot drift again when the rail changes. */
  const [railH, setRailH] = useState(112);
  const railRef = useRef<HTMLDivElement | null>(null);
  /* Measured after EVERY render, not from a ResizeObserver. The rail only
     changes height when this component re-renders -- the reveal puts a
     two-line prompt and three buttons where one button was -- so a render-time
     measurement catches every change that can happen. It also works where the
     observer does not: RO was not delivering callbacks in this page at all,
     not even the one it owes on observe(), so the reserve stayed at the rail's
     pre-reveal 78px while the rail stood at 155 and the foot of a tall figure
     sat behind it with no way to scroll to it. Guarded on a real change, or
     the setState would re-render forever. */
  useLayoutEffect(() => {
    const el = railRef.current;
    if (!el) return;
    const h = Math.ceil(el.getBoundingClientRect().height);
    if (h && h !== railH) setRailH(h);
  });
  const [queue, setQueue] = useState(() => visibleSessionExercises(cards).map(c => c.id));
  const [position, setPosition] = useState(0);
  // Embedded, the scheme is all there is to show.
  const [revealed, setRevealed] = useState(Boolean(embedded));
  const [claims, setClaims] = useState<Record<string, RowClaim>>({});
  const [picks, setPicks] = useState<Record<string, number[]>>({});
  const [rubricScores, setRubricScores] = useState<RubricScores>({});
  const [requirementChecks, setRequirementChecks] = useState<Record<number, boolean>>({});
  const [answerVariantId, setAnswerVariantId] = useState<string | null>(null);
  const [results, setResults] = useState<SessionCardResult[]>([]);
  const [whisper, setWhisper] = useState<string | null>(null);
  const [mediaAvailability, setMediaAvailability] = useState<Record<string, MediaAvailability>>({});

  const [confirmExit, setConfirmExit] = useState(false);
  const [waysInOpen, setWaysInOpen] = useState(false);
  const [waysInFocusMode, setWaysInFocusMode] = useState(false);
  const [waysInWork, setWaysInWork] = useState<WaysInWork>(emptyWaysInWork);
  const [schemeInteracted, setSchemeInteracted] = useState(false);
  const waysInEntryRef = useRef<HTMLButtonElement | null>(null);
  const questionPaneRef = useRef<HTMLDivElement | null>(null);
  const leaveButtonRef = useRef<HTMLButtonElement | null>(null);
  // The practice card (paper layout): a full screen of its own with Close at the top left.
  const practiceRef = useRef<HTMLDivElement | null>(null);
  const practice = Boolean(paperLayout && !embedded);
  const phone = usePhoneWidth();
  const sideEdge = useSidebarEdge(practice);
  const keepReviewButtonRef = useRef<HTMLButtonElement | null>(null);
  const leaveSessionButtonRef = useRef<HTMLButtonElement | null>(null);
  const byId = useMemo(() => new Map(cards.map(c => [c.id, c])), [cards]);

  const card = byId.get(queue[position]);
  // When this card came on screen and when its answer was shown: the think time.
  const shownAtRef = useRef(0);
  const revealedAtRef = useRef(0);
  useEffect(() => {
    shownAtRef.current = Date.now();
    revealedAtRef.current = 0;
  }, [card?.id, position]);
  const isStudyReview = Boolean(studyReview);
  useEffect(() => {
    if (!isStudyReview) return;
    studyTitleRef.current?.focus({ preventScroll: true });
  }, [card?.id, isStudyReview]);
  const savedResponse = card && studyReview?.responses?.[card.id];
  const revisit = Boolean(studyReview?.revisit);
  const needsAttempt = Boolean(studyReview?.requireAttempt && card && !revisit
    && !drafts[card.id]?.trim() && !paperAttempts[card.id]);
  useEffect(() => {
    if (!revisit || !card) return;
    const ticks = savedResponse?.claims ?? {};
    const choices = savedResponse?.picks ?? {};
    const unclaimed = (parent: string) => !isClaimed(ticks, parent);
    setClaims(isPointCard(card) ? clearDependentAwards(card, ticks, unclaimed) : ticks);
    setPicks(isPointCard(card) ? clearDependentAwards(card, choices, unclaimed) : choices);
    setRubricScores(savedResponse?.rubricScores ?? {});
    setRequirementChecks(savedResponse?.requirementChecks ?? {});
    setDrafts(previous => ({ ...previous, [card.id]: savedResponse?.draft ?? '' }));
    setWaysInWork(savedResponse?.waysInWork ?? emptyWaysInWork());
    setRevealed(true);
  }, [card, revisit, savedResponse]);
  const listeningKey = card ? listeningExerciseKey(card) : null;
  const listeningCards = useMemo(() => listeningKey
    ? cards.filter((candidate): candidate is SecCard & { audioMaterial: CardAudioMaterial } =>
      listeningExerciseKey(candidate) === listeningKey && Boolean(candidate.audioMaterial))
    : [], [cards, listeningKey]);
  const listeningAssessmentCards = useMemo(
    () => listeningCards.filter(isIrishListeningCard),
    [listeningCards],
  );
  const hasCombinedListeningAssessment = listeningCards.length > 1
    && listeningAssessmentCards.length === listeningCards.length;
  const baseAssessmentCard = useMemo(() => {
    if (hasCombinedListeningAssessment) {
      return combinedListeningAssessment(listeningAssessmentCards);
    }
    return card;
  }, [card, hasCombinedListeningAssessment, listeningAssessmentCards]);
  const answerVariants = baseAssessmentCard && isPointCard(baseAssessmentCard)
    ? baseAssessmentCard.answerVariants ?? []
    : [];
  const assessmentCard = useMemo(() => {
    if (!baseAssessmentCard || !isPointCard(baseAssessmentCard)
        || !baseAssessmentCard.answerVariants?.length || !answerVariantId) {
      return baseAssessmentCard;
    }
    const selected = baseAssessmentCard.answerVariants.find(
      variant => variant.id === answerVariantId,
    );
    return selected ? { ...baseAssessmentCard, rows: selected.rows } : baseAssessmentCard;
  }, [answerVariantId, baseAssessmentCard]);
  const audioUrl = assessmentCard?.audioMaterial ? audioPlaybackUrl(assessmentCard.audioMaterial) : null;
  const videoUrl = assessmentCard?.videoMaterial ? audioPlaybackUrl(assessmentCard.videoMaterial) : null;
  const updateMedia = useCallback((url: string | null, status: MediaAvailability) => {
    if (!url) return;
    setMediaAvailability(previous => previous[url] === status ? previous : { ...previous, [url]: status });
  }, []);
  const updateAudio = useCallback((status: MediaAvailability) => updateMedia(audioUrl, status), [audioUrl, updateMedia]);
  const updateVideo = useCallback((status: MediaAvailability) => updateMedia(videoUrl, status), [videoUrl, updateMedia]);
  const recordingUnpublished = Boolean(assessmentCard?.sourceMaterial?.recordingUnpublished
    || assessmentCard?.additionalSourceMaterials?.some(source => source.recordingUnpublished));
  // Embedded schemes are saved by Listening Studio, which owns its recording.
  const mediaBlocked = !embedded && (recordingUnpublished
    || [audioUrl, videoUrl].some(url => url && mediaAvailability[url] !== 'ready'));
  const mediaFailed = recordingUnpublished
    || [audioUrl, videoUrl].some(url => url && mediaAvailability[url] === 'unavailable');
  const atlasLink = useMemo(() => (assessmentCard ? atlasLinkForCard(assessmentCard.id, assessmentCard.questionRef) : null), [assessmentCard]);
  const wholeResponseAssessment = Boolean(assessmentCard && isPointCard(assessmentCard)
    && assessmentCard.tariffModel.kind === 'questionTotal');
  const referenceAnswer = wholeResponseAssessment && isPointCard(assessmentCard)
    && assessmentCard.answerPresentation === 'reference';
  const assessmentRows = assessmentCard && isPointCard(assessmentCard)
    ? assessmentCard.rows.filter(row => !isNoticeRow(row, assessmentCard.rows)) : [];
  const hasMarkChoices = assessmentRows.some(row => Boolean(row.permittedMarks));
  const marksOnly = hasMarkChoices && assessmentRows.every(row => Boolean(row.permittedMarks));
  // A held task (isConfidenceReviewCard) is reviewed against its guidance with
  // no mark total: the reviewed sources do not settle one.
  const confidenceReview = Boolean(assessmentCard && isConfidenceReviewCard(assessmentCard));
  // A paper that prices only the question's section (CARD-STANDARD 10i): a
  // self-check with the section's printed total, never scored.
  const unpricedSection = assessmentCard && isUnpricedSectionCard(assessmentCard) ? assessmentCard.unpricedSection : null;
  const noAward = assessmentCard && isNoAwardCard(assessmentCard) ? assessmentCard.noAward : null;
  const mathematicsCard = assessmentCard && isPointCard(assessmentCard) && assessmentCard.mathematicsScale
    ? assessmentCard as MathematicsScaleCard : undefined;
  useEffect(() => {
    setAnswerVariantId(revisit ? savedResponse?.answerVariantId ?? null : null);
  }, [baseAssessmentCard?.id, revisit, savedResponse]);
  const exerciseTotal = visibleSessionExercises(cards).length;
  const distinctDone = new Set(results.map(result => {
    const resultCard = byId.get(result.cardId);
    return resultCard ? listeningExerciseKey(resultCard) ?? resultCard.id : result.cardId;
  })).size;

  const claimOf = useCallback((id: string): RowClaim => claims[id] ?? 'no', [claims]);
  const rowClaims = useMemo(() => {
    if (!assessmentCard || !isPointCard(assessmentCard)) return {};
    const out: Record<string, RowClaim> = {};
    assessmentCard.rows.forEach((r, i) => {
      const id = rowId(r, i);
      out[id] = claimOf(id);
      const copyLanguageClaim = (answerId: string, optionIndex?: number) => {
        if (assessmentCard.answerLanguageRule) {
          const key = answerLanguageClaimId(answerId, optionIndex);
          out[key] = claimOf(key);
        }
      };
      copyLanguageClaim(id);
      r.group?.options.forEach((_, optionIndex) => copyLanguageClaim(id, optionIndex));
      for (let other = 1; other <= otherAnswerSlots(r); other++) copyLanguageClaim(id, -other);
      for (const part of r.parts ?? []) {
        const partId = partClaimId(id, part.id);
        out[partId] = claimOf(partId);
        copyLanguageClaim(partId);
      }
    });
    if (assessmentCard.questionBonus) {
      out[assessmentCard.questionBonus.id] = claimOf(assessmentCard.questionBonus.id);
      const key = answerLanguageClaimId(assessmentCard.questionBonus.id);
      if (assessmentCard.answerLanguageRule) out[key] = claimOf(key);
    }
    if (assessmentCard.extraneousMaterialRule) out[extraneousMaterialClaimId] = claimOf(extraneousMaterialClaimId);
    for (const requirement of assessmentCard.conditionalMarks?.requirements ?? []) {
      const key = conditionalRequirementId(requirement.id);
      out[key] = claimOf(key);
    }
    return out;
  }, [assessmentCard, claimOf]);

  const total = assessmentCard ? claimableTotal(assessmentCard) : 0;
  const got = assessmentCard
    ? mathematicsCard ? mathematicsScaleMarks(mathematicsCard, rubricScores.mathematics, rubricScores)
      : isRubricCard(assessmentCard) ? rubricMarks(assessmentCard, rubricScores) : marksClaimed(assessmentCard, rowClaims, picks)
    : 0;
  const left = Math.max(0, total - got);

  /**
   * What the student has not ticked, named rather than counted.
   *
   * "You left 6 marks behind" makes the student the subject of a failure verb.
   * The same six marks listed as "cohesion · root pressure" is task-focused, and
   * doubles as the revision list for the card they are about to grade. Rows on a
   * route they did not take are excluded — those marks were never theirs to get.
   */
  const unclaimed = useMemo(() => {
    if (!assessmentCard || !isPointCard(assessmentCard)) return [];
    const route = committedRoute(assessmentCard, rowClaims, picks);
    return assessmentCard.rows
      .filter((r, i) => {
        if (r.route && route && r.route !== route) return false;
        // A notice is not something to tick (isNoticeRow).
        if (isNoticeRow(r, assessmentCard.rows)) return false;
        // An anyN group is partially claimable, so it is never simply "unclaimed".
        // A published-allocation row is one whole response; its guidance's
        // examples carry no marks of their own, so none is a missing item
        // (clas-2011-hl-t2i named "mother of his child…" from a spaced hyphen).
        if (r.kind === 'anyN' || isPublishedAllocationRow(r)) return false;
        if (r.parts) return partsMarksClaimed(r, rowId(r, i), rowClaims) === 0;
        return (rowClaims[rowId(r, i)] ?? 'no') === 'no';
      })
      // The scheme's own wording, minus an unambiguous "Label — " prefix;
      // working, dates and ranges keep their minus signs (see sessionText).
      .map(r => unclaimedName(r.verbatim));
  }, [assessmentCard, rowClaims, picks]);
  /* Three names fit the band; beyond that the count carries it. Naming all six
     would wrap the bar and push the grade buttons around. */
  const unclaimedNames = unclaimed.slice(0, 3);
  const unclaimedMore = unclaimed.length - unclaimedNames.length;
  const allocationPlacementPending = Boolean(assessmentCard && isPointCard(assessmentCard)
    && assessmentCard.rows.some(row => isPublishedAllocationRow(row) && row.parts!.some(part => {
      const value = claims[partClaimId(row.id, part.id)];
      return value !== 'yes' && !(typeof value === 'number' && part.permittedMarks.includes(value));
    })));
  const numericAssessmentPending = Boolean(assessmentCard && isPointCard(assessmentCard)
    && !numericPlacementComplete(assessmentCard, claims, picks));
  const assessmentPending = numericAssessmentPending || allocationPlacementPending || Boolean(assessmentCard && isRubricCard(assessmentCard)
    && assessmentCard.rubric.system === 'politics' && !politicsPlacementComplete(assessmentCard.rubric, rubricScores));
  const suggested = numericAssessmentPending ? 'shaky' : assessmentCard
    ? mathematicsCard ? got === total ? 'got' : got > 0 ? 'shaky' : 'missed'
      : isRubricCard(assessmentCard) ? suggestRubricGrade(assessmentCard, rubricScores) : suggestGrade(assessmentCard, rowClaims, picks)
    : 'shaky';
  const reportAssessment = embedded?.onAssessment;
  useEffect(() => {
    if (!reportAssessment || !card) return;
    reportAssessment({
      cardId: card.id, grade: suggested, marksClaimed: assessmentPending ? 0 : got,
      marksAvailable: assessmentPending ? 0 : reportableTotal(card), touched: schemeInteracted, assessmentPending,
    });
  }, [reportAssessment, card, suggested, got, schemeInteracted, assessmentPending]);
  /* A History essay is placed in two halves, paragraph by paragraph and then
     as a whole. Until the whole answer is placed on an OE band its marks are a
     running total, and a grade suggested from them preselected "Missed it"
     after two paragraphs. Every other rubric is placed in one go. */
  /* A translation is marked unit by unit: a grade suggested before every unit
     is marked would read the unmarked units as wrong. */
  const placementPending = assessmentPending || Boolean(assessmentCard && isRubricCard(assessmentCard)
    && ((assessmentCard.rubric.system === 'history-essay'
      && !historyEssayPlacementComplete(assessmentCard.rubric, rubricScores))
    || (assessmentCard.rubric.system === 'translation'
      && !translationPlacementComplete(assessmentCard.rubric, rubricScores))));
  const rubricLabel = assessmentCard && isRubricCard(assessmentCard)
    ? assessmentCard.rubric.system === 'pclm' ? 'PCLM'
      : assessmentCard.rubric.system === 'irish' ? 'Irish rubric'
      : assessmentCard.rubric.system === 'politics' ? 'Politics and Society'
      : assessmentCard.rubric.system === 'religious-education' ? 'Religious Education band grid'
      : assessmentCard.rubric.system === 'art' ? 'Art descriptor'
      : assessmentCard.rubric.system === 'physical-education' ? 'Physical Education criteria'
      : assessmentCard.rubric.system === 'applied-mathematics' ? 'SEC allocation'
      : assessmentCard.rubric.system === 'accounting' ? 'Accounting allocation'
      : assessmentCard.rubric.system === 'french' ? `${rubricLanguage(assessmentCard.subjectId)} marking grid`
      : assessmentCard.rubric.system === 'language-writing' ? 'Writing marking grid'
      : assessmentCard.rubric.system === 'language-points' ? 'SEC answer allocation'
      : assessmentCard.rubric.system === 'business' ? 'Business allocation'
      : assessmentCard.rubric.system === 'history-essay' ? 'History essay'
      : assessmentCard.rubric.system === 'translation' ? 'unit-by-unit' : 'Geography allocation'
    : 'rubric';
  const routeTaken = assessmentCard ? committedRoute(assessmentCard, rowClaims, picks) : null;

  const setClaim = useCallback((id: string, next: RowClaim) => {
    studyReview?.onCue('tap');
    setSchemeInteracted(true);
    if (assessmentCard && isPointCard(assessmentCard) && !isClaimed({ [id]: next }, id)) {
      const cleared = (parent: string) => parent === id;
      setClaims(prev => clearDependentAwards(assessmentCard, { ...prev, [id]: next }, cleared));
      setPicks(prev => clearDependentAwards(assessmentCard, prev, cleared));
    } else {
      setClaims(prev => ({ ...prev, [id]: next }));
    }
  }, [assessmentCard, studyReview]);

  const setRubricScore = useCallback((id: RubricScoreId, marks: number) => {
    studyReview?.onCue('tap');
    setSchemeInteracted(true);
    setRubricScores(prev => {
      const next = { ...prev, [id]: marks };
      // A Mathematics step mark replaces any deduction placed against the old one.
      if (id.startsWith('mathematics:') && id !== 'mathematics:deduction') next['mathematics:deduction'] = 0;
      // The SEC's cap is a rule, not a warning. Lowering Purpose also lowers a
      // previously selected C/L mark so the visible state can never imply an
      // award the examiner is forbidden to make.
      if (id === 'purpose') {
        if ((next.coherence ?? 0) > marks) next.coherence = marks;
        if ((next.language ?? 0) > marks) next.language = marks;
      }
      return next;
    });
  }, [studyReview]);

  const toggleRequirement = useCallback((index: number) => {
    setRequirementChecks(prev => ({ ...prev, [index]: !prev[index] }));
  }, []);

  /**
   * Options already claimed in some OTHER menu on this card, per row.
   *
   * Only meaningful where a card carries several menus over the SAME list — the
   * "7 + 7 + 6 across three answers" shape. One answer earns marks once, so an
   * item ticked in the first menu must not still be tickable in the second.
   */
  const takenByRow = useMemo(() => {
    const out: Record<string, Set<string>> = {};
    if (!assessmentCard || !isPointCard(assessmentCard)) return out;
    const menus = assessmentCard.rows
      .map((r, i) => ({ r, id: rowId(r, i) }))
      .filter(({ r }) => r.kind === 'anyN' && r.group);
    for (const { id } of menus) out[id] = new Set<string>();
    for (const { r, id } of menus) {
      for (const oi of picks[id] ?? []) {
        const option = r.group!.options[oi];
        if (option === undefined) continue;
        for (const other of menus) if (other.id !== id) out[other.id].add(option);
      }
    }
    return out;
  }, [assessmentCard, picks]);

  /** Toggle one option inside a bounded "Any N" group. */
  const togglePick = useCallback((id: string, optionIndex: number) => {
    studyReview?.onCue('tap');
    setSchemeInteracted(true);
    setPicks(prev => {
      const current = prev[id] ?? [];
      const next = current.includes(optionIndex)
        ? current.filter(i => i !== optionIndex)
        : [...current, optionIndex];
      return { ...prev, [id]: next };
    });
  }, [studyReview]);

  const claimAll = useCallback(() => {
    if (!assessmentCard || !isPointCard(assessmentCard)) return;
    if (!conditionalRequirementsMet(assessmentCard, claims)) return;
    studyReview?.onCue('tap');
    setSchemeInteracted(true);
    const chosen = selectAllClaims(assessmentCard);
    setClaims(prev => ({ ...prev, ...chosen.claims }));
    setPicks(prev => ({ ...prev, ...chosen.picks }));
  }, [assessmentCard, studyReview, claims]);

  /** "Select all" on one answer route: only one route scores (routes.ts). */
  const claimRoute = useCallback((route: string) => {
    if (!assessmentCard || !isPointCard(assessmentCard)) return;
    studyReview?.onCue('tap');
    setSchemeInteracted(true);
    const chosen = selectAllClaims(assessmentCard, route);
    setClaims(prev => ({ ...prev, ...chosen.claims }));
    setPicks(prev => ({ ...prev, ...chosen.picks }));
  }, [assessmentCard, studyReview]);

  const advanceStudy = useCallback((result?: SessionCardResult) => {
    if (!card || !studyReview || advancedStudyCard.current === card.id) return;
    advancedStudyCard.current = card.id;
    if (!revisit) {
      if (!mediaBlocked) studyReview.onResponse(card.id, { claims, picks, rubricScores, requirementChecks, answerVariantId, draft: drafts[card.id] ?? '', waysInWork });
      if (result) onGrade(result);
    }
    const nextResults = result ? [...results, result] : results;
    setResults(nextResults);
    studyReview.onCue(result || revisit ? 'swipe' : 'skip');
    if (position + 1 >= queue.length) { onFinish(nextResults); return; }
    setClaims({}); setPicks({}); setRubricScores({}); setRequirementChecks({});
    setAnswerVariantId(null); setRevealed(false); setWaysInOpen(false);
    setWaysInFocusMode(false); setWaysInWork(emptyWaysInWork()); setSchemeInteracted(false);
    setPosition(position + 1);
  }, [card, studyReview, revisit, mediaBlocked, claims, picks, rubricScores, requirementChecks, answerVariantId, drafts, waysInWork, onGrade, results, position, queue.length, onFinish]);

  const skipUnavailableMedia = useCallback(() => {
    if (!card || !mediaBlocked) return;
    if (studyReview) { advanceStudy(); return; }
    setClaims({}); setPicks({}); setRubricScores({}); setRequirementChecks({});
    setAnswerVariantId(null); setRevealed(false); setWaysInOpen(false);
    setWaysInFocusMode(false); setWaysInWork(emptyWaysInWork()); setSchemeInteracted(false);
    setWhisper(null);
    if (position + 1 >= queue.length) onFinish(results);
    else setPosition(position + 1);
  }, [card, mediaBlocked, studyReview, advanceStudy, position, queue.length, onFinish, results]);

  const commit = useCallback((grade: MarkBankGrade) => {
    if (!card || mediaBlocked) return;
    if (studyReview) {
      advanceStudy({ cardId: card.id, grade, marksClaimed: assessmentPending ? 0 : got, marksAvailable: referenceAnswer || assessmentPending ? 0 : total });
      return;
    }
    const gradedCards: SecCard[] = hasCombinedListeningAssessment
      ? listeningAssessmentCards
      : [card];
    const gradedResults = gradedCards.map(member => {
      const memberGot = hasCombinedListeningAssessment && isIrishListeningCard(member)
        ? irishMarks(member, listeningMemberScores(member, rubricScores))
        : got;
      return {
        cardId: member.id,
        grade,
        marksClaimed: assessmentPending ? 0 : memberGot,
        marksAvailable: assessmentPending ? 0 : reportableTotal(member),
      } satisfies SessionCardResult;
    });
    let words: string | void;
    const timing = { shownAt: shownAtRef.current, revealedAt: revealedAtRef.current || Date.now() };
    for (const result of gradedResults) {
      onCardTiming?.(result.cardId, timing);
      words = onGrade(result) || words;
    }
    const note = gradeNote?.(card.id);
    const nextResults = [...results, ...gradedResults];
    setResults(nextResults);

    // Never "correct" or "failed" — only when it comes back, and always warmly.
    //
    // A first encounter graded well still returns within the hour: that is the
    // learning step doing its job, consolidating before the card is spaced out.
    // Said plainly it would read as a punishment for getting it right, so a
    // same-day return after a positive grade is framed as what it is.
    const soon = !!words && /today/.test(words);
    setWhisper(
      words
        ? grade === 'missed'
          ? `No bother. It's back ${words}.`
          : soon
            ? `Good — one more look ${words}, then it starts spacing out.`
            : `Nice. This one's back ${words}.`
        : grade === 'got' ? "Nice. You won't see this one for a while."
        : grade === 'shaky' ? 'Good — that one comes back soon.'
        : "No bother. It'll come back before you finish today.",
    );
    if (note) setWhisper(current => (current ? `${current} ${note}` : note));

    // "Missed it" re-serves the card at the end of the sitting, so the number of
    // presentations exceeds the session size while the number of DISTINCT cards
    // does not. The session simply ends when the queue runs out — an earlier
    // "finished" heuristic discarded the re-queued card unless it was last, which
    // silently broke the one mechanic that makes a missed card come back.
    const nextQueue = grade === 'missed' ? [...queue, card.id] : queue;

    setQueue(nextQueue);
    setClaims({});
    setPicks({});
    setRubricScores({});
    setRequirementChecks({});
    setAnswerVariantId(null);
    setRevealed(false);
    setWaysInOpen(false);
    setWaysInFocusMode(false);
    setWaysInWork(emptyWaysInWork());
    setSchemeInteracted(false);

    if (position + 1 >= nextQueue.length) onFinish(nextResults);
    else setPosition(position + 1);
  }, [
    card, got, hasCombinedListeningAssessment, listeningAssessmentCards, assessmentPending,
    rubricScores, onGrade, gradeNote, onCardTiming, results, queue, position, onFinish, studyReview, advanceStudy, total, referenceAnswer, mediaBlocked,
  ]);

  useEffect(() => {
    if (!whisper) return;
    const t = setTimeout(() => setWhisper(null), reduced ? 400 : 1100);
    return () => clearTimeout(t);
  }, [whisper, reduced]);

  const closeWaysIn = useCallback(() => {
    setWaysInFocusMode(false);
    setWaysInOpen(false);
    requestAnimationFrame(() => waysInEntryRef.current?.focus());
  }, []);

  const openExitConfirmation = useCallback(() => {
    // Unmounting Ways In first also stops speech and removes its Escape handler.
    // Do not send focus back to the background entry while the modal is open.
    setWaysInOpen(false);
    setWaysInFocusMode(false);
    if (studyReview) { onExit(); return; }
    setConfirmExit(true);
  }, [studyReview, onExit]);

  const closeExitConfirmation = useCallback(() => {
    setConfirmExit(false);
    requestAnimationFrame(() => (leaveButtonRef.current ?? practiceRef.current?.querySelector<HTMLElement>('[aria-label="Close practice"]'))?.focus());
  }, []);

  // The practice card's bar gains its hairline once the work has scrolled under it, as every
  // page's bar does (tokens.md, "Bars"); a new card starts at the top, unruled.
  const [underBar, setUnderBar] = useState(false);
  useEffect(() => { setUnderBar(false); }, [card?.id]);
  // On a phone the agreed card opens the scheme scrolled to it (board r5-c2), landing the
  // standard gap under the bar (scroll-margin-top in practice-card.css).
  useEffect(() => {
    if (!paperLayout || embedded || !phone || !revealed || revisit) return undefined;
    const frame = requestAnimationFrame(() => {
      practiceRef.current?.querySelector<HTMLElement>('.mb-scheme-reveal')
        ?.scrollIntoView?.({ block: 'start', behavior: reduced ? 'auto' : 'smooth' });
    });
    return () => cancelAnimationFrame(frame);
  }, [paperLayout, embedded, phone, revealed, revisit, reduced, card?.id]);


  if (!card || !assessmentCard) return null;

  const levelLabel = `${MARK_BANK_LEVEL_LABELS[assessmentCard.level].toUpperCase()} LEVEL`;
  const figure = 'figure' in assessmentCard ? assessmentCard.figure : undefined;
  const questionFigure = 'questionFigure' in assessmentCard ? assessmentCard.questionFigure : undefined;
  const sourceMaterial = assessmentCard.sourceMaterial;
  const sourceMaterials = [
    ...(sourceMaterial ? [sourceMaterial] : []),
    ...(assessmentCard.additionalSourceMaterials ?? []),
  ];
  const isSchemeSource = (source: CardSourceMaterial) => source.documentKind === 'scheme'
    || source.kind === 'marking-scheme' || source.kind === 'source-scheme';
  const printedPaperFileid = sourceMaterial?.sourceFileid ?? assessmentCard.paperFileid;
  const printedSource = printedPaperFileid && (!questionFigure || questionFigure.includesPrompt === false)
    && sourceMaterial?.kind === 'source-question' && !isSchemeSource(sourceMaterial) && sourceMaterial.displayInline
    // A measured cut moved onto the card sits under the card's own words; it does not replace them.
    && !sourceMaterial.onCardCut
    ? sourceMaterial : undefined;
  // A cut that prints every word the card types stands in place of those words (Alex, 4 December 2026: "just the
  // pic is perfect"); the build checked it word by word, and a card whose words carry more keeps them.
  const printedWordsOnCut = !questionFigure && !assessmentCard.audioMaterial && !assessmentCard.questionChoices
    && sourceMaterials.some(source => source.onCardCut && source.printedWords && source.displayInline && !isSchemeSource(source));
  const printedQuestionReplacesText = Boolean((questionFigure && questionFigure.includesPrompt !== false) || printedSource || printedWordsOnCut);
  const questionSources = sourceMaterials.filter(source => source !== printedSource && !isSchemeSource(source));
  const renderSourceReader = (source: CardSourceMaterial, index: number) => {
    const sourceFileid = source.sourceFileid ?? assessmentCard.paperFileid;
    return sourceFileid ? (
      <SourceMaterialReader
        key={`${sourceFileid}-${source.label}-${index}`}
        source={source}
        subjectId={assessmentCard.subjectId}
        questionRef={assessmentCard.questionRef}
        year={assessmentCard.year}
        paperFileid={sourceFileid}
        embedded={source.displayInline}
      />
    ) : null;
  };
  const sourceReaders = questionSources.map(renderSourceReader);
  // What a question needs in order to be answered is on the card, with the
  // question (Alex, 4 December 2026): a source drawn on the card sits straight
  // under the question's words. A source that opens in the reader keeps its
  // button below the links.
  const onCardSourceReaders = sourceReaders.filter((_, index) => questionSources[index].displayInline);
  const buttonSourceReaders = sourceReaders.filter((_, index) => !questionSources[index].displayInline);
  const answerSourceReaders = sourceMaterials.filter(isSchemeSource).map(renderSourceReader);
  // The printed listening task is safe to open before answering. A language
  // transcript is a different source kind and must not be exposed here.
  const listeningQuestionReaders = sourceReaders.filter((_, index) => questionSources[index].kind === 'source-question');
  const audioMaterial = assessmentCard.audioMaterial;
  const readersSitWithRecording = Boolean(audioMaterial && !printedQuestionReplacesText && assessmentCard.subjectId !== 'french');
  /* What a card's tick parts are about is seen before the ticks (Alex, 23 December
     2026: "picture first"): it sits under the card's opening words, ahead of the
     first part. sourcesBeforeParts says how many of the card's pictures that is. */
  const drawnBeforeParts = audioMaterial || printedQuestionReplacesText || printedWordsOnCut ? 0
    : sourcesBeforeParts(assessmentCard.partChoices, assessmentCard.stem, onCardSourceReaders.length);
  const sourceReadersBeforeParts = onCardSourceReaders.slice(0, drawnBeforeParts);
  const sourceReadersUnderQuestion = onCardSourceReaders.slice(drawnBeforeParts);
  const labelKey = assessmentCard.kind === 'diagram' ? assessmentCard.labelKey : undefined;

  const banked = results.reduce((n, r) => n + r.marksClaimed, 0);
  const subjectColour = getSubjectHex(subjectLabel);

  /* PORTALLED TO THE BODY, and that is load-bearing rather than tidiness. The
     tool renders inside `<main class="relative z-10">`, which opens a stacking
     context — so a z-index of 70 on a descendant is resolved INSIDE that context
     and still loses to the app header's z-60. The takeover appeared correctly in
     the DOM and rendered underneath the header. Portalling escapes the context. */
  const surface = (
    /* A full-viewport takeover, not a page inside the tool shell. Review is one
       task with one action, and every mature reviewer treats it that way — Anki
       ships a fullscreen mode, RemNote drops its sidebar, Mochi dims the app.
       Sitting inside the shell means the app's own header competes with the exam
       question for the top of the screen, and loses the student ~150px of it. */
    /* NO entrance fade on this element. It is the whole screen, and an opacity
       animation here restarts on every re-render of the session — the tool was
       measured sitting at opacity 0.2 four seconds after opening. A decorative
       fade whose failure mode is an invisible tool is not worth having; the
       transitions that earn their place are inside, where a stall costs one card
       rather than everything. */
    <div className={`mark-bank-theme ${paperLayout ? 'mb-paper-session' : ''}`} data-embedded={embedded ? '' : undefined} style={embedded ? { fontFamily: SANS } : {
      /* Above the app's own z-100 chrome overlay. During a review the points
         chip and notification bell are exactly what should step aside — and the
         points chip is doubly wrong here, since Mark Bank is deliberately exempt
         from the points system. */
      position: 'fixed', inset: 0, zIndex: 120,
      background: PAPER, fontFamily: SANS,
      overflowY: 'auto', overscrollBehavior: 'contain',
      paddingBottom: `calc(${railH + 20}px + var(--sab, 0px))`,
    }}>
      {/* Session bar. Full-bleed, so the work surface below reads as contained
          by a declared edge rather than adrift in a wide window. */}
      {!paperLayout && studyReview?.banner}
      {embedded ? null : paperLayout ? <>
        {/* The practice card's one bar (c-markbank-practice, r5-mark-bank): Close at the top
            left, Mark Bank over the subject. On a laptop, Expand folds the sidebar away and
            Contract brings it back; a phone has no Expand: the card already fills the screen. */}
        {/* The bookmark (c-markbank, r5-mark-bank): at the right end, after Expand on a laptop. It saves
            and unsaves the card on screen; Saved questions on the subject home lists them. */}
        {(() => {
          const saved = Boolean(onToggleSaved && isSaved?.(assessmentCard.id));
          const bookmark = onToggleSaved ? <IconButton className="mb-save" label="Save this question" aria-pressed={saved} onClick={() => onToggleSaved(assessmentCard.id)}
            icon={<Bookmark className="ui-icon" width={24} height={24} strokeWidth={1.75} fill={saved ? 'currentColor' : 'none'} aria-hidden="true" focusable="false" />} /> : null;
          const expand = <UiButton size="sm" aria-label={expanded ? 'Contract to compact view' : 'Expand to full screen'} aria-pressed={expanded}
            onClick={() => setExpanded(value => !value)}><Glyph icon={expanded ? Minimize2 : Maximize2} size={16} />{expanded ? 'Contract' : 'Expand'}</UiButton>;
          return <TopBar tool ruled={!phone || underBar} className="mb-practice-bar" leave={{ kind: 'close', onPress: openExitConfirmation, label: 'Close practice' }}
            over={studyReview?.barOver ?? 'Mark Bank'} title={subjectLabel}
            action={phone ? bookmark ?? undefined : bookmark ? <span className="mb-practice-acts">{expand}{bookmark}</span> : expand} />;
        })()}
        {!studyReview?.barOver && studyReview?.banner}
      </> : <div style={{
        position: 'sticky', top: 0, zIndex: 3,
        background: 'var(--mb-paper)', borderBottom: `1px solid ${HAIRLINE_2}`,
      }}>
        {mobileAppDesign ? <div className="mb-mobile-session-header">
          <ActionButton ref={leaveButtonRef} intent="quiet" aria-label="Leave review" onClick={openExitConfirmation}><LogOut size={18} aria-hidden="true" /></ActionButton>
          <span>{subjectLabel} · {assessmentCard.level === 'higher' ? 'HL' : assessmentCard.level === 'common' ? 'CL' : 'OL'}</span>
          <strong aria-label={`${Math.min(distinctDone + 1, exerciseTotal)} of ${exerciseTotal} this review`}>{Math.min(distinctDone + 1, exerciseTotal)} <small>/ {exerciseTotal}</small></strong>
        </div> : (
        <div className="mb-session-bar" style={{
          maxWidth: wide ? SURFACE : COLUMN, margin: '0 auto', padding: '0 16px',
          height: 58, display: 'flex', alignItems: 'center', gap: 14,
        }}>
          {/* Icon-only on a phone (mark-bank-session-paper.css): the words wrapped
              to two lines there and squeezed the subject to "Econo…". */}
          <ActionButton ref={leaveButtonRef} intent="secondary" className="mb-session-leave" aria-label="Leave review" onClick={openExitConfirmation}>
            <LogOut size={16} aria-hidden="true" /><span className="mb-session-leave-label">Leave review</span>
          </ActionButton>

          {/* One line where four stacked headings used to be. */}
          <span style={{
            // 1.5, not 1: a line box the same height as the type clips every
            // descender, and `overflow: hidden` — needed for the ellipsis —
            // turns that clip into a straight cut through the g's.
            font: `500 13px/1.5 ${SANS}`, color: INK_2,
            overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap',
            flexShrink: 1, minWidth: 0,
          }}>
            <span aria-hidden="true" style={{ display: 'inline-block', width: 7, height: 7, borderRadius: '50%', background: subjectColour, marginRight: 7 }} />
            {subjectLabel} · {MARK_BANK_LEVEL_SHORT_LABELS[assessmentCard.level]}
          </span>

          <span style={{ flex: 1 }} />

          <span style={{
            font: `700 11.5px/1.5 ${MONO}`, color: MUTED,
            fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap', textAlign: 'right',
          }}>
            <span style={{ display: 'block' }}>
              <span className="mb-session-count-long">{Math.min(distinctDone + 1, exerciseTotal)} of {exerciseTotal} this review</span>
              <span className="mb-session-count-short">{Math.min(distinctDone + 1, exerciseTotal)} of {exerciseTotal}</span>
            </span>
            {reviewPoolTotal !== undefined && reviewPoolLabel && (
              <span className="mb-session-pool" style={{ display: 'block', color: LABEL, fontSize: 9.5 }}>
                {reviewPoolTotal} {reviewPoolTotal === 1 ? 'card' : 'cards'} in {reviewPoolLabel}
              </span>
            )}
          </span>
          {banked > 0 && (
            <span style={{
              font: `700 11.5px/1.5 ${MONO}`, color: SUCCESS_TEXT,
              fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap',
            }}>
              {banked} banked
            </span>
          )}
        </div>
        )}
        <ProgressRail total={exerciseTotal} done={distinctDone} current={distinctDone} />
      </div>}

      {/* The work surface. Two panes from the FIRST frame, never assembled at the
          moment of reveal — re-laying out exactly when the student starts reading
          evidence is the worst possible time to move anything. */}
      {/* Keyed, but NOT inside an AnimatePresence: `mode="wait"` holds the next
          question back until the old one has finished leaving, which adds a third
          of a second to every card in a twelve-card sitting. Re-keying alone
          re-runs `initial -> animate`, so the new card fades up immediately while
          the panes below ease to their new heights.

          Opacity ONLY. A y-offset leaves a transform on this element, and a
          transformed ancestor becomes the containing block for position:sticky —
          which would silently kill the sticky question pane inside it. */}
      <div
        key={listeningKey ?? card.id}
        className={embedded ? undefined : 'mb-card-in mb-session-workspace'}
        data-focus={waysInFocusMode}
        onScroll={paperLayout && !embedded ? event => {
          const under = event.currentTarget.scrollTop > 4;
          setUnderBar(previous => (previous === under ? previous : under));
        } : undefined}
        style={embedded ? undefined : {
          maxWidth: waysInFocusMode ? COLUMN : wide ? SURFACE : COLUMN,
          margin: '0 auto', padding: '38px 16px 0',
          display: 'flex', alignItems: 'flex-start',
          gap: wide ? 32 : 0, flexDirection: wide ? 'row' : 'column',
        }}
      >
      {paperLayout && !embedded && (() => {
        const shownTotal = studyReview ? queue.length : exerciseTotal;
        const now = studyReview ? position + 1 : Math.min(distinctDone + 1, exerciseTotal);
        return (
          <div className="mb-p-progress" data-under={underBar || undefined}>
            <h2 ref={studyTitleRef} tabIndex={studyReview ? -1 : undefined} className="mb-p-progress-label">
              <span>{studyReview ? studyReview.topicTitle(assessmentCard) : reviewPoolLabel || subjectLabel}</span>{' '}
              <span className="mb-p-progress-count">· {now} / {shownTotal}</span>
            </h2>
            <span className="mb-p-steps" aria-hidden="true">
              {Array.from({ length: Math.min(shownTotal, 24) }, (_, i) => <i key={i} data-on={i < now || undefined} />)}
            </span>
          </div>
        );
      })()}
      {!embedded && <div
        ref={questionPaneRef}
        data-testid="mark-bank-question-pane"
        hidden={waysInFocusMode}
        style={{
        width: wide ? QUESTION_W : '100%',
        maxWidth: '100%',
        flex: '0 0 auto',
        // Stays put while the marking points scroll beneath it: the exact wording
        // is the evidence a student marks against, so it must never leave view.
        position: wide ? 'sticky' : 'static', top: 96, scrollMarginTop: 74,
      }}>
        {/* The question card is built like the top of a small stack of
            papers: the white sheet with its ink border, and behind it two
            flat accent sheets of the SAME SIZE, offset on opposite diagonals
            — one up-left, one down-right. Each shows only the L-shaped band
            the card leaves uncovered, so every visible edge either hugs the
            card or ends in a square cut where a real sheet's corner would
            be; nothing terminates in mid-air. Both layers are filled bands
            of identical weight and colour — siblings — because a hairline
            paired with a slab reads as two unrelated marks, not a stack.

            The colour is a flat white-mixed tint of the accent, not full
            orange: on this light page a full-strength band out-shouts the
            question text, which is the actual content. The geometry carries
            the depth; the tint keeps the frame subordinate. (A concentric
            ring at an even gap is not an alternative — it reads as a focus
            state.)

            Square corners are deliberate and load-bearing. Where an offset
            layer disappears behind the sheet, a straight edge cuts it cleanly —
            at a rounded corner the same stroke emerges mid-curve as a stub and
            reads as a fault. The rest of the screen keeps the system's 14–18px
            radii; this card alone is squared, because it is the one element
            that IS a printed exam paper. */}
        <div className="mb-session-paper" style={{ position: 'relative' }}>
          <div
            aria-hidden
            style={{
              position: 'absolute', inset: '8px -8px -8px 8px',
              background: 'transparent', pointerEvents: 'none',
            }}
          />
          {FRAME === 'stack' ? (
            <div
              aria-hidden
              style={{
                  position: 'absolute', inset: '-8px 8px 8px -8px',
                  background: 'transparent', pointerEvents: 'none',
              }}
            />
          ) : (
            /* 'registration': the up-left layer is a crisp full-accent stroke
               rather than a second tinted sheet — the founder's reference pairs
               a thin stroke with a mass.

               Four bars, not a bordered box, for two reasons. The design guard
               in test/markBankSession.test.tsx forbids coloured left borders in
               this file, and separate bars let each arm stop exactly where it
               should.

               The two long arms run the full width and height of the card, and
               each one TURNS onto the card at its far end — the top arm drops
               FRAME_OFFSET down onto the card's top edge, the left arm runs
               FRAME_OFFSET right onto its left edge. Without those turns the
               arms simply stopped in space and the frame read as a rectangle
               someone had failed to finish. With them the stroke closes onto
               the sheet, so it reads as a register mark tucked behind the
               paper rather than as an unfinished outline. */
            <>
              <div
                aria-hidden
                style={{
                  ...ACCENT_BAR,
                  background: 'transparent',
                  top: -FRAME_OFFSET, left: -FRAME_OFFSET, right: 0, height: STROKE,
                }}
              />
              <div
                aria-hidden
                style={{
                  ...ACCENT_BAR,
                  background: 'transparent',
                  top: -FRAME_OFFSET, right: 0, width: STROKE, height: FRAME_OFFSET,
                }}
              />
              <div
                aria-hidden
                style={{
                  ...ACCENT_BAR,
                  background: 'transparent',
                  top: -FRAME_OFFSET, left: -FRAME_OFFSET, bottom: 0, width: STROKE,
                }}
              />
              <div
                aria-hidden
                style={{
                  ...ACCENT_BAR,
                  background: 'transparent',
                  bottom: 0, left: -FRAME_OFFSET, width: FRAME_OFFSET, height: STROKE,
                }}
              />
            </>
          )}
        <MotionDiv className="mb-question-sheet"
          layout={reduced ? false : true}
          transition={{ duration: 0.26, ease: EASE }}
          style={{
            position: 'relative',
            background: 'var(--mb-paper)', overflow: 'hidden', border: `1.5px solid ${MUTED_BORDER}`,
            borderRadius: 16,
            boxShadow: '0 12px 28px rgba(38, 32, 27, .055)',
          }}
        >
          {paperLayout && <div className="mb-p-cite">
            <span className="ui-readout">{assessmentCard.questionRef}</span>
            <span className="ui-readout mb-p-ink3">{noAward ? 'No marks awarded' : confidenceReview ? 'Confidence review' : unpricedSection ? unpricedSectionChip(unpricedSection) : `${assessmentCard.totalMarks} ${marksWord(assessmentCard.totalMarks)}`}</span>
          </div>}
          <div style={{ padding: '16px 18px 18px' }}>
            {!paperLayout && <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 10 }}>
              <span style={{
                font: `700 9.5px/1.5 ${SANS}`, letterSpacing: '.11em',
                textTransform: 'uppercase', color: LABEL,
              }}>
                {subjectLabel} · {levelLabel} · {assessmentCard.year} · {assessmentCard.questionRef.replace(/^\d{4}\s+(HL|OL|FL)\s+/, '')}
              </span>
              {/* Inverted chip: ink as the fill. The text must flip WITH it --
                  --mb-ink goes near-white in dark mode, so hard-coded white
                  left this at 1.11:1. --mb-paper is the exact opposite token. */}
              <span style={{
                font: `700 11.5px/1 ${MONO}`, background: INK, color: 'var(--mb-paper)',
                borderRadius: 6, padding: '5px 8px', fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap',
              }}>
                {noAward ? 'No marks awarded' : confidenceReview ? 'Confidence review' : unpricedSection ? unpricedSectionChip(unpricedSection) : `${assessmentCard.totalMarks}m`}
              </span>
            </div>}

            {assessmentCard.kind === 'question' && assessmentCard.mathematicsScale?.practiceInstruction && (
              <p style={{ margin: '12px 0 0', font: `600 14px/1.6 ${SANS}`, color: INK }}>
                {assessmentCard.mathematicsScale.practiceInstruction}
              </p>
            )}

            {assessmentCard.stem && !printedQuestionReplacesText && (
              /* A printed bullet list keeps one item to a line; a History or
                 Music stem keeps the paper's own line breaks. See stemText. */
              <p style={{ margin: '10px 0 0', font: `400 14.5px/1.6 ${SANS}`, color: INK_2, whiteSpace: 'pre-line' }}>
                {stemKeepsPrintedBreaks(assessmentCard.subjectId, assessmentCard.stem)
                  ? stemWithPrintedBreaks(assessmentCard.stem)
                  : stemWithListBreaks(assessmentCard.stem)}
              </p>
            )}

            {printedSource && printedPaperFileid && <SourceMaterialReader
              key={assessmentCard.id} source={printedSource} subjectId={assessmentCard.subjectId}
              questionRef={assessmentCard.questionRef} year={assessmentCard.year}
              paperFileid={printedPaperFileid} embedded
            />}

            {/* The printed extract in place of the typed words; the words stay for a screen reader. */}
            {printedWordsOnCut && <>
              <p className="sr-only">{[assessmentCard.stem, assessmentCard.questionText].filter(Boolean).join(' ')}</p>
              {onCardSourceReaders}
            </>}

            {questionFigure && (
              /* The SEC's own print of the question — setup, notation and
                 diagram exactly as the paper sets them. It replaces the text
                 stem AND the retyped ask: re-telling either alongside the
                 print could only duplicate or contradict it. */
              <figure style={{ margin: '14px 0 0' }}>
                {/* Opens full screen to zoom: a wide crop sets 7.5-10 px text on a phone. */}
                <FigureZoom
                  src={figureUrl(questionFigure.src)} alt={questionFigure.alt}
                  imgStyle={{ maxWidth: '100%', maxHeight: 720, objectFit: 'contain', display: 'block' }}
                  kicker={printedQuestionReplacesText ? 'Printed question' : 'Figure'}
                  caption={questionFigure.attribution}
                  captionStyle={{ marginTop: 6, font: `400 10.5px/1.4 ${SANS}`, color: LABEL }}
                />
              </figure>
            )}

            {/* The recording stays playable when the SEC's printed question replaces
                the typed text (a Japanese listening crop): hiding it withheld the one
                thing the student has to hear. */}
            {printedQuestionReplacesText && audioMaterial && <AudioSourcePlayer source={audioMaterial} onAvailabilityChange={updateAudio} />}
            {/* The picture prints the question and its boxes; the boxes a student can press are these. */}
            {printedQuestionReplacesText && assessmentCard.questionChoices && <FrenchQuestionChoices key={assessmentCard.id} options={assessmentCard.questionChoices} pick={assessmentCard.questionChoicesPick} />}
            {assessmentCard.videoMaterial && <VideoSourcePlayer source={assessmentCard.videoMaterial} onAvailabilityChange={updateVideo} />}
            {!printedQuestionReplacesText && (audioMaterial && listeningScoredAlone(assessmentCard) ? (
              <>
                <AudioSourcePlayer source={audioMaterial} onAvailabilityChange={updateAudio} />
                {/* Music keeps its listening booklet. Language cards may open their
                    original question, while transcripts remain hidden. French's
                    existing reader placement follows the question below. */}
                {assessmentCard.subjectId === 'music' ? sourceReaders
                  : assessmentCard.subjectId !== 'french' && listeningQuestionReaders}
                {assessmentCard.partChoices
                  ? <PartQuestionChoices key={assessmentCard.id} text={assessmentCard.questionText} parts={assessmentCard.partChoices}
                    renderText={text => <QuestionText text={text} />} />
                  : <QuestionText text={assessmentCard.questionChoices ? assessmentCard.questionText.split('\n')[0] : assessmentCard.questionText} />}
                {assessmentCard.questionChoices && <FrenchQuestionChoices key={assessmentCard.id} options={assessmentCard.questionChoices} pick={assessmentCard.questionChoicesPick} />}
              </>
            ) : audioMaterial ? (
              <>
                <AudioSourcePlayer source={audioMaterial} onAvailabilityChange={updateAudio} />
                {sourceReaders}
                <ListeningQuestionSet cards={listeningCards} />
              </>
            ) : assessmentCard.partChoices ? (
              <>
                {sourceReadersBeforeParts.length > 0 && <div data-testid="mb-sources-before-parts" style={{ marginBottom: 20 }}>{sourceReadersBeforeParts}</div>}
                <PartQuestionChoices key={assessmentCard.id} text={assessmentCard.questionText} parts={assessmentCard.partChoices}
                  renderText={text => <QuestionText text={text} />} />
              </>
            ) : (assessmentCard.subjectId === 'french' || assessmentCard.subjectId.startsWith('jc-')) && assessmentCard.questionChoices ? <>
              <QuestionText text={assessmentCard.subjectId === 'french' ? assessmentCard.questionText.split('\n')[0]
                : textBeforeChoices(assessmentCard.questionText, assessmentCard.questionChoices)} />
              <FrenchQuestionChoices key={assessmentCard.id} options={assessmentCard.questionChoices} pick={assessmentCard.questionChoicesPick} />
            </> : <QuestionText text={assessmentCard.questionText} />)}

            {assessmentCard.practiceFocus && <p style={{ marginTop: 12, color: INK, fontWeight: 700 }}>
              Practise: {assessmentCard.practiceFocus}
            </p>}

            {/* Listening cards place their readers beside the recording, above. */}
            {!readersSitWithRecording && !printedWordsOnCut && sourceReadersUnderQuestion}

            {figure && !(mathematicsCard && figure.solution) && (revealed || !figure.solution) && (
              /* The crop sits directly on the sheet — no third box competing
                 with the card's own border. A full-bleed hairline rule marks
                 where our typesetting ends and the SEC's print begins.
                 A SOLUTION crop waits for the reveal: the scheme's worked
                 answer printed in the question area answers the question for
                 the student before they have tried it. */
              <figure style={{ margin: '16px -18px 0', padding: '14px 18px 0', borderTop: `1px solid ${HAIRLINE_2}` }}>
                <FigureZoom
                  src={figureUrl(figure.src)} alt={figure.alt}
                  imgWrapStyle={{ textAlign: 'center' }}
                  imgStyle={{ maxWidth: '100%', maxHeight: 640, objectFit: 'contain', display: 'inline-block' }}
                  /* 640, not 340: a Maths figure is a worked solution to be READ, and
                     a tall one shrank to a 126px-wide thumbnail. Both bounds only ever
                     shrink an image, so a wide diagram -- already limited by width --
                     is unaffected and nothing is upscaled into blur. */
                  kicker={figure.solution ? 'Marking scheme' : 'Figure'}
                  caption={figure.attribution}
                  captionStyle={{ marginTop: 8, font: `400 10.5px/1.4 ${SANS}`, color: LABEL }}
                />
              </figure>
            )}

            {/* main's #441 gives the link the archive's own subject and edition (originalPaperHref); the design opens it in place, with the forward arrow. */}
            {paperLayout && assessmentCard.paperFileid && <a className="mb-original-paper" {...inPlaceLinkProps(originalPaperHref(assessmentCard) ?? '', openInPlace)}>Open original paper<Arrow meaning="forward" /></a>}
            {/* The single model (atlasModel.ts): the card knows its Topic Atlas question and heading. */}
            {paperLayout && atlasLink && <a className="mb-original-paper" data-testid="mb-atlas-link" style={{ display: 'flex', marginTop: 10 }} {...inPlaceLinkProps(atlasLink.href, openInPlace)}>In the Topic Atlas: {atlasLink.heading.label} · {atlasLink.question}<Arrow meaning="forward" /></a>}
            {/* Irish listening cards show their readers beside the recording, above. */}
            {!readersSitWithRecording && buttonSourceReaders}

            {answerVariants.length > 0 && (
              <fieldset className="mb-route-chooser">
                <legend className="mb-scheme-label">
                  Match the route you answered
                </legend>
                <p className="mb-scheme-sub">
                  This is one exam question. Choose your example so the reveal shows its exact SEC scheme.
                </p>
                <div className="inline-flex max-w-full flex-wrap items-center gap-1 rounded-xl border border-[var(--outline-soft)] bg-[var(--surface-soft)] p-1">
                  {answerVariants.map(variant => {
                    const selected = answerVariantId === variant.id;
                    return (
                      <button
                        key={variant.id}
                        type="button"
                        aria-pressed={selected}
                        onClick={() => {
                          setAnswerVariantId(variant.id);
                          setClaims({});
                          setPicks({});
                          setSchemeInteracted(false);
                        }}
                        className={`min-h-9 min-w-0 max-w-full shrink-0 whitespace-normal [overflow-wrap:anywhere] rounded-lg border px-3 text-[13px] font-semibold transition-colors ${selected ? 'border-[var(--outline-strong)] bg-[var(--surface-paper)] text-[var(--ink-primary)] shadow-sm' : 'border-transparent text-[var(--ink-muted)] hover:text-[var(--ink-secondary)]'}`}
                      >
                        {variant.label}
                      </button>
                    );
                  })}
                </div>
              </fieldset>
            )}

          </div>
        </MotionDiv>
        </div>
      </div>}

      {/* The scheme pane. Present from the first frame so nothing moves on
          reveal — before it, it holds the tariff and the instruction; after, the
          marking points themselves. */}
      <div className="mb-scheme-pane" style={{
        width: embedded || waysInFocusMode ? '100%' : wide ? SCHEME_W : '100%',
        maxWidth: '100%',
        flex: '0 0 auto',
        /* 14px of visible gap: the question card's accent plate reaches 8px
           below its sheet, so the margin allows for it in single-column mode. */
        marginTop: embedded || waysInFocusMode || wide ? 0 : 22,
      }}>
        <MotionDiv className={embedded ? undefined : 'mb-scheme-sheet'}
          /* The pane still grows from the prompt to the marking points within a
             single card; `layout` eases that instead of snapping to the new size. */
          layout={reduced || embedded ? false : true}
          transition={{ duration: 0.26, ease: EASE }}
          style={embedded ? undefined : {
            background: 'var(--mb-paper)', borderRadius: 16, overflow: 'hidden',
            border: '1.5px solid #383838', boxShadow: '0 12px 28px rgba(38, 32, 27, .045)',
          }}
        >
          {paperLayout && !waysInOpen && <div className="mb-paper-draft"><div className="mb-p-answer-head"><label htmlFor="mark-bank-draft">Your answer</label><span>You can also work on paper</span></div><textarea data-slot="textarea" id="mark-bank-draft" readOnly={revisit} value={drafts[card.id] ?? ''} onChange={event=>setDrafts(previous=>({...previous,[card.id]:event.target.value}))} placeholder="Write your answer here"/></div>}
          {!revealed && !waysInOpen && paperLayout && (
            <TextButton ref={waysInEntryRef} tone="quiet" className="mb-p-waysin" aria-label="Need a way into the question? Open Ways In" onClick={() => setWaysInOpen(true)}>
              Need a way into the question?
            </TextButton>
          )}
          {!revealed && !waysInOpen && !paperLayout && (
            <div className="mb-wi-entry">
              <span>Before the scheme</span>
              <h2>Need a way into the question?</h2>
              <p>
                Focus one line at a time, map the instruction and hold your plan beside the exact SEC wording.
              </p>
              <button
                ref={waysInEntryRef}
                type="button"
                onClick={() => setWaysInOpen(true)}
              >
                Open Ways In
              </button>
              <small>Uses the printed question only. No marking point is opened or inferred.</small>
            </div>
          )}

          {!revealed && waysInOpen && (
            <WaysInPanel
              card={assessmentCard}
              subjectLabel={subjectLabel}
              work={waysInWork}
              setWork={setWaysInWork}
              focusMode={waysInFocusMode}
              onFocusModeChange={focused => {
                setWaysInFocusMode(focused);
              }}
              onClose={closeWaysIn}
            />
          )}

          <AnimatePresence>
            {revealed && (
              <MotionDiv
                key="scheme"
                className="mb-scheme-reveal"
                initial={reduced ? { opacity: 0 } : { opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: reduced ? 0.12 : 0.18, ease: EASE }}
              >
                <fieldset disabled={revisit || Boolean(embedded?.locked)} style={{ padding: embedded ? 0 : '4px 18px 18px', margin: 0, border: 0, minWidth: 0 }}>
                  <WaysInAttemptReview work={waysInWork} card={assessmentCard} subjectLabel={subjectLabel} />
                  <div className="mb-scheme-head" style={{
                    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    padding: '12px 0 9px',
                  }}>
                    {embedded ? <span /> : <span style={{
                      font: `700 9.5px/1.5 ${SANS}`, letterSpacing: '.12em',
                      textTransform: 'uppercase', color: LABEL,
                    }}>
                      The scheme
                    </span>}
                    {isPointCard(assessmentCard) && !wholeResponseAssessment && !mathematicsCard && cardRoutes(assessmentCard.rows).length < 2 && (
                      <button
                        type="button" className="mb-select-all" onClick={claimAll} disabled={!conditionalRequirementsMet(assessmentCard, claims)}
                        style={{
                          background: 'none', border: 'none', padding: 0, cursor: 'pointer',
                          font: `600 11.5px/1.5 ${SANS}`, color: INK_2,
                          borderBottom: `1px solid ${MUTED_BORDER}`,
                        }}
                      >
                        {marksOnly ? 'Select full marks' : 'Select all — I had them all'}
                      </button>
                    )}
                  </div>

                  {answerSourceReaders}

                  {/* Studio owns the question pane and withholds solution crops
                      while answering. Its embedded marking pane must restore
                      the actual scheme figure after reveal, with the same reader. */}
                  {embedded && figure?.solution && !mathematicsCard && (
                    <figure style={{ margin: 'var(--space-4, 16px) 0', padding: 0 }}>
                      <FigureZoom
                        src={figureUrl(figure.src)} alt={figure.alt}
                        imgWrapStyle={{ textAlign: 'center' }}
                        imgStyle={{ maxWidth: '100%', maxHeight: 640, objectFit: 'contain', display: 'inline-block' }}
                        kicker="Marking scheme"
                        caption={figure.attribution}
                        captionStyle={{ marginTop: 'var(--space-2, 8px)', font: `400 13px/1.4 ${SANS}`, color: LABEL }}
                      />
                    </figure>
                  )}

                  {isNoSchemeCard(assessmentCard) ? (
                    /* No scheme was published for this paper (PLAN R4): the
                       card says so and offers nothing to claim. Its one row
                       is the fixed line; its note, where there is one, is
                       what the SEC archive holds instead. */
                    <section
                      aria-label="No marking scheme"
                      data-testid="mark-bank-no-scheme"
                      style={{
                        display: 'grid', gap: 7, padding: '13px 14px', borderRadius: 12,
                        border: `1.5px solid ${MUTED_BORDER}`, background: 'var(--mb-raised)',
                      }}
                    >
                      <p style={{ margin: 0, font: `600 18px/1.3 ${SERIF}`, color: INK }}>{NO_SCHEME_PUBLISHED}</p>
                      <p style={{ margin: 0, font: `400 13px/1.5 ${SANS}`, color: INK_2 }}>
                        This question cannot be scored here: there is no answer and no marking to check yours against.
                        {' '}On the paper it is worth {assessmentCard.totalMarks} marks.
                      </p>
                      {isPointCard(assessmentCard) && assessmentCard.rows[0]?.contextNote && (
                        <p style={{ margin: 0, font: `400 12px/1.5 ${SANS}`, color: MUTED }}>{assessmentCard.rows[0].contextNote}</p>
                      )}
                    </section>
                  ) : mathematicsCard ? (
                    <MathematicsScalePanel card={mathematicsCard}
                      selected={rubricScores.mathematics}
                      onSelect={marks => setRubricScore('mathematics', marks)}
                      componentScores={rubricScores}
                      onComponentSelect={(id, marks) => setRubricScore(`mathematics:${id}`, marks)} />
                  ) : isPointCard(assessmentCard) ? (
                    <>
                      {/* The scheme's own conditions on its marks (#513). In the approved design
                          a check that carries no marks is the flag check the scheme already
                          uses (.mb-language-flag), and its words are the scheme's secondary line. */}
                      {assessmentCard.conditionalMarks && (
                        <section aria-label="Conditions for the published marks" className="mb-conditions">
                          <p className="mb-scheme-sub" style={{ whiteSpace: 'pre-line' }}>{assessmentCard.conditionalMarks.sourceText}</p>
                          {assessmentCard.conditionalMarks.requirements.map(requirement => (
                            <label key={requirement.id} className="mb-language-flag mb-condition">
                              <input type="checkbox" aria-label={requirement.label}
                                checked={claims[conditionalRequirementId(requirement.id)] === 'yes'}
                                onChange={event => {
                                  const checked = event.currentTarget.checked;
                                  studyReview?.onCue('tap'); setSchemeInteracted(true);
                                  setClaims(previous => changeConditionalRequirement(assessmentCard, previous, requirement.id, checked));
                                }} />
                              <span>{requirement.label}</span>
                            </label>
                          ))}
                          <p className="mb-scheme-sub">These checks carry no marks. Changing a check clears the affected awards so you can assess them again.</p>
                          {!conditionalRequirementsMet(assessmentCard, claims) && assessmentCard.conditionalMarks.unitGroups?.map(group => (
                            <p key={group.rowIds.join(':')} className="mb-scheme-sub">{group.guidanceWithoutAll}</p>
                          ))}
                          {!conditionalRequirementsMet(assessmentCard, claims) && assessmentCard.conditionalMarks.rows.map(limit => (
                            <p key={limit.rowId} className="mb-scheme-sub">{limit.guidanceWithoutAll}</p>
                          ))}
                        </section>
                      )}
                      <div className="mb-scheme-intro" hidden={Boolean(embedded) && !wholeResponseAssessment} style={{ margin: '0 0 14px', padding: '0 0 13px', borderBottom: `1px solid ${HAIRLINE_2}` }}>
                        <p style={{ margin: 0, font: `600 18px/1.3 ${SERIF}`, color: INK }}>
                          {wholeResponseAssessment
                            ? 'Check your complete response.'
                            : marksOnly ? 'Choose your marks.'
                            : hasMarkChoices ? 'Mark your answer.' : 'Select the points you actually got.'}
                        </p>
                        <p style={{ margin: '5px 0 0', font: `400 12px/1.5 ${SANS}`, color: MUTED }}>
                          {unpricedSection?.notation
                            ? 'Compare your answer with the scheme below. The examiner marks these parts together.'
                            : wholeResponseAssessment
                            ? referenceAnswer
                              ? 'Use the published guidance to review your complete response.'
                              : 'Compare your answer with the guidance and examples below. Tick each part you completed, then choose your grade for the full response.'
                            : hasMarkChoices
                              ? `${marksOnly
                                ? 'Compare your answer with the published guidance, then choose the marks for each part.'
                                : 'Select the points that appeared in your answer and use the published guidance to choose marks for the remaining parts.'} ${studyReview
                                ? 'Then continue to the next question.'
                                : 'This gives you a mark-based suggestion; you can still choose your own grade below.'}`
                              : studyReview ? 'Tap every point that appeared in your answer, then continue to the next question.'
                              : 'Tap every point that appeared in your answer. This gives you a mark-based suggestion; you can still choose your own grade below.'}
                        </p>
                      </div>

                      {referenceAnswer ? (
                        <section aria-label="Published answer guidance">
                          {assessmentCard.rows.map(row => (
                            <p key={row.id} dir="auto" style={{ margin: '0 0 14px', font: `400 13.5px/1.5 ${SANS}`, color: INK_2, whiteSpace: 'pre-line', overflowWrap: 'anywhere' }}>
                              {row.noteBeforeAnswer && row.contextNote && <span style={{ display: 'block', marginBottom: 6, color: MUTED }}>{row.contextNote}</span>}
                              {row.printedAnswer && <span className="mb-printed-answer" style={{ display: 'block', marginBottom: 6 }}>{row.printedAnswer}</span>}
                              {!row.noteBeforeAnswer && row.contextNote && <span style={{ display: 'block', marginBottom: 6, color: MUTED }}>{row.contextNote}</span>}
                              {row.verbatim}{row.accepts?.length ? ` or ${row.accepts.join(' or ')}` : ''}
                            </p>
                          ))}
                        </section>
                      ) : routeDisplayOrder(assessmentCard.rows).map(i => {
                        const row = assessmentCard.rows[i];
                        const id = rowId(row, i);
                        const taskGroup = assessmentCard.taskGroups?.find(group => group.rowIds[0] === id);
                        const routeHead = routeHeadAt(assessmentCard.rows, i);
                        const unitLimit = conditionalUnitLimit(assessmentCard, row, rowClaims);
                        const displayedRow = row.noteBeforeAnswer ? { ...row, contextNote: undefined } : row;
                        return (
                          <React.Fragment key={id}>
                          {taskGroup && (
                            <h3 className="mb-task-head">
                              {taskGroup.label} · {taskGroup.marks} {marksWord(taskGroup.marks)}
                            </h3>
                          )}
                          {routeHead && <RouteHeading head={routeHead} taken={routeTaken} onSelectAll={claimRoute} />}
                          {row.noteBeforeAnswer && row.contextNote && (
                            <p className="mb-scheme-sub mb-answer-context" dir="auto" style={{ whiteSpace: printedLines(row.contextNote) }}>
                              {row.contextNote}
                            </p>
                          )}
                          {row.printedAnswer && (
                            <p className="mb-criterion-name mb-printed-answer" dir="auto" style={{ whiteSpace: 'pre-line', margin: '14px 0 6px' }}>
                              {row.printedAnswer}
                            </p>
                          )}
                          {unitLimit && <p className="mb-scheme-sub mb-condition-limit">
                            Only {unitLimit.maximumPositiveWithoutAll} units may receive marks until all question requirements are addressed. Set another credited unit to 0 before awarding marks here.
                          </p>}
                          {isNoticeRow(row, assessmentCard.rows) ? <SchemeNotice row={displayedRow} /> : <MarkRowView
                            row={assessmentCard.conditionalMarks ? { ...displayedRow, permittedMarks: conditionalPermittedMarks(assessmentCard, row, rowClaims) } : displayedRow} id={id} index={i}
                            wholeResponse={wholeResponseAssessment}
                            keepLines={assessmentCard.subjectId === 'history'}
                            claim={claimOf(id)}
                            showMarks={showsRowMarks(assessmentCard)}
                            blocked={
                              !prerequisiteMet(row, rowClaims)
                              || (!!row.route && !!routeTaken && row.route !== routeTaken)
                            }
                            blockedReason={
                              // A route the student did not take says so once, under
                              // its heading (RouteHeading), not under every row.
                              !!row.route && !!routeTaken && row.route !== routeTaken
                                ? ''
                                : !prerequisiteMet(row, rowClaims)
                                  ? 'This mark requires the earlier answer linked to it in the scheme.'
                                  : undefined
                            }
                            reduced={reduced}
                            picks={picks[id] ?? []}
                            takenElsewhere={takenByRow[id]}
                            partClaims={row.parts ? Object.fromEntries(row.parts.map(part => [part.id, rowClaims[partClaimId(id, part.id)] ?? 'no'])) : undefined}
                            answerLanguageRule={assessmentCard.answerLanguageRule}
                            languageClaims={rowClaims}
                            onClaim={setClaim}
                            onPick={togglePick}
                          />}
                          </React.Fragment>
                        );
                      })}

                      {assessmentCard.questionBonus && (
                        <div style={{ marginTop: 18, paddingTop: 12, borderTop: `1px solid ${HAIRLINE_2}` }}>
                          <h3 style={{ margin: '0 0 8px', font: `600 16px/1.4 ${SERIF}`, color: INK }}>Question bonus</h3>
                          <MarkRowView
                            row={assessmentCard.questionBonus}
                            id={assessmentCard.questionBonus.id}
                            index={assessmentCard.rows.length}
                            claim={claimOf(assessmentCard.questionBonus.id)}
                            showMarks={true}
                            blocked={false}
                            reduced={reduced}
                            picks={[]}
                            answerLanguageRule={assessmentCard.answerLanguageRule}
                            languageClaims={rowClaims}
                            onClaim={setClaim}
                            onPick={togglePick}
                          />
                        </div>
                      )}

                      {assessmentCard.answerLanguageRule && <p style={{ font: `400 12px/1.5 ${SANS}`, color: MUTED }}>
                        {assessmentCard.answerLanguageRule.sourceText}
                      </p>}
                      {assessmentCard.extraneousMaterialRule && <div>
                        <label className="mb-language-flag">
                          <input type="checkbox" aria-label={assessmentCard.extraneousMaterialRule.conditionLabel
                            ?? 'Strong evidence of extraneous material in this response'}
                            checked={rowClaims[extraneousMaterialClaimId] === 1}
                            onChange={event => setClaim(extraneousMaterialClaimId, event.currentTarget.checked ? 1 : 0)} />
                          <span>{assessmentCard.extraneousMaterialRule.conditionLabel
                            ?? 'Strong evidence of extraneous material'} · half credit</span>
                        </label>
                        <p style={{ font: `400 12px/1.5 ${SANS}`, color: MUTED }}>
                          {assessmentCard.extraneousMaterialRule.sourceText}
                        </p>
                      </div>}

                      {/* Said only of a split that falls: "4 + 4" pays every answer
                          the same, and "higher than the rest" would be false of it. */}
                      {!confidenceReview && !unpricedSection && !referenceAnswer
                        && assessmentCard.tariffModel.kind === 'orderedSplit' && descendingSplit(assessmentCard.tariffModel.notation) && (
                        <p style={{ margin: '2px 0 0', font: `400 12px/1.45 ${SANS}`, color: MUTED }}>
                          The examiner marks the first correct answers higher than the rest
                          ({assessmentCard.tariffModel.notation}) — so what these are worth depends on how many you got.
                        </p>
                      )}
                      {noAward ? (
                        <section aria-label="Published no-award instruction" data-testid="mark-bank-no-award">
                          <p className="mb-scheme-sub">{noAward.sourceText}</p>
                          <p className="mb-scheme-sub">
                            The scheme awards no marks for this question. You can practise it and compare
                            your answer with the published answer above. It is excluded from mark totals and accuracy.
                          </p>
                        </section>
                      ) : unpricedSection ? (
                        /* The paper prices the section, not this question
                           (CARD-STANDARD 10i): the fixed line, filled from the
                           card, and nothing scored. */
                        <section
                          aria-label="No marks for this question on its own"
                          data-testid="mark-bank-unpriced-section"
                          style={{
                            display: 'grid', gap: 7, marginTop: 4, padding: '13px 14px', borderRadius: 12,
                            border: `1.5px solid ${MUTED_BORDER}`, background: 'var(--mb-raised)',
                          }}
                        >
                          <p style={{ margin: 0, font: `600 16px/1.35 ${SERIF}`, color: INK }}>{unpricedSectionLine(unpricedSection)}</p>
                          <p style={{ margin: 0, font: `400 13px/1.5 ${SANS}`, color: INK_2 }}>
                            This question cannot be scored here: it has no marks of its own to check yours against.
                            {' '}Compare your answer with the scheme's above, then choose how it went.
                          </p>
                        </section>
                      ) : assessmentCard.tariffModel.kind === 'questionTotal' && (
                        <p style={{ margin: '2px 0 0', font: `400 12px/1.45 ${SANS}`, color: MUTED }}>
                          {referenceAnswer ? <>
                            This question carries {assessmentCard.totalMarks} marks on the paper. Compare your complete answer with the published guidance,
                            then choose how securely you answered.
                          </> : confidenceReview ? <>
                            Review your complete answer against the source guidance and required parts above,
                            then choose how securely you answered.
                          </> : <>
                            Assess your complete answer against the {assessmentCard.totalMarks}-mark total.
                            Check the required parts above, then choose how securely you answered.
                          </>}
                        </p>
                      )}
                      {assessmentCard.tariffModel.kind === 'bestNofParts' && (
                        <p style={{ margin: '2px 0 0', font: `400 12px/1.45 ${SANS}`, color: MUTED }}>
                          Answer any {assessmentCard.tariffModel.answer} of these {assessmentCard.tariffModel.ofParts} —
                          {' '}{assessmentCard.tariffModel.perPart} {marksWord(assessmentCard.tariffModel.perPart)} each.
                        </p>
                      )}
                      {/* NextStepUni's own notes on using the card, never the scheme's, under
                          the same app label a grid card's carry (FrenchRubricPanel). */}
                      {assessmentCard.practiceNotes && assessmentCard.practiceNotes.length > 0 && (
                        <section className="mb-french-practice" aria-label="NextStepUni practice notes">
                          <p className="mb-french-eyebrow">NextStepUni practice notes</p>
                          <p className="mb-french-practice-source">Our guidance for using this card. Not part of the SEC marking scheme.</p>
                          <ul>{assessmentCard.practiceNotes.map((text, index) => <li key={index}>{text}</li>)}</ul>
                        </section>
                      )}
                    </>
                  ) : (
                    <RubricPanel
                      card={assessmentCard}
                      scores={rubricScores}
                      requirementChecks={requirementChecks}
                      onScore={setRubricScore}
                      onRequirement={toggleRequirement}
                    />
                  )}

                  {labelKey && <LabelKeyPanel keys={labelKey} />}

                  {!embedded && <p className="mb-scheme-cite">
                    {assessmentCard.schemeCitation}
                  </p>}
                </fieldset>
              </MotionDiv>
            )}
          </AnimatePresence>
        </MotionDiv>
      </div>
      </div>

      {/* The interval whisper lives OUTSIDE the grade bar on purpose. Grading
          advances the card and closes the scheme, so anything rendered inside
          the bar unmounts at exactly the moment it has something to say — the
          message would only ever be seen by a student who tapped through fast
          enough to keep the bar alive. The schedule speaks on its own surface. */}
      {/* ONE bottom rail, not three fixed siblings competing for bottom: 0.
          The whisper STACKS above the action rather than replacing it — an
          earlier arrangement suppressed the reveal button for the 1.1s the
          whisper was on screen, so the next card briefly had no way in. */}
      <div className="mb-session-rail" ref={railRef} style={embedded ? { display: 'none' } : {
        position: 'fixed', left: 0, right: 0, bottom: 0, zIndex: 2,
        background: '#FFFFFF', borderTop: `1px solid ${HAIRLINE_2}`,
        boxShadow: '0 -10px 30px rgba(38, 32, 27, .045)',
      }}>
        {/* A plain element with a CSS fade, for the same reason as the card: an
            animated HEIGHT that stalls leaves the sentence sliced in half by the
            rail's edge, which is exactly what it did. It appears when the
            schedule has something to say and disappears when the timer clears
            it — no exit animation to get stuck partway. */}
        {whisper && (
          <p
            key={whisper}
            className="mb-card-in mb-whisper"
            style={{
              maxWidth: wide ? SURFACE : COLUMN, margin: '0 auto', padding: '12px 16px 0',
              font: `500 13.5px/1.45 ${SANS}`, color: SUCCESS_TEXT,
            }}
          >
            {whisper}
          </p>
        )}

        {/* The action. Reveal and grade occupy the same band, so nothing shifts
            at the moment the student's attention moves to the marking points. */}
        {mediaBlocked && <div style={{ maxWidth: wide ? SURFACE : COLUMN, margin: '0 auto', padding: '12px 16px' }}>
          <p role="status" className="t-sub" style={{ margin: '0 0 8px' }}>
            {mediaFailed ? 'The required recording is unavailable.' : 'The required recording has not loaded yet.'}
            {' '}You can read the marking guidance or skip this question. No attempt will be saved.
          </p>
          {!studyReview && <UiButton onClick={skipUnavailableMedia}>Skip question</UiButton>}
        </div>}
        {!revealed && (
          <div className="mb-reveal-area" style={{ padding: `16px 16px calc(16px + var(--sab, 0px))` }}>
            <div className="mb-reveal-inner" style={{ maxWidth: wide ? SURFACE : COLUMN, margin: '0 auto' }}>
              {studyReview?.requireAttempt && !mediaBlocked && <label className="mb-starting-attempt">
                <input type="checkbox" checked={paperAttempts[card.id] ?? false}
                  onChange={event => setPaperAttempts(previous => ({ ...previous, [card.id]: event.target.checked }))} />
                I tried this on paper or in my head, even if I couldn’t recall an answer.
              </label>}
              <button
                type="button"
                className="mb-reveal-button"
                autoFocus={answerVariants.length === 0}
                // Focus lands here on arrival as it always did, without a ring until a key is pressed (area 9).
                data-quiet-focus={answerVariants.length === 0 ? quietFocus() : undefined}
                disabled={(!mediaBlocked && needsAttempt) || (answerVariants.length > 0 && !answerVariantId)}
                // Clear any lingering whisper so the schedule note for the card
                // just graded does not hang over the one now in front of them.
                onClick={() => {
                  setWhisper(null);
                  setWaysInOpen(false);
                  setWaysInFocusMode(false);
                  setSchemeInteracted(false);
                  studyReview?.onCue('complete');
                  revealedAtRef.current = Date.now();
                  setRevealed(true);
                }}
                style={{
                  width: '100%', padding: '15px 18px', borderRadius: 12,
                  background: ACCENT, color: '#FFFFFF', border: 'none',
                  boxShadow: '0 5px 14px rgba(181,77,20,.22)',
                  font: `650 15px/1 ${SANS}`,
                  cursor: (!mediaBlocked && needsAttempt) || (answerVariants.length > 0 && !answerVariantId) ? 'not-allowed' : 'pointer',
                  opacity: (!mediaBlocked && needsAttempt) || (answerVariants.length > 0 && !answerVariantId) ? .48 : 1,
                }}
              >
                {!mediaBlocked && needsAttempt ? 'Try the question first'
                  : answerVariants.length > 0 && !answerVariantId
                  ? 'Choose your answer route first'
                  : 'Reveal the marking scheme'}
              </button>
              {paperLayout && !studyReview && <p className="mb-p-reveal-note">Write an answer. Then open the scheme.</p>}
            </div>
          </div>
        )}

      {studyReview && <div className="sq-question-actions">
        <span aria-live="polite">{revisit ? 'Reviewing your answers' : mediaBlocked ? 'No attempt will be saved.' : revealed ? assessmentPending ? 'Assessment not finished. You can continue without assessed marks.' : referenceAnswer ? 'Compare your answer with the published guidance. Marks are not calculated for this task.' : `${got} / ${total} self-assessed marks` : 'Try the question before revealing the scheme.'}</span>
        <div>
          {!revisit && <UiButton size="lg" onClick={() => advanceStudy()}>Skip question</UiButton>}
          {revealed && (!mediaBlocked || revisit) && <UiButton kind="main" size="lg" onClick={() => revisit ? advanceStudy() : commit(assessmentPending ? 'shaky' : suggested)}>
            {position + 1 < queue.length ? 'Next question' : revisit ? 'Back to summary' : 'See review summary'}
          </UiButton>}
        </div>
      </div>}

      {/* Grade bar. Solid white, never translucent — blurred glass over a
          saturated colour goes muddy and reads as generated UI. */}
      {revealed && !studyReview && !mediaBlocked && (
        <div className="mb-grade-area" style={{ padding: `12px 16px calc(12px + var(--sab, 0px))` }}>
          <div className="mb-grade-inner" style={{ maxWidth: wide ? SURFACE : COLUMN, margin: '0 auto' }}>
            {showsRowMarks(assessmentCard) && (
              /* Never "you left 6 marks behind". Same information, but the
                 student is not the subject of a failure verb — and naming the
                 points turns the tally into a revision list instead of a
                 verdict. An unclaimed point is neutral, so this band is too. */
              <div className="mb-unclaimed" data-all={left === 0 || undefined} style={{
                marginBottom: 10, padding: '8px 11px', borderRadius: 10,
                background: left === 0 ? SUCCESS_TINT : 'var(--mb-raised)',
                color: left === 0 ? SUCCESS_TEXT : INK_2,
                font: `500 12px/1.5 ${SANS}`,
              }}>
                {/* Whole-response criteria can be paragraphs long. This is a
                    summary; the full wording remains in the scheme above. The
                    clamp sits INSIDE the padding: clamped on the padded box, a
                    fourth line showed through the bottom padding. */}
                <div data-testid="mark-bank-unclaimed-summary" style={{
                  display: '-webkit-box', WebkitBoxOrient: 'vertical',
                  WebkitLineClamp: 3, overflow: 'hidden',
                }}>
                {left === 0 ? (
                  <span style={{
                    font: `700 9.5px/1.5 ${SANS}`, letterSpacing: '.11em', textTransform: 'uppercase',
                  }}>
                    All {total} marks. Nothing left behind.
                  </span>
                ) : (
                  <>
                    <span style={{ color: MUTED }}>Not claimed yet · </span>
                    <span style={{ font: `700 13px/1 ${MONO}`, fontVariantNumeric: 'tabular-nums' }}>
                      <Tally value={left} reduced={reduced} />
                    </span>
                    <span style={{ color: MUTED }}>{left === 1 ? ' mark' : ' marks'}</span>
                    {unclaimedNames.length > 0 && (
                      <>
                        {' · '}
                        {unclaimedNames.join(' · ')}
                        {unclaimedMore > 0 && <span style={{ color: MUTED }}> and {unclaimedMore} more</span>}
                      </>
                    )}
                  </>
                )}
                </div>
              </div>
            )}

            <AnimatePresence mode="wait">
              {(
                <MotionDiv key="grades" className="mb-grade-motion" initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.18 }}>
                  <p id="mark-bank-grade-guidance" style={{ margin: '0 0 9px', font: `400 12px/1.45 ${SANS}`, color: INK_2 }}>
                    {isNoSchemeCard(assessmentCard) || unpricedSection || noAward
                      ? <>Nothing on this card can be scored, so there is no suggestion. Choose how it went yourself.</>
                      : referenceAnswer
                      ? <>Compare your complete response with the published guidance, then choose how securely you answered. Marks are not calculated for this task.</>
                      : mathematicsCard
                      ? !schemeInteracted
                        ? <>No credit selected yet. Use the SEC {mathematicsCard.mathematicsScale.methods ? 'step marks' : 'scale'} above for a mark-based suggestion, or choose your own grade now.</>
                        : <>Your SEC {mathematicsCard.mathematicsScale.methods ? 'award' : 'scale award'} is {got} of {total} marks — that looks like {GRADE_COPY[suggested]}.</>
                      : !schemeInteracted
                      ? isRubricCard(assessmentCard)
                        ? <>No {rubricLabel} placement selected yet. Use the SEC grid above for a mark-based suggestion, or choose your own grade now.</>
                        : confidenceReview
                          ? <>Compare your response with the scheme, then choose how securely you answered. Marks are not calculated for this task.</>
                          : hasMarkChoices
                            ? <>{marksOnly ? 'No marks selected yet.' : 'Nothing selected yet.'} Use the guidance above for a mark-based suggestion, or choose your own grade now.</>
                            : <>No points selected yet. Select them above for a mark-based suggestion, or choose your own grade now.</>
                      : numericAssessmentPending && !allocationPlacementPending
                        ? <>Your assessment is not finished. Choose marks for each remaining part for a mark-based suggestion, or choose your own grade now.</>
                      : isRubricCard(assessmentCard)
                        ? placementPending
                          ? assessmentCard.rubric.system === 'translation'
                            ? <>Your unit-by-unit marking is not finished. Mark every unit for a mark-based suggestion, or choose your own grade now.</>
                            : assessmentCard.rubric.system === 'politics'
                              ? <>Your Politics and Society placement is not finished. Place each remaining part on its bands for a mark-based suggestion, or choose your own grade now.</>
                            : <>Your {rubricLabel} placement is not finished. Place the whole answer on an OE band for a mark-based suggestion, or choose your own grade now.</>
                          : <>Your {rubricLabel} placement is {got} of {total} marks — that looks like {GRADE_COPY[suggested]}.</>
                        : allocationPlacementPending
                          ? <>Your assessment is not finished. Assess each published allocation against the full guidance for a mark-based suggestion, or choose your own grade now.</>
                        : showsRowMarks(assessmentCard)
                        ? <>You claimed {got} of {total} marks — that looks like {GRADE_COPY[suggested]}.</>
                        : <>That looks like {GRADE_COPY[suggested]}.</>}
                    <br />
                    <em style={{ color: MUTED }}>You decide. Tap any of the three.</em>
                  </p>
                  {/* Capped and left-aligned under the copy that explains them.
                      Stretching three two-word labels across 1092px gives each a
                      360px hit area and makes the rail read as a toolbar. */}
                  <div className="mb-grades" style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0, 168px))', gap: 8 }}>
                    {(['missed', 'shaky', 'got'] as MarkBankGrade[]).map(g => {
                      const isSuggested = schemeInteracted && !placementPending && !unpricedSection && !referenceAnswer && g === suggested;
                      return (
                        <button
                          key={g}
                          type="button"
                          onClick={() => commit(g)}
                          aria-describedby="mark-bank-grade-guidance"
                          data-suggested={isSuggested || undefined}
                          className="mb-grade-button"
                          style={{
                            padding: '12px 4px', borderRadius: 11, cursor: 'pointer',
                            background: '#FFFFFF', color: INK,
                            border: `${isSuggested ? 2 : 1}px solid ${isSuggested ? INK : MUTED_BORDER}`,
                            // The suggestion is physical, never chromatic: orange
                            // must not come to mean "correct".
                            boxShadow: isSuggested ? `0 3px 0 0 ${INK}` : 'none',
                            transform: isSuggested ? 'translateY(-1px)' : 'none',
                            font: `650 13.5px/1.2 ${SANS}`,
                          }}
                        >
                          {GRADE_COPY[g]}
                        </button>
                      );
                    })}
                  </div>
                </MotionDiv>
              )}
            </AnimatePresence>
          </div>
        </div>
      )}
      </div>

      {confirmExit && (
        <div
          role="dialog"
          aria-modal="true"
          className="mb-exit"
          aria-labelledby="mark-bank-exit-title"
          onKeyDown={event => {
            if (event.key === 'Escape') {
              event.preventDefault();
              closeExitConfirmation();
              return;
            }
            if (event.key !== 'Tab') return;
            const buttons = [keepReviewButtonRef.current, leaveSessionButtonRef.current]
              .filter((button): button is HTMLButtonElement => button !== null);
            if (!buttons.length) return;
            const first = buttons[0];
            const last = buttons[buttons.length - 1];
            if (event.shiftKey && document.activeElement === first) {
              event.preventDefault();
              last.focus();
            } else if (!event.shiftKey && document.activeElement === last) {
              event.preventDefault();
              first.focus();
            } else if (!buttons.includes(document.activeElement as HTMLButtonElement)) {
              event.preventDefault();
              first.focus();
            }
          }}
          style={{
            position: 'fixed', inset: 0, zIndex: 20, display: 'flex', alignItems: 'center', justifyContent: 'center',
            padding: 20, background: 'rgba(26,26,26,.42)',
          }}
        >
          <div style={{ width: '100%', maxWidth: 420, padding: '24px', borderRadius: 14, border: `1.5px solid ${MUTED_BORDER}`, background: 'var(--mb-paper)', boxShadow: 'none' }}>
            <span className="mb-scheme-label">Leave session?</span>
            <h2 id="mark-bank-exit-title" style={{ margin: '6px 0 7px', font: `700 23px/1.2 ${SERIF}`, color: INK }}>Your completed cards are safe.</h2>
            <p style={{ margin: '0 0 18px', font: `400 13.5px/1.55 ${SANS}`, color: MUTED }}>
              You have finished {distinctDone} of {exerciseTotal}. This exercise will stay ungraded and return next time.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 9 }}>
              <UiButton ref={keepReviewButtonRef} kind="main" block autoFocus onClick={closeExitConfirmation}>Keep reviewing</UiButton>
              <UiButton ref={leaveSessionButtonRef} block onClick={onExit}>Leave review</UiButton>
            </div>
          </div>
        </div>
      )}
    </div>
  );
  // In place, inside the host's own sheet: no dialog and no portal.
  if (embedded) return surface;
  if (paperLayout) {
    // A full screen of its own (an over-screen): over the whole window on a phone or when
    // expanded, beside sidebar B otherwise. Escape contracts an expanded card first, then asks
    // before leaving, as the dialog did; Escape inside Ways In closes Ways In.
    const covers = phone || expanded || sideEdge === 0;
    return (
      <OverScreen ref={practiceRef} className="mb-practice" data-expanded={String(expanded)} modal={covers} left={covers ? 0 : sideEdge} away={away}
        label={`Practice: ${studyReview ? studyReview.topicTitle(assessmentCard) : reviewPoolLabel || subjectLabel}`}
        onEscape={() => { if (confirmExit || waysInOpen) return; if (expanded) setExpanded(false); else openExitConfirmation(); }}>
        <KobraScope className="mb-practice-scope">{surface}</KobraScope>
      </OverScreen>
    );
  }
  return createPortal(surface, document.body);
};

export default SessionScreen;
