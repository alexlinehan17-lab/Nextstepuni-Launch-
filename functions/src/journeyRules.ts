/**
 * Journey Points: every way to earn, and the one streak (Alex, 4 December 2026).
 *
 * The proposal page is https://claude.ai/artifact/546HrvczCk9rZAjhtWEmnj and his
 * rulings are in the design skill's decisions.md ("Journey Points: more ways to
 * earn, one streak"). In short:
 *  - the app says what happened; the server applies these rules and adds the
 *    points (functions/src/journeyLedger.ts), so the app never sends a figure;
 *  - pay for trying, never for the marks a student gives themselves;
 *  - a think time before an answer can pay; each thing pays once; a daily ceiling
 *    on every source; the day is Irish time as the server sees it;
 *  - one streak for real study, with two rest days a week, shields (earned at
 *    every 7 days kept, or bought for 75 JP, two held at most) and a win-back.
 *
 * Pure on purpose: no Firebase imports. The server trigger applies these rules
 * and the app reads the same module to draw the streak, so the two never
 * disagree about what a day was.
 */

export const IRISH_TIME_ZONE = 'Europe/Dublin';
const DAY_MS = 86_400_000;

// ─── Days ──────────────────────────────────────────────────────────────────

const dayFormatter = new Intl.DateTimeFormat('en-CA', {
  timeZone: IRISH_TIME_ZONE,
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
});

/** The Irish calendar day ('YYYY-MM-DD') of an instant. */
export function irishDay(ms: number): string {
  return dayFormatter.format(new Date(ms));
}

function dayToUtc(day: string): number {
  const [y, m, d] = day.split('-').map(Number);
  return Date.UTC(y, m - 1, d);
}

export function addDays(day: string, n: number): string {
  return new Date(dayToUtc(day) + n * DAY_MS).toISOString().slice(0, 10);
}

/** Whole days from a to b (b later is positive). */
export function daysBetween(a: string, b: string): number {
  return Math.round((dayToUtc(b) - dayToUtc(a)) / DAY_MS);
}

/** 0 = Monday … 6 = Sunday. */
export function weekdayIndex(day: string): number {
  return (new Date(dayToUtc(day)).getUTCDay() + 6) % 7;
}

export function mondayOf(day: string): string {
  return addDays(day, -weekdayIndex(day));
}

export function monthOf(day: string): string {
  return day.slice(0, 7);
}

/** Refs become Firestore map keys: letters, digits and a few separators only. */
export function journeyKey(value: unknown): string {
  return String(value ?? '').slice(0, 200).replace(/[^A-Za-z0-9_\-:#|]/g, '_');
}

/** The event exactly as the server applies it: refs and topics as map-safe keys. */
export function normaliseJourneyEvent(event: JourneyEventInput): JourneyEventInput {
  const data = { ...(event.data ?? {}) };
  if (typeof data.topic === 'string') data.topic = journeyKey(data.topic);
  return { kind: event.kind, ref: journeyKey(event.ref), data };
}

export function isDayKey(value: unknown): value is string {
  return typeof value === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value);
}

const WEEKDAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

/**
 * The streak allows two rest days a week (Alex, 4 Dec 2026). Today a student
 * may have set up to six; until they choose again, the two kept are the ones
 * nearest the weekend (Sunday first), which is where most rest days sit.
 */
export function pickRestDays(names: unknown): number[] {
  if (!Array.isArray(names)) return [];
  const chosen = new Set(
    names
      .map((name) => WEEKDAY_NAMES.indexOf(String(name)))
      .filter((index) => index >= 0),
  );
  const preference = [6, 5, 4, 3, 2, 1, 0];
  return preference.filter((index) => chosen.has(index)).slice(0, JOURNEY_RATES.streak.restDaysPerWeek).sort();
}

// ─── Rates ─────────────────────────────────────────────────────────────────

export const JOURNEY_RATES = {
  study: {
    /** JP for every full 10 minutes in the study room. */
    per10: 10,
    /** Full rate for the first 3 hours a day (18 blocks of 10 minutes)… */
    fullRateBlocks: 18,
    /** …half rate for the next 2 hours, nothing after 5 hours. */
    halfRateBlocks: 12,
    finishShort: 10,
    finishLong: 20,
    keepGoing: 10,
    debriefQuick: 10,
    debriefFull: 20,
    debriefMinMinutes: 10,
    maxSessionMinutes: 300,
    /** Minutes allowed beyond the server's own clock for a session it saw start. */
    startGraceMinutes: 5,
    /** Sessions the server never saw start (offline, or an old app) pay for an hour a day between them. */
    unseenStartMinutes: 60,
  },
  logged: {
    per10: 5,
    maxMinutesPerLog: 60,
    maxJpPerDay: 60,
    /** Today and the six days before it (Alex, 4 Dec 2026). */
    daysBack: 6,
    streakMinutes: 20,
    streakDaysInSeven: 2,
  },
  card: {
    thinkPerMark: 3,
    thinkMin: 20,
    thinkMax: 180,
    dailyCap: 60,
    dueClear: 10,
    dueClearMin: 5,
  },
  atlas: {
    thinkPerMark: 3,
    thinkMin: 60,
    thinkMax: 600,
    dailyCap: 60,
    topic: 25,
    topicMin: 4,
    againAfterDays: 30,
  },
  paper: {
    full: 80,
    fullPerDay: 1,
    section: 25,
    sectionsPerDay: 2,
    debrief: 15,
    againAfterDays: 30,
    /** The clock has to run for at least half the paper's own time. */
    minClockShare: 0.5,
  },
  daily10: { jp: 20, thinkPerCard: 20 },
  listening: { whole: 30, wholePerDay: 2, section: 8, sectionsPerDay: 2, againAfterDays: 30, playThrough: 0.9 },
  reflex: { round: 5, perDay: 3, minQuestions: 5 },
  setup: {
    jp: 15,
    tools: ['points-passport', 'future-finder', 'college-compass', 'coursework-companion', 'comeback-engine'],
  },
  mix: { jp: 30, kinds: 3 },
  /** Seconds of think time the server lets a student spend at once; refills in real time. */
  effortBucketSeconds: 1200,
  streak: {
    keep: { studyMinutes: 20, cards: 10, atlas: 2, sections: 1, listening: 1, loggedMinutes: 20 },
    restDaysPerWeek: 2,
    shieldEvery: 7,
    shieldMax: 2,
    shieldPrice: 75,
    winBackDays: 2,
    /** Daily bonus by streak length: from day 3, 7, 14 and 30. */
    daily: [
      { from: 30, jp: 20 },
      { from: 14, jp: 15 },
      { from: 7, jp: 10 },
      { from: 3, jp: 5 },
    ],
    milestones: [
      { day: 7, jp: 40, monthly: true },
      { day: 14, jp: 60, monthly: true },
      { day: 30, jp: 150, monthly: false },
      { day: 60, jp: 250, monthly: false },
      { day: 100, jp: 400, monthly: false },
    ],
    weekFive: 30,
    weekAll: 50,
    reviewRun: [
      { day: 7, jp: 30 },
      { day: 30, jp: 100 },
    ],
    /** On the switch, the streak a student already has carries over, up to this. */
    seedCap: 100,
  },
} as const;

/** JP for a Mark Bank card by the marks it is worth. */
export function cardJp(marks: number): number {
  if (marks <= 20) return 2;
  if (marks <= 40) return 4;
  return 6;
}

/** JP for a Topic Atlas past question by its marks. */
export function atlasJp(marks: number): number {
  if (marks <= 20) return 3;
  if (marks <= 50) return 6;
  return 10;
}

export function thinkSeconds(marks: number, perMark: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, Math.round(marks * perMark)));
}

/** JP for study-room blocks, given how many blocks were already counted that day. */
export function studyBlocksJp(blocksBefore: number, blocks: number): number {
  const { per10, fullRateBlocks, halfRateBlocks } = JOURNEY_RATES.study;
  let jp = 0;
  for (let i = blocksBefore; i < blocksBefore + blocks; i++) {
    if (i < fullRateBlocks) jp += per10;
    else if (i < fullRateBlocks + halfRateBlocks) jp += per10 / 2;
  }
  return jp;
}

// ─── State ─────────────────────────────────────────────────────────────────

/** What a student did on one Irish day. Short keys: this map is rewritten on every event. */
export interface DayLog {
  /** study-room minutes */ sm?: number;
  /** study-room 10-minute blocks counted toward the day's rate */ sb?: number;
  /** minutes paid from sessions the server never saw start (an hour a day at most) */ um?: number;
  /** Mark Bank cards tried with their think time */ cd?: number;
  /** JP from cards */ cj?: number;
  /** cards that paid today */ cids?: string[];
  /** Topic Atlas questions done and marked */ at?: number;
  /** JP from Topic Atlas */ aj?: number;
  /** past-paper sittings (a full paper or a section) */ ps?: number;
  /** full papers paid */ pf?: number;
  /** paper sections paid */ px?: number;
  /** the Daily 10 finished */ d10?: number;
  /** listening sections played through and checked */ ls?: number;
  /** listening sections paid */ lp?: number;
  /** whole listenings paid */ lw?: number;
  /** listening sections saved today, by key */ lks?: string[];
  /** Command-Word Reflex rounds paid */ rx?: number;
  /** minutes of study logged afterwards that may keep the streak */ lg?: number;
  /** due cards cleared (bonus paid) */ dc?: number;
  /** the streak's daily bonus paid */ kp?: number;
}

export interface StreakCheckpoint {
  /** Last day folded for good. Days after it are still open to logs or a win-back. */
  day: string;
  current: number;
  longest: number;
  shields: number;
  /** Days kept by logged study alone, in the trailing week. */
  logOnly: string[];
  broken?: { on: string; was: number };
  winBackMonth?: string;
}

export interface RecentSession {
  /** day it counts for */ d: string;
  /** start, end (client ms) */ s: number;
  e: number;
  /** minutes paid for */ m: number;
  /** server ms when the session was seen to start */ st?: number;
  /** 1 once paid */ p?: number;
  /** 1 for study logged afterwards */ lg?: number;
}

export interface JourneyState {
  v: 1;
  cp: StreakCheckpoint;
  days: Record<string, DayLog>;
  /** Days kept and settled, most recent fortnight (the week bonus and the calendar read them). */
  kept: string[];
  /** Days a shield covered, most recent fortnight. */
  covered: string[];
  rest: { from: string; days: number[] }[];
  bought: { day: string; n: number }[];
  ms: { m7?: string; m14?: string; m30?: number; m60?: number; m100?: number };
  /** This week: bonuses paid, kinds of study, and (for the admin's weekly check)
   *  JP earned and attempts refused for rushing. */
  wk: { w: string; b5?: number; ball?: number; kinds: string[]; mix?: number; jp?: number; rf?: number };
  /** Last week's tallies, kept for the admin's weekly check. */
  pw?: { w: string; jp: number; rf: number };
  rv: { cur: number; last?: string; p7?: string };
  ss: Record<string, RecentSession>;
  /** JP from logged study, by the day studied (last 8 days). */
  lj: Record<string, number>;
  bucket: { t: number; s: number };
  setup: string[];
  /** JP earned and spent through the ledger, all time. The server adds the same
   *  figures to progress/{uid}.pointsData.journeyEarned / journeySpent in the same
   *  transaction, so the app can tell which awards a loaded total already holds. */
  jt: number;
  js: number;
}

export interface PaidEntry {
  /** times paid */ n: number;
  /** day last paid */ last: string;
  /** topic (Topic Atlas) */ t?: string;
  /** debrief paid for this sitting's day */ db?: string;
}

export interface ProgressFacts {
  restDays?: unknown;
  timetableStreak?: { currentStreak?: unknown; longestStreak?: unknown; lastActiveDate?: unknown };
  earned: number;
  spent: number;
}

export interface JourneyEventInput {
  kind: string;
  ref: string;
  data: Record<string, unknown>;
}

export interface LedgerLine {
  label: string;
  jp: number;
  /** Why a line paid nothing, in the student's words. */
  reason?: string;
  /** 1 when the attempt was refused for rushing (an answer shown before its think
   *  time, too many too quickly, a clock or recording cut short). The admin's
   *  weekly check counts these (Alex, 6 Dec 2026). */
  rush?: 1;
}

export interface JourneyOutcome {
  state: JourneyState;
  /** Entries to merge into the event's paid-once bucket. */
  paid?: Record<string, PaidEntry>;
  lines: LedgerLine[];
  earned: number;
  spent: number;
  day: string;
}

/** Which paid-once bucket (progress/{uid}/journeyPaid/{bucket}) an event reads. */
export function paidBucketFor(kind: string): string | null {
  switch (kind) {
    case 'atlas':
    case 'atlas-topic':
      return 'atlas';
    case 'paper':
    case 'paper-section':
    case 'paper-debrief':
      return 'papers';
    case 'listening':
    case 'listening-section':
      return 'listening';
    default:
      return null;
  }
}

export const JOURNEY_EVENT_KINDS = [
  'start',
  'session-start',
  'session',
  'logged',
  'card',
  'due-cleared',
  'daily10',
  'atlas',
  'atlas-topic',
  'paper',
  'paper-section',
  'paper-debrief',
  'listening',
  'listening-section',
  'reflex',
  'setup',
  'shield-buy',
] as const;

/**
 * Kinds only the server may add; firestore.rules refuses them from the app.
 *  - gift: points from Nextstepuni, one ledger line (data: { jp, label }). It adds to
 *    the student's earned total and to nothing else: not the streak, not the week's
 *    tallies, and not `jt`, which counts what the student's own study earned.
 *  - replay: applies the student's waiting events (ones that failed), as they happened.
 */
export const JOURNEY_SERVER_KINDS = ['gift', 'replay'] as const;

/** The most one gift can hold. */
export const JOURNEY_GIFT_MAX = 5000;

/** A gift as the one ledger line the student sees, or null when its figures cannot be used. */
export function giftLine(data: Record<string, unknown>): LedgerLine | null {
  const jp = typeof data.jp === 'number' && Number.isFinite(data.jp) ? Math.floor(data.jp) : 0;
  const label = typeof data.label === 'string' ? data.label.trim().slice(0, 80) : '';
  return jp >= 1 && jp <= JOURNEY_GIFT_MAX && label ? { label, jp } : null;
}

/**
 * Which waiting events (ones whose trigger failed) can still be applied as they
 * happened, oldest first. An event is left alone when a later one has already been
 * applied (`lastAppliedMs`): the streak has moved past its day and the week's tallies
 * past its week, and applying it would turn both back. It is also left alone when it
 * is newer than `beforeMs`, because its own trigger may still be running.
 */
export function replayOrder(waiting: { id: string; ms: number }[], lastAppliedMs: number, beforeMs: number): string[] {
  return waiting
    .filter(event => event.ms > lastAppliedMs && event.ms <= beforeMs)
    .sort((a, b) => a.ms - b.ms || a.id.localeCompare(b.id))
    .map(event => event.id);
}

// ─── The streak ────────────────────────────────────────────────────────────

export type DayStatus = 'kept' | 'rest' | 'covered' | 'missed' | 'pending' | 'open' | 'winback';

function num(value: unknown): number {
  return typeof value === 'number' && Number.isFinite(value) ? value : 0;
}

function restDaysOn(state: Pick<JourneyState, 'rest'>, day: string): number[] {
  let days: number[] = [];
  for (const entry of state.rest) {
    if (entry.from <= day) days = entry.days;
  }
  return days;
}

export function isRestDay(state: Pick<JourneyState, 'rest'>, day: string): boolean {
  return restDaysOn(state, day).includes(weekdayIndex(day));
}

/** Kept by real study, by a log, or not at all. */
export function keptBy(log: DayLog | undefined, logOnlyBefore: string[], day: string): 'real' | 'log' | null {
  const keep = JOURNEY_RATES.streak.keep;
  if (log) {
    if (
      num(log.sm) >= keep.studyMinutes ||
      num(log.cd) >= keep.cards ||
      num(log.d10) >= 1 ||
      num(log.at) >= keep.atlas ||
      num(log.ps) >= keep.sections ||
      num(log.ls) >= keep.listening
    )
      return 'real';
    if (num(log.lg) >= keep.loggedMinutes) {
      const windowStart = addDays(day, -6);
      const used = logOnlyBefore.filter((d) => d >= windowStart && d < day).length;
      if (used < JOURNEY_RATES.logged.streakDaysInSeven) return 'log';
    }
  }
  return null;
}

/** A double day (twice what keeps the streak) wins back a broken streak. Logs never count. */
export function isDoubleDay(log: DayLog | undefined): boolean {
  if (!log) return false;
  const keep = JOURNEY_RATES.streak.keep;
  const units =
    Math.floor(num(log.sm) / keep.studyMinutes) +
    Math.floor(num(log.cd) / keep.cards) +
    (num(log.d10) >= 1 ? 1 : 0) +
    Math.floor(num(log.at) / keep.atlas) +
    num(log.ps) +
    num(log.ls);
  return units >= 2;
}

/**
 * One day of the streak. `today` decides what is still open: today itself, and
 * yesterday (study from yesterday may still be logged until midnight tonight).
 * A missed day after that uses a shield if one is held; otherwise the streak
 * breaks, and a double day within the next two days wins it back, once a month.
 */
export function foldDay(
  cp: StreakCheckpoint,
  day: string,
  log: DayLog | undefined,
  state: Pick<JourneyState, 'rest' | 'bought'>,
  today: string,
): { cp: StreakCheckpoint; status: DayStatus; shieldEarned: boolean } {
  const { shieldEvery, shieldMax, winBackDays } = JOURNEY_RATES.streak;
  const next: StreakCheckpoint = { ...cp, day, logOnly: cp.logOnly.filter((d) => d >= addDays(day, -6)) };
  for (const purchase of state.bought) {
    if (purchase.day === day) next.shields = Math.min(shieldMax, next.shields + purchase.n);
  }
  let status: DayStatus;
  let shieldEarned = false;
  const kept = keptBy(log, cp.logOnly, day);
  if (kept) {
    if (kept === 'log') next.logOnly = [...next.logOnly, day];
    next.current = cp.current + 1;
    status = 'kept';
    if (
      cp.broken &&
      daysBetween(cp.broken.on, day) <= winBackDays &&
      isDoubleDay(log) &&
      cp.winBackMonth !== monthOf(day)
    ) {
      next.current = cp.broken.was + next.current;
      next.winBackMonth = monthOf(day);
      delete next.broken;
      status = 'winback';
    } else if (next.current % shieldEvery === 0 && next.shields < shieldMax) {
      next.shields += 1;
      shieldEarned = true;
    }
    next.longest = Math.max(next.longest, next.current);
  } else if (isRestDay(state, day)) {
    status = 'rest';
  } else if (day >= today) {
    status = 'open';
  } else if (daysBetween(day, today) === 1) {
    status = 'pending';
  } else if (next.shields > 0) {
    next.shields -= 1;
    status = 'covered';
  } else {
    next.broken = { on: day, was: cp.current };
    next.current = 0;
    status = 'missed';
  }
  // The win-back window closes once the second day after the break is over.
  if (next.broken && status !== 'missed') {
    const since = daysBetween(next.broken.on, day);
    if (since > winBackDays || (since === winBackDays && status !== 'open' && status !== 'pending')) {
      // Removed, never set to undefined: the database refuses to save undefined.
      delete next.broken;
    }
  }
  return { cp: next, status, shieldEarned };
}

export interface StreakView {
  current: number;
  longest: number;
  shields: number;
  /** The last 14 days, oldest first, ending today. */
  recent: { day: string; status: DayStatus }[];
  /** Set while a broken streak can still be won back. */
  winBack?: { was: number; until: string };
  today: { kept: boolean; studyMinutes: number; cards: number };
  /** Yesterday not yet kept, still open to a log; a held shield covers it tonight. */
  yesterdayOpen: boolean;
}

/** The streak as the student sees it today, from the server's state. */
export function streakView(state: JourneyState, today: string): StreakView {
  let cp = state.cp;
  const statuses = new Map<string, DayStatus>();
  for (const d of state.kept) statuses.set(d, 'kept');
  for (const d of state.covered) statuses.set(d, 'covered');
  for (let day = addDays(cp.day, 1); day <= today; day = addDays(day, 1)) {
    const folded = foldDay(cp, day, state.days[day], state, today);
    cp = folded.cp;
    statuses.set(day, folded.status);
  }
  const recent: StreakView['recent'] = [];
  for (let i = 13; i >= 0; i--) {
    const day = addDays(today, -i);
    let status = statuses.get(day);
    if (!status) status = isRestDay(state, day) ? 'rest' : day <= state.cp.day ? 'missed' : 'open';
    recent.push({ day, status });
  }
  const log = state.days[today];
  return {
    current: cp.current,
    longest: Math.max(cp.longest, cp.current),
    shields: cp.shields,
    recent,
    winBack: cp.broken ? { was: cp.broken.was, until: addDays(cp.broken.on, JOURNEY_RATES.streak.winBackDays) } : undefined,
    today: { kept: keptBy(log, cp.logOnly, today) !== null, studyMinutes: num(log?.sm), cards: num(log?.cd) },
    yesterdayOpen: statuses.get(addDays(today, -1)) === 'pending',
  };
}

// ─── Applying an event ─────────────────────────────────────────────────────

function emptyState(today: string, progress: ProgressFacts, data: Record<string, unknown>): JourneyState {
  const cap = JOURNEY_RATES.streak.seedCap;
  let seed = 0;
  let longest = 0;
  const ts = progress.timetableStreak;
  if (ts && isDayKey(ts.lastActiveDate) && daysBetween(ts.lastActiveDate, today) <= 3) {
    seed = num(ts.currentStreak) - (ts.lastActiveDate === today ? 1 : 0);
    longest = num(ts.longestStreak);
  }
  // Paper Trail kept its own streak on the device; the app reports it once.
  if (isDayKey(data.paperTrailLast) && daysBetween(data.paperTrailLast, today) <= 1) {
    seed = Math.max(seed, num(data.paperTrail) - (data.paperTrailLast === today ? 1 : 0));
  }
  seed = Math.max(0, Math.min(cap, Math.floor(seed)));
  longest = Math.max(seed, Math.min(365, Math.floor(longest)));
  return {
    v: 1,
    cp: {
      day: addDays(today, -1),
      current: seed,
      longest,
      shields: seed >= JOURNEY_RATES.streak.shieldEvery ? 1 : 0,
      logOnly: [],
    },
    days: {},
    kept: [],
    covered: [],
    rest: [{ from: '2000-01-01', days: pickRestDays(progress.restDays) }],
    bought: [],
    ms: {},
    wk: { w: mondayOf(today), kinds: [] },
    rv: { cur: 0 },
    ss: {},
    lj: {},
    bucket: { t: 0, s: JOURNEY_RATES.effortBucketSeconds },
    setup: [],
    jt: 0,
    js: 0,
  };
}

function cloneState(state: JourneyState): JourneyState {
  return JSON.parse(JSON.stringify(state)) as JourneyState;
}

/** Settle every day that can no longer change: three days back and earlier. */
function settle(state: JourneyState, today: string): void {
  const last = addDays(today, -3);
  while (state.cp.day < last) {
    const day = addDays(state.cp.day, 1);
    const folded = foldDay(state.cp, day, state.days[day], state, today);
    state.cp = folded.cp;
    if (folded.status === 'kept' || folded.status === 'winback') state.kept.push(day);
    if (folded.status === 'covered') state.covered.push(day);
    delete state.days[day];
    state.bought = state.bought.filter((b) => b.day > day);
  }
  const fortnight = addDays(today, -14);
  state.kept = state.kept.filter((d) => d >= fortnight);
  state.covered = state.covered.filter((d) => d >= fortnight);
  for (const day of Object.keys(state.days)) {
    if (day <= state.cp.day) delete state.days[day];
  }
  const week = addDays(today, -8);
  for (const [id, session] of Object.entries(state.ss)) {
    if (session.d < week) delete state.ss[id];
  }
  for (const day of Object.keys(state.lj)) {
    if (day < week) delete state.lj[day];
  }
  // Keep the rest-day choice in force on the settled day and every later one.
  const keepFrom = state.rest.reduce((idx, entry, i) => (entry.from <= state.cp.day ? i : idx), 0);
  state.rest = state.rest.slice(keepFrom);
  if (state.wk.w !== mondayOf(today)) {
    state.pw = { w: state.wk.w, jp: num(state.wk.jp), rf: num(state.wk.rf) };
    state.wk = { w: mondayOf(today), kinds: [] };
  }
}

/** A change of rest days counts from tomorrow, so a missed day can't be renamed a rest day. */
function syncRestDays(state: JourneyState, today: string, restDays: unknown): void {
  const wanted = pickRestDays(restDays);
  const latest = state.rest[state.rest.length - 1];
  if (latest && latest.days.join(',') === wanted.join(',')) return;
  const from = addDays(today, 1);
  state.rest = state.rest.filter((entry) => entry.from < from);
  state.rest.push({ from, days: wanted });
}

function dayLog(state: JourneyState, day: string): DayLog {
  if (!state.days[day]) state.days[day] = {};
  return state.days[day];
}

/** Take think time from the effort bucket, which refills at the speed of real time. */
function spendEffort(state: JourneyState, nowMs: number, seconds: number): boolean {
  const cap = JOURNEY_RATES.effortBucketSeconds;
  const held = state.bucket.t === 0 ? cap : Math.min(cap, state.bucket.s + Math.max(0, nowMs - state.bucket.t) / 1000);
  if (held < seconds) {
    state.bucket = { t: nowMs, s: held };
    return false;
  }
  state.bucket = { t: nowMs, s: held - seconds };
  return true;
}

function addKind(state: JourneyState, kind: string, lines: LedgerLine[]): void {
  if (state.wk.kinds.includes(kind)) return;
  state.wk.kinds.push(kind);
  if (state.wk.kinds.length >= JOURNEY_RATES.mix.kinds && !state.wk.mix) {
    state.wk.mix = 1;
    lines.push({ label: 'Mix it up: three kinds of study this week', jp: JOURNEY_RATES.mix.jp });
  }
}

/**
 * Pay the streak's bonuses the first time a day is kept: the daily bonus by
 * length, a milestone, and the full week. Runs after every event that adds study.
 */
function streakBonuses(state: JourneyState, day: string, today: string, lines: LedgerLine[]): void {
  const log = state.days[day];
  if (!log || log.kp) return;
  let cp = state.cp;
  let status: DayStatus = 'open';
  let shieldEarned = false;
  for (let d = addDays(cp.day, 1); d <= day; d = addDays(d, 1)) {
    const folded = foldDay(cp, d, state.days[d], state, today);
    cp = folded.cp;
    status = folded.status;
    shieldEarned = folded.shieldEarned;
  }
  if (status !== 'kept' && status !== 'winback') return;
  log.kp = 1;
  const length = cp.current;
  if (status === 'winback') lines.push({ label: `Streak won back: ${length} days`, jp: 0 });
  const tier = JOURNEY_RATES.streak.daily.find((t) => length >= t.from);
  if (tier) lines.push({ label: `Streak day ${length}`, jp: tier.jp });
  for (const milestone of JOURNEY_RATES.streak.milestones) {
    if (length !== milestone.day) continue;
    const key = `m${milestone.day}` as keyof JourneyState['ms'];
    if (milestone.monthly) {
      if (state.ms[key] === monthOf(day)) continue;
      (state.ms as Record<string, string | number>)[key] = monthOf(day);
    } else {
      if (state.ms[key]) continue;
      (state.ms as Record<string, string | number>)[key] = 1;
    }
    lines.push({ label: `${milestone.day} days in a row`, jp: milestone.jp });
  }
  if (shieldEarned) lines.push({ label: 'A streak shield for 7 days kept', jp: 0 });

  // The full week, Monday to Sunday.
  const week = mondayOf(day);
  if (state.wk.w !== week) return;
  let keptDays = 0;
  let restDays = 0;
  let probe = state.cp;
  const settledKept = new Set(state.kept);
  for (let i = 0; i < 7; i++) {
    const d = addDays(week, i);
    if (isRestDay(state, d)) restDays += 1;
    if (d <= state.cp.day) {
      if (settledKept.has(d)) keptDays += 1;
      continue;
    }
    if (d > today) continue;
    const folded = foldDay(probe, d, state.days[d], state, today);
    probe = folded.cp;
    if (folded.status === 'kept' || folded.status === 'winback') keptDays += 1;
  }
  const { weekFive, weekAll } = JOURNEY_RATES.streak;
  if (keptDays >= 5 && !state.wk.b5) {
    state.wk.b5 = 1;
    lines.push({ label: 'Five study days this week', jp: weekFive });
  }
  if (keptDays >= 5 && keptDays >= 7 - restDays && !state.wk.ball) {
    state.wk.ball = 1;
    lines.push({ label: 'Every study day this week', jp: weekAll - weekFive });
  }
}

function reviewRun(state: JourneyState, day: string, lines: LedgerLine[]): void {
  if (state.rv.last === day) return;
  state.rv.cur = state.rv.last === addDays(day, -1) ? state.rv.cur + 1 : 1;
  state.rv.last = day;
  for (const step of JOURNEY_RATES.streak.reviewRun) {
    if (state.rv.cur !== step.day) continue;
    if (step.day === 7) {
      if (state.rv.p7 === monthOf(day)) continue;
      state.rv.p7 = monthOf(day);
    }
    lines.push({ label: `Review run: ${step.day} days`, jp: step.jp });
  }
}

function zero(label: string, reason: string): LedgerLine {
  return { label, jp: 0, reason };
}

/** A refusal for rushing: pays nothing, and counts toward the admin's weekly check. */
function rushed(label: string, reason: string): LedgerLine {
  return { label, jp: 0, reason, rush: 1 };
}

function str(value: unknown, max = 120): string {
  return typeof value === 'string' ? value.slice(0, max) : '';
}

/** The day a piece of study counts for: its own day while it is still open, otherwise today. */
function countingDay(state: JourneyState, startMs: number, today: string): string {
  const day = irishDay(startMs);
  return day > state.cp.day && day <= today ? day : today;
}

/**
 * Apply one event. `nowMs` is when the server received it. Returns the new state,
 * the ledger lines (the event's own line first, then any bonus), and the change
 * to the student's earned and spent totals.
 */
export function applyJourneyEvent(input: {
  nowMs: number;
  state: JourneyState | null;
  paid: Record<string, PaidEntry>;
  progress: ProgressFacts;
  event: JourneyEventInput;
}): JourneyOutcome {
  const { nowMs, event, progress, paid } = input;
  const today = irishDay(nowMs);
  const data = event.data ?? {};
  const state = input.state ? cloneState(input.state) : emptyState(today, progress, data);
  settle(state, today);
  syncRestDays(state, today, progress.restDays);
  const lines: LedgerLine[] = [];
  const paidUpdates: Record<string, PaidEntry> = {};
  let spent = 0;
  const ref = str(event.ref, 200);
  const R = JOURNEY_RATES;

  const recentStart = nowMs - 2 * DAY_MS;
  const notFuture = (ms: number) => ms <= nowMs + 120_000;

  switch (event.kind) {
    case 'start':
      break;

    case 'session-start': {
      if (!ref || state.ss[ref]) break;
      state.ss[ref] = { d: today, s: nowMs, e: nowMs, m: 0, st: nowMs };
      break;
    }

    case 'session': {
      const label = 'Study room';
      const startedAt = num(data.startedAt);
      const endedAt = num(data.endedAt);
      const minutes = Math.floor(num(data.minutes));
      const seen = state.ss[ref];
      if (!ref || seen?.p) {
        lines.push(zero(label, 'This session was already counted.'));
        break;
      }
      if (startedAt < recentStart || !notFuture(endedAt) || endedAt <= startedAt || minutes <= 0) {
        lines.push(zero(label, 'The session times could not be checked.'));
        break;
      }
      const overlaps = Object.entries(state.ss).some(
        ([id, s]) => id !== ref && s.p && s.s < endedAt - 60_000 && startedAt + 60_000 < s.e,
      );
      if (overlaps) {
        lines.push(zero(label, 'It overlaps another session. One session at a time.'));
        break;
      }
      let allowed = Math.min(minutes, R.study.maxSessionMinutes, Math.floor((endedAt - startedAt) / 60_000) + 1);
      // A start that reached the server late (the student was offline) is treated as unseen.
      const startSeen = Boolean(seen?.st) && num(seen?.st) <= startedAt + R.study.startGraceMinutes * 60_000;
      const day = countingDay(state, startedAt, today);
      const log = dayLog(state, day);
      if (seen?.st && startSeen) {
        allowed = Math.min(allowed, Math.floor((nowMs - num(seen.st)) / 60_000) + R.study.startGraceMinutes);
      } else {
        // Sessions the server never saw start share one hour a day between them.
        allowed = Math.min(allowed, Math.max(0, R.study.unseenStartMinutes - num(log.um)));
        log.um = num(log.um) + Math.max(0, allowed);
      }
      allowed = Math.max(0, allowed);
      const blocks = Math.floor(allowed / 10);
      const base = studyBlocksJp(num(log.sb), blocks);
      log.sb = num(log.sb) + blocks;
      log.sm = num(log.sm) + allowed;
      state.ss[ref] = { d: day, s: startedAt, e: endedAt, m: allowed, ...(seen?.st ? { st: seen.st } : {}), p: 1 };
      lines.push(
        base > 0
          ? { label: `${label}: ${allowed} min`, jp: base }
          : zero(`${label}: ${allowed} min`, blocks > 0 ? 'Past 5 hours today. The time is still saved.' : 'Under 10 minutes.'),
      );
      const planned = Math.floor(num(data.planned));
      const byClock = data.byClock === true;
      const openEnded = data.openEnded === true;
      if (!openEnded && byClock && planned >= 25 && allowed >= planned - 1) {
        lines.push({ label: 'Finished as planned', jp: planned >= 50 ? R.study.finishLong : R.study.finishShort });
      }
      if (!openEnded && byClock && data.extended === true) {
        lines.push({ label: 'Keep going: extra time finished', jp: R.study.keepGoing });
      }
      const debrief = Math.floor(num(data.debrief));
      if (debrief > 0 && allowed >= R.study.debriefMinMinutes) {
        lines.push(
          debrief >= 2
            ? { label: 'Written reflection', jp: R.study.debriefFull }
            : { label: 'Quick debrief', jp: R.study.debriefQuick },
        );
      }
      if (base > 0) addKind(state, 'study', lines);
      streakBonuses(state, day, today, lines);
      break;
    }

    case 'logged': {
      const label = 'Study logged afterwards';
      const studiedOn = str(data.studiedOn, 10);
      const startAt = num(data.startAt);
      const minutes = Math.floor(num(data.minutes));
      if (!ref || state.ss[ref]) {
        lines.push(zero(label, 'This log was already counted.'));
        break;
      }
      if (
        !isDayKey(studiedOn) ||
        studiedOn > today ||
        daysBetween(studiedOn, today) > R.logged.daysBack ||
        minutes <= 0 ||
        !notFuture(startAt + minutes * 60_000)
      ) {
        lines.push(zero(label, 'Only study from the last 7 days, and nothing later than now.'));
        break;
      }
      const end = startAt + minutes * 60_000;
      const overlaps = Object.values(state.ss).some((s) => s.p && s.s < end - 60_000 && startAt + 60_000 < s.e);
      if (overlaps) {
        lines.push(zero(label, 'It overlaps a session already saved.'));
        break;
      }
      const counted = Math.min(minutes, R.logged.maxMinutesPerLog);
      const room = Math.max(0, R.logged.maxJpPerDay - num(state.lj[studiedOn]));
      const jp = Math.min(room, Math.floor(counted / 10) * R.logged.per10);
      state.lj[studiedOn] = num(state.lj[studiedOn]) + jp;
      state.ss[ref] = { d: studiedOn, s: startAt, e: end, m: counted, p: 1, lg: 1 };
      lines.push(jp > 0 ? { label: `${label}: ${minutes} min`, jp } : zero(`${label}: ${minutes} min`, room === 0 ? 'Logged study pays up to 60 JP a day.' : 'Under 10 minutes.'));
      // It keeps the streak only if logged by the end of the next day.
      if (studiedOn > state.cp.day && daysBetween(studiedOn, today) <= 1 && minutes >= R.logged.streakMinutes) {
        const log = dayLog(state, studiedOn);
        log.lg = num(log.lg) + minutes;
        streakBonuses(state, studiedOn, today, lines);
      }
      break;
    }

    case 'card': {
      const label = 'Mark Bank card';
      const marks = Math.floor(num(data.marks));
      const shownAt = num(data.shownAt);
      const revealedAt = num(data.revealedAt);
      if (!ref || marks <= 0 || marks > 400) {
        lines.push(zero(label, 'This card has no marks to count.'));
        break;
      }
      const think = thinkSeconds(marks, R.card.thinkPerMark, R.card.thinkMin, R.card.thinkMax);
      if (shownAt < recentStart || !notFuture(revealedAt) || revealedAt < shownAt) {
        lines.push(zero(label, 'The card times could not be checked.'));
        break;
      }
      if (revealedAt - shownAt < think * 1000) {
        lines.push(rushed(label, `Answer shown before the think time (${think} seconds).`));
        break;
      }
      if (!spendEffort(state, nowMs, think)) {
        lines.push(rushed(label, 'Too many cards too quickly.'));
        break;
      }
      const log = dayLog(state, today);
      log.cd = num(log.cd) + 1;
      const cids = log.cids ?? [];
      if (cids.includes(ref)) {
        lines.push(zero(label, 'This card already paid today.'));
      } else if (data.due !== true && data.fresh !== true) {
        lines.push(zero(label, 'Practised ahead of schedule: good for memory, no points.'));
      } else if (num(log.cj) >= R.card.dailyCap) {
        lines.push(zero(label, "Today's Mark Bank limit (60 JP) is reached."));
      } else {
        const jp = Math.min(cardJp(marks), R.card.dailyCap - num(log.cj));
        log.cj = num(log.cj) + jp;
        log.cids = [...cids, ref];
        lines.push({ label, jp });
        addKind(state, 'markbank', lines);
      }
      streakBonuses(state, today, today, lines);
      break;
    }

    case 'due-cleared': {
      const due = Math.floor(num(data.due));
      const log = dayLog(state, today);
      if (log.dc || due < R.card.dueClearMin || num(log.cd) < due) break;
      log.dc = 1;
      lines.push({ label: `Due cards cleared (${due})`, jp: R.card.dueClear });
      reviewRun(state, today, lines);
      break;
    }

    case 'daily10': {
      const label = 'The Daily 10';
      const cards = Math.floor(num(data.cards));
      const log = dayLog(state, today);
      if (log.d10) {
        lines.push(zero(label, 'Already finished today.'));
        break;
      }
      if (cards < 1 || !spendEffort(state, nowMs, Math.min(cards, 10) * R.daily10.thinkPerCard)) {
        lines.push(rushed(label, 'Too quick to count.'));
        break;
      }
      log.d10 = 1;
      lines.push({ label, jp: R.daily10.jp });
      addKind(state, 'papers', lines);
      reviewRun(state, today, lines);
      streakBonuses(state, today, today, lines);
      break;
    }

    case 'atlas': {
      const label = 'Topic Atlas question';
      const marks = Math.floor(num(data.marks));
      const openedAt = num(data.openedAt);
      const doneAt = num(data.doneAt);
      const topic = str(data.topic, 120);
      if (!ref || marks <= 0 || marks > 400) {
        lines.push(zero(label, 'This question has no marks to count.'));
        break;
      }
      const think = thinkSeconds(marks, R.atlas.thinkPerMark, R.atlas.thinkMin, R.atlas.thinkMax);
      if (openedAt < recentStart || !notFuture(doneAt) || doneAt - openedAt < think * 1000) {
        lines.push(rushed(label, `Done too quickly to count (${Math.round(think / 60)} min at least).`));
        break;
      }
      if (!spendEffort(state, nowMs, think)) {
        lines.push(rushed(label, 'Too many questions too quickly.'));
        break;
      }
      const log = dayLog(state, today);
      log.at = num(log.at) + 1;
      const before = paid[ref];
      if (before && daysBetween(before.last, today) < R.atlas.againAfterDays) {
        lines.push(zero(label, 'Already done. It counts again after 30 days.'));
      } else if (num(log.aj) >= R.atlas.dailyCap) {
        lines.push(zero(label, "Today's Topic Atlas limit (60 JP) is reached."));
      } else {
        const jp = Math.min(atlasJp(marks), R.atlas.dailyCap - num(log.aj));
        log.aj = num(log.aj) + jp;
        paidUpdates[ref] = { n: (before?.n ?? 0) + 1, last: today, t: topic || before?.t };
        lines.push({ label, jp });
        addKind(state, 'papers', lines);
      }
      streakBonuses(state, today, today, lines);
      break;
    }

    case 'atlas-topic': {
      const count = Math.floor(num(data.count));
      const key = `topic:${ref}`;
      if (!ref || paid[key] || count < R.atlas.topicMin) break;
      const done = Object.values(paid).filter((entry) => entry.t === ref).length +
        Object.values(paidUpdates).filter((entry) => entry.t === ref).length;
      if (done < count) break;
      paidUpdates[key] = { n: 1, last: today };
      lines.push({ label: 'Every question in a topic done', jp: R.atlas.topic });
      break;
    }

    case 'paper':
    case 'paper-section': {
      const full = event.kind === 'paper';
      const label = full ? 'Past paper sat and marked' : 'Paper section sat and marked';
      const startedAt = num(data.startedAt);
      const endedAt = num(data.endedAt);
      const allowMin = num(data.allowMin);
      const marked = Math.floor(num(data.marked));
      const total = Math.floor(num(data.total));
      if (!ref || total <= 0 || marked < total) {
        lines.push(zero(label, 'Every question has to be marked.'));
        break;
      }
      if (startedAt < recentStart || !notFuture(endedAt) || allowMin <= 0 || endedAt - startedAt < allowMin * 60_000 * R.paper.minClockShare) {
        lines.push(rushed(label, "The clock has to run for at least half the paper's time."));
        break;
      }
      const log = dayLog(state, today);
      log.ps = num(log.ps) + 1;
      const before = paid[ref];
      const perDayFull = full ? num(log.pf) < R.paper.fullPerDay : num(log.px) < R.paper.sectionsPerDay;
      if (before && daysBetween(before.last, today) < R.paper.againAfterDays) {
        lines.push(zero(label, 'Already paid. It pays half again after 30 days.'));
      } else if (!perDayFull) {
        lines.push(zero(label, full ? 'One paper a day pays.' : 'Two sections a day pay.'));
      } else {
        const rate = full ? R.paper.full : R.paper.section;
        const jp = before ? Math.round(rate / 2) : rate;
        if (full) log.pf = num(log.pf) + 1;
        else log.px = num(log.px) + 1;
        paidUpdates[ref] = { n: (before?.n ?? 0) + 1, last: today };
        lines.push({ label, jp });
        addKind(state, 'papers', lines);
      }
      streakBonuses(state, today, today, lines);
      break;
    }

    case 'paper-debrief': {
      const entry = paid[ref];
      if (!entry || daysBetween(entry.last, today) > 1 || entry.db === entry.last) break;
      paidUpdates[ref] = { ...entry, db: entry.last };
      lines.push({ label: 'Paper debrief: where the marks went', jp: R.paper.debrief });
      break;
    }

    case 'listening-section': {
      const label = 'Listening section';
      const startedAt = num(data.startedAt);
      const endedAt = num(data.endedAt);
      const audioSec = num(data.audioSec);
      if (!ref || audioSec <= 0 || startedAt < recentStart || !notFuture(endedAt) || endedAt - startedAt < audioSec * 1000 * R.listening.playThrough) {
        lines.push(rushed(label, 'The recording has to play through.'));
        break;
      }
      const log = dayLog(state, today);
      log.ls = num(log.ls) + 1;
      log.lks = [...(log.lks ?? []), ref].slice(-20);
      const before = paid[ref];
      if (before && daysBetween(before.last, today) < R.listening.againAfterDays) {
        lines.push(zero(label, 'Already paid. It pays half again after 30 days.'));
      } else if (num(log.lp) >= R.listening.sectionsPerDay) {
        lines.push(zero(label, 'Two sections a day pay.'));
      } else {
        const jp = before ? R.listening.section / 2 : R.listening.section;
        log.lp = num(log.lp) + 1;
        paidUpdates[ref] = { n: (before?.n ?? 0) + 1, last: today };
        lines.push({ label, jp });
        addKind(state, 'listening', lines);
      }
      // The section that completes a sitting today pays the whole listening, in the same
      // transaction (a separate event could be applied before its last section).
      const sitting = ref.split('#')[0];
      const sections = Math.floor(num(data.sections));
      const sittingDone = new Set((log.lks ?? []).filter((key) => key.startsWith(`${sitting}#`))).size;
      if (sitting && sections >= 2 && sittingDone >= sections) {
        const whole = paid[sitting];
        if (whole && daysBetween(whole.last, today) < R.listening.againAfterDays) {
          // Already paid within 30 days: the section line says enough.
        } else if (num(log.lw) < R.listening.wholePerDay) {
          log.lw = num(log.lw) + 1;
          paidUpdates[sitting] = { n: (whole?.n ?? 0) + 1, last: today };
          lines.push({ label: 'A whole listening sat and checked', jp: whole ? R.listening.whole / 2 : R.listening.whole });
        }
      }
      streakBonuses(state, today, today, lines);
      break;
    }

    case 'listening': {
      const label = 'A whole listening sat and checked';
      const sections = Math.floor(num(data.sections));
      const log = dayLog(state, today);
      const savedToday = (log.lks ?? []).filter((key) => key.startsWith(`${ref}#`)).length;
      if (!ref || sections < 2 || savedToday < sections) {
        lines.push(zero(label, 'Every section has to be played and checked today.'));
        break;
      }
      const before = paid[ref];
      if (before && daysBetween(before.last, today) < R.listening.againAfterDays) {
        lines.push(zero(label, 'Already paid. It pays half again after 30 days.'));
      } else if (num(log.lw) >= R.listening.wholePerDay) {
        lines.push(zero(label, 'Two listenings a day pay.'));
      } else {
        log.lw = num(log.lw) + 1;
        paidUpdates[ref] = { n: (before?.n ?? 0) + 1, last: today };
        lines.push({ label, jp: before ? R.listening.whole / 2 : R.listening.whole });
      }
      break;
    }

    case 'reflex': {
      const label = 'Command-Word Reflex round';
      const questions = Math.floor(num(data.questions));
      const log = dayLog(state, today);
      if (questions < R.reflex.minQuestions || !spendEffort(state, nowMs, questions * 5)) {
        lines.push(rushed(label, 'Too quick to count.'));
      } else if (num(log.rx) >= R.reflex.perDay) {
        lines.push(zero(label, 'Three rounds a day pay.'));
      } else {
        log.rx = num(log.rx) + 1;
        lines.push({ label, jp: R.reflex.round });
      }
      break;
    }

    case 'setup': {
      if (!(R.setup.tools as readonly string[]).includes(ref) || state.setup.includes(ref)) break;
      state.setup.push(ref);
      lines.push({ label: 'First set-up of a tool', jp: R.setup.jp });
      break;
    }

    case 'shield-buy': {
      // The view already holds any shield bought earlier today.
      const view = streakView(state, today);
      const { shieldMax, shieldPrice } = R.streak;
      const balance = progress.earned - progress.spent;
      if (view.shields >= shieldMax) {
        lines.push(zero('Streak shield', 'You already hold two shields.'));
      } else if (balance < shieldPrice) {
        lines.push(zero('Streak shield', 'Not enough JP.'));
      } else {
        // A shield bought today is held from today.
        state.bought.push({ day: today, n: 1 });
        spent = shieldPrice;
        lines.push({ label: `Streak shield bought (${shieldPrice} JP)`, jp: 0 });
      }
      break;
    }

    default:
      break;
  }

  const earned = lines.reduce((sum, line) => sum + line.jp, 0);
  state.jt = num(state.jt) + earned;
  state.wk.jp = num(state.wk.jp) + earned;
  const rush = lines.filter(line => line.rush).length;
  if (rush) state.wk.rf = num(state.wk.rf) + rush;
  state.js = num(state.js) + spent;
  // The trigger saves the state, the lines and what has paid exactly as returned,
  // and the database refuses a document that holds `undefined` anywhere. On 22
  // December 2026 two such values (a closed win-back window, and a session the
  // server never saw start) had cost five students 31 events. So nothing leaves
  // here with one: the copy below drops any key whose value is undefined.
  return savable({
    state,
    paid: Object.keys(paidUpdates).length ? paidUpdates : undefined,
    lines,
    earned,
    spent,
    day: today,
  });
}

/** A copy with no `undefined` anywhere inside, which the database can save. */
function savable<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T;
}
