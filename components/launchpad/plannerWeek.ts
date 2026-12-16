/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The planner's week as a list of dated blocks, shared by the laptop's workbench and the phone's week.
 */
import { getBlockId, toDateKey, type StudyBlock, type WeeklyTimetable } from '../subjectData';

export interface PlannerEntry { block: StudyBlock; day: number; index: number; id: string; dateKey: string; key: string; }
export function plannerEntries(timetable: WeeklyTimetable, weekStart: Date): PlannerEntry[] {
  return timetable.flatMap((day, dayIndex) => day.blocks.map((block, index) => {
    const date = new Date(weekStart); date.setDate(date.getDate() + dayIndex);
    const dateKey = toDateKey(date); const id = getBlockId(block, index);
    return { block, day: dayIndex, index, id, dateKey, key: `${dateKey}|${id}` };
  }));
}
export const PLAN_METHOD = { 'new-learning': 'New learning', practice: 'Practice', revision: 'Revision' };
export const planTime = (minutes: number) => minutes < 60 ? `${minutes}m` : `${Math.floor(minutes / 60)}h${minutes % 60 ? ` ${minutes % 60}m` : ''}`;
