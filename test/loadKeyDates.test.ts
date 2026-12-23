/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The one-off loader for the admin's key date calendar: what it refuses, and what a load would write.
 * The rule it protects: a load only ever touches the fields that come from the file, so the admin's
 * ticks, removed items, new names, chosen days and "do this week" survive every reload, and nothing
 * stored is deleted. Every item here is made up: the real dates are private.
 */
import { describe, expect, it } from 'vitest';
import { faultsIn, planLoad } from '../scripts/load-key-dates.mjs';

const item = (over: Record<string, unknown> = {}) => ({
  id: 'kd-001', month: '2027-03', title: 'Post the spring letters', category: 'Schools', source: 'Plan', ...over,
});

describe('the key date loader refuses a bad file whole', () => {
  it('passes a clean file', () => {
    expect(faultsIn([item(), item({ id: 'kd-002', day: 5, endDay: 6 })])).toEqual([]);
  });

  it('names a repeated id, a month outside the calendar and a field it does not load', () => {
    expect(faultsIn([item(), item()]).length).toBeGreaterThan(0);
    expect(faultsIn([item({ month: '2026-12' })]).length).toBeGreaterThan(0);
    expect(faultsIn([item({ month: '2028-10' })]).length).toBeGreaterThan(0);
    expect(faultsIn([item({ done: true })]).join(' ')).toContain('done');
  });

  it('wants an end day when a dated item runs into a later month', () => {
    expect(faultsIn([item({ day: 29, endMonth: '2027-04' })]).length).toBeGreaterThan(0);
    expect(faultsIn([item({ day: 29, endDay: 1, endMonth: '2027-04' })])).toEqual([]);
  });
});

describe('what a load would write', () => {
  it('writes every loaded field of an item that is not stored yet', () => {
    const plan = planLoad([item({ day: 5 })], new Map());
    expect(plan.fresh).toEqual([{
      id: 'kd-001', set: { month: '2027-03', title: 'Post the spring letters', category: 'Schools', source: 'Plan', day: 5 }, remove: [],
    }]);
    expect(plan.changed).toEqual([]);
    expect(plan.same).toBe(0);
  });

  it('leaves an item alone when the stored copy already matches, whatever the admin has done to it', () => {
    const stored = new Map([['kd-001', {
      month: '2027-03', title: 'Post the spring letters', category: 'Schools', source: 'Plan',
      done: true, doneAt: '2027-03-02T10:00:00.000Z', hidden: true, customTitle: 'Letters', customDay: 9, thisWeek: '2027-03-01',
    }]]);
    const plan = planLoad([item()], stored);
    expect(plan.fresh).toEqual([]);
    expect(plan.changed).toEqual([]);
    expect(plan.same).toBe(1);
  });

  it('never names a field the admin owns, even when the item itself changed', () => {
    const stored = new Map([['kd-001', {
      month: '2027-03', title: 'Old name', category: 'Schools', source: 'Plan', day: 12,
      done: true, hidden: true, customTitle: 'Mine', customDay: 9, thisWeek: '2027-03-01',
    }]]);
    const [write] = planLoad([item()], stored).changed;
    expect(write.set).toEqual({ month: '2027-03', title: 'Post the spring letters', category: 'Schools', source: 'Plan' });
    // The file no longer gives a day, so the stored day goes; nothing else is taken away.
    expect(write.remove).toEqual(['day']);
    for (const owned of ['done', 'doneAt', 'hidden', 'customTitle', 'customDay', 'thisWeek', 'added']) {
      expect(Object.keys(write.set)).not.toContain(owned);
      expect(write.remove).not.toContain(owned);
    }
  });

  it('counts what is stored but not in the file, and plans no write for it', () => {
    const stored = new Map<string, Record<string, unknown>>([
      ['kd-900', { month: '2027-05', title: 'Dropped from the file', category: 'Schools', source: 'Plan' }],
      ['mine-1', { month: '2027-05', title: 'Added in the app', category: 'Other', source: 'Added by you', added: true }],
    ]);
    const plan = planLoad([item()], stored);
    expect(plan.others).toEqual(['kd-900']);
    expect(plan.addedInApp).toBe(1);
    expect([...plan.fresh, ...plan.changed].map(write => write.id)).toEqual(['kd-001']);
  });

  it('trims stray spaces so the same text does not count as a change', () => {
    const stored = new Map([['kd-001', { month: '2027-03', title: 'Post the spring letters', category: 'Schools', source: 'Plan' }]]);
    expect(planLoad([item({ title: ' Post the spring letters ' })], stored).same).toBe(1);
  });
});
