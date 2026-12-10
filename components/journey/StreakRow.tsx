/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The one streak on Home (Journey Points, Alex, 4 Dec 2026): how long it is,
 * the shields held, how far today is towards keeping it, and exactly what keeps
 * it. One more row of today's plan, beside the daily quest, in the shared parts.
 */
import React from 'react';
import { List, Row } from '../ui/List';
import { JOURNEY_RATES, weekdayIndex, type StreakView } from '../../functions/src/journeyRules';

const WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

/** The next milestone and what it pays. */
function nextMilestone(current: number): { day: number; jp: number } | null {
  return JOURNEY_RATES.streak.milestones.find(milestone => milestone.day > current) ?? null;
}

/** The sentence under the streak: what keeps today, or what to do now. */
export function streakSentence(view: StreakView): string {
  const keep = JOURNEY_RATES.streak.keep;
  const todayStatus = view.recent[view.recent.length - 1]?.status;
  if (view.winBack) {
    return `Your ${view.winBack.was}-day streak broke. A double day by ${WEEKDAYS[weekdayIndex(view.winBack.until)]} wins it back: 40 minutes of study, or 20 Mark Bank cards.`;
  }
  if (view.yesterdayOpen) {
    return view.shields > 0
      ? 'Yesterday isn’t kept yet. A shield covers it tonight, or log the study you did away from the app.'
      : 'Yesterday isn’t kept yet. Log the study you did away from the app before midnight, or the streak starts again.';
  }
  if (view.today.kept) {
    const next = nextMilestone(view.current);
    return next && next.day === view.current + 1
      ? `Streak kept. Tomorrow is day ${next.day}: +${next.jp} JP.`
      : `Streak kept. Tomorrow is day ${view.current + 1}.`;
  }
  if (todayStatus === 'rest') return 'A rest day. Your streak waits for you.';
  const minutes = Math.max(0, keep.studyMinutes - view.today.studyMinutes);
  const cards = Math.max(0, keep.cards - view.today.cards);
  return `${minutes} more minute${minutes === 1 ? '' : 's'} in the study room, or ${cards} more Mark Bank card${cards === 1 ? '' : 's'}, keeps your streak.`;
}

export default function StreakRow({ view }: { view: StreakView }) {
  const keep = JOURNEY_RATES.streak.keep;
  const share = view.today.kept
    ? 1
    : Math.max(view.today.studyMinutes / keep.studyMinutes, view.today.cards / keep.cards);
  const next = nextMilestone(view.current);
  const shields = view.shields === 1 ? '1 shield' : `${view.shields} shields`;
  const days = view.current === 1 ? '1 day' : `${view.current} days`;
  const todayLine = view.today.kept
    ? 'Today kept'
    : view.today.cards > view.today.studyMinutes / 2
      ? `Today ${Math.min(view.today.cards, keep.cards)} / ${keep.cards} cards`
      : `Today ${Math.min(view.today.studyMinutes, keep.studyMinutes)} / ${keep.studyMinutes} min`;
  return <List className="home-plan-list home-quest home-streak" label="Your streak">
    <Row className="home-plan-row" over="Your streak" title={days}
      progress={Math.min(1, share)}
      meta={<>{todayLine} · {streakSentence(view)}{next && !view.winBack && !(view.today.kept && next.day === view.current + 1) ? <> · Next: {next.day} days, +{next.jp} JP</> : null}</>}
      value={view.shields > 0 ? shields : undefined} />
  </List>;
}
