/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import { useCallback, useLayoutEffect, useRef } from 'react';
import { MotionDiv } from '../../Motion';
import './points-trajectory.css';

export interface TrajectoryColumn { id: string; label: string; /** A second line under the label (a date). */ sub?: string; points: number; /** The dashed outline: where the student stands today. */ now?: boolean }

const BAR_MAX = 128;
const POINTS_MAX = 625;
const barHeight = (points: number) => Math.round(Math.min(1, Math.max(0, points) / POINTS_MAX) * BAR_MAX);

/** Points over time as the student's own orange bars: one fixed-width column a sitting, oldest to newest, the
 *  total in the mono over each bar and the change from the sitting before. The strip slides sideways when the
 *  columns do not fit and opens on the newest. It is Points Passport's Mock Tracker chart (the picture Alex
 *  approved), shared so My Progress draws mock points the same way (2 Dec 2026: "I'd like this chart on the
 *  practice page to be laid out as bars ... The orange bars?"; it was a black line there). */
export function PointsTrajectory({ columns, label = 'Points trajectory' }: { columns: TrajectoryColumn[]; label?: string }) {
  const slideRef = useRef<HTMLDivElement | null>(null);
  // Its right end is shown before the first paint, so nothing jumps.
  const attach = useCallback((slide: HTMLDivElement | null) => {
    slideRef.current = slide;
    if (slide) slide.scrollLeft = slide.scrollWidth;
  }, []);
  useLayoutEffect(() => {
    const slide = slideRef.current;
    if (slide) slide.scrollLeft = slide.scrollWidth;
  }, [columns.length]);
  const sittings = columns.filter(column => !column.now);
  return (
    <div className="pp7-slide" ref={attach} role="group" tabIndex={0} aria-label={label}>
      <div className="pp7-chart">
        {columns.map((column, index) => {
          const at = sittings.indexOf(column);
          const delta = at > 0 ? column.points - sittings[at - 1].points : null;
          return (
            <div key={column.id} className="pp7-col">
              <div className="pp7-plot">
                <span className="t-readout">{column.points}</span>
                {delta !== null && <span className="pp7-delta">{delta >= 0 ? '+' : ''}{delta}</span>}
                <MotionDiv className={column.now ? 'pp7-chart-bar pp7-chart-bar--now' : 'pp7-chart-bar'} initial={{ height: 0 }} animate={{ height: barHeight(column.points) }} transition={{ delay: index * 0.1, duration: 0.5 }} />
              </div>
              <span className={column.now ? 'pp7-col-label pp7-col-label--now' : 'pp7-col-label'}>{column.label}{column.sub ? <span className="pp7-col-sub">{column.sub}</span> : null}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
