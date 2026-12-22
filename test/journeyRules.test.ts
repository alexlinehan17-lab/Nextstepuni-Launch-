/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Journey Points rules (functions/src/journeyRules.ts): what each event pays,
 * the guards against cheating, and the one streak.
 */
import { describe, expect, it } from 'vitest';
import {
  JOURNEY_EVENT_KINDS,
  addDays,
  applyJourneyEvent,
  giftLine,
  irishDay,
  pickRestDays,
  replayOrder,
  streakView,
  studyBlocksJp,
  type JourneyEventInput,
  type JourneyState,
  type PaidEntry,
  type ProgressFacts,
} from '../functions/src/journeyRules';

const MIN = 60_000;
const HOUR = 60 * MIN;

/** Noon, Irish time, on a day. */
function noon(day: string): number {
  return Date.parse(`${day}T12:00:00Z`);
}

class Student {
  state: JourneyState | null = null;
  paid: Record<string, Record<string, PaidEntry>> = {};
  earned = 1000;
  spent = 0;
  progress: Omit<ProgressFacts, 'earned' | 'spent'> = { restDays: ['Sunday'] };
  lines: { day: string; label: string; jp: number; reason?: string; rush?: 1 }[] = [];

  send(nowMs: number, kind: string, ref = '', data: Record<string, unknown> = {}) {
    const event: JourneyEventInput = { kind, ref, data };
    const bucket = kind.startsWith('atlas') ? 'atlas' : kind.startsWith('paper') ? 'papers' : kind.startsWith('listening') ? 'listening' : '';
    const out = applyJourneyEvent({
      nowMs,
      state: this.state,
      paid: bucket ? (this.paid[bucket] ?? {}) : {},
      progress: { ...this.progress, earned: this.earned, spent: this.spent },
      event,
    });
    this.state = out.state;
    if (out.paid && bucket) this.paid[bucket] = { ...(this.paid[bucket] ?? {}), ...out.paid };
    this.earned += out.earned;
    this.spent += out.spent;
    for (const line of out.lines) this.lines.push({ day: out.day, ...line });
    return out;
  }

  card(nowMs: number, id: string, marks = 10, extra: Record<string, unknown> = {}) {
    return this.send(nowMs, 'card', id, { marks, shownAt: nowMs - 40_000, revealedAt: nowMs - 5_000, due: true, ...extra });
  }

  /** A timed session the server saw start. */
  session(startMs: number, minutes: number, extra: Record<string, unknown> = {}) {
    const id = `ss_${startMs}`;
    this.send(startMs, 'session-start', id);
    const end = startMs + minutes * MIN;
    return this.send(end + MIN, 'session', id, { startedAt: startMs, endedAt: end, minutes, planned: minutes, byClock: true, ...extra });
  }

  /** Keep a day with 20 minutes of study. */
  keep(day: string, minutes = 20) {
    return this.session(noon(day), minutes);
  }
}

describe('days', () => {
  it('uses the Irish calendar day', () => {
    expect(irishDay(Date.parse('2026-12-04T23:30:00Z'))).toBe('2026-12-04');
    expect(irishDay(Date.parse('2026-12-05T00:30:00Z'))).toBe('2026-12-05');
    // Summer time: 23:30 UTC is 00:30 the next day in Ireland.
    expect(irishDay(Date.parse('2026-06-03T23:30:00Z'))).toBe('2026-06-04');
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01');
  });

  it('keeps two rest days, nearest the weekend first', () => {
    expect(pickRestDays(['Sunday'])).toEqual([6]);
    expect(pickRestDays(['Wednesday', 'Saturday', 'Sunday'])).toEqual([5, 6]);
    expect(pickRestDays(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'])).toEqual([4, 5]);
    expect(pickRestDays(undefined)).toEqual([]);
  });
});

describe('the study room', () => {
  it('pays 10 per full 10 minutes, half after 3 hours, nothing after 5', () => {
    expect(studyBlocksJp(0, 5)).toBe(50);
    expect(studyBlocksJp(16, 4)).toBe(30);
    expect(studyBlocksJp(29, 3)).toBe(5);
  });

  it('pays a finished 50-minute session with a debrief 80 JP', () => {
    const s = new Student();
    const out = s.session(noon('2026-12-07'), 50, { debrief: 1 });
    expect(out.lines.map((l) => [l.label, l.jp])).toEqual([
      ['Study room: 50 min', 50],
      ['Finished as planned', 20],
      ['Quick debrief', 10],
    ]);
  });

  it('pays no finish bonus when the student pressed Stop or used the stopwatch', () => {
    const s = new Student();
    expect(s.session(noon('2026-12-07'), 30, { byClock: false }).earned).toBe(30);
    expect(s.session(noon('2026-12-07') + 2 * HOUR, 30, { openEnded: true }).earned).toBe(30);
  });

  it('counts a session once, and never two at the same time', () => {
    const s = new Student();
    const start = noon('2026-12-07');
    s.session(start, 30);
    const again = s.send(start + 40 * MIN, 'session', `ss_${start}`, { startedAt: start, endedAt: start + 30 * MIN, minutes: 30 });
    expect(again.earned).toBe(0);
    const overlap = s.send(start + 50 * MIN, 'session', 'other', { startedAt: start + 10 * MIN, endedAt: start + 40 * MIN, minutes: 30 });
    expect(overlap.earned).toBe(0);
    expect(overlap.lines[0].reason).toMatch(/One session at a time/);
  });

  it("never pays for more time than the server's own clock saw", () => {
    const s = new Student();
    const start = noon('2026-12-07');
    s.send(start, 'session-start', 'x');
    // Claims 3 hours, sent 30 minutes after it started.
    const out = s.send(start + 30 * MIN, 'session', 'x', { startedAt: start, endedAt: start + 30 * MIN, minutes: 180 });
    expect(out.lines[0].label).toBe('Study room: 31 min');
    // Claiming an earlier start makes it a session the server never saw start: an hour a day, shared.
    const early = s.send(start + 4 * HOUR, 'session', 'w', { startedAt: start + HOUR, endedAt: start + 4 * HOUR, minutes: 180 });
    expect(early.lines[0].label).toBe('Study room: 60 min');
    const again = s.send(start + 7 * HOUR, 'session', 'v', { startedAt: start + 4 * HOUR + MIN, endedAt: start + 7 * HOUR, minutes: 170 });
    expect(again.earned).toBe(0);
  });

  it('treats a start that reached the server late (offline) as unseen, not as a 5-minute session', () => {
    const s = new Student();
    const start = noon('2026-12-07');
    // Offline for the whole session: the start arrives with the finish.
    s.send(start + 90 * MIN, 'session-start', 'z');
    const out = s.send(start + 90 * MIN, 'session', 'z', { startedAt: start, endedAt: start + 90 * MIN, minutes: 90 });
    expect(out.lines[0].label).toBe('Study room: 60 min');
  });

  it('pays a session the server never saw start for an hour at most', () => {
    const s = new Student();
    const end = noon('2026-12-07');
    const out = s.send(end, 'session', 'y', { startedAt: end - 2 * HOUR, endedAt: end, minutes: 120 });
    expect(out.lines[0].label).toBe('Study room: 60 min');
  });
});

describe('Mark Bank', () => {
  it('pays by the size of the question, whatever the student marks', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    expect(s.card(t, 'a', 4, { grade: 'missed' }).earned).toBe(2);
    expect(s.card(t + MIN, 'b', 30, { shownAt: t + MIN - 120_000 }).earned).toBe(4);
    expect(s.card(t + 4 * MIN, 'c', 60, { shownAt: t + 4 * MIN - 200_000 }).earned).toBe(6);
  });

  it('pays nothing when the answer is shown before the think time', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    const out = s.card(t, 'a', 10, { shownAt: t - 10_000, revealedAt: t - 2_000 });
    expect(out.earned).toBe(0);
    expect(out.lines[0].reason).toMatch(/think time \(30 seconds\)/);
  });

  it('pays each card once a day, never for practising ahead, and stops at 60 JP', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    expect(s.card(t, 'a').earned).toBe(2);
    expect(s.card(t + MIN, 'a').earned).toBe(0);
    expect(s.card(t + 2 * MIN, 'b', 10, { due: false }).earned).toBe(0);
    let total = 2;
    for (let i = 0; i < 40; i++) total += s.card(t + (3 + i) * MIN, `c${i}`).earned;
    expect(total).toBe(60);
  });

  it('refuses a burst of cards faster than real time', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    let paidCards = 0;
    // 100 cards claimed within one second: the 20-minute bucket covers 40 of them.
    for (let i = 0; i < 100; i++) if (s.card(t, `burst${i}`, 10, { fresh: true }).lines[0].reason !== 'Too many cards too quickly.') paidCards++;
    expect(paidCards).toBe(40);
  });

  it('pays for clearing the due cards once a day, only after that many were tried', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    expect(s.send(t, 'due-cleared', '', { due: 5 }).earned).toBe(0);
    for (let i = 0; i < 5; i++) s.card(t + i * MIN, `d${i}`);
    expect(s.send(t + 6 * MIN, 'due-cleared', '', { due: 5 }).lines[0]).toMatchObject({ jp: 10 });
    expect(s.send(t + 7 * MIN, 'due-cleared', '', { due: 5 }).earned).toBe(0);
  });
});

describe('the streak', () => {
  it('keeps a day with 20 minutes of study or 10 cards, and pays from day 3', () => {
    const s = new Student();
    s.keep('2026-12-07');
    s.keep('2026-12-08');
    const third = s.keep('2026-12-09');
    expect(third.lines.find((l) => l.label === 'Streak day 3')?.jp).toBe(5);
    const t = noon('2026-12-10');
    for (let i = 0; i < 10; i++) s.card(t + i * MIN, `k${i}`);
    expect(streakView(s.state!, '2026-12-10').current).toBe(4);
  });

  it('skips the rest day and pays the full week', () => {
    const s = new Student();
    s.progress.restDays = ['Saturday', 'Sunday'];
    for (const day of ['2026-12-07', '2026-12-08', '2026-12-09', '2026-12-10']) s.keep(day);
    const friday = s.keep('2026-12-11');
    expect(friday.lines.map((l) => l.label)).toEqual(
      expect.arrayContaining(['Five study days this week', 'Every study day this week']),
    );
    expect(friday.lines.filter((l) => l.label.includes('week')).reduce((a, l) => a + l.jp, 0)).toBe(50);
    s.keep('2026-12-14');
    expect(streakView(s.state!, '2026-12-14').current).toBe(6);
  });

  it('a change of rest day counts from tomorrow, not for a day already missed', () => {
    const s = new Student();
    s.progress.restDays = [];
    s.keep('2026-12-07');
    s.keep('2026-12-08');
    // Wednesday missed; on Thursday the student makes Wednesday a rest day.
    s.progress.restDays = ['Wednesday'];
    s.keep('2026-12-10');
    s.keep('2026-12-11');
    const view = streakView(s.state!, '2026-12-11');
    expect(view.recent.find((r) => r.day === '2026-12-09')?.status).not.toBe('rest');
    expect(view.current).toBe(2);
  });

  it('earns a shield at 7 days and spends it on a missed day', () => {
    const s = new Student();
    s.progress.restDays = [];
    let day = '2026-12-07';
    for (let i = 0; i < 7; i++, day = addDays(day, 1)) s.keep(day);
    expect(s.lines.find((l) => l.label === '7 days in a row')?.jp).toBe(40);
    expect(streakView(s.state!, '2026-12-13').shields).toBe(1);
    // 14 Dec missed; 15 and 16 kept.
    s.keep('2026-12-15');
    s.keep('2026-12-16');
    const view = streakView(s.state!, '2026-12-16');
    expect(view.recent.find((r) => r.day === '2026-12-14')?.status).toBe('covered');
    expect(view.shields).toBe(0);
    expect(view.current).toBe(9);
  });

  it('breaks without a shield, and a double day within two days wins it back', () => {
    const s = new Student();
    s.progress.restDays = [];
    for (const day of ['2026-12-01', '2026-12-02', '2026-12-03', '2026-12-04']) s.keep(day);
    // 5 Dec missed, no shield. 6 Dec kept normally, 7 Dec a double day.
    s.keep('2026-12-06');
    expect(streakView(s.state!, '2026-12-07').winBack).toEqual({ was: 4, until: '2026-12-07' });
    const double = s.keep('2026-12-07', 40);
    expect(double.lines[0].label).toBe('Study room: 40 min');
    expect(double.lines.some((l) => l.label.startsWith('Streak won back'))).toBe(true);
    expect(streakView(s.state!, '2026-12-07').current).toBe(6);
  });

  it('logged study keeps the streak on two days in seven, only if logged by the next day', () => {
    const s = new Student();
    s.progress.restDays = [];
    const log = (studied: string, at: number, id: string) =>
      s.send(at, 'logged', id, { studiedOn: studied, startAt: noon(studied) - 3 * HOUR, minutes: 30 });
    s.keep('2026-12-07');
    log('2026-12-08', noon('2026-12-09'), 'l1');
    log('2026-12-09', noon('2026-12-09') + HOUR, 'l2');
    log('2026-12-10', noon('2026-12-10'), 'l3'); // a third log-only day in a week: no
    s.keep('2026-12-11');
    let view = streakView(s.state!, '2026-12-11');
    expect(view.recent.find((r) => r.day === '2026-12-08')?.status).toBe('kept');
    expect(view.recent.find((r) => r.day === '2026-12-09')?.status).toBe('kept');
    expect(view.recent.find((r) => r.day === '2026-12-10')?.status).toBe('pending');
    // A log five days late pays half rate but cannot keep the streak.
    const late = log('2026-12-06', noon('2026-12-11'), 'l4');
    expect(late.earned).toBe(15);
    view = streakView(s.state!, '2026-12-11');
    expect(view.recent.find((r) => r.day === '2026-12-06')?.status).not.toBe('kept');
  });

  it('carries over the streak a student already has', () => {
    const s = new Student();
    s.progress.timetableStreak = { currentStreak: 12, longestStreak: 20, lastActiveDate: '2026-12-06' };
    s.keep('2026-12-07');
    const view = streakView(s.state!, '2026-12-07');
    expect(view.current).toBe(13);
    expect(view.longest).toBe(20);
    expect(view.shields).toBe(1);
  });
});

describe('shields', () => {
  it('can be bought for 75 JP, two held at most', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    expect(s.send(t, 'shield-buy').spent).toBe(75);
    expect(s.send(t + MIN, 'shield-buy').spent).toBe(75);
    const third = s.send(t + 2 * MIN, 'shield-buy');
    expect(third.spent).toBe(0);
    expect(third.lines[0].reason).toBe('You already hold two shields.');
    expect(streakView(s.state!, '2026-12-07').shields).toBe(2);
  });

  it('cannot be bought without the points', () => {
    const s = new Student();
    s.earned = 50;
    expect(s.send(noon('2026-12-07'), 'shield-buy').spent).toBe(0);
  });
});

describe('Topic Atlas and past papers', () => {
  it('pays a past question once, after its think time, and the whole topic', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    const q = (i: number, at: number) =>
      s.send(at, 'atlas', `q${i}`, { marks: 20, openedAt: at - 2 * MIN, doneAt: at, topic: 'cells' });
    expect(q(1, t).earned).toBe(3);
    expect(q(1, t + 5 * MIN).earned).toBe(0);
    expect(s.send(t + 6 * MIN, 'atlas', 'quick', { marks: 20, openedAt: t + 6 * MIN - 30_000, doneAt: t + 6 * MIN }).lines[0].reason).toBe(
      'Done too quickly to count (1 min at least).',
    );
    for (let i = 2; i <= 4; i++) q(i, t + (10 + i * 3) * MIN);
    expect(s.send(t + 40 * MIN, 'atlas-topic', 'cells', { count: 4 }).earned).toBe(25);
    expect(s.send(t + 41 * MIN, 'atlas-topic', 'cells', { count: 4 }).earned).toBe(0);
  });

  it('pays a paper sat against the clock, once, and half again after 30 days', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    const sit = (at: number, minutes: number) =>
      s.send(at, 'paper', 'bio-2019-hl', { startedAt: at - minutes * MIN, endedAt: at, allowMin: 180, marked: 10, total: 10 });
    expect(sit(t, 60).earned).toBe(0);
    expect(sit(t + HOUR, 100).lines[0].jp).toBe(80);
    expect(s.send(t + 2 * HOUR, 'paper-debrief', 'bio-2019-hl').earned).toBe(15);
    expect(s.send(t + 3 * HOUR, 'paper-debrief', 'bio-2019-hl').earned).toBe(0);
    expect(sit(noon('2027-01-07'), 100).lines[0].jp).toBe(40);
  });
});

describe('Listening Studio, the Daily 10 and Command-Word Reflex', () => {
  it('pays a section played through, and the whole listening with its last section', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    const section = (key: string, at: number, played = 300) =>
      s.send(at, 'listening-section', `fr-2025-hl#${key}`, { startedAt: at - played * 1000, endedAt: at, audioSec: 300, sections: 2 });
    expect(section('a', t, 60).lines[0].reason).toBe('The recording has to play through.');
    expect(section('a', t + 10 * MIN).earned).toBe(8);
    const last = section('b', t + 20 * MIN);
    expect(last.lines.map(l => [l.label, l.jp])).toEqual([
      ['Listening section', 8],
      ['A whole listening sat and checked', 30],
    ]);
  });

  it('pays the Daily 10 once a day', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    expect(s.send(t, 'daily10', 'daily10', { cards: 10 }).earned).toBe(20);
    expect(s.send(t + HOUR, 'daily10', 'daily10', { cards: 10 }).earned).toBe(0);
  });

  it('pays three Command-Word Reflex rounds a day', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    const paid = [0, 1, 2, 3].map(i => s.send(t + i * 10 * MIN, 'reflex', 'business', { questions: 12 }).earned);
    expect(paid).toEqual([5, 5, 5, 0]);
  });

  it('pays Mix it up for three kinds of study in a week', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    s.session(t, 30);
    s.card(t + 2 * HOUR, 'mix-card');
    const third = s.send(t + 3 * HOUR, 'daily10', 'daily10', { cards: 10 });
    expect(third.lines.some(l => l.label.startsWith('Mix it up') && l.jp === 30)).toBe(true);
  });
});


describe('first set-ups and the admin weekly check (Alex, 6 Dec 2026)', () => {
  it('pays 15 for the first set-up of each of the five tools, once ever', () => {
    const s = new Student();
    const t = noon('2026-12-07');
    expect(s.send(t, 'setup', 'points-passport').earned).toBe(15);
    expect(s.send(t + MIN, 'setup', 'points-passport').earned).toBe(0);
    expect(s.send(t + 2 * MIN, 'setup', 'some-other-tool').earned).toBe(0);
    for (const tool of ['future-finder', 'college-compass', 'coursework-companion', 'comeback-engine']) {
      expect(s.send(t + 3 * MIN, 'setup', tool).earned).toBe(15);
    }
    expect(s.state!.setup).toHaveLength(5);
  });

  it('no longer pays for planning the week', () => {
    const s = new Student();
    expect(JOURNEY_EVENT_KINDS as readonly string[]).not.toContain('week-plan');
    expect(s.send(noon('2026-12-07'), 'week-plan', '', { blocks: 6 }).earned).toBe(0);
  });

  it("counts the week's JP and the attempts refused for rushing, not the daily limits", () => {
    const s = new Student();
    const t = noon('2026-12-07');
    expect(s.card(t, 'a').earned).toBe(2);
    // Already paid today: a limit, not rushing.
    expect(s.card(t + MIN, 'a').lines[0].rush).toBeUndefined();
    // The answer shown before its think time: rushing.
    const early = s.card(t + 2 * MIN, 'b', 10, { shownAt: t + 2 * MIN - 10_000, revealedAt: t + 2 * MIN - 2_000 });
    expect(early.lines[0].rush).toBe(1);
    expect(s.state!.wk).toMatchObject({ w: '2026-12-07', jp: 2, rf: 1 });
  });

  it('moves the week into last week on Monday', () => {
    const s = new Student();
    s.card(noon('2026-12-12'), 'a');
    s.card(noon('2026-12-12') + MIN, 'b', 10, { shownAt: noon('2026-12-12'), revealedAt: noon('2026-12-12') + 5_000 });
    s.card(noon('2026-12-14'), 'c');
    expect(s.state!.pw).toEqual({ w: '2026-12-07', jp: 2, rf: 1 });
    expect(s.state!.wk).toMatchObject({ w: '2026-12-14', jp: 2 });
    expect(s.state!.wk.rf).toBeUndefined();
  });
});

/** Every key whose value is `undefined`, anywhere inside. The server's database refuses to save one. */
function emptyValues(value: unknown, path = ''): string[] {
  if (!value || typeof value !== 'object') return [];
  return Object.entries(value).flatMap(([key, inner]) =>
    inner === undefined ? [`${path}${key}`] : emptyValues(inner, `${path}${key}.`));
}

/** What the trigger saves from one outcome: the state, the ledger lines and what has paid once. */
function saved(out: ReturnType<typeof applyJourneyEvent>) {
  return { state: out.state, lines: out.lines, paid: out.paid ?? {} };
}

describe('what the server saves (22 Dec 2026: 31 events from five students were refused)', () => {
  // The database refuses a document that holds `undefined`, and the trigger saves the
  // state as the rules return it. Two places returned one, so the whole event was
  // refused: no points, no ledger line, no streak. A student wrote in on 22 December
  // 2026 ("The points doesn't count on my island bank").

  it('saves the streak once the win-back window has closed', () => {
    const s = new Student();
    s.keep('2026-12-07');
    s.keep('2026-12-08');
    // Wednesday the 9th is missed; the 10th and 11th are kept, so the window closes on the 11th.
    s.keep('2026-12-10');
    s.keep('2026-12-11');
    // The first event on Monday the 14th settles the days up to the 11th. It is this
    // event's state the database refused; every later one met the same refusal.
    const out = s.send(noon('2026-12-14'), 'session-start', 'ss_monday');
    expect(out.state.cp).toMatchObject({ day: '2026-12-11', current: 2 });
    expect(emptyValues(saved(out))).toEqual([]);
    expect(Object.keys(out.state.cp)).not.toContain('broken');
    expect(s.keep('2026-12-14').earned).toBe(20);
  });

  it('saves the streak once it has been won back', () => {
    const s = new Student();
    s.keep('2026-12-07');
    s.keep('2026-12-08');
    // The 9th is missed; a double day on the 10th (50 minutes) wins the streak back.
    s.session(noon('2026-12-10'), 50);
    // The first event on Sunday the 13th settles the days up to the 10th.
    const out = s.send(noon('2026-12-13'), 'session-start', 'ss_sunday');
    expect(out.state.cp).toMatchObject({ day: '2026-12-10', current: 3, winBackMonth: '2026-12' });
    expect(emptyValues(saved(out))).toEqual([]);
    expect(Object.keys(out.state.cp)).not.toContain('broken');
  });

  it('saves a session the server never saw start', () => {
    const s = new Student();
    const start = noon('2026-12-07');
    const out = s.send(start + 31 * MIN, 'session', 'ss_unseen', { startedAt: start, endedAt: start + 30 * MIN, minutes: 30 });
    expect(out.earned).toBe(30);
    expect(Object.keys(out.state.ss.ss_unseen)).not.toContain('st');
    expect(emptyValues(saved(out))).toEqual([]);
  });

  it('never returns an empty value, whatever a student does over ten weeks', () => {
    // A fixed pseudo-random run, so a failure can be repeated.
    let seed = 20261222;
    const random = () => {
      seed = (seed + 0x6d2b79f5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    const pick = <T,>(items: readonly T[]): T => items[Math.floor(random() * items.length)];
    let events = 0;
    for (let student = 0; student < 12; student++) {
      const s = new Student();
      s.progress = { restDays: pick([['Sunday'], ['Friday', 'Saturday'], [], undefined, ['Saturday', 'Sunday']]) };
      let day = '2026-10-05';
      for (let n = 0; n < 70; n++, day = addDays(day, 1)) {
        // Gaps of every length, so streaks break, are covered, are won back and lapse.
        if (random() < 0.45) continue;
        let at = noon(day) + Math.floor(random() * 6) * HOUR;
        for (let k = 0, count = 1 + Math.floor(random() * 5); k < count; k++, at += 20 * MIN) {
          const kind = pick(JOURNEY_EVENT_KINDS);
          const ref = `${kind}_${Math.floor(random() * 40)}`;
          const minutes = pick([5, 20, 30, 50, 120]);
          const out = s.send(at, kind, pick([ref, ref, '']), pick([
            {},
            { startedAt: at - minutes * MIN, endedAt: at - MIN, minutes, planned: minutes, byClock: true, debrief: pick([0, 1, 2]) },
            { marks: pick([2, 10, 50]), shownAt: at - 90_000, revealedAt: at - 5_000, due: true, topic: 'topic', done: true },
            { studiedOn: addDays(day, -pick([0, 1, 2, 5])), startAt: at - 26 * HOUR, minutes },
            { minutes, seconds: minutes * 60, playedSeconds: minutes * 60, length: minutes * 60, sections: 3, section: 1, last: true, tool: 'passport', score: 8, total: 10 },
          ]));
          events++;
          expect(emptyValues(saved(out)), `${kind} on ${day}`).toEqual([]);
        }
      }
    }
    expect(events).toBeGreaterThan(1000);
  });
});

describe('gifts and replays, which only the server can add', () => {
  it('reads a gift as one ledger line, and refuses figures it cannot use', () => {
    expect(giftLine({ jp: 1000, label: 'A thank-you from Nextstepuni' })).toEqual({ label: 'A thank-you from Nextstepuni', jp: 1000 });
    expect(giftLine({ jp: 130.9, label: ' Study the app missed ' })).toEqual({ label: 'Study the app missed', jp: 130 });
    for (const data of [{}, { jp: 1000 }, { jp: 0, label: 'x' }, { jp: -5, label: 'x' }, { jp: 5001, label: 'x' }, { jp: '1000', label: 'x' }, { jp: 10, label: '  ' }]) {
      expect(giftLine(data)).toBeNull();
    }
    expect(JOURNEY_EVENT_KINDS).not.toContain('gift');
    expect(JOURNEY_EVENT_KINDS).not.toContain('replay');
  });

  it('replays waiting events oldest first, and only those nothing later has overtaken', () => {
    const waiting = [{ id: 'c', ms: 300 }, { id: 'a', ms: 100 }, { id: 'b', ms: 200 }, { id: 'd', ms: 400 }];
    // Nothing applied since: all of them, in the order they happened, up to the grace line.
    expect(replayOrder(waiting, 0, 350)).toEqual(['a', 'b', 'c']);
    // An event applied at 200 means the state has moved past a and b.
    expect(replayOrder(waiting, 200, 1000)).toEqual(['c', 'd']);
    expect(replayOrder(waiting, 500, 1000)).toEqual([]);
    expect(replayOrder([], 0, 1000)).toEqual([]);
  });
});
