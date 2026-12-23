/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The steps of a learning method and the best efforts Milestones shows, read by its laptop page and its phone one.
 */
import type { MasteryTier } from '../../../types';

export const tiers: Record<MasteryTier, { label: string; level: number }> = {
  none: { label: 'Not started', level: 0 }, learned: { label: 'Read', level: 1 },
  practiced: { label: 'Practised', level: 2 }, applied: { label: 'Applied', level: 3 }, habitual: { label: 'Habitual', level: 4 },
};
export const recordGroups = [
  { title: 'In a day', records: [{ key: 'bestDayPoints', label: 'Points earned' }, { key: 'bestDaySections', label: 'Sections completed' }] },
  { title: 'In a week', records: [{ key: 'bestWeekPoints', label: 'Points earned' }, { key: 'bestWeekSessions', label: 'Study sessions' }] },
] as const;
