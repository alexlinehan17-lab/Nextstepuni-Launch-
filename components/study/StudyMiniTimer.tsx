/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The study engine keeps counting while students move the timer out of
 * the way. Only its placement lives here, for the current study session.
 */

import React from 'react';
import { ChevronLeft, ChevronRight, PanelLeftClose, PanelRightClose, Pause, Play } from 'lucide-react';
import { useSharedStudySession, type StudySessionState } from '../../contexts/StudySessionContext';
import { Button, Glyph, IconButton } from '../ui/Button';
import { FramePortal } from '../ui/Frame';
import { PressBox } from '../ui/List';
import { useMovableFloat } from '../ui/useMovableFloat';
import { ClockFigures, formatTime } from './StudySessionTimer';
import './study-mini-timer.css';

type Props = { onOpen: () => void; view: string };

export default function StudyMiniTimer(props: Props) {
  const session = useSharedStudySession();
  if (!session || session.phase === 'idle') return null;
  return <SessionFloat {...props} session={session} />;
}

function SessionFloat({ onOpen, view, session }: Props & { session: StudySessionState }) {
  const { frameProps, itemProps, docked, side, toggleDock } = useMovableFloat();
  // Keep the student's placement when they visit the room and minimise again.
  if (view === 'study-session') return null;
  const done = session.phase === 'complete';
  const paused = session.phase === 'paused';
  const ranOut = done && !session.openEnded && session.elapsedSeconds >= session.totalDuration;
  const shown = session.openEnded ? session.elapsedSeconds : Math.max(0, session.totalDuration - session.elapsedSeconds);
  const progress = session.openEnded || !session.totalDuration ? 0 : Math.min(100, session.elapsedSeconds / session.totalDuration * 100);
  const status = done ? (ranOut ? 'Time’s up' : 'Ready to log') : paused ? 'Paused' : session.openEnded ? 'Studying' : 'Remaining';
  const spoken = done ? status : `${formatTime(shown)} ${session.openEnded ? 'studied' : 'remaining'}${paused ? ', paused' : ''}`;
  const clock = <span className="study-mini-digits t-clock" aria-hidden="true"><ClockFigures time={formatTime(shown)} /></span>;
  const Tuck = side === 'right' ? PanelRightClose : PanelLeftClose;
  const Restore = side === 'right' ? ChevronLeft : ChevronRight;

  return (
    <FramePortal>
      <div {...frameProps}>
        <aside {...itemProps} className="study-mini" data-state={done ? 'done' : paused ? 'paused' : 'running'} data-view={view} aria-label="Study timer">
          {!docked && (
            <>
              <PressBox className="study-mini-open" onPress={onOpen} label={`Open the study timer: ${session.subject}, ${spoken}`}>
                <span className="study-mini-label"><strong>{session.subject}</strong><small>{status}</small></span>
                {!done && clock}
              </PressBox>
              {!done && (
                <IconButton className="study-mini-toggle" onClick={paused ? session.resumeSession : session.pauseSession}
                  label={paused ? 'Resume study session' : 'Pause study session'}
                  icon={paused ? <Play size={16} fill="currentColor" aria-hidden="true" /> : <Glyph icon={Pause} size={16} />} />
              )}
              {ranOut && <Button className="study-mini-action" onClick={() => session.extendSession(5)} aria-label="Keep going for 5 more minutes">+5 min</Button>}
              {done && <Button kind="main" className="study-mini-action study-mini-log" onClick={onOpen}>Log it</Button>}
            </>
          )}
          <IconButton className="study-mini-dock" onClick={toggleDock} aria-expanded={!docked}
            label={docked ? `Show timer controls: ${session.subject}, ${spoken}` : `Tuck timer to the ${side}`}
            aria-keyshortcuts="ArrowUp ArrowDown ArrowLeft ArrowRight"
            title={docked ? 'Show timer controls. Drag to move.' : `Tuck timer to the ${side}. Drag or use arrow keys to move.`}
            icon={docked ? (
              <>
                <Glyph icon={Restore} size={16} />
                {paused && <Pause size={14} aria-hidden="true" />}
                {done ? status : clock}
              </>
            ) : <Glyph icon={Tuck} size={20} />} />
          {progress > 0 && <i className="study-mini-progress" style={{ width: `${progress}%` }} aria-hidden="true" />}
        </aside>
      </div>
    </FramePortal>
  );
}
