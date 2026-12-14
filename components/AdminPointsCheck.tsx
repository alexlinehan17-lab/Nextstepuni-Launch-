/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

/**
 * Points to check (Alex, 6 December 2026): each week, the students whose Journey
 * Points look unusual, with the reason beside each name. Read only. It reads the
 * weekly tallies the server keeps on progress/{uid}.journey (wk: this week, pw:
 * last week; functions/src/journeyRules.ts), which the dashboard already loads,
 * so it costs no extra reads.
 */
import React from 'react';
import { addDays, irishDay, mondayOf } from '../functions/src/journeyRules';
import { List, Row } from './ui/List';
import { LoadingShape } from './ui/States';

/** A week's JP this many times the typical student's, and at least the floor, shows. */
export const POINTS_CHECK_TIMES = 3;
export const POINTS_CHECK_FLOOR = 500;
/** This many attempts refused for rushing in a week shows. */
export const POINTS_CHECK_RUSHED = 15;

export interface PointsCheckRecord {
  uid: string;
  name: string;
  school?: string;
  /** progress/{uid}.journey, the server's copy of the student's state. */
  journey?: unknown;
}

export interface PointsFlag {
  uid: string;
  name: string;
  school?: string;
  jp: number;
  rushed: number;
  reasons: string[];
}

export interface PointsWeek {
  /** The week's Monday (Irish calendar). */
  monday: string;
  /** Students who earned any JP that week. */
  earners: number;
  /** The middle of their weekly JP. */
  typical: number;
  flagged: PointsFlag[];
}

type Tally = { w?: unknown; jp?: unknown; rf?: unknown };

function count(value: unknown): number {
  return typeof value === 'number' && Number.isFinite(value) && value > 0 ? value : 0;
}

/** The student's tallies for the week starting `monday`, or nothing. */
function weekTally(journey: unknown, monday: string): { jp: number; rushed: number } {
  const state = (journey && typeof journey === 'object' ? journey : {}) as { wk?: Tally; pw?: Tally };
  // This week's tallies roll into last week's only at the student's next event,
  // so last week can still be sitting in wk.
  const tally = [state.wk, state.pw].find(entry => entry?.w === monday);
  return { jp: count(tally?.jp), rushed: count(tally?.rf) };
}

function median(values: number[]): number {
  if (!values.length) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return Math.round(sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2);
}

export function pointsWeek(records: PointsCheckRecord[], monday: string): PointsWeek {
  const tallies = records.map(record => ({ record, ...weekTally(record.journey, monday) }));
  const earned = tallies.filter(t => t.jp > 0).map(t => t.jp);
  const typical = median(earned);
  const bar = Math.max(POINTS_CHECK_FLOOR, POINTS_CHECK_TIMES * typical);
  const flagged: PointsFlag[] = [];
  for (const { record, jp, rushed } of tallies) {
    const reasons: string[] = [];
    if (jp >= bar) {
      reasons.push(typical > 0 ? `${Math.round(jp / typical)} times the typical student` : 'far above everyone else');
    }
    if (rushed >= POINTS_CHECK_RUSHED) reasons.push(`${rushed} attempts refused for rushing`);
    if (reasons.length) flagged.push({ uid: record.uid, name: record.name, school: record.school, jp, rushed, reasons });
  }
  flagged.sort((a, b) => b.jp - a.jp || b.rushed - a.rushed || a.name.localeCompare(b.name));
  return { monday, earners: earned.length, typical, flagged };
}

/** This week (from Monday) and last week. */
export function pointsCheck(records: PointsCheckRecord[], nowMs: number): { thisWeek: PointsWeek; lastWeek: PointsWeek } {
  const monday = mondayOf(irishDay(nowMs));
  return { thisWeek: pointsWeek(records, monday), lastWeek: pointsWeek(records, addDays(monday, -7)) };
}

/** "Mon 30 Nov", as the dashboard's bar writes a day, from a day key without the time zone moving it. */
function dayWords(day: string): string {
  const [y, m, d] = day.split('-').map(Number);
  const date = new Date(Date.UTC(y, m - 1, d));
  const part = (options: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat('en-IE', { ...options, timeZone: 'UTC' }).format(date);
  return `${part({ weekday: 'short' })} ${part({ day: 'numeric' })} ${part({ month: 'short' })}`;
}

const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;

function WeekSection({ id, label, week, schoolLabel }: { id: string; label: string; week: PointsWeek; schoolLabel: (school?: string) => string }) {
  const heading = week.flagged.length ? `${plural(week.flagged.length, 'student')} to check` : 'Nothing unusual';
  const typical = week.earners
    ? `Typical student ${week.typical.toLocaleString('en-IE')} JP · ${plural(week.earners, 'student')} earned any`
    : 'No Journey Points earned';
  return (
    <section className="gc8-sec" aria-labelledby={id}>
      <div className="gc8-sechead">
        <div className="gc8-sechead-col">
          <p className="gc8-label">{label}</p>
          <h2 id={id} className="gc8-h">{heading}</h2>
        </div>
        <span className="gc8-meta">{typical}</span>
      </div>
      {week.flagged.length > 0 && (
        <List className="gc8-list" label={`${label}: students to check`}>
          {week.flagged.map(flag => (
            <Row
              key={flag.uid}
              title={flag.name || 'Unnamed student'}
              meta={`${flag.reasons.join(' · ')} · ${schoolLabel(flag.school)}`}
              // The figure keeps its even digits; the space and unit do not (this typeface widens a space set in them).
              value={<>{flag.jp.toLocaleString('en-IE')}<span className="adm-unit-plain">{'\u00a0'}JP</span></>}
            />
          ))}
        </List>
      )}
    </section>
  );
}

export default function AdminPointsCheck({
  weeks,
  loading,
  unavailable,
  schoolLabel,
}: {
  weeks: { thisWeek: PointsWeek; lastWeek: PointsWeek };
  loading: boolean;
  /** The dashboard's own error, with its Retry, when the student records failed to load. */
  unavailable: React.ReactNode;
  schoolLabel: (school?: string) => string;
}) {
  return (
    <>
      <header className="gc8-head adm-head">
        <h1 className="gc8-title">Points to check</h1>
        <p className="gc8-sub">
          Students whose Journey Points look unusual, across every school: a week at least {POINTS_CHECK_TIMES} times the
          typical student&apos;s and over {POINTS_CHECK_FLOOR} JP, or {POINTS_CHECK_RUSHED} or more attempts refused for rushing
          (an answer shown before its think time, too many too quickly, a clock or recording cut short). Rushed attempts never pay.
        </p>
      </header>
      {loading ? <LoadingShape rows={4} label="Loading existing records" />
        : unavailable ?? (
          <>
            <WeekSection id="adm-points-this" label={`This week, from ${dayWords(weeks.thisWeek.monday)}`} week={weeks.thisWeek} schoolLabel={schoolLabel} />
            <WeekSection id="adm-points-last" label={`Last week, from ${dayWords(weeks.lastWeek.monday)}`} week={weeks.lastWeek} schoolLabel={schoolLabel} />
          </>
        )}
    </>
  );
}
