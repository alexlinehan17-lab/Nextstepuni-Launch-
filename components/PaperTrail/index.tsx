import { catalogueSubject, subjectHasWrittenExam, LCA_SUBJECTS } from '../subjectData';
import { examinationYearFromDate, resolveSubjectId } from '../../curriculumRegistry';
import { peekTopicPractice, clearTopicPractice } from '../../utils/topicLaunch';
import { COLORS } from '../../design/tokens';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — every SEC exam paper and marking scheme, three taps away.
 *
 * IA rules (from the design review of examinations.ie's failure modes):
 *  - Paper and scheme are attributes of ONE exam entity — never separate
 *    branches. Each paper row carries both buttons; the viewer carries a
 *    persistent toggle that keeps your place in each document.
 *  - Year GRID, not dropdown cascades; unavailable years are greyed WITH the
 *    reason, never dead links; every empty state explains itself.
 *  - Human labels only; file sizes shown for students on metered data.
 *  - ≤3 taps cold (subject → year → paper), 1–2 warm (recents rail).
 *
 * Visual register: white archive surfaces, full charcoal outlines, existing
 * orange controls and the shared Source Serif / DM Sans type system.
 */

import { useSubjectAccess } from '../launchpad/SubjectAccess';
import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { ArrowRight, Bookmark } from 'lucide-react';
import { useBackStep, useOptionalNavigation } from '../../contexts/NavigationContext';
import PaperSelection, { LEVEL_LABEL, paperLabel, type YearCell } from './PaperSelection';
import KobraScope from '../approved-ui-runtime';
import { PaperSubjects, PaperSubjectArtwork, PaperSubjectFinder } from './PaperSubjects';
import { IconButton, TextButton } from '../ui/Button';
import { List, Row } from '../ui/List';
import './paper-kobra.css';
import './archive.css';
import { baseName, displayName } from '../shared/subjectNames';
import Viewer from './Viewer';
import ImageViewer from './ImageViewer';
import { grammarFor, timingFor } from './subjectMeta';
import { atlasCourseId } from './atlasModel';
import { taggedSubjects, topicsForPaper, type TopicSibling } from './topics';
import { lcaTask } from './lcaTasks';
import { fullPaperQuestionFor } from './physicalEducationTasks';
import { attemptNs } from './attemptStore';
import { examinerInsightsFor } from '../../data/paperTrail/examinerInsights';
import { earlierSyllabusNote, syllabusBoundary, syllabusGridNote, syllabusTag } from '../../data/paperTrail/syllabusChanges';
import WeaknessMap from './WeaknessMap';
import ReviseByTopic from './ReviseByTopic';
import ReviewSession from './ReviewSession';
import StreakStrip from './StreakStrip';
import StreakRow from '../journey/StreakRow';
import { useOptionalProgress } from '../../contexts/ProgressContext';
import CountdownCard from './CountdownCard';
import ProgressDashboard from './ProgressDashboard';
import MockExamBuilder from './MockExamBuilder';
import { LoadingState } from '../ui/SystemState';
import { LoadingSpinner } from '../LoadingSpinner';
import Flashcards from './Flashcards';
import FirstRunCoach from './FirstRunCoach';
import MilestoneCelebration from './MilestoneCelebration';
import { deckStats } from './reviewStore';
import { allMarks } from './attemptStore';
import { composeCoach } from './coach';
import { composeDebrief, debriefSeen, markDebriefSeen } from './debrief';
import { pendingMilestones, acknowledgeMilestone, type Milestone } from './milestones';
import { paperAnswersPath, paperStoragePath, paperUrl } from './storage';
import { archiveHealth } from './archiveHealth';
import { hostedAnchorsUrl, preferredAnswersUrl } from './vaultResolve';
import { isPinned, listPins, listRecentOpens, recordRecentOpen, syncPins, togglePin, type PaperRef } from './recentsStore';
import { recordVisit } from '../lastVisited';
import { toolClosedForCycle } from '../MarkBank/juniorRelease';
import {
  FORMULAE_BOOKLET_LIVE,
  FORMULAE_BOOKLET_PATH,
  FORMULAE_INDEX_PATH,
  FORMULAE_SECTIONS,
  FORMULAE_SUBJECTS,
  type FormulaeHandle,
} from '../../data/paperTrailFormulae';
import { usePaperFinder } from '../../hooks/usePaperFinder';
import { getLinkParam, linkGeneration, linkOpenedInPlace } from '../../utils/inPlaceLink';
import { resolvePaperDeepLink } from './paperDeepLink';
import { findIndexedItem, yearEntryView } from './indexLookup';
import { hasInitialVaultTopic } from './vaultDeepLink';
import {
  PAPER_TRAIL_GAPS,
  PAPER_TRAIL_INDEX,
  PAPER_TRAIL_SUBJECTS,
} from '../../paperTrailData';
import {
  recentKey,
  type PaperEntry,
  type PaperItem,
  type PaperLang,
  type PaperLevel,
  type PaperTrailSubject,
} from '../../types/paperTrail';

/** Student-vernacular names the generator's SEC/profile aliases don't cover. */
const SEARCH_ALIASES: Record<string, string[]> = {
  mathematics: ['maths', 'math'],
  'applied-mathematics': ['applied maths'],
  'physical-education': ['pe', 'lcpe'],
  'religious-education': ['re', 'religion'],
  'politics-and-society': ['politics'],
  'construction-studies': ['construction'],
  'agricultural-science': ['ag science', 'ag sci'],
  'design-and-communication-graphics': ['dcg'],
  'home-economics': ['home ec'],
  'jc-mathematics': ['maths', 'math'],
  'jc-business-studies': ['business'],
};

const allSubjectsById = new Map(PAPER_TRAIL_SUBJECTS.map(s => [s.id, s]));

// The SEC archive contains a small number of distinct syllabuses whose
// cycle-filtered display names collapse to the same label (for example,
// "History" and "History (Early Modern)"). Keep the short label everywhere
// it is unambiguous, but preserve the qualifier when stripping it would create
// two indistinguishable subjects.
const subjectLabelCounts = PAPER_TRAIL_SUBJECTS.reduce((counts, subject) => {
  const key = `${subject.cycle}:${displayName(subject.name)}`;
  counts.set(key, (counts.get(key) ?? 0) + 1);
  return counts;
}, new Map<string, number>());

export const paperTrailSubjectLabel = (subject: PaperTrailSubject) =>
  (subjectLabelCounts.get(`${subject.cycle}:${displayName(subject.name)}`) ?? 0) > 1
    ? subject.name
    : displayName(subject.name);

/** Keep Topic Atlas/Mock Builder inside the student's actual programme. LC
 * and LCA reuse several display names, so a name-only profile match must never
 * pull both syllabuses into "My subjects". */
export const paperTrailSubjectVisibleForProfile = (
  subject: Pick<PaperTrailSubject, 'cycle'>,
  junior: boolean,
  isLca: boolean,
) => junior
  ? subject.cycle === 'jc'
  : subject.cycle === 'lc' || (isLca && subject.cycle === 'lca');

// A separately examined LC subject selected through the LCA catalogue keeps
// its canonical LC paper id. Same-named common-level LCA courses stay separate.
const lcaEstablishedSubjects = LCA_SUBJECTS.filter(course => course.levels?.some(level => level !== 'common'));
export const paperTrailSubjectMatchesStudentName = (
  subject: Pick<PaperTrailSubject, 'name' | 'aliases' | 'cycle' | 'id'>, name: string, examYear?: number,
) => {
  const course = catalogueSubject(subject.cycle, name);
  if (course) {
    if (!subjectHasWrittenExam(course, examYear)) return false;
    if (course.paperSubjectId) return course.paperSubjectId === subject.id;
    if (subject.cycle === 'lca' && course.establishedSubject) return false;
  }
  const established = catalogueSubject('lca', name)?.establishedSubject;
  if (established) return subject.cycle === 'lc' && resolveSubjectId(established) === subject.id;
  return baseName(name) === baseName(subject.name) || (subject.aliases ?? []).some(alias => baseName(alias) === baseName(name));
};

export const paperTrailSubjectMatchesProfileCycle = (
  subject: Pick<PaperTrailSubject, 'cycle'> & Partial<Pick<PaperTrailSubject, 'id'>>,
  junior: boolean,
  isLca: boolean,
  studentSubjects: readonly string[] = [],
) => subject.cycle === (junior ? 'jc' : isLca ? 'lca' : 'lc') ||
  (!junior && isLca && subject.cycle === 'lc' && lcaEstablishedSubjects.some(course =>
    studentSubjects.some(name => baseName(name) === baseName(course.name)) && resolveSubjectId(course.name) === subject.id));

const subjectLabelForId = (id: string) => {
  const subject = allSubjectsById.get(id);
  return subject ? paperTrailSubjectLabel(subject) : displayName(id);
};

/** The June sitting's entry (not the deferred sitting or sample papers). */
const hasJuneSitting = (entry: PaperEntry) => !entry.sitting;

/** The subject's newest June sitting in the archive — the reference point for
 *  syllabus wording (a change up to it is past, a later one is announced). */
const latestExamYearFor = (subjectId: string) =>
  Math.max(0, ...(PAPER_TRAIL_INDEX[subjectId] ?? []).filter(hasJuneSitting).map(e => e.year));

/** Viewer heading parts: sample papers are named for the specification's first
 *  exam year; anything set on an earlier syllabus says so beside the level. */
const viewerYearText = (year: number, item: PaperItem) =>
  item.sitting === 'sample' ? `${year} sample` : String(year);
const syllabusSuffix = (subjectId: string, year: number) =>
  earlierSyllabusNote(subjectId, subjectLabelForId(subjectId), year, latestExamYearFor(subjectId))
    ? ` · ${syllabusTag(subjectId)}`
    : '';


// Deep-link params are snapshotted at boot by utils/bootParams (this lazy
// chunk loads long after NavigationContext rewrites the URL), or held for a
// link opened in place (utils/inPlaceLink). Each link is applied at most once,
// inside an effect (StrictMode-safe: state survives the simulated remount, and
// the module's record of the link generation stops a second application).
let bootAppliedGeneration = -1;

/** A Topic Vault feed launch origin — closing the viewer returns here instead
 *  of the subject paper list, so a "Full paper" round-trip keeps the feed. */
type VaultOrigin = { subjectId: string; subtopicId: string; level?: string };

type View =
  | { v: 'home' }
  | { v: 'saved' }
  | { v: 'practice' }
  | { v: 'revise'; restore?: VaultOrigin; byLink?: boolean; subjectId?: string }
  | { v: 'review' }
  | { v: 'progress' }
  | { v: 'mock' }
  | { v: 'cards' }
  | { v: 'subject'; subjectId: string }
  | {
      v: 'viewer';
      subjectId: string;
      year: number;
      level: PaperLevel;
      lang: PaperLang;
      item: PaperItem;
      side: 'paper' | 'scheme';
      paperPage?: number;
      schemePage?: number;
      /** Cross-year jump landing target — scroll here once anchors load. */
      focusQuestion?: string;
      focusTopicId?: string;
      /** The screen to return to when the viewer is closed. Set for every
       *  cross-year jump (Revise feed, Mock builder, Progress, Weakness Map,
       *  Review) so Close lands back where the student launched from rather than
       *  dumping them on the subject year-grid. Absent for the normal
       *  open-from-year-grid flow (openItem), which falls back to the grid. */
      returnTo?: View;
      /** Opened by a link pressed in another tool (a Mark Bank card's "Open original paper"):
       *  Close goes back there. */
      byLink?: boolean;
    };

interface PaperTrailProps {
  uid?: string;
  studentSubjects?: string[];
  /** Subject name → chosen level, from the subject profile. */
  studentLevels?: { name: string; level: string }[];
  studentCycle?: 'junior-cycle' | 'leaving-cert';
  /** Leaving Cert Applied student — shows the LCA archive group (hidden for
   *  everyone else). */
  isLca?: boolean;
  /** Exam start date from onboarding (subjectProfile.examStartDate, ISO) —
   *  pre-fills the countdown so the student needn't re-enter it. */
  onboardingExamDate?: string;
  /** Cross-tool routing (error autopsy) — opens another Launchpad tool by id. */
  onOpenTool?: (toolId: string) => void;
  /** The signed-out preview has no Examiner’s Chair. */
  disableExaminer?: boolean;
  /** Open straight into a sub-surface (the Topic Atlas tool card mounts the
   *  same component aimed at the topic browser). */
  initialView?: 'revise';
  initialTopic?: VaultOrigin;
  /** The Topic Atlas tool for a junior student: list only these subjects (the released Junior Cycle subjects,
   *  MarkBank/juniorRelease.ts). Unset, the topic browser lists every tagged subject in the student's cycle. */
  atlasSubjectIds?: readonly string[];
}

const PaperTrail: React.FC<PaperTrailProps> = ({
  uid,
  studentSubjects,
  studentLevels,
  studentCycle,
  isLca = false,
  onboardingExamDate,
  onOpenTool,
  disableExaminer = false,
  initialView,
  initialTopic,
  atlasSubjectIds,
}) => {
  const canSelectSubject = useSubjectAccess();
  const availableSubjects = useMemo(
    () => PAPER_TRAIL_SUBJECTS.filter(subject => canSelectSubject(paperTrailSubjectLabel(subject))),
    [canSelectSubject],
  );
  const subjectById = useMemo(() => new Map(availableSubjects.map(s => [s.id, s])), [availableSubjects]);
  const { state, isLoaded, recordRecent, updatePage, setFilters, finishReading } = usePaperFinder(uid);
  const journeyView = useOptionalProgress()?.journeyView ?? null;
  const profileExamYear = examinationYearFromDate(onboardingExamDate);
  const junior = studentCycle === 'junior-cycle';
  // The Examiner's Chair marks Leaving Cert scripts: a junior student is not sent there.
  const chairClosed = disableExaminer || toolClosedForCycle('examiners-chair', junior ? 'junior' : 'senior');

  const [view, setView] = useState<View>(() => {
    if (initialTopic && subjectById.has(initialTopic.subjectId)) return { v: 'revise', restore: initialTopic };
    const launch = peekTopicPractice(uid);
    return launch ? { v: 'revise', restore: launch, ...(launch.byLink ? { byLink: true } : {}) } : initialView === 'revise' ? { v: 'revise' } : { v: 'home' };
  });
  useEffect(() => { clearTopicPractice(uid); }, [uid]);
  const [paperEntryPending, setPaperEntryPending] = useState(() => bootAppliedGeneration !== linkGeneration() && !!getLinkParam('paper'));
  const [level, setLevel] = useState<PaperLevel | null>(null);
  const [lang, setLang] = useState<PaperLang | null>(null);
  const [year, setYear] = useState<number | null>(null);
  // Inside Paper Trail a subject, Saved and the study screens are steps of the
  // archive: the top bar's one Back returns to the archive's front page before
  // it leaves the tool (navigation.md: Back returns to the screen you came from).
  // The viewer comes up over the subject and has its own Close.
  // A topic a link in another tool opened (a Mark Bank card's "In the Topic Atlas") is the first page of
  // this visit: Back returns to the card, not to the archive's front page.
  useBackStep(!initialView && view.v !== 'home' && view.v !== 'viewer' && !(view.v === 'revise' && view.byLink), () => { setView({ v: 'home' }); setYear(null); setAllYears(false); });
  const nav = useOptionalNavigation();
  // All years on a subject's page: held here so closing the reader returns to the list it was opened from.
  const [allYears, setAllYears] = useState(false);
  const [scope, setScope] = useState<'mine' | 'all'>('mine');
  const [query, setQuery] = useState('');
  // Learning-milestone celebration — detected once at mount, shown one at a time.
  const [milestone, setMilestone] = useState<Milestone | null>(() => pendingMilestones(uid, Date.now())[0] ?? null);
  const dismissMilestone = useCallback(() => {
    setMilestone(prev => {
      if (prev) acknowledgeMilestone(uid, prev.id);
      return pendingMilestones(uid, Date.now())[0] ?? null;
    });
  }, [uid]);

  // Sample availability without blocking browsing or reporting local network
  // failures as an archive outage. A later visit can detect recovery.
  const [archiveDown, setArchiveDown] = useState(false);
  useEffect(() => {
    const subj = availableSubjects.find(s => (PAPER_TRAIL_INDEX[s.id] ?? []).some(e => e.papers.length > 0));
    const entry = subj && PAPER_TRAIL_INDEX[subj.id]!.find(e => e.papers.length > 0);
    if (!subj || !entry) return;
    let cancelled = false;
    archiveHealth(paperUrl(paperStoragePath(subj.cycle, subj.id, entry.year, 'paper', entry.papers[0].doc.f)))
      .then(h => {
        if (!cancelled) setArchiveDown(h === 'down');
      });
    return () => {
      cancelled = true;
    };
  }, [availableSubjects]);

  /** Outage notice — rendered on the home screen AND the subject view (deep
   *  links land on the subject view without ever passing through home, and on
   *  desktop the subject view IS the home screen). */
  const archiveDownBanner = archiveDown ? (
    <div className="pt-archive-alert" role="status">
      <p className="pt-archive-alert-title">Some papers may be temporarily unavailable.</p>
      <p>
        We couldn’t reach a document in the archive. You can keep browsing and try opening
        your paper again later. Your study progress is unchanged.
      </p>
    </div>
  ) : null;

  // ── matching the student's profile to paper subjects ──
  const matchesStudent = useCallback(
    (s: PaperTrailSubject, names: Set<string>) =>
      [...names].some(name => paperTrailSubjectMatchesStudentName(s, name, profileExamYear)),
    [profileExamYear],
  );

  const groups = useMemo(() => {
    const mineNames = new Set(studentSubjects ?? []);
    const inCycle = availableSubjects.filter(s =>
      junior ? s.cycle === 'jc' : s.cycle !== 'jc',
    );
    const main = inCycle
      .filter(s => (junior ? true : s.cycle === 'lc'))
      .sort((a, b) => paperTrailSubjectLabel(a).localeCompare(paperTrailSubjectLabel(b)));
    // The LCA archive group only surfaces for LCA students — everyone else
    // never sees Leaving Cert Applied subjects in their picker.
    const lca = (junior || !isLca ? [] : inCycle.filter(s => s.cycle === 'lca')).sort((a, b) =>
      paperTrailSubjectLabel(a).localeCompare(paperTrailSubjectLabel(b)),
    );
    const mineIds = [
      ...main.filter(s => paperTrailSubjectMatchesProfileCycle(s, junior, isLca, studentSubjects) && matchesStudent(s, mineNames)).map(s => s.id),
      ...lca.filter(s => matchesStudent(s, mineNames)).map(s => s.id),
    ];
    return { main, lca, mineIds };
  }, [junior, isLca, studentSubjects, matchesStudent, availableSubjects]);

  /** The student's chosen level for a subject, where the profile knows it. */
  const profileLevelFor = useCallback(
    (subj: PaperTrailSubject): PaperLevel | null => {
      for (const sl of studentLevels ?? []) {
        const n = sl.name;
        if (paperTrailSubjectMatchesStudentName(subj, n, profileExamYear)) {
          const lv = sl.level.toLowerCase();
          if (subj.levels.includes(lv as PaperLevel)) return lv as PaperLevel;
        }
      }
      return null;
    },
    [studentLevels, profileExamYear],
  );

  // ── search accelerator ("english 2022 hl") ──
  const suggestions = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (q.length < 2) return null;
    let yr: number | undefined;
    let lv: PaperLevel | undefined;
    const words: string[] = [];
    for (const tok of q.split(/\s+/)) {
      if (/^(19|20)\d\d$/.test(tok)) yr = Number(tok);
      else if (['hl', 'higher'].includes(tok)) lv = 'higher';
      else if (['ol', 'ordinary'].includes(tok)) lv = 'ordinary';
      else if (['fl', 'foundation'].includes(tok)) lv = 'foundation';
      else if (!/^p(aper)?\d?$/.test(tok) && !/^\d$/.test(tok)) words.push(tok);
    }
    const name = words.join(' ');
    const pool = junior
      ? availableSubjects.filter(s => s.cycle === 'jc')
      : availableSubjects.filter(s => s.cycle === 'lc' || (isLca && s.cycle === 'lca'));
    return pool
      .filter(s => {
        if (name.length === 0) return true;
        const names = [s.name, ...(s.aliases ?? []), ...(SEARCH_ALIASES[s.id] ?? [])].map(n =>
          n.toLowerCase(),
        );
        return names.some(n => n.includes(name));
      })
      .slice(0, 6)
      .map(s => ({ subject: s, year: yr, level: lv }));
  }, [query, junior, isLca, availableSubjects]);

  // ── viewer launch helpers ──
  const openItem = useCallback(
    (subj: PaperTrailSubject, entry: PaperEntry, item: PaperItem, side: 'paper' | 'scheme') => {
      const key = recentKey(subj.id, entry.year, entry.level, entry.lang, item.doc.f);
      const existing = state.recents.find(r => r.key === key);
      setView({
        v: 'viewer',
        subjectId: subj.id,
        year: entry.year,
        level: entry.level,
        lang: entry.lang,
        item,
        side,
        paperPage: existing?.paperPage,
        schemePage: existing?.schemePage,
      });
      recordRecent({
        key,
        subjectId: subj.id,
        year: entry.year,
        level: entry.level,
        lang: entry.lang,
        label: item.label,
        kind: side,
        doc: item.doc,
        ...(item.scheme ? { scheme: item.scheme } : {}),
      });
    },
    [recordRecent, state.recents],
  );

  // ── deep link (?tool=paper-trail&subject=…&year=…), applied once per load ──
  useEffect(() => {
    if (bootAppliedGeneration === linkGeneration() || !isLoaded) return;
    bootAppliedGeneration = linkGeneration();
    setPaperEntryPending(false);
    // A link pressed in another tool, opened in place: what it opens returns there (Back, Close).
    const byLink = linkOpenedInPlace();
    // A shared Topic Vault link (?subject=…&topic=…) opens the vault feed; the
    // feed itself consumes the target subject/topic. Wins over the paper-list
    // deep link when a valid topic is present.
    if (hasInitialVaultTopic()) { setView(byLink ? { v: 'revise', byLink } : { v: 'revise' }); return; }
    const subjectId = getLinkParam('subject');
    if (!subjectId || !subjectById.has(subjectId)) return;
    const subj = subjectById.get(subjectId)!;
    if (junior !== (subj.cycle === 'jc')) return; // cycle guard
    const y = Number(getLinkParam('year') ?? '');
    if (Number.isFinite(y) && y > 1990) setYear(y);
    const target = resolvePaperDeepLink(subjectId, getLinkParam);
    if (target) {
      setLevel(target.entry.level);
      setLang(target.entry.lang);
      openItem(subj, target.entry, target.item, target.side);
      if (byLink) setView(opened => (opened.v === 'viewer' ? { ...opened, byLink } : opened));
    } else {
      setView({ v: 'subject', subjectId });
    }
  }, [isLoaded, junior, openItem, subjectById]);

  // Cross-year topic jump: resolve the sibling's paper from the index and open
  // it on the paper side, focused on the target question. Close must return the
  // student to wherever they launched from:
  //   - a Topic Vault (Revise feed) launch passes `from` → return to that feed,
  //     subject/topic restored;
  //   - Mock builder / Progress / Weakness Map / Review pass nothing → return to
  //     the screen that was on-screen when the jump was made (`prev`);
  //   - a jump made INSIDE the viewer inherits the previous viewer's returnTo,
  //     so the whole round-trip still ends where it began.
  const openCrossYear = useCallback((t: TopicSibling, from?: VaultOrigin) => {
    if (!subjectById.has(t.subjectId)) return;
    const task = lcaTask(t);
    const item = findIndexedItem(t.subjectId, t.year, t.level, t.lang, t.fileid)?.item;
    if (!item) return;
    setView(prev => {
      const returnTo: View = from
        ? { v: 'revise', restore: from, ...(prev.v === 'revise' && prev.byLink ? { byLink: true } : {}) }
        : prev.v === 'viewer'
          ? prev.returnTo ?? { v: 'subject', subjectId: t.subjectId }
          : prev;
      return {
        v: 'viewer',
        subjectId: t.subjectId,
        year: t.year,
        level: t.level,
        lang: t.lang,
        item,
        side: 'paper',
        ...(task?.openPage ? { paperPage: task.page } : { focusQuestion: fullPaperQuestionFor(t) }),
        focusTopicId: from?.subtopicId ?? t.focusTopicId,
        returnTo,
      };
    });
  }, [subjectById]);

  // ── local recents + pins (recentsStore) ──
  // Bumped whenever the localStorage-backed rails change, so home re-reads them.
  const [, bumpRails] = useState(0);
  // Saved papers belong to the account: join this device's with the account's when Paper Trail opens.
  useEffect(() => {
    let current = true;
    void syncPins(uid).then(list => { if (current && list) bumpRails(n => n + 1); });
    return () => { current = false; };
  }, [uid]);

  // Record a recent (and the cross-tool last-visit for the home resume card)
  // whenever a paper is ACTUALLY opened in the viewer — this catches openItem,
  // the rails, cross-year jumps and deep links in one place. Idempotent, so a
  // StrictMode double-fire is harmless.
  useEffect(() => {
    if (view.v !== 'viewer') return;
    const subj = subjectById.get(view.subjectId);
    if (!subj) return;
    recordRecentOpen(
      uid,
      {
        key: recentKey(view.subjectId, view.year, view.level, view.lang, view.item.doc.f),
        subjectId: view.subjectId,
        year: view.year,
        level: view.level,
        lang: view.lang,
        fileid: view.item.doc.f,
        label: paperLabel(view.item.label),
        kind: view.side,
      },
      Date.now(),
    );
    recordVisit(uid, {
      kind: 'tool',
      id: 'paper-trail',
      label: 'Paper Trail',
      sub: `${paperTrailSubjectLabel(subj)} · ${view.year} · ${LEVEL_LABEL[view.level]}`,
    });
    bumpRails(n => n + 1);
  }, [view, uid, subjectById]);

  const handleTogglePin = useCallback(
    (ref: Omit<PaperRef, 'at'>) => {
      togglePin(uid, ref, Date.now());
      bumpRails(n => n + 1);
    },
    [uid],
  );

  /** Open a stored (pinned/recent) paper — the live entry + item are resolved
   *  from the index so a stale stored record can never open a dead link. */
  const openStoredRef = useCallback(
    (r: PaperRef) => {
      const subj = subjectById.get(r.subjectId);
      const found = findIndexedItem(r.subjectId, r.year, r.level, r.lang, r.fileid);
      if (!subj || !found) return;
      const { entry, item } = found;
      openItem(subj, entry, item, r.kind === 'scheme' && item.scheme ? 'scheme' : 'paper');
    },
    [openItem, subjectById],
  );

  const subjects = [...groups.main, ...groups.lca];
  const visibleSubjects = scope === 'mine' ? subjects.filter(s => groups.mineIds.includes(s.id)) : subjects;
  const pickSubject = (id: string, selectedYear?: number, selectedLevel?: PaperLevel) => {
    if (!subjectById.has(id)) return;
    setQuery('');
    setYear(selectedYear ?? null);
    setLevel(selectedLevel ?? null);
    setLang(null);
    setAllYears(false);
    setView({ v: 'subject', subjectId: id });
  };

  // Keep direct document entries covered during hydration and the first
  // commit, before the boot-link effect replaces the archive with the reader.
  if (getLinkParam('paper') && (!isLoaded || paperEntryPending)) {
    return <LoadingSpinner overlay label="Opening your paper" />;
  }
  if (!isLoaded) {
    return <LoadingState label="Opening the Paper Trail" />;
  }

  // ═══════════════════════ VIEWER ═══════════════════════
  if (view.v === 'viewer') {
    const subj = subjectById.get(view.subjectId)!;
    const key = recentKey(view.subjectId, view.year, view.level, view.lang, view.item.doc.f);
    const url = (kind: 'paper' | 'scheme', f: string) =>
      paperUrl(paperStoragePath(subj.cycle, subj.id, view.year, kind, f));
    // Image supplements (Geography aerial photo / map sheets and cousins) get
    // the lightbox — pdf.js has nothing to say about a JPEG.
    if (/\.jpg$/i.test(view.item.doc.f)) {
      return (
        <ImageViewer
          title={`${paperTrailSubjectLabel(subj)} · ${viewerYearText(view.year, view.item)}`}
          subtitle={`${paperLabel(view.item.label)} · ${LEVEL_LABEL[view.level]}${view.lang === 'iv' ? ' · Gaeilge' : ''}${syllabusSuffix(subj.id, view.year)}`}
          barName={paperTrailSubjectLabel(subj)}
          barOver={`${viewerYearText(view.year, view.item)} · ${LEVEL_LABEL[view.level]} · ${paperLabel(view.item.label)}${view.lang === 'iv' ? ' · Gaeilge' : ''}${syllabusSuffix(subj.id, view.year)}`}
          url={url('paper', view.item.doc.f)}
          onClose={() => {
            if (view.byLink && nav) { nav.goBack(); return; }
            setLevel(view.level);
            setLang(view.lang);
            setYear(view.year);
            setView(view.returnTo ?? { v: 'subject', subjectId: view.subjectId });
          }}
        />
      );
    }
    // The `answers` flag lives on the index, not on the recents snapshot — look
    // the live item up so the toggle appears even when re-opened from Recents.
    const liveItem = findIndexedItem(subj.id, view.year, view.level, view.lang, view.item.doc.f)?.item;
    const hasAnswers = liveItem?.answers === 1 && !!view.item.scheme;
    // Formulae & Tables quick-jump — only for booklet subjects, and only once
    // the booklet is uploaded + the flag flipped (nothing dead ships).
    const formulae: FormulaeHandle | undefined =
      FORMULAE_BOOKLET_LIVE && FORMULAE_SUBJECTS[subj.id]
        ? {
            bookletUrl: paperUrl(FORMULAE_BOOKLET_PATH),
            indexUrl: paperUrl(FORMULAE_INDEX_PATH),
            sections: FORMULAE_SECTIONS.filter(s => s.subjects.includes(subj.id)),
          }
        : undefined;
    // Topic tags — present only when this exact paper is tagged (needs anchors,
    // so also gated on the answer map). The committed record carries a stable
    // paperKey, so pass it through by reference (keeps the viewer's memo stable).
    // The bar names the subject, with the year, level and paper as its small line;
    // Tools can save this paper under the same identity as the page's Save.
    const barOver = `${viewerYearText(view.year, view.item)} · ${LEVEL_LABEL[view.level]} · ${paperLabel(view.item.label)}${view.lang === 'iv' ? ' · Gaeilge' : ''}${syllabusSuffix(subj.id, view.year)}`;
    const saveRef: Omit<PaperRef, 'at'> = { key, subjectId: subj.id, year: view.year, level: view.level, lang: view.lang, fileid: view.item.doc.f, label: paperLabel(view.item.label), kind: 'paper' };
    const topics =
      (hasAnswers
        ? topicsForPaper(subj.id, view.year, view.level, view.lang, view.item.doc.f)
        : null) ?? undefined;
    return (
      <Viewer
        title={`${paperTrailSubjectLabel(subj)} · ${viewerYearText(view.year, view.item)}`}
        subtitle={`${paperLabel(view.item.label)} · ${LEVEL_LABEL[view.level]}${view.lang === 'iv' ? ' · Gaeilge' : ''}${syllabusSuffix(subj.id, view.year)}`}
        barName={paperTrailSubjectLabel(subj)}
        barOver={barOver}
        saved={isPinned(uid, key)}
        onSave={() => handleTogglePin(saveRef)}
        paper={{ url: url('paper', view.item.doc.f), label: paperLabel(view.item.label), bytes: view.item.doc.b }}
        scheme={
          view.item.scheme
            ? { url: url('scheme', view.item.scheme.f), label: 'Marking scheme', bytes: view.item.scheme.b }
            : undefined
        }
        answersUrl={
          hasAnswers
            ? preferredAnswersUrl(
                subj.id,
                view.year,
                view.item.doc.f,
                paperUrl(paperAnswersPath(subj.cycle, subj.id, view.year, view.item.doc.f)),
                view.focusQuestion ? 'topic' : 'paper',
              )
            : undefined
        }
        focusAnchorsUrl={
          view.focusQuestion ? hostedAnchorsUrl(view.year, view.item.doc.f) : undefined
        }
        timing={timingFor(subj.id, view.item.label)}
        grammar={grammarFor(subj.id)}
        formulae={formulae}
        topics={topics}
        onCrossYear={openCrossYear}
        focusQuestion={view.focusQuestion}
        focusTopicId={view.focusTopicId}
        storageNs={attemptNs(uid, subj.id, view.year, view.level, view.lang, view.item.doc.f)}
        examinerInsights={examinerInsightsFor(subj.id) ?? undefined}
        initialSide={view.side}
        initialPaperPage={view.paperPage ?? 1}
        initialSchemePage={view.schemePage ?? 1}
        onClose={() => {
          finishReading();
          // Opened by a link in another tool (a Mark Bank card): Close returns there, the run as it was.
          if (view.byLink && nav) { nav.goBack(); return; }
          setLevel(view.level);
          setLang(view.lang);
          setYear(view.year);
          setView(view.returnTo ?? { v: 'subject', subjectId: view.subjectId });
        }}
        onPosition={(side, page) => updatePage(key, page, side)}
      />
    );
  }

  // The archive owns its padding; the existing study screens previously
  // inherited theirs from Launchpad. Keep that inset when entered here.
  const studySurface = (content: React.ReactNode) => (
    <div className={initialView ? undefined : 'pt-study-surface px-6 pt-6'}>{content}</div>
  );

  // ═══════════════════════ REVISE BY TOPIC ═══════════════════════
  if (view.v === 'revise') {
    const inCycleTagged = [...new Set(taggedSubjects().map(atlasCourseId))]
      .map(id => subjectById.get(id))
      .filter((s): s is PaperTrailSubject => (
        !!s && paperTrailSubjectVisibleForProfile(s, junior, isLca) && (!atlasSubjectIds || atlasSubjectIds.some(id => atlasCourseId(id) === s.id))
      ))
      .sort((a, b) => paperTrailSubjectLabel(a).localeCompare(paperTrailSubjectLabel(b)));
    const mineNames = new Set(studentSubjects ?? []);
    return studySurface(
      <ReviseByTopic
        subjects={inCycleTagged.map(s => ({ id: s.id, label: paperTrailSubjectLabel(s) }))}
        mineIds={inCycleTagged.filter(s => (
          paperTrailSubjectMatchesProfileCycle(s, junior, isLca, studentSubjects)
          && matchesStudent(s, mineNames)
        )).map(s => s.id)}
        uid={uid}
        subjectLabel={subjectLabelForId}
        restore={view.restore}
        openedByLink={view.byLink}
        initialSubjectId={view.subjectId}
        onOpenQuestion={openCrossYear}
        onBack={() => setView({ v: 'home' })}
      />
    );
  }

  // ═══════════════════════ MOCK-SET BUILDER ═══════════════════════
  if (view.v === 'mock') {
    const inCycleTagged = [...new Set(taggedSubjects().map(atlasCourseId))]
      .map(id => subjectById.get(id))
      .filter((s): s is PaperTrailSubject => (
        !!s && paperTrailSubjectVisibleForProfile(s, junior, isLca)
      ))
      .sort((a, b) => paperTrailSubjectLabel(a).localeCompare(paperTrailSubjectLabel(b)));
    const mineNames = new Set(studentSubjects ?? []);
    return studySurface(
      <MockExamBuilder
        uid={uid}
        now={Date.now()}
        subjects={inCycleTagged.map(s => ({ id: s.id, label: paperTrailSubjectLabel(s) }))}
        mineIds={inCycleTagged.filter(s => (
          paperTrailSubjectMatchesProfileCycle(s, junior, isLca, studentSubjects)
          && matchesStudent(s, mineNames)
        )).map(s => s.id)}
        subjectLabel={subjectLabelForId}
        onOpenQuestion={openCrossYear}
        onBack={() => setView({ v: 'home' })}
      />
    );
  }

  // ═══════════════════════ FLASHCARDS ═══════════════════════
  if (view.v === 'cards') {
    return studySurface(<Flashcards uid={uid} now={Date.now()} onBack={() => setView({ v: 'home' })} />);
  }

  // ═══════════════════════ DAILY REVIEW (SRS) ═══════════════════════
  if (view.v === 'review') {
    return studySurface(
      <ReviewSession
        uid={uid}
        now={Date.now()}
        subjectLabel={subjectLabelForId}
        onOpenQuestion={openCrossYear}
        onBack={() => setView({ v: 'home' })}
      />
    );
  }

  // ═══════════════════════ PROGRESS DASHBOARD ═══════════════════════
  if (view.v === 'progress') {
    return studySurface(
      <ProgressDashboard
        uid={uid}
        now={Date.now()}
        subjectLabel={subjectLabelForId}
        onDrill={openCrossYear}
        onBack={() => setView({ v: 'home' })}
        onStart={() => setView({ v: 'home' })}
        chairClosed={chairClosed}
        onRoute={route => {
          if (route === 'timed') setView({ v: 'mock' });
          else if (route === 'drill') setView({ v: 'revise' });
          else if (route === 'reflex') onOpenTool?.('command-word-reflex');
          else if (route === 'chair') onOpenTool?.('examiners-chair');
        }}
      />
    );
  }

  // ═══════════════════════ SUBJECT ═══════════════════════
  // On a laptop too, a subject opens its own page: the list of subjects is
  // drawn on its own (r5-paper-trail, approved 26 Nov 2026).
  if (view.v === 'subject') {
    const subj = subjectById.get(view.subjectId)!;
    const entries = PAPER_TRAIL_INDEX[subj.id] ?? [];
    const activeLevel: PaperLevel =
      level && subj.levels.includes(level)
        ? level
        : (profileLevelFor(subj) ??
          (state.lastLevel && subj.levels.includes(state.lastLevel)
            ? state.lastLevel
            : subj.levels[0]));

    // Language: offer the toggle only where this LEVEL has both versions;
    // fall back to whichever language actually has entries (some Irish-medium
    // material is IV-first).
    const levelEntries = entries.filter(e => e.level === activeLevel);
    const langsAtLevel = [...new Set(levelEntries.map(e => e.lang))];
    const activeLang: PaperLang =
      lang && langsAtLevel.includes(lang)
        ? lang
        : state.lastLang && langsAtLevel.includes(state.lastLang)
          ? state.lastLang
          : (langsAtLevel[0] ?? 'ev');

    const slice = levelEntries.filter(e => e.lang === activeLang);
    const availableYears = [...new Set(slice.map(e => e.year))].sort((a, b) => b - a);
    const gapsForSubject = PAPER_TRAIL_GAPS.filter(g => g.subjectId === subj.id);
    const subjectLabel = paperTrailSubjectLabel(subj);
    const latestExamYear = latestExamYearFor(subj.id);
    const boundary = syllabusBoundary(subj.id, latestExamYear);
    // One chronological grid: real years + explained gaps, newest first. A
    // year tile says when it also holds the deferred sitting, holds only
    // sample papers, or sits before a syllabus change the archive straddles.
    const yearCells: YearCell[] = [
      ...availableYears.map((y): YearCell => {
        const papers = slice.filter(e => e.year === y).flatMap(e => e.papers);
        return {
          year: y,
          ...(papers.some(p => p.sitting === 'deferred') ? { deferred: true } : {}),
          ...(papers.every(p => p.sitting === 'sample') ? { sample: true } : {}),
          ...(boundary != null && y < boundary ? { earlier: true } : {}),
        };
      }),
      ...gapsForSubject
        .filter(g => !availableYears.includes(g.year))
        .map(g => ({ year: g.year, gap: g.reason })),
    ].sort((a, b) => b.year - a.year);

    // Default to the newest June sitting: sample papers for a specification not
    // yet examined never displace the latest real paper.
    const defaultYear = availableYears.find(y => slice.some(e => e.year === y && hasJuneSitting(e))) ?? availableYears[0];
    const activeYear = year && availableYears.includes(year) ? year : defaultYear;
    // June papers, then the deferred sitting's, in one list for the year.
    const entry = yearEntryView(subj.id, slice.filter(e => e.year === activeYear));
    const requestedMissing = year != null && !availableYears.includes(year) && availableYears.length > 0;
    // Every year's papers at this level and language, newest first (All years).
    const everyYear = availableYears
      .map(y => yearEntryView(subj.id, slice.filter(e => e.year === y)))
      .filter((e): e is PaperEntry => Boolean(e));

    return <PaperSelection
      key={subj.id}
      uid={uid} subject={subj} label={paperTrailSubjectLabel(subj)}
      level={activeLevel} lang={activeLang} langs={langsAtLevel}
      year={activeYear} years={yearCells} entry={entry} everyYear={everyYear}
      allYears={allYears} onAllYears={setAllYears}
      notice={requestedMissing ? `${year} isn’t available here — showing ${activeYear} instead.` : undefined}
      syllabusNote={entry ? earlierSyllabusNote(subj.id, subjectLabel, entry.year, latestExamYear) ?? undefined : undefined}
      gridNote={syllabusGridNote(subj.id, subjectLabel, latestExamYear) ?? undefined}
      earlierTag={syllabusTag(subj.id)}
      banner={archiveDownBanner}
      onLevel={lv => { setLevel(lv); setFilters({ lastLevel: lv }); setYear(null); }}
      onLang={lg => { setLang(lg); setFilters({ lastLang: lg }); setYear(null); }}
      onYear={setYear}
      onOpen={(selectedEntry, item, side) => openItem(subj, selectedEntry, item, side)}
      onSave={handleTogglePin}
      onBack={() => { setView({ v: 'home' }); setYear(null); setAllYears(false); }}
      onTopics={() => setView({ v: 'revise', subjectId: subj.id })}
    />;
  }

  // Saved records always resolve against the live index before being offered.
  const isAvailable = (r: PaperRef) => {
    const s = subjectById.get(r.subjectId);
    return s && paperTrailSubjectVisibleForProfile(s, junior, isLca)
      && (PAPER_TRAIL_INDEX[r.subjectId] ?? []).some(e => e.year === r.year
        && e.level === r.level && e.lang === r.lang && e.papers.some(p => p.doc.f === r.fileid));
  };
  const syncedRecents: PaperRef[] = state.recents.map(r => ({
    key: r.key, subjectId: r.subjectId, year: r.year, level: r.level, lang: r.lang,
    fileid: r.doc.f, label: paperLabel(r.label), kind: r.kind, at: r.at,
  }));
  const mergedRecents = new Map<string, PaperRef>();
  for (const r of [...listRecentOpens(uid), ...syncedRecents]) {
    if (!mergedRecents.has(r.key) || mergedRecents.get(r.key)!.at <= r.at) mergedRecents.set(r.key, r);
  }
  const recents = [...mergedRecents.values()].filter(isAvailable).sort((a, b) => b.at - a.at).slice(0, 8);
  const pins = listPins(uid).filter(isAvailable);
  const lastOpened = recents[0];
  // Saved and Practice tools return to the archive's front page through the
  // top bar's one Back (useBackStep above); they carry no second "← Paper Trail".

  if (view.v === 'saved') {
    const row = (r: PaperRef) => {
      const saved = isPinned(uid, r.key);
      const position = state.recents.find(p => p.key === r.key);
      const page = r.kind === 'scheme' ? position?.schemePage : position?.paperPage;
      // A row that opens the paper, with its bookmark beside it (never inside it).
      return <Row key={r.key} className="pt-saved-row" onPress={() => openStoredRef(r)}
        title={`${subjectLabelForId(r.subjectId)} · ${r.label}`}
        meta={`${r.year} · ${LEVEL_LABEL[r.level]} level · ${r.lang === 'ev' ? 'English' : 'Gaeilge'}${r.kind === 'scheme' ? ' · Marking scheme' : ''}${page && page > 1 ? ` · Page ${page}` : ''}`}
        end={<IconButton className="pt-saved-mark" onClick={() => handleTogglePin(r)} aria-pressed={saved} label={`${saved ? 'Remove saved' : 'Save'} ${subjectLabelForId(r.subjectId)} ${r.year} ${r.label}`}
          icon={<Bookmark className="ui-icon" width={20} height={20} strokeWidth={1.75} fill={saved ? 'currentColor' : 'none'} aria-hidden="true" focusable="false" />} />} />;
    };
    return <section className="pt-archive pt-saved">
      <h1 className="pt-title">Saved papers</h1>
      <p className="pt-page-intro">Your papers, ready when you are.</p>
      {pins.length ? <List label="Saved papers">{pins.map(row)}</List> : <p className="pt-notice">Tap the bookmark beside a paper to save it here.</p>}
      <h2 className="pt-section-heading">Recently opened</h2>
      {recents.length ? <List label="Recently opened">{recents.map(row)}</List> : <p className="pt-notice">Papers you open will appear here so you can pick up where you left off.</p>}
    </section>;
  }

  const review = deckStats(uid, Date.now());
  // The Coach — tonight's session, composed across every tool's signals.
  const coachPlan = composeCoach(uid, Date.now()).filter(item => !(chairClosed && item.route === 'chair'));
  // The Sunday Debrief — weekly recap, shown Sun/Mon until dismissed (F11).
  const debriefDay = [0, 1].includes(new Date().getUTCDay());
  const debrief = debriefDay && !debriefSeen(uid, Date.now()) ? composeDebrief(uid, Date.now()) : null;
  // First-run coach: a live checklist that ticks as the student works the loop.
  const coachSteps = [
    { label: 'Open any paper beside its official marking scheme.', done: recents.length > 0 },
    { label: 'Mark yourself against it — tag where you lost the marks.', done: allMarks(uid).length > 0 },
    { label: 'Save a question to spaced review — we resurface it on schedule.', done: review.total > 0 },
  ];

  if (view.v === 'practice') return <section className="pt-archive pt-practice">
      <h1 className="pt-title">Practice tools</h1>
      <p className="pt-page-intro">Build on every paper you practise.</p>
      <button className="pt-topic-link" onClick={() => setView({ v: 'progress' })}>Your progress <ArrowRight size={18} aria-hidden /></button>
      <button className="pt-topic-link" onClick={() => setView({ v: 'revise' })}>Topic Atlas <ArrowRight size={18} aria-hidden /></button>
      {/* Exam countdown + daily focus (A3). */}
      <CountdownCard uid={uid} now={Date.now()} onboardingExamDate={onboardingExamDate} onOpen={() => setView({ v: 'progress' })} />

      {/* Practice streak + daily goal (B3) — hidden until first practice; opens
          the progress dashboard when tapped. */}
      {/* The one streak (Journey Points, 4 Dec 2026) replaces Paper Trail's own once the server has it. */}
      {journeyView ? <StreakRow view={journeyView} /> : <StreakStrip uid={uid} now={Date.now()} onOpen={() => setView({ v: 'progress' })} />}

      {/* First-run coach — a live checklist of the loop; retires once it's running. */}
      <FirstRunCoach uid={uid} steps={coachSteps} />

      {/* The Sunday Debrief — the week in the student's own numbers (F11). */}
      {debrief && (
        <section className="rounded-2xl border-2 border-[#1a1a1a] dark:border-zinc-700 bg-white dark:bg-surface-paper px-4 py-4 mb-6">
          <div className="flex items-start justify-between gap-2">
            <div>
              <p className="text-[10.5px] font-bold uppercase tracking-[0.12em] mb-1" style={{ color: '#9e9186' }}>The Sunday debrief</p>
              <h3 className="text-[16px] font-semibold mb-2" style={{ fontFamily: "'Source Serif 4', serif", color: '#1a1a1a' }}>
                {debrief.headline}
              </h3>
            </div>
            <button
              onClick={() => { markDebriefSeen(uid, Date.now()); setView({ v: 'practice' }); }}
              aria-label="Dismiss debrief"
              className="p-1.5 rounded-lg text-[12px] font-semibold"
              style={{ color: '#9e9186' }}
            >
              ✕
            </button>
          </div>
          <ul className="space-y-1 mb-2">
            {debrief.lines.map((l, i) => (
              <li key={i} className="text-[13px] leading-relaxed" style={{ color: '#3a3530' }}>{l}</li>
            ))}
          </ul>
          {debrief.focus && (
            <p className="text-[12.5px] italic rounded-lg px-3 py-2" style={{ backgroundColor: '#FDEEDF', color: COLORS.accentDarkText, borderLeft: '3px solid var(--nsu-orange)' }}>
              {debrief.focus}
            </p>
          )}
        </section>
      )}

      {/* The Coach — "your next 20 minutes", composed across every tool's signals. */}
      {coachPlan.length > 0 && (
        <section className="rounded-2xl border-2 border-[#1a1a1a] dark:border-zinc-700 bg-white dark:bg-surface-paper px-4 py-3.5 mb-6">
          <div className="flex items-baseline justify-between mb-2.5">
            <h3 className="text-[15px] font-semibold" style={{ fontFamily: "'Source Serif 4', serif", color: '#1a1a1a' }}>
              Your next {coachPlan.reduce((a, i) => a + i.minutes, 0)} minutes
            </h3>
            <span className="text-[10.5px] font-bold uppercase tracking-[0.12em]" style={{ color: '#9e9186' }}>The Coach</span>
          </div>
          <div className="space-y-1.5">
            {coachPlan.map((item, i) => (
              <button
                key={item.id}
                onClick={() => {
                  if (item.route === 'chair') onOpenTool?.('examiners-chair');
                  else setView({ v: item.route });
                }}
                className="w-full flex items-center gap-3 rounded-xl border-2 border-[#d0cdc8] dark:border-zinc-700 px-3 py-2.5 text-left transition-transform active:translate-y-0.5 hover:border-accent"
              >
                <span
                  className="shrink-0 w-7 h-7 rounded-full flex items-center justify-center text-[13px] font-bold text-white"
                  style={{ backgroundColor: COLORS.accent, fontFamily: "'Source Serif 4', serif" }}
                >
                  {i + 1}
                </span>
                <span className="flex-1 min-w-0">
                  <span className="block text-[13.5px] font-semibold truncate" style={{ color: '#1a1a1a' }}>{item.title}</span>
                  <span className="block text-[11.5px] leading-snug" style={{ color: '#7a7068' }}>{item.sub}</span>
                </span>
                <span className="shrink-0 text-[11px] tabular-nums" style={{ color: '#9e9186' }}>~{item.minutes}m</span>
              </button>
            ))}
          </div>
        </section>
      )}

      {/* Your practice — self-mark weakness map (Tier 3). Renders only if the
          student has self-marked at least one question. */}
      <WeaknessMap
        uid={uid}
        subjectName={subjectLabelForId}
        onDrill={openCrossYear}
        onOpenDashboard={() => setView({ v: 'progress' })}
      />

  </section>;

  // Find your paper (c-papers-pick, r5-paper-trail): the big title beside the
  // character of the student's first subject; search, Saved and which subjects;
  // then one boxed list, a character on every subject. On a laptop the block
  // sits at the left, halfway down, and the list beside it.
  const heroSubject = visibleSubjects[0] ?? subjects[0];
  const levelFor = (s: PaperTrailSubject) => LEVEL_LABEL[profileLevelFor(s) ?? (state.lastLevel && s.levels.includes(state.lastLevel) ? state.lastLevel : s.levels[0])];
  return <KobraScope className="pt-kobra"><section className="pt-archive pt-home" aria-label="Paper Trail archive">
    {milestone && <MilestoneCelebration milestone={milestone} dateIso={new Date().toISOString().slice(0, 10)} onClose={dismissMilestone} />}
    <div className="pt-cols">
      <div className="pt-lead">
        <header className="pt-top">
          <div className="pt-top-copy"><h1 className="t-display">Find your paper.</h1><p className="t-sub">Exam papers & marking schemes.</p></div>
          {heroSubject && <PaperSubjectArtwork label={paperTrailSubjectLabel(heroSubject)} className="pt-top-art" />}
        </header>
        {archiveDownBanner}
        <PaperSubjectFinder subjects={visibleSubjects} labelFor={paperTrailSubjectLabel}
          scope={scope} onScope={setScope} query={query} onQuery={setQuery} suggestions={suggestions} onSelect={pickSubject}
          onSaved={() => setView({ v: 'saved' })} />
      </div>
      <div className="pt-side">
        {lastOpened && <div className="pt-lastopened">
          <div><p className="t-label">Last opened</p><p className="t-row">{subjectLabelForId(lastOpened.subjectId)} · {lastOpened.label}</p><p className="t-meta">{lastOpened.year} · {LEVEL_LABEL[lastOpened.level]} level{lastOpened.kind === 'scheme' ? ' · Scheme' : ''}</p></div>
          <TextButton arrow="forward" onClick={() => openStoredRef(lastOpened)}>Continue</TextButton>
        </div>}
        <PaperSubjects subjects={visibleSubjects} labelFor={paperTrailSubjectLabel} levelFor={levelFor}
          scope={scope} onScope={setScope} query={query} onQuery={setQuery} suggestions={suggestions} onSelect={pickSubject} />
        {/* No "Open Topic Atlas" here (Alex, 2 Dec 2026: "We can remove this button from the bottom of the
            screen."). The Topic Atlas is a tool of its own in the Launchpad and the sidebar, and each subject's
            page keeps its door to that subject's topics. */}
        <section className="pt-end">
          <p className="t-meta">{junior ? 'Junior Cycle' : isLca ? 'Leaving Cert Applied' : 'Leaving Certificate'} · Your subjects, your levels</p>
        </section>
      </div>
    </div>
  </section></KobraScope>;
};

export default PaperTrail;
