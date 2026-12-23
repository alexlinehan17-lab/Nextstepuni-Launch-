/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The key date calendar's sums (the admin's own tab; components/AdminKeyDateCalendar.tsx).
 *
 * A key date is one dated commitment. Most are known to the month only; some
 * have a day, a run of days, or run on into later months. The items themselves
 * are not in this repository: they live in the admin-only Firestore collection
 * `adminCalendar` (utils/keyDateStore.ts), loaded there once from a file on the
 * admin's own computer (scripts/load-key-dates.mjs).
 *
 * This file is pure: what a given "today" and a shown month put in each group
 * (this week, this month, still open from earlier months), and the words and
 * readouts each row shows. No Firestore, no React, so it can be tested as sums.
 */

/** One document of `adminCalendar`. The first block is what the loader writes and
 *  the app never changes; the second is what the admin's own actions write. */
export interface KeyDateItem {
  id: string;
  /** 'YYYY-MM': the month it belongs to (its start). */
  month: string;
  /** Day of that month, when it has one. */
  day?: number;
  /** Last day, when it runs over several days (in `endMonth` when that is given, else the same month). */
  endDay?: number;
  /** 'YYYY-MM': it runs on to this later month. */
  endMonth?: string;
  title: string;
  category: string;
  /** Where it came from ("p14", "Events list", "Added by you"). */
  source: string;
  note?: string;

  done?: boolean;
  doneAt?: string;
  /** Removed from the calendar; it can be put back. */
  hidden?: boolean;
  /** The admin's own name for it; the loaded title is kept. */
  customTitle?: string;
  /** The admin's own day for it; 0 means "no day, just the month". */
  customDay?: number;
  /** "Do this week": the Monday ('YYYY-MM-DD') of the week it was put in, so it lapses when that week ends. */
  thisWeek?: string;
  /** Added in the app, not loaded. */
  added?: boolean;
}

/** What the admin's actions may change; null clears a field. */
export type KeyDateChange = {
  [K in 'done' | 'doneAt' | 'hidden' | 'customTitle' | 'customDay' | 'thisWeek']?: KeyDateItem[K] | null;
};

export const ALL_CATEGORIES = 'all';

const FIRST_YEAR = 2027;
/** January 2027 to September 2028, counted from 0. */
export const FIRST_MONTH_INDEX = 0;
export const LAST_MONTH_INDEX = 20;

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

const pad = (value: number) => String(value).padStart(2, '0');

/** 'YYYY-MM' to months since January 2027 (may fall outside the calendar's range). */
export function monthIndex(month: string): number {
  return (Number(month.slice(0, 4)) - FIRST_YEAR) * 12 + Number(month.slice(5, 7)) - 1;
}

export function monthOf(index: number): string {
  return `${FIRST_YEAR + Math.floor(index / 12)}-${pad((((index % 12) + 12) % 12) + 1)}`;
}

export function clampMonth(index: number): number {
  return Math.min(LAST_MONTH_INDEX, Math.max(FIRST_MONTH_INDEX, index));
}

export function monthIndexOfDate(date: Date): number {
  return (date.getFullYear() - FIRST_YEAR) * 12 + date.getMonth();
}

export const yearOfIndex = (index: number) => FIRST_YEAR + Math.floor(index / 12);
export const monthName = (index: number) => MONTHS[((index % 12) + 12) % 12];
export const monthLabel = (index: number) => `${monthName(index)} ${yearOfIndex(index)}`;
/** The first day of a shown month, for the month grid. */
export const firstOfMonth = (index: number) => new Date(yearOfIndex(index), ((index % 12) + 12) % 12, 1);
export const daysInMonth = (index: number) => new Date(yearOfIndex(index), (((index % 12) + 12) % 12) + 1, 0).getDate();

export interface Week { start: Date; end: Date; key: string }

/** The Monday-to-Sunday week that holds `today`. */
export function weekOf(today: Date): Week {
  const start = new Date(today.getFullYear(), today.getMonth(), today.getDate() - ((today.getDay() + 6) % 7));
  const end = new Date(start.getFullYear(), start.getMonth(), start.getDate() + 6);
  return { start, end, key: `${start.getFullYear()}-${pad(start.getMonth() + 1)}-${pad(start.getDate())}` };
}

/** "Mon 1 to Sun 7 March", or "Mon 29 March to Sun 4 April" across two months. */
export function weekLabel(week: Week): string {
  const tail = `Sun ${week.end.getDate()} ${MONTHS[week.end.getMonth()]}`;
  return week.start.getMonth() === week.end.getMonth()
    ? `Mon ${week.start.getDate()} to ${tail}`
    : `Mon ${week.start.getDate()} ${MONTHS[week.start.getMonth()]} to ${tail}`;
}

/** "Wed 3 Mar": the short date in the bar. */
export function shortDay(date: Date): string {
  return `${WEEKDAYS[date.getDay()]} ${date.getDate()} ${MONTHS[date.getMonth()].slice(0, 3)}`;
}

export const shownTitle = (item: KeyDateItem) => item.customTitle?.trim() || item.title;

/** The day it shows on: the admin's own day when set (0 = none), else the loaded one. */
export function shownDay(item: KeyDateItem): number | undefined {
  if (item.customDay !== undefined) return item.customDay > 0 ? item.customDay : undefined;
  return item.day && item.day > 0 ? item.day : undefined;
}

interface Span { start: Date; end: Date; startDay: number; endDay?: number; endIndex: number }

/** The days an item covers, when it has a day. A day the admin set replaces the loaded run of days. */
function span(item: KeyDateItem): Span | null {
  const day = shownDay(item);
  if (!day) return null;
  const index = monthIndex(item.month);
  const own = item.customDay !== undefined;
  const endDay = !own && item.endDay && item.endDay > 0 ? item.endDay : undefined;
  const endIndex = endDay && item.endMonth ? monthIndex(item.endMonth) : index;
  const start = new Date(yearOfIndex(index), index % 12, day);
  const end = endDay ? new Date(yearOfIndex(endIndex), endIndex % 12, endDay) : start;
  return { start, end: end < start ? start : end, startDay: day, endDay: end < start ? undefined : endDay, endIndex };
}

/** The date readout at the right of a row: "3 MAR", "3–5 MAR", "29 SEP–1 OCT"; empty for a month-only item. */
export function dateReadout(item: KeyDateItem): string {
  const s = span(item);
  if (!s) return '';
  const index = monthIndex(item.month);
  const short = (i: number) => monthName(i).slice(0, 3).toUpperCase();
  if (!s.endDay) return `${s.startDay} ${short(index)}`;
  return s.endIndex === index ? `${s.startDay}–${s.endDay} ${short(index)}` : `${s.startDay} ${short(index)}–${s.endDay} ${short(s.endIndex)}`;
}

/** The same date in words, for a phone's second line: "3 March", "3 to 5 March", "29 September to 1 October". */
export function dateWords(item: KeyDateItem): string {
  const s = span(item);
  if (!s) return '';
  const index = monthIndex(item.month);
  if (!s.endDay) return `${s.startDay} ${monthName(index)}`;
  return s.endIndex === index ? `${s.startDay} to ${s.endDay} ${monthName(index)}` : `${s.startDay} ${monthName(index)} to ${s.endDay} ${monthName(s.endIndex)}`;
}

/** A row's small second line: "Schools · plan p14", and " · runs to March" for an item that runs on. */
export function metaLine(item: KeyDateItem): string {
  const source = /^p\d/.test(item.source) ? `plan ${item.source}` : item.source;
  const runsOn = !shownDay(item) && item.endMonth && monthIndex(item.endMonth) > monthIndex(item.month)
    ? ` · runs to ${monthName(monthIndex(item.endMonth))}` : '';
  return `${[item.category, source].filter(Boolean).join(' · ')}${runsOn}`;
}

/** The days of a shown month that hold an item (for the grid's dots). */
export function daysWithItems(items: KeyDateItem[], shown: number): number[] {
  const days = new Set<number>();
  const last = daysInMonth(shown);
  for (const item of items) {
    if (item.hidden) continue;
    const s = span(item);
    if (!s) continue;
    const from = monthIndex(item.month);
    if (shown < from || shown > s.endIndex) continue;
    const first = shown === from ? s.startDay : 1;
    const end = shown === s.endIndex ? (s.endDay ?? s.startDay) : last;
    for (let day = first; day <= Math.min(end, last); day += 1) days.add(day);
  }
  return [...days].sort((a, b) => a - b);
}

export interface Arranged {
  /** The shown month is today's month. */
  isCurrent: boolean;
  /** The shown month holds part of this week, so the "This week" group is shown. */
  showsWeek: boolean;
  weekLabel: string;
  /** Marked "do this week", or on a day inside this week. */
  week: KeyDateItem[];
  /** The rest of the shown month. */
  month: KeyDateItem[];
  /** Everything in the shown month (for "N of M done"). */
  monthAll: KeyDateItem[];
  monthDone: number;
  /** Not done, from months before this one; only when the shown month is the current one. */
  earlier: KeyDateItem[];
  /** The shown month's items that have a day, in order (the calendar's "On a day" list). */
  dated: KeyDateItem[];
  /** Taken off the calendar (any month, any category). */
  removed: KeyDateItem[];
  subLine: string;
}

const byDay = (a: KeyDateItem, b: KeyDateItem) =>
  (monthIndex(a.month) - monthIndex(b.month)) || ((shownDay(a) ?? 99) - (shownDay(b) ?? 99)) || a.id.localeCompare(b.id, undefined, { numeric: true });

export function isThisWeek(item: KeyDateItem, week: Week): boolean {
  if (item.thisWeek === week.key) return true;
  const s = span(item);
  return !!s && s.start <= week.end && s.end >= week.start;
}

/** Which rows go in which group, for one "today", one shown month and one category. */
export function arrange(items: KeyDateItem[], options: { today: Date; shown: number; category?: string }): Arranged {
  const { today, shown, category = ALL_CATEGORIES } = options;
  const week = weekOf(today);
  const todayIndex = monthIndexOfDate(today);
  const isCurrent = todayIndex === shown;
  const showsWeek = monthIndexOfDate(week.start) === shown || monthIndexOfDate(week.end) === shown;

  const live = items.filter(item => !item.hidden && (category === ALL_CATEGORIES || item.category === category));
  const monthAll = live.filter(item => monthIndex(item.month) === shown).sort(byDay);
  const weekItems = showsWeek ? live.filter(item => isThisWeek(item, week)).sort(byDay) : [];
  const inWeek = new Set(weekItems.map(item => item.id));
  const month = monthAll.filter(item => !inWeek.has(item.id));
  const earlier = isCurrent ? live.filter(item => monthIndex(item.month) < shown && !item.done && !inWeek.has(item.id)).sort(byDay) : [];
  const monthDone = monthAll.filter(item => item.done).length;

  // An empty calendar says so: "0 key dates in March" would read as a quiet month, not as nothing stored.
  const subLine = !items.length ? 'No key dates are stored yet. Add one, or load the plan\u2019s dates.'
    : `${monthAll.length} key ${monthAll.length === 1 ? 'date' : 'dates'} in ${monthName(shown)}. ${monthDone} done.`
      + (earlier.length ? ` ${earlier.length} still open from earlier months.` : '');

  return {
    isCurrent, showsWeek, weekLabel: weekLabel(week), week: weekItems, month, monthAll, monthDone, earlier,
    dated: monthAll.filter(item => shownDay(item)),
    removed: items.filter(item => item.hidden).sort(byDay),
    subLine,
  };
}

/** How many of each month are still open (not removed, not done), for the month menu. */
export function openByMonth(items: KeyDateItem[]): number[] {
  const counts = Array.from({ length: LAST_MONTH_INDEX + 1 }, () => 0);
  for (const item of items) {
    const index = monthIndex(item.month);
    if (!item.hidden && !item.done && index >= FIRST_MONTH_INDEX && index <= LAST_MONTH_INDEX) counts[index] += 1;
  }
  return counts;
}

/** The categories in use, in alphabetical order. */
export function categoriesOf(items: KeyDateItem[]): string[] {
  return [...new Set(items.map(item => item.category).filter(Boolean))].sort((a, b) => a.localeCompare(b));
}

/** What the phone's way in on Overview says: this week's count and this month's. */
export function headline(items: KeyDateItem[], today: Date): { week: number; month: number } {
  const week = weekOf(today);
  const live = items.filter(item => !item.hidden);
  return {
    week: live.filter(item => !item.done && isThisWeek(item, week)).length,
    month: live.filter(item => monthIndex(item.month) === monthIndexOfDate(today)).length,
  };
}

/** A new item's id: time-ordered, and never one the loader uses ("kd-001"). */
export function newItemId(now: Date = new Date()): string {
  return `own-${now.getTime().toString(36)}-${Math.random().toString(36).slice(2, 7)}`;
}
