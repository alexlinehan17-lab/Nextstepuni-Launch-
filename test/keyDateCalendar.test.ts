/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The admin's key date calendar: which row goes in which group, what each date reads as, and what a
 * tick, a rename, a day and a removal do to the copy the screen holds. Every item here is made up:
 * the real dates are private and live only in the admin-only collection.
 */
import { describe, expect, it } from 'vitest';
import {
  ALL_CATEGORIES,
  LAST_MONTH_INDEX,
  arrange,
  categoriesOf,
  clampMonth,
  dateReadout,
  dateWords,
  daysInMonth,
  daysWithItems,
  headline,
  metaLine,
  monthIndex,
  monthIndexOfDate,
  monthLabel,
  monthOf,
  newItemId,
  openByMonth,
  shownDay,
  shownTitle,
  weekLabel,
  weekOf,
  type KeyDateItem,
} from '../utils/keyDateCalendar';
import { applyChange, memoryKeyDateStore } from '../utils/keyDateStore';

const item = (id: string, month: string, extra: Partial<KeyDateItem> = {}): KeyDateItem =>
  ({ id, month, title: `Made-up ${id}`, category: 'Schools', source: 'p4', ...extra });

const ITEMS: KeyDateItem[] = [
  item('kd-001', '2027-01', { title: 'Old job left open' }),
  item('kd-002', '2027-02', { title: 'Old job done', done: true }),
  item('kd-003', '2027-03', { day: 3, title: 'On Wednesday' }),
  item('kd-004', '2027-03', { day: 5, endDay: 6, title: 'Two days', category: 'Events', source: 'Events list' }),
  item('kd-005', '2027-03', { title: 'Month only' }),
  item('kd-006', '2027-03', { day: 22, title: 'Later in the month', category: 'Parents' }),
  item('kd-007', '2027-03', { title: 'Taken off', hidden: true }),
  item('kd-008', '2027-03', { title: 'Runs on', endMonth: '2027-05' }),
  item('kd-009', '2027-09', { day: 29, endDay: 1, endMonth: '2027-10', title: 'Across two months', category: 'Events' }),
  item('kd-010', '2027-04', { title: 'Next month' }),
];

/** Wednesday 3 March 2027: the week is Monday 1 to Sunday 7 March. */
const TODAY = new Date(2027, 2, 3);
const MARCH = monthIndex('2027-03');

describe('months', () => {
  it('counts months from January 2027 and back again', () => {
    expect(monthIndex('2027-01')).toBe(0);
    expect(monthIndex('2028-09')).toBe(LAST_MONTH_INDEX);
    expect(monthOf(0)).toBe('2027-01');
    expect(monthOf(14)).toBe('2028-03');
    expect(monthLabel(20)).toBe('September 2028');
    expect(monthIndexOfDate(new Date(2026, 11, 19))).toBe(-1);
    expect(daysInMonth(monthIndex('2028-02'))).toBe(29);
    expect(daysInMonth(monthIndex('2027-02'))).toBe(28);
  });

  it('keeps the shown month inside the calendar', () => {
    expect(clampMonth(-1)).toBe(0);
    expect(clampMonth(40)).toBe(LAST_MONTH_INDEX);
    expect(clampMonth(7)).toBe(7);
  });
});

describe('the week', () => {
  it('runs Monday to Sunday, whichever day today is', () => {
    expect(weekOf(TODAY).key).toBe('2027-03-01');
    expect(weekOf(new Date(2027, 2, 7)).key).toBe('2027-03-01');
    expect(weekOf(new Date(2027, 2, 8)).key).toBe('2027-03-08');
    expect(weekLabel(weekOf(TODAY))).toBe('Mon 1 to Sun 7 March');
    expect(weekLabel(weekOf(new Date(2027, 2, 31)))).toBe('Mon 29 March to Sun 4 April');
  });
});

describe('what a date reads as', () => {
  it('shows a day, a run of days, and a run across two months', () => {
    expect(dateReadout(ITEMS[2])).toBe('3 MAR');
    expect(dateReadout(ITEMS[3])).toBe('5–6 MAR');
    expect(dateReadout(ITEMS[8])).toBe('29 SEP–1 OCT');
    expect(dateWords(ITEMS[3])).toBe('5 to 6 March');
    expect(dateWords(ITEMS[8])).toBe('29 September to 1 October');
  });

  it('shows nothing for an item known to the month only', () => {
    expect(dateReadout(ITEMS[4])).toBe('');
    expect(dateWords(ITEMS[4])).toBe('');
    expect(shownDay(ITEMS[4])).toBeUndefined();
  });

  it("uses the admin's own day and name over the loaded ones, and 0 means no day", () => {
    const moved = applyChange(ITEMS[3], { customDay: 12 });
    expect(dateReadout(moved)).toBe('12 MAR');
    expect(shownDay(applyChange(ITEMS[2], { customDay: 0 }))).toBeUndefined();
    expect(shownDay(applyChange(moved, { customDay: null }))).toBe(5);
    expect(shownTitle(applyChange(ITEMS[2], { customTitle: 'A better name' }))).toBe('A better name');
    expect(shownTitle(applyChange(ITEMS[2], { customTitle: '   ' }))).toBe('On Wednesday');
  });

  it('writes the small second line', () => {
    expect(metaLine(ITEMS[2])).toBe('Schools · plan p4');
    expect(metaLine(ITEMS[3])).toBe('Events · Events list');
    expect(metaLine(ITEMS[7])).toBe('Schools · plan p4 · runs to May');
  });

  it('marks the days of a month that hold something', () => {
    expect(daysWithItems(ITEMS, MARCH)).toEqual([3, 5, 6, 22]);
    expect(daysWithItems(ITEMS, monthIndex('2027-09'))).toEqual([29, 30]);
    expect(daysWithItems(ITEMS, monthIndex('2027-10'))).toEqual([1]);
    expect(daysWithItems(ITEMS, monthIndex('2027-04'))).toEqual([]);
  });
});

describe('the groups on the screen', () => {
  it('puts this week first, then the rest of the month, then what is still open from before', () => {
    const view = arrange(ITEMS, { today: TODAY, shown: MARCH });
    expect(view.isCurrent).toBe(true);
    expect(view.showsWeek).toBe(true);
    expect(view.weekLabel).toBe('Mon 1 to Sun 7 March');
    expect(view.week.map(i => i.id)).toEqual(['kd-003', 'kd-004']);
    expect(view.month.map(i => i.id)).toEqual(['kd-006', 'kd-005', 'kd-008']);
    expect(view.earlier.map(i => i.id)).toEqual(['kd-001']);
    expect(view.dated.map(i => i.id)).toEqual(['kd-003', 'kd-004', 'kd-006']);
    expect(view.removed.map(i => i.id)).toEqual(['kd-007']);
    expect(view.subLine).toBe('5 key dates in March. 0 done. 1 still open from earlier months.');
  });

  it('shows a weekly item once, at its start, and never in a later month', () => {
    expect(arrange(ITEMS, { today: TODAY, shown: monthIndex('2027-04') }).monthAll.map(i => i.id)).toEqual(['kd-010']);
    expect(arrange(ITEMS, { today: TODAY, shown: monthIndex('2027-10') }).monthAll).toEqual([]);
  });

  it('moves an item to this week when the admin says so, and lets it lapse when the week ends', () => {
    const marked = ITEMS.map(i => (i.id === 'kd-005' ? applyChange(i, { thisWeek: weekOf(TODAY).key }) : i));
    expect(arrange(marked, { today: TODAY, shown: MARCH }).week.map(i => i.id)).toEqual(['kd-003', 'kd-004', 'kd-005']);
    const nextWeek = arrange(marked, { today: new Date(2027, 2, 10), shown: MARCH });
    expect(nextWeek.week).toEqual([]);
    expect(nextWeek.month.map(i => i.id)).toContain('kd-005');
  });

  it('pulls an earlier open item into this week without listing it twice', () => {
    const marked = ITEMS.map(i => (i.id === 'kd-001' ? applyChange(i, { thisWeek: weekOf(TODAY).key }) : i));
    const view = arrange(marked, { today: TODAY, shown: MARCH });
    expect(view.week.map(i => i.id)).toEqual(['kd-001', 'kd-003', 'kd-004']);
    expect(view.earlier).toEqual([]);
  });

  it('has no "This week" and no "earlier" group on a month that is not this one', () => {
    const view = arrange(ITEMS, { today: TODAY, shown: monthIndex('2027-09') });
    expect(view.isCurrent).toBe(false);
    expect(view.showsWeek).toBe(false);
    expect(view.week).toEqual([]);
    expect(view.earlier).toEqual([]);
    expect(view.month.map(i => i.id)).toEqual(['kd-009']);
    expect(view.subLine).toBe('1 key date in September. 0 done.');
  });

  it('says so when nothing is stored at all', () => {
    const view = arrange([], { today: new Date(2027, 2, 3), shown: 2 });
    expect(view.subLine).toBe('No key dates are stored yet. Add one, or load the plan\u2019s dates.');
    expect(view.month).toEqual([]);
  });

  it('shows the week on both months it touches', () => {
    const lateMarch = new Date(2027, 2, 31);
    expect(arrange(ITEMS, { today: lateMarch, shown: MARCH }).showsWeek).toBe(true);
    expect(arrange(ITEMS, { today: lateMarch, shown: monthIndex('2027-04') }).showsWeek).toBe(true);
    expect(arrange(ITEMS, { today: lateMarch, shown: monthIndex('2027-05') }).showsWeek).toBe(false);
  });

  it('opens before the calendar starts with nothing due', () => {
    const view = arrange(ITEMS, { today: new Date(2026, 11, 19), shown: 0 });
    expect(view.isCurrent).toBe(false);
    expect(view.showsWeek).toBe(false);
    expect(view.month.map(i => i.id)).toEqual(['kd-001']);
  });

  it('filters by category, and counts what is done', () => {
    const ticked = ITEMS.map(i => (i.id === 'kd-004' ? applyChange(i, { done: true, doneAt: '2027-03-05T10:00:00.000Z' }) : i));
    const events = arrange(ticked, { today: TODAY, shown: MARCH, category: 'Events' });
    expect(events.monthAll.map(i => i.id)).toEqual(['kd-004']);
    expect(events.monthDone).toBe(1);
    expect(events.earlier).toEqual([]);
    expect(arrange(ticked, { today: TODAY, shown: MARCH, category: ALL_CATEGORIES }).monthDone).toBe(1);
    expect(categoriesOf(ITEMS)).toEqual(['Events', 'Parents', 'Schools']);
  });

  it('counts what is open in each month, leaving out done and removed items', () => {
    const counts = openByMonth(ITEMS);
    expect(counts).toHaveLength(LAST_MONTH_INDEX + 1);
    expect(counts.slice(0, 4)).toEqual([1, 0, 5, 1]);
    expect(counts[monthIndex('2027-09')]).toBe(1);
  });

  it("says what Overview's row needs: open this week, and everything this month", () => {
    expect(headline(ITEMS, TODAY)).toEqual({ week: 2, month: 5 });
    const ticked = ITEMS.map(i => (i.id === 'kd-003' ? applyChange(i, { done: true }) : i));
    expect(headline(ticked, TODAY)).toEqual({ week: 1, month: 5 });
    expect(headline(ITEMS, new Date(2026, 11, 19))).toEqual({ week: 0, month: 0 });
  });
});

describe('changes', () => {
  it('ticks and unticks, removes and puts back, without touching the loaded fields', () => {
    const done = applyChange(ITEMS[4], { done: true, doneAt: '2027-03-09T09:00:00.000Z' });
    expect(done).toMatchObject({ id: 'kd-005', title: 'Month only', done: true, doneAt: '2027-03-09T09:00:00.000Z' });
    const undone = applyChange(done, { done: null, doneAt: null });
    expect(undone).toEqual(ITEMS[4]);
    const gone = applyChange(ITEMS[4], { hidden: true });
    expect(arrange([gone], { today: TODAY, shown: MARCH }).monthAll).toEqual([]);
    expect(arrange([gone], { today: TODAY, shown: MARCH }).removed.map(i => i.id)).toEqual(['kd-005']);
    expect(applyChange(gone, { hidden: null })).toEqual(ITEMS[4]);
  });

  it('keeps changes and added items in the store, and hands out copies', async () => {
    const store = memoryKeyDateStore(ITEMS);
    await store.change('kd-005', { done: true });
    await store.add(item('own-1', '2027-03', { title: 'Added by the admin', source: 'Added by you', added: true }));
    const loaded = await store.load();
    expect(loaded.find(i => i.id === 'kd-005')?.done).toBe(true);
    expect(loaded.find(i => i.id === 'own-1')?.added).toBe(true);
    expect(ITEMS[4].done).toBeUndefined();
    loaded[0].title = 'Changed outside';
    expect((await store.load())[0].title).toBe('Old job left open');
  });

  it("gives an added item an id the loader never uses", () => {
    const a = newItemId(new Date(2027, 2, 3));
    expect(a).toMatch(/^own-[a-z0-9]+-[a-z0-9]+$/);
    expect(a.startsWith('kd-')).toBe(false);
  });
});
