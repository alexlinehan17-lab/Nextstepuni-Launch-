/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Milestones on a phone (Alex, 15 Dec 2026: "let's implement and push 1,4,5,6,7"). The rank, the four figures and
 * the week's three targets stay on the page; every other part of the record is one row that opens its own page.
 * The laptop and the iPad keep ProgressMilestones. Everything shown is handed in or read from the same helpers.
 */
import { useState } from 'react';
import { Check, ChevronRight } from 'lucide-react';
import type { GamificationState, WeeklyGoal } from '../../../gamificationConfig';
import type { AchievementDefinition } from '../../../achievementData';
import type { StreakData } from '../../../hooks/useStreak';
import type { WeeklyChallengeState } from '../../../hooks/useWeeklyChallenge';
import type { StudySessionRecord } from '../../../utils/strategyRegistry';
import type { StrategyMasteryRecord } from '../../../types';
import type { CurriculumLevel } from '../../../utils/authUtils';
import { Button } from '../../ui/Button';
import { Drawing, StepMarks } from '../../ui/Drawing';
import { List, Row } from '../../ui/List';
import { PhoneHead, PhonePage, type InnerPage } from '../../ui/PhonePage';
import { Sheet } from '../../ui/Sheet';
import AchievementGallery, { AchievementBadge } from '../../AchievementGallery';
import PointsHistory, { usePointsRecord } from '../../journey/PointsHistory';
import { SaveTermReview, useTermReview } from '../TermReviewCard';
import { Bar, Duration, Figures } from './ProgressParts';
import { recordGroups, tiers } from './milestoneRecord';
import './phone-milestones.css';

export type MilestonePage = 'badges' | 'best' | 'methods' | 'term' | 'points';

interface Method { moduleId: string; strategyName: string; description: string; record: StrategyMasteryRecord }

interface Props {
  state: GamificationState; streak: StreakData; sessions: StudySessionRecord[]; curriculumLevel: CurriculumLevel;
  rankProgress: number; pointsAvailable?: number; minutes: number;
  earned: number; possible: number; recent: AchievementDefinition[]; dateLabel: (id: string) => string; onBadge: (id: string) => void;
  methods: Method[]; weeklyGoals: WeeklyGoal[]; resetDays: number;
  weeklyChallenge?: WeeklyChallengeState | null; claiming: boolean; claimError: boolean; onClaim: () => void;
  inner: InnerPage<MilestonePage>;
}

const count = (value: number, one: string, many = `${one}s`) => `${value.toLocaleString()} ${value === 1 ? one : many}`;

export function PhoneMilestones(props: Props) {
  const { state, streak, sessions, curriculumLevel, rankProgress, pointsAvailable, minutes, earned, possible, recent, dateLabel, onBadge,
    methods, weeklyGoals, resetDays, weeklyChallenge, claiming, claimError, onClaim, inner } = props;
  const [method, setMethod] = useState<string | null>(null);
  const [challengeOpen, setChallengeOpen] = useState(false);
  const term = useTermReview({ sessions, streak });
  const points = usePointsRecord();
  const best = state.personalBests;

  if (inner.page === 'badges') return (
    <PhonePage title="Marks of progress" over="Milestones" onBack={inner.back} className="pms-page pms-gallery">
      <PhoneHead headline="The collection so far." />
      <AchievementGallery unlockedAchievements={state.unlockedAchievements} achievementTimestamps={state.achievementTimestamps} curriculumLevel={curriculumLevel} showHeader={false} />
    </PhonePage>
  );
  if (inner.page === 'best') return (
    <PhonePage title="Best efforts" over="Milestones" onBack={inner.back} className="pms-page">
      <PhoneHead headline="A few days and weeks to remember." />
      {recordGroups.map(group => <section key={group.title} className="pms-best" aria-label={group.title}>
        <h3 className="t-heading">{group.title}</h3>
        <Figures className="pms-figs" items={group.records.map(item => ({ name: item.label, value: best[item.key] > 0 ? best[item.key].toLocaleString() : '–', description: best[item.key] > 0 ? undefined : 'Yet to record' }))} />
      </section>)}
      <p className="t-sub pms-close">Every session has its place.</p>
    </PhonePage>
  );
  if (inner.page === 'methods') {
    const open = methods.find(item => item.moduleId === method);
    const said = (item: Method) => `${count(item.record.sessionCount, 'session')}, ${tiers[item.record.tier].label}`;
    return (
      <PhonePage title="From knowing to doing" over="Milestones" onBack={inner.back} className="pms-page">
        <PhoneHead headline="Techniques you have brought into your learning." />
        {methods.length ? <List label="Learning methods" className="pms-methods">
          {methods.map(item => <Row key={item.moduleId} title={item.strategyName} meta={said(item)} label={`${item.strategyName}: ${said(item)}`}
            value={<StepMarks reached={tiers[item.record.tier].level} />} onPress={() => setMethod(item.moduleId)} />)}
        </List> : <p className="t-sub">Complete a strategy module, then use that technique during a study session to begin tracking it here.</p>}
        <Sheet open={Boolean(open)} onClose={() => setMethod(null)} title={open?.strategyName ?? 'Learning method'}>
          {open && <div className="pms-method">
            <p className="t-body">{open.description}.{open.record.subjectsSeen.length > 0 && <> Used in {open.record.subjectsSeen.join(', ')}.</>}</p>
            <ol className="pms-steps" aria-label={`Reached: ${tiers[open.record.tier].label}`}>
              {Object.values(tiers).filter(tier => tier.level).map(tier => <li key={tier.label} data-on={tier.level <= tiers[open.record.tier].level ? '' : undefined}><i aria-hidden="true" /><span className="t-meta">{tier.label}</span></li>)}
            </ol>
            <p className="t-sub">{count(open.record.sessionCount, 'study session')} with this method.</p>
          </div>}
        </Sheet>
      </PhonePage>
    );
  }
  if (inner.page === 'term') return (
    <PhonePage title="A term taking shape" over="Milestones" onBack={inner.back} className="pms-page">
      <PhoneHead headline={<>{term.stats.hours}h focused since {term.stats.startLabel}.</>} />
      <List label="Your term" className="pms-term">
        <Row title="Sessions" trailing={<span className="ph-row-words">{term.stats.sessions.toLocaleString()}</span>} />
        <Row title="Most studied" trailing={<span className="ph-row-words">{term.stats.topSubject}</span>} />
        <Row title="Longest streak" trailing={<span className="ph-row-words">{count(term.stats.bestStreak, 'day')}</span>} />
      </List>
      <div className="pms-save"><SaveTermReview review={term} block /></div>
    </PhonePage>
  );
  if (inner.page === 'points') return (
    <PhonePage title="Journey Points" over="Milestones" onBack={inner.back} className="pms-page pms-points"><PointsHistory /></PhonePage>
  );

  const challenge = weeklyChallenge?.isLoaded ? weeklyChallenge.challenge : null;
  const reached = challenge && weeklyChallenge ? `${Math.min(weeklyChallenge.current, challenge.target)} / ${challenge.target}` : '';
  const efforts = [best.bestDayPoints > 0 ? `${count(best.bestDayPoints, 'point')} in a day` : '', best.bestWeekPoints > 0 ? `${best.bestWeekPoints.toLocaleString()} in a week` : ''].filter(Boolean).join(', ');
  return (
    <div className="pms">
      <section aria-labelledby="pms-title">
        <h2 id="pms-title" className="t-name">The work adds up.</h2>
        <div className="pms-rank">
          <Drawing src="/assets/star-crew/personal/07-maker.png" size={54} eager />
          <div className="pms-rank-words"><p className="t-label">Your rank</p><h3 className="t-heading">{state.currentRank.title}</h3>
            <p className="t-meta">{state.nextRank ? `${Math.max(0, state.nextRank.minPoints - state.totalPointsEarned).toLocaleString()} points to ${state.nextRank.title}` : 'Highest rank reached.'}</p></div>
          <span className="pms-percent">{rankProgress}<small>%</small></span>
        </div>
        <div className="pms-rankbar" role="progressbar" aria-label="Rank progress" aria-valuenow={rankProgress} aria-valuemin={0} aria-valuemax={100}
          aria-valuetext={`${rankProgress}% of the way from ${state.currentRank.title} to ${state.nextRank?.title ?? 'the top'}`}><i style={{ width: `${rankProgress}%` }} /></div>
        <p className="t-meta">{`${state.totalPointsEarned.toLocaleString()} XP earned`}{pointsAvailable !== undefined ? `, ${pointsAvailable.toLocaleString()} JP available to spend` : ''}</p>
        <Figures className="pms-figs" items={[
          { name: 'Day streak', value: streak.currentStreak.toLocaleString(), unit: streak.currentStreak === 1 ? 'day' : 'days', note: `Longest streak: ${count(streak.longestStreak, 'day')}` },
          { name: 'Sessions', value: sessions.length.toLocaleString() },
          { name: 'Focused time', value: <Duration minutes={minutes} /> },
          { name: 'Badges', value: earned, unit: `/ ${possible}` },
        ]} />
      </section>
      <section className="pms-ruled" aria-labelledby="pms-week">
        <p className="t-label">{`This week, ${resetDays === 1 ? 'resets tomorrow' : `resets in ${resetDays} days`}`}</p>
        <h2 id="pms-week" className="t-heading">Three useful targets.</h2>
        <div className="pms-bars">{weeklyGoals.map(goal => {
          const current = Math.min(goal.target, Math.max(0, state.weeklyGoalProgress[goal.metric] ?? 0));
          const done = current >= goal.target;
          return <div key={goal.id} role="progressbar" aria-label={goal.label} aria-valuenow={current} aria-valuemin={0} aria-valuemax={goal.target}>
            <Bar title={goal.label} readout={`${current} / ${goal.target}${done ? ', done' : ''}`} share={current / goal.target} done={done} />
          </div>;
        })}</div>
      </section>
      <section className="pms-ruled" aria-labelledby="pms-more">
        <h2 id="pms-more" className="t-heading">More of your record</h2>
        <div className="pms-box">
          <div className="pms-marks">
            <button type="button" className="ui-part pms-marks-open" onClick={() => inner.open('badges')}>
              <span><span className="t-row">Marks of progress</span><span className="t-meta">{earned ? `${earned} earned` : 'Every collection starts with a first step.'}</span></span>
              <ChevronRight className="ph-chev" size={20} strokeWidth={1.75} aria-hidden="true" />
            </button>
            {recent.length ? <div className="pms-badges">{recent.map(item => <button type="button" className="ui-part" key={item.id} onClick={() => onBadge(item.id)}>
              <AchievementBadge achievementId={item.id} size={80} /><span className="pms-badge-name">{item.title}</span><span className="t-meta">{dateLabel(item.id)}</span></button>)}</div> : null}
          </div>
          <List label="More of your record" className="pms-rows">
            <Row title="Best efforts" meta={efforts || 'Your best day and week will appear here.'} onPress={() => inner.open('best')} />
            <Row title="From knowing to doing" meta={methods.length ? `${count(methods.length, 'learning method')} read` : 'Your learning methods will appear here.'} onPress={() => inner.open('methods')} />
            <Row title="A term taking shape" meta={`${term.stats.hours}h focused since ${term.stats.startLabel}`} onPress={() => inner.open('term')} />
            {points.kept && <Row title="Where your points came from" meta={`${count(points.shields, 'streak shield')} held`} onPress={() => inner.open('points')} />}
            {challenge && <Row title="Weekly challenge" meta={challenge.title} trailing={<span className="ph-row-words">{weeklyChallenge?.isClaimed ? 'Claimed' : reached}</span>} onPress={() => setChallengeOpen(true)} />}
          </List>
        </div>
      </section>
      <Sheet open={challengeOpen && Boolean(challenge)} onClose={() => setChallengeOpen(false)} title={challenge?.title ?? 'Weekly challenge'} meta={`Weekly challenge, ${reached}`}>
        {challenge && <div className="pms-challenge">
          <p className="t-body">{challenge.description}</p>
          {weeklyChallenge?.isClaimed ? <p className="t-body pms-claimed"><Check className="ui-icon" size={18} aria-hidden="true" />Reward claimed</p>
            : weeklyChallenge?.isCompleted ? <Button kind="main" block onClick={onClaim} aria-busy={claiming || undefined}>{claiming ? 'Claiming…' : `Claim ${challenge.rewardPoints} JP`}</Button>
            : <p className="t-sub">{challenge.rewardPoints} JP when complete.</p>}
          {claimError && <p role="alert" className="t-body">The reward could not be claimed. Please try again.</p>}
        </div>}
      </Sheet>
    </div>
  );
}
