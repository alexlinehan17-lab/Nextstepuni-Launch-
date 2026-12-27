import { markBankCurriculumMenu, cardsForMenuTopic } from './curriculumMenu';
import { consumeInitialPracticeLink, readInitialPracticeLink } from './markBankDeepLink';
import { linkOpenedInPlace } from '../../utils/inPlaceLink';
import { listSavedQuestions, syncSavedQuestions, toggleSavedQuestion } from './savedQuestions';
import { useOptionalNavigation } from '../../contexts/NavigationContext';
import { askRecord, isCurrentCard, loadAtlasModel } from '../PaperTrail/atlasModel';
import { resolveSubjectId } from '../../curriculumRegistry';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — the tool.
 *
 * Screen flow: the Bank (home) → a topic board → a review session → the session
 * close. The session screen itself lives in SessionScreen.tsx; this is the shell
 * that gets a student to it and reports back afterwards.
 *
 * Progress is measured in MARKS, never a percentage and never a grade. Marks are
 * external and awarded by an examiner, so no progress statement here can be read
 * as a verdict on the student. "Marks secure" counts the marks on cards the
 * scheduler still predicts you would recall — so it moves as time passes and
 * degrades gently rather than snapping to zero.
 *
 * Deliberately absent: streaks, points, XP, badges, leaderboards, and any count
 * of what is "overdue". A student who lost a week to a chaotic fortnight should
 * open this and find it forgiving, not accusatory.
 */

import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import MarkBankLibrary, { type LibraryPage } from './MarkBankLibrary';
import ListeningStudio from '../ListeningStudio';
import { LISTENING_SUBJECT_IDS } from '../ListeningStudio/model';
import StartingPointCheck from './StartingPointCheck';
import { useSubjectAccess } from '../launchpad/SubjectAccess';
import SessionScreen, { type SessionCardResult } from './SessionScreen';
import {
  NEW_CARD, grade as gradeCard, intervalWords, isDue, retentionFor,
} from './scheduler';
import { useOptionalProgress } from '../../contexts/ProgressContext';
import { irishDay } from '../../functions/src/journeyRules';
import {
  listeningExerciseKey,
  nextSessionActionLabel,
  resolveSessionQueue,
  sessionExerciseCount,
} from './sessionPlanning';
import { SUBJECTS, deckSize, hasPapersOnly, levelsFor, loadCards, markBankSubjectsForCycle, type Level, type MarkBankCycle, type MarkBankSubject } from './deck';
import { catalogueSubject } from '../subjectData';
import { isJuniorDeck } from '../../utils/markBankSubjectFamily.mjs';
import {
  commitReview, ensureDeck, fetchDeck, mergeDecks, readChoice, readLocal,
  writeChoice, writeLocal, type DeckState,
} from './store';
import { MARK_BANK_LEVEL_LABELS, isUnscoredReviewCard, isWrittenPracticeCard, type SecCard } from '../../types/markBank';

import { Button } from '../ui/Button';
import { AnswerTick } from '../ui/Choice';
import { trackProgrammeEvent } from '../../utils/programmeAnalytics';
import { DEMO_STUDENT_UID } from '../../data/devStudent';

type Screen =
  | { name: 'board' }
  | { name: 'starting-point' }
  | { name: 'session'; cards: SecCard[]; topicId?: string; byLink?: boolean }
  | { name: 'close'; results: SessionCardResult[]; topicId?: string };

export interface MarkBankProps {
  uid?: string;
  examDate?: string | null;
  studentSubjects?: Array<{ subjectName: string; level?: string }>;
  /**
   * Listening Studio. Every card with a recording is sat there, not in a
   * review: the Studio is this same tool on its own front page, so the cards,
   * the student's memory of them and the recorder are the ones a review uses.
   */
  studio?: boolean;
  /** Opens Listening Studio from Mark Bank's board. */
  onOpenListeningStudio?: () => void;
  /** Leaves Listening Studio for the Launchpad (the Studio fills the screen). */
  onLeaveStudio?: () => void;
  /** The student's cycle. A junior student is offered the released Junior Cycle subjects only
   *  (deck.ts markBankSubjectsForCycle); while none is released the tool is as before. Default senior. */
  cycle?: MarkBankCycle;
  /** Injected for tests. */
  now?: () => number;
  /** A link on a practice card opened another tool in place: the run stays as it is, out of sight,
   *  until Back returns to it (launchpad/openInPlace.ts). Default false. */
  away?: boolean;
}

const isListeningSubject = (subjectId: string) => (LISTENING_SUBJECT_IDS as readonly string[]).includes(subjectId);

/** This device's copy of a deck has been synced or graded before. The first open writes the
 *  merged deck back with the remote's `updatedAt` (ensureDeck stamps it), and a grade adds a card. */
const heldOnDevice = (held: DeckState) => held.updatedAt > 0 || Object.keys(held.cards).length > 0;

/* ------------------------------------------------------------------ bits ---- */

/**
 * A compact group of mutually exclusive choices using the platform selection
 * language. Mark Bank keeps its editorial typography and dense information,
 * while its controls now belong to the same product as Study and onboarding.
 *
 * An option with no cards behind it stays selectable and says so, rather than
 * being hidden or disabled: a student looking for Chemistry needs to see that it
 * exists and is being written, not to wonder whether the tool has it at all.
 */


/* ------------------------------------------------------------------ tool ---- */

const normaliseSubjectName = (name: string) => name.toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]/g, '');
const MARK_BANK_SUBJECT_ALIASES: Record<string, string> = {
  maths: 'mathematics',
  mathematic: 'mathematics',
  agscience: 'agriculturalscience',
  homeec: 'homeeconomics',
  construction: 'constructionstudies',
};

/** A profile subject name as one of the offered Mark Bank subjects. A Junior Cycle list reads the name in the
 *  Junior Cycle catalogue ("Mathematics" is jc-mathematics there), never as the Leaving Certificate subject of the
 *  same name; a Leaving Certificate list reads it as before. */
function offeredSubjectForName(name: string, subjects: readonly MarkBankSubject[]): MarkBankSubject | undefined {
  if (subjects.some(subject => isJuniorDeck(subject.id))) {
    const juniorId = catalogueSubject('jc', name)?.paperSubjectId;
    return juniorId ? subjects.find(subject => subject.id === juniorId) : undefined;
  }
  if (subjects.some(subject => subject.id.startsWith('lca-'))) {
    const course = catalogueSubject('lca', name);
    return subjects.find(subject => subject.title === course?.name);
  }
  const raw = normaliseSubjectName(name);
  const canonical = resolveSubjectId(name);
  const wanted = MARK_BANK_SUBJECT_ALIASES[raw] ?? raw;
  return subjects.find(candidate => canonical ? resolveSubjectId(candidate.id) === canonical : normaliseSubjectName(candidate.title) === wanted);
}

export function profileDeckChoice(
  studentSubjects?: MarkBankProps['studentSubjects'], subjects: readonly MarkBankSubject[] = SUBJECTS,
): { subjectId: string; level: Level } | null {
  for (const profileSubject of studentSubjects ?? []) {
    const subject = offeredSubjectForName(profileSubject.subjectName, subjects);
    if (!subject) continue;
    // A common-level subject has no Higher/Ordinary to read off the profile,
    // and a profile that says "Higher" for one is saying nothing about it.
    // A Foundation student practises the Foundation deck where one is built
    // (Irish), and Ordinary everywhere else.
    const levels = levelsFor(subject.id);
    const stated = profileSubject.level?.toLowerCase() ?? '';
    const level: Level = levels.length === 1 ? levels[0]
      : stated.startsWith('foundation') ? (levels.includes('foundation') ? 'foundation' : 'ordinary')
      : stated.startsWith('ordinary') ? 'ordinary' : 'higher';
    if (deckSize(subject.id, level) > 0 || hasPapersOnly(subject.id, level)) return { subjectId: subject.id, level };
  }
  return null;
}

const MarkBank: React.FC<MarkBankProps> = ({ uid, studentSubjects, examDate, studio = false, onOpenListeningStudio, onLeaveStudio, cycle = 'senior', now = () => Date.now(), away = false }) => {
  const subjects = useMemo(() => markBankSubjectsForCycle(cycle), [cycle]);
  const nav = useOptionalNavigation();
  const canSelectSubject = useSubjectAccess();
  /* Read synchronously on mount. A Chemistry Ordinary student must never watch
     the tool open on Biology Higher and correct it — that is two clicks every
     session, forever. */
  const saved = useMemo(() => readChoice(uid), [uid]);
  const profileDefault = useMemo(() => {
    const selectable = studentSubjects?.filter(s => canSelectSubject(s.subjectName));
    if (!studio) return profileDeckChoice(selectable, subjects);
    // The Studio opens on the first of the student's subjects that has listenings.
    for (const profileSubject of selectable ?? []) {
      const choice = profileDeckChoice([profileSubject], subjects);
      if (choice && isListeningSubject(choice.subjectId)) return choice;
    }
    return null;
  }, [studentSubjects, canSelectSubject, studio, subjects]);
  const savedIsValid = Boolean(
    saved
    && subjects.some(subject => subject.id === saved.subjectId && canSelectSubject(subject.title))
    && (deckSize(saved.subjectId, saved.level) > 0 || hasPapersOnly(saved.subjectId, saved.level))
    && (cycle !== 'lca' || !profileDefault || studentSubjects?.some(s => offeredSubjectForName(s.subjectName, subjects)?.id === saved.subjectId))
    && (!studio || isListeningSubject(saved.subjectId)),
  );
  // A Topic Atlas question's "Practise these parts" link opens its own deck (markBankDeepLink).
  const [practiceLink] = useState(() => {
    const link = readInitialPracticeLink();
    const subject = link && subjects.find(s => s.id === link.subjectId);
    const linkLevel = link && levelsFor(link.subjectId).find(l => l === link.level);
    // The deck choice is rebuilt from the deck's own subject and level values, never copied from the URL.
    return link && subject && linkLevel && canSelectSubject(subject.title) && deckSize(subject.id, linkLevel) > 0
      ? { subjectId: subject.id, level: linkLevel, ids: link.ids, inPlace: linkOpenedInPlace() } : null;
  });
  const linkedChoice = practiceLink ? { subjectId: practiceLink.subjectId, level: practiceLink.level } : null;
  const studioSubjects = useMemo(
    () => subjects.filter(s => isListeningSubject(s.id) && canSelectSubject(s.title) && levelsFor(s.id).some(l => deckSize(s.id, l) > 0)),
    [canSelectSubject, subjects],
  );
  // The student's own subjects that have listenings: the Studio's tabs.
  const myStudioSubjectIds = useMemo(() => {
    const ids = new Set<string>();
    for (const profileSubject of studentSubjects ?? []) {
      const choice = canSelectSubject(profileSubject.subjectName) ? profileDeckChoice([profileSubject], subjects) : null;
      if (choice && isListeningSubject(choice.subjectId)) ids.add(choice.subjectId);
    }
    return [...ids];
  }, [studentSubjects, canSelectSubject, subjects]);
  // The subjects the student takes (Your setup, the same list study set-up reads), as Mark Bank
  // subjects with questions: the only ones its subject button offers (Alex, 26 Nov 2026: "it should
  // only show you your subjects, not every subject"). A student with none set is offered every subject.
  const mySubjectIds = useMemo(() => {
    const ids: string[] = [];
    for (const profileSubject of studentSubjects ?? []) {
      const choice = canSelectSubject(profileSubject.subjectName) ? profileDeckChoice([profileSubject], subjects) : null;
      if (choice && !ids.includes(choice.subjectId)) ids.push(choice.subjectId);
    }
    return ids;
  }, [studentSubjects, canSelectSubject, subjects]);
  const firstStudioSubject = studioSubjects[0];
  const fallbackSubject = subjects.find(s => canSelectSubject(s.title)) ?? subjects[0];
  const fallbackChoice = studio && firstStudioSubject
    ? { subjectId: firstStudioSubject.id, level: levelsFor(firstStudioSubject.id).find(l => deckSize(firstStudioSubject.id, l) > 0) ?? ('higher' as Level) }
    : { subjectId: fallbackSubject.id, level: levelsFor(fallbackSubject.id)[0] };
  const initialChoice = (studio ? null : linkedChoice) ?? (savedIsValid && saved ? saved : profileDefault) ?? fallbackChoice;
  const [subjectId, setSubjectId] = useState<string>(initialChoice.subjectId);
  const [level, setLevel] = useState<Level>(initialChoice.level);
  const chooseSubject = useCallback((id: string) => {
    const chosen = subjects.find(s => s.id === id);
    if (!chosen || !canSelectSubject(chosen.title)) return;
    setSubjectId(id);
    // A subject examined at one level has no Higher deck to carry the current
    // choice into; without this, picking LCVP opened an empty Higher deck.
    const levels = levelsFor(id);
    const next = levels.includes(level) ? level : levels[0];
    setLevel(next);
    writeChoice(uid, { subjectId: id, level: next });
  }, [uid, level, canSelectSubject, subjects]);
  const chooseLevel = useCallback((l: Level) => {
    setLevel(l);
    writeChoice(uid, { subjectId, level: l });
  }, [uid, subjectId]);
  const subject = subjects.find(s => s.id === subjectId) ?? subjects[0];
  // One deck per subject AND level, so a student's Biology work is untouched by
  // anything they do in Chemistry, and dropping a level never disturbs either.
  const papersOnly = hasPapersOnly(subjectId, level);
  const deckId = `${subjectId}-${level}`;
  const [deck, setDeck] = useState<DeckState>(() => readLocal(uid, deckId));
  const [screen, setScreen] = useState<Screen>({ name: 'board' });
  // Saved questions (the bookmark on the practice card), per deck, most recently saved first: this device's
  // list at once, then joined with the account's (savedQuestions.ts), so they follow the student.
  const [savedIds, setSavedIds] = useState<string[]>(() => listSavedQuestions(uid, deckId).map(entry => entry.id));
  useEffect(() => {
    let current = true;
    setSavedIds(listSavedQuestions(uid, deckId).map(entry => entry.id));
    if (papersOnly) return;
    void syncSavedQuestions(uid, deckId).then(list => { if (current && list) setSavedIds(list.map(entry => entry.id)); });
    return () => { current = false; };
  }, [uid, deckId, papersOnly]);
  const toggleSaved = useCallback((cardId: string) => {
    toggleSavedQuestion(uid, deckId, cardId, now());
    setSavedIds(listSavedQuestions(uid, deckId).map(entry => entry.id));
  }, [uid, deckId, now]);
  const isSaved = useCallback((cardId: string) => savedIds.includes(cardId), [savedIds]);
  // The library's page (a strand, a topic), held here so a practice run returns
  // the student to where they started it; a new subject or level opens on its home.
  const [libraryPlace, setLibraryPlace] = useState<{ deckId: string; pages: LibraryPage[] }>({ deckId, pages: [{ at: 'home' }] });
  // Keep the selected paper section when the library unmounts for practice.
  const [pickedSection, setPickedSection] = useState<{ deckId: string; name: string }>();
  const libraryPages = libraryPlace.deckId === deckId ? libraryPlace.pages : undefined;
  const setLibraryPages = useCallback((pages: LibraryPage[]) => setLibraryPlace({ deckId, pages }), [deckId]);
  // Ready to schedule as soon as this device holds a copy of the deck (every open writes the
  // merged deck back, every grade writes here first), so Practise works at once instead of
  // waiting on the network on every open; the remote copy is merged in when it arrives. A
  // device that has never opened this deck still waits, so its first queue is not built
  // from nothing.
  const [deckReady, setDeckReady] = useState(() => heldOnDevice(deck));
  const [online, setOnline] = useState(() => typeof navigator === 'undefined' ? true : navigator.onLine);

  useEffect(() => {
    const goOnline = () => setOnline(true);
    const goOffline = () => setOnline(false);
    window.addEventListener('online', goOnline);
    window.addEventListener('offline', goOffline);
    return () => {
      window.removeEventListener('online', goOnline);
      window.removeEventListener('offline', goOffline);
    };
  }, []);

  // Seed FRESH from Firestore on mount — never from the app-start progress
  // snapshot, which is what makes other tools lose state saved this session.
  useEffect(() => {
    let cancelled = false;
    const local = readLocal(uid, deckId);
    setDeck(local);
    setDeckReady(papersOnly || heldOnDevice(local));
    if (papersOnly) return;
    // The deck document must exist before any per-card updateDoc: updateDoc
    // fails on a missing document, and those writes are fired and never awaited,
    // so without this every single review was silently lost.
    ensureDeck(uid, deckId, Date.now());
    fetchDeck(uid, deckId).then(remote => {
      if (cancelled) return;
      // Re-read rather than closing over the snapshot taken before the fetch —
      // a grade made while the read was in flight would otherwise be overwritten.
      const merged = mergeDecks(readLocal(uid, deckId), remote);
      writeLocal(uid, deckId, merged);
      setDeck(merged);
      setDeckReady(true);
    });
    return () => { cancelled = true; };
  }, [uid, deckId, papersOnly]);

  // Cards for the current level only, fetched on demand so a student never
  // downloads the level they are not sitting.
  const [cards, setCards] = useState<SecCard[]>([]);
  const [cardsLoading, setCardsLoading] = useState(true);
  const [cardsError, setCardsError] = useState(false);
  const [cardsAttempt, setCardsAttempt] = useState(0);
  const [launchingTopicId, setLaunchingTopicId] = useState<string | null>(null);
  const launchTimerRef = useRef<number | null>(null);
  useEffect(() => {
    let cancelled = false;
    setCardsLoading(true);
    setCardsError(false);
    // The subject's filing under the Topic Atlas headings arrives with its cards (atlasModel.ts).
    Promise.all([loadCards(subjectId, level), loadAtlasModel(subjectId)]).then(([loaded]) => {
      if (cancelled) return;
      setCards(loaded);
      setCardsLoading(false);
    }).catch(() => {
      if (cancelled) return;
      setCards([]);
      setCardsError(true);
      setCardsLoading(false);
    });
    return () => { cancelled = true; };
  }, [subjectId, level, cardsAttempt]);

  useEffect(() => () => {
    if (launchTimerRef.current !== null) window.clearTimeout(launchTimerRef.current);
  }, []);

  const practiceLinkUsed = useRef(false);
  useEffect(() => {
    if (!practiceLink || practiceLinkUsed.current || cardsLoading || cardsError || subjectId !== practiceLink.subjectId || level !== practiceLink.level) return;
    const byId = new Map(cards.map(card => [card.id, card]));
    const queue = practiceLink.ids.map(id => byId.get(id)).filter((card): card is SecCard => Boolean(card));
    if (!queue.length) return;
    practiceLinkUsed.current = true;
    consumeInitialPracticeLink();
    // Opened by a link pressed in the Topic Atlas inside the app: closing the practice returns there.
    setScreen(practiceLink.inPlace ? { name: 'session', cards: queue, byLink: true } : { name: 'session', cards: queue });
  }, [practiceLink, cards, cardsLoading, cardsError, subjectId, level]);

  const memories = deck.cards;
  const retention = retentionFor(now(), deck.examTs);
  /* Cards with a recording are sat in Listening Studio, so they are not in
     the board's counts or in any review queue. They are still this deck's
     cards: the Studio records them through handleGrade below. */
  const writtenCards = useMemo(() => cards.filter(isWrittenPracticeCard), [cards]);
  // Only advertise recordings the student can actually play.
  const listeningCount = useMemo(() => cards.filter(card => card.audioMaterial).length, [cards]);
  // A former syllabus part can still open from the archive, a saved set or a shared link.
  const reviewCards = useMemo(() => writtenCards.filter(isCurrentCard), [writtenCards]);

  const selected = pickedSection?.deckId === deckId ? pickedSection.name : 'all';
  const filtered = useMemo(() => selected === 'all' ? reviewCards :
    reviewCards.filter(card => askRecord(card.id)?.paperSection === selected), [reviewCards, selected]);
  const paperSection = filtered.length ? selected : 'all';
  const practiceCards = filtered.length ? filtered : reviewCards;
  const cohortMenu = useMemo(() => markBankCurriculumMenu(subjectId, level, examDate, writtenCards), [subjectId, level, examDate, writtenCards]);
  const topicCardsFor = (id: string, pool: SecCard[]) => cardsForMenuTopic(id, pool, cohortMenu);

  const startSession = (topicId?: string, preparedQueue?: SecCard[]) => {
    if (launchingTopicId !== null) return;
    const pool = topicId ? topicCardsFor(topicId, writtenCards) : reviewCards;
    if (!pool.length && !preparedQueue?.length) return;
    const queue = preparedQueue
      ?? resolveSessionQueue(pool, memories, now(), deck.examTs);
    if (!queue.length) return;
    // A few frames for the pressed row to show before the fixed question
    // workspace takes over: navigation continuity, not a loading interstitial
    // (it was 180ms, which read as a slow tap).
    setLaunchingTopicId(topicId ?? '__all__');
    launchTimerRef.current = window.setTimeout(() => {
      setScreen({ name: 'session', cards: queue, topicId });
      setLaunchingTopicId(null);
      launchTimerRef.current = null;
    }, 60);
  };

  // Journey Points (4 Dec 2026): each card tried pays by its size, whatever the
  // grade, once its think time has passed; the server checks and adds it.
  const journey = useOptionalProgress();
  const sendJourneyEvent = journey?.sendJourneyEvent;
  const gradeNotes = useRef(new Map<string, string>());
  const cardTimings = useRef(new Map<string, { shownAt: number; revealedAt: number }>());
  const dueClearedSent = useRef(false);
  /** Cards due when this deck was first opened today: clearing them all pays once. */
  const dueAtStart = useMemo(() => {
    const day = irishDay(now());
    const key = `nextstepuni:mb-due-start:v1:${uid ?? 'anon'}:${deckId}:${day}`;
    try {
      const saved = Number(localStorage.getItem(key));
      if (saved > 0) return saved;
    } catch { /* storage unavailable: count afresh */ }
    const t = now();
    const count = reviewCards.filter(card => memories[card.id] && isDue(card.id, memories[card.id], t, retention)).length;
    try { localStorage.setItem(key, String(count)); } catch { /* not kept */ }
    return count;
    // Counted once per deck and day (kept in storage), so later grades do not move it.
  }, [uid, deckId, reviewCards.length]);

  const handleGrade = useCallback((r: SessionCardResult): string => {
    const t = now();
    const before = memories[r.cardId] ?? NEW_CARD;
    const after = gradeCard(before, r.grade, t, retention);
    const nextDeck = commitReview(uid, deckId, r.cardId, after, t);
    setDeck(nextDeck);
    const card = cards.find(candidate => candidate.id === r.cardId);
    // Only a practice card carries its think time; Listening Studio and the starting-point check earn their own way.
    const timing = cardTimings.current.get(r.cardId);
    cardTimings.current.delete(r.cardId);
    if (sendJourneyEvent && card && timing && !isUnscoredReviewCard(card)) {
      const marks = r.marksAvailable || card.totalMarks || 0;
      const outcome = sendJourneyEvent('card', r.cardId, {
        marks,
        shownAt: timing.shownAt,
        revealedAt: timing.revealedAt,
        due: Boolean(memories[r.cardId]) && isDue(r.cardId, before, t, retention),
        fresh: !memories[r.cardId],
      });
      const line = outcome?.lines[0];
      if (line) gradeNotes.current.set(r.cardId, line.jp > 0 ? `+${line.jp} JP.` : line.reason?.startsWith('Answer shown') ? 'Take the full think time to earn points.' : '');
      const stillDue = reviewCards.filter(c => nextDeck.cards[c.id] && isDue(c.id, nextDeck.cards[c.id], t, retention)).length;
      if (dueAtStart >= 5 && stillDue === 0 && !dueClearedSent.current) {
        dueClearedSent.current = true;
        sendJourneyEvent('due-cleared', deckId, { due: dueAtStart });
      }
    }
    // Unscored reviews, including an explicit SEC no-award, are not assessed
    // zeros: they record no numerical accuracy.
    if (uid && uid !== DEMO_STUDENT_UID && card && !isUnscoredReviewCard(card)) {
      const ratio = r.marksAvailable > 0 ? r.marksClaimed / r.marksAvailable : 0;
      const accuracyBand = ratio >= 1 ? 'full' : ratio >= 0.7 ? 'strong' : ratio > 0 ? 'partial' : 'none';
      trackProgrammeEvent('practice_attempt_completed', {
        source: 'practice',
        subjectId: card.subjectId,
        topicId: card.topicId,
        accuracyBand,
      });
    }
    return intervalWords(r.cardId, after, t, retention);
  }, [cards, memories, uid, deckId, retention, now, sendJourneyEvent, reviewCards, dueAtStart]);

  /* ------------------------------------------------------------ session ---- */

  if (screen.name === 'starting-point') return <StartingPointCheck
    subjectLabel={subject.title} level={level} spec={cohortMenu.spec} cards={reviewCards}
    memories={memories} now={now} examTs={deck.examTs} onGrade={handleGrade}
    onClose={() => setScreen({ name: 'board' })}
    onPractice={(topicId, card) => startSession(topicId, [card])}
  />;

  if (screen.name === 'session') {
    const reviewPool = screen.topicId ? topicCardsFor(screen.topicId, practiceCards) : practiceCards;
    const reviewPoolLabel = screen.topicId
      ? cohortMenu.strands
        .flatMap(strand => strand.topics)
        .find(topic => topic.id === screen.topicId)?.title ?? 'this topic'
      : subject.title;
    return (
      <SessionScreen
        paperLayout
        cards={screen.cards}
        subjectLabel={subject.title}
        reviewPoolTotal={reviewPool.length}
        reviewPoolLabel={reviewPoolLabel}
        onGrade={handleGrade}
        gradeNote={cardId => gradeNotes.current.get(cardId)}
        onCardTiming={(cardId, timing) => cardTimings.current.set(cardId, timing)}
        onExit={() => { if (screen.byLink && nav) nav.goBack(); else setScreen({ name: 'board' }); }}
        onFinish={results => setScreen({ name: 'close', results, topicId: screen.topicId })}
        away={away}
        isSaved={isSaved}
        onToggleSaved={toggleSaved}
      />
    );
  }

  // Kept out of sight while a link it opened is on screen: only a practice run is kept (above).
  if (away) return null;

  /* -------------------------------------------------------------- close ---- */

  if (screen.name === 'close') {
    // Unscored reviews stay out of totals, percentages and missed-mark suggestions.
    const scored = screen.results.filter(result => {
      const resultCard = cards.find(card => card.id === result.cardId);
      return !resultCard || !isUnscoredReviewCard(resultCard);
    });
    const unscoredCount = screen.results.length - scored.length;
    const reviewOnly = scored.length === 0;
    const claimed = scored.reduce((n, r) => n + r.marksClaimed, 0);
    const available = scored.reduce((n, r) => n + r.marksAvailable, 0);
    const left = available - claimed;
    const worst = [...scored].sort(
      (a, b) => (b.marksAvailable - b.marksClaimed) - (a.marksAvailable - a.marksClaimed),
    )[0];
    const worstCard = worst && cards.find(c => c.id === worst.cardId);
    const worstGap = worst ? worst.marksAvailable - worst.marksClaimed : 0;
    const distinct = new Set(screen.results.map(result => {
      const resultCard = cards.find(card => card.id === result.cardId);
      return resultCard ? listeningExerciseKey(resultCard) ?? resultCard.id : result.cardId;
    })).size;
    const nextPool = screen.topicId ? topicCardsFor(screen.topicId, practiceCards) : practiceCards;
    const nextQueue = resolveSessionQueue(nextPool, memories, now(), deck.examTs);
    const nextAction = nextSessionActionLabel(
      sessionExerciseCount(nextQueue),
      Boolean(screen.topicId),
      subject.title,
    );

    // The end of a run, in the agreed look (mark-bank-library.css, "The end of a practice
    // run"): a light headline on the white page, the three figures in one line, the next
    // review under a rule, and two buttons of one height (the charcoal one goes back).
    const figures = [
      { label: 'Marks banked', value: claimed, success: true },
      { label: 'Available', value: available, success: false },
      { label: 'To revisit', value: Math.max(0, left), success: false },
    ];
    return (
      <div className="mark-bank-theme mb-close">
        <div className="mb-close-col">
          <span className="t-label mb-close-label">Session complete</span>
          <h2 className="t-title mb-close-title">
            {reviewOnly ? 'Your review is complete.' : left === 0 ? 'Every mark banked.' : 'Good work. Keep building.'}
          </h2>
          <p className="t-sub mb-close-sub">
            {distinct} {distinct === 1 ? 'question' : 'questions'} reviewed · {subject.title} · {MARK_BANK_LEVEL_LABELS[level]} level
          </p>

          {!reviewOnly && (
            <dl className="mb-close-figures">
              {figures.map(figure => (
                <div key={figure.label} className="mb-close-fig">
                  <dt className="t-label mb-close-fig-name">
                    {figure.success && figure.value > 0 ? <AnswerTick className="mb-close-tick" /> : null}
                    {figure.label}
                  </dt>
                  <dd className="mb-close-fig-value">{figure.value}</dd>
                </div>
              ))}
            </dl>
          )}
          {unscoredCount > 0 && <p className="t-meta mb-close-note">
            {unscoredCount} {unscoredCount === 1 ? 'answer review had' : 'answer reviews had'} no calculated marks
            {reviewOnly ? '.' : unscoredCount === 1 ? ' and is excluded from these totals.' : ' and are excluded from these totals.'}
          </p>}

          {!reviewOnly && ((left > 0 && worstCard) || left === 0) && <section className="mb-close-next">
            {left > 0 && worstCard && (
              <>
                <span className="t-label mb-close-label">Best next review</span>
                <p className="t-row mb-close-next-title">
                  {worstCard.questionRef} · {worstGap} {worstGap === 1 ? 'mark' : 'marks'} to recover
                </p>
                <p className="t-meta mb-close-next-text">{worstCard.questionText}</p>
              </>
            )}
            {left === 0 && (
              <p className="t-body mb-close-next-done">
                <AnswerTick className="mb-close-tick" />
                <span>Nothing left behind. The scheduler will bring these marks back before they fade.</span>
              </p>
            )}
          </section>}

          <div className="mb-close-acts">
            <Button kind="main" size="lg" block onClick={() => setScreen({ name: 'board' })}>Back to Mark Bank</Button>
            {nextQueue.length > 0 && (
              <Button size="lg" block onClick={() => startSession(screen.topicId, nextQueue)}>
                {nextAction}
              </Button>
            )}
          </div>
        </div>
      </div>
    );
  }

  if (studio) return <ListeningStudio
    uid={uid} subjectId={subjectId} subjectLabel={subject.title} level={level}
    subjects={studioSubjects.map(s => ({ id: s.id, title: s.title }))} mySubjectIds={myStudioSubjectIds}
    chooseSubject={chooseSubject} chooseLevel={chooseLevel}
    cards={cards} memories={memories} loading={cardsLoading} error={cardsError}
    onRetry={() => setCardsAttempt(value => value + 1)} onGrade={handleGrade} onLeave={onLeaveStudio}
  />;

  return <MarkBankLibrary key={deckId} examDate={examDate} subjectId={subjectId} level={level} cards={writtenCards} state={deck} now={now}
    listeningCount={listeningCount} onOpenListeningStudio={onOpenListeningStudio}
    paperSection={paperSection} onPaperSectionChange={name => setPickedSection({ deckId, name })}
    pages={libraryPages} onPagesChange={setLibraryPages} mySubjectIds={mySubjectIds}
    chooseSubject={chooseSubject} chooseLevel={chooseLevel} canSelectSubject={canSelectSubject} subjects={subjects}
    onStartingPoint={() => setScreen({ name: 'starting-point' })}
    onStart={startSession} busy={launchingTopicId!==null} ready={deckReady&&!cardsLoading&&!cardsError} savedIds={savedIds}
    loading={cardsLoading} error={cardsError} onRetry={()=>setCardsAttempt(value=>value+1)} online={online}/>;
};
export default MarkBank;
