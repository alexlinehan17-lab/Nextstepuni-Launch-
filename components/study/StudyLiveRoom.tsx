/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The running study room and its "Finish for now?" sheet, for both study views (phone and laptop draw the
 * same room). This is the part that shows the time, so it alone reads the live session, which changes every
 * second; the view around it reads the steady one (contexts/StudySessionContext, `useSteadyStudySession`)
 * and is not re-rendered by the clock.
 */

import React from 'react';
import StudySessionRoom from './StudySessionRoom';
import { getSubjectFill } from '../../utils/subjectColors';
import { MIN_STUDY_SESSION_MINUTES } from '../../hooks/useStudySession';
import { useSharedStudySession } from '../../contexts/StudySessionContext';
import type { useStudyTransitionSound } from '../../hooks/useStudyTransitionSound';
import type { StudyTimerAppearance } from '../../hooks/useStudyTimerAppearance';
import { Sheet } from '../ui/Sheet';
import { Button, TextButton } from '../ui/Button';
import { formatStudyTime } from '../../utils/studyTime';

interface StudyLiveRoomProps {
  /** The session type's name ("New Learning"). */
  type: string;
  /** Time's up, drawn over the room that stays mounted beneath it. */
  timeUp: React.ReactNode;
  sound: ReturnType<typeof useStudyTransitionSound>;
  appearance: StudyTimerAppearance;
  onMinimise?: () => void;
  confirmQuit: boolean;
  setConfirmQuit: (open: boolean) => void;
}

export default function StudyLiveRoom({ type, timeUp, sound, appearance, onMinimise, confirmQuit, setConfirmQuit }: StudyLiveRoomProps) {
  // The view renders this only once the shared session exists.
  const session = useSharedStudySession()!;
  const subjectHex = getSubjectFill(session.subject);

  const handleEndEarly = () => {
    if (!session.canRecordSession) return;
    session.endSession();
    setConfirmQuit(false);
  };

  const handleDiscard = () => {
    session.cancelSession();
    setConfirmQuit(false);
  };

  return (
    <div className={`ss-timer-view${timeUp ? ' ss-timer-complete' : ''}`}>
      <StudySessionRoom
        completion={timeUp}
        sound={sound}
        appearance={appearance}
        subject={session.subject}
        subjectColor={subjectHex}
        type={type}
        totalSeconds={session.totalDuration}
        elapsedSeconds={session.elapsedSeconds}
        plannedSeconds={session.plannedSeconds}
        extendedMinutes={session.extendedMinutes}
        openEnded={session.openEnded}
        canFinish={session.canRecordSession}
        onFinish={() => { if (session.canRecordSession) session.endSession(); }}
        onMinimise={onMinimise}
        paused={session.phase === 'paused'}
        onLeave={() => setConfirmQuit(true)}
        onPause={session.pauseSession}
        onResume={session.resumeSession}
        prompt={session.currentPrompt}
        onCompletePrompt={session.completePrompt}
        onSkipPrompt={session.dismissPrompt}
      />

      {/* Finish for now (c-study-pause, agreed 24 Nov 2026): what happens to
          the time, then three named choices; Discard is red words, clear of
          the bottom edge. The same three actions as before. */}
      <Sheet open={confirmQuit} onClose={() => setConfirmQuit(false)} plain title="Finish for now?" className="ss-exit-sheet"
        footer={<>
          {session.canRecordSession
            ? <Button kind="main" size="lg" block arrow="forward" onClick={handleEndEarly}>{`End and keep ${Math.floor(session.elapsedSeconds / 60)} min`}</Button>
            : <Button size="lg" block unavailable={`Your time is kept from ${MIN_STUDY_SESSION_MINUTES} minutes.`} onClick={handleEndEarly}>{`End early after ${MIN_STUDY_SESSION_MINUTES} min`}</Button>}
          <Button size="lg" block onClick={() => setConfirmQuit(false)}>Keep studying</Button>
          <TextButton tone="danger" className="ss-exit-discard" onClick={handleDiscard}>Discard without saving</TextButton>
        </>}>
        <p className="t-sub">
          {session.canRecordSession
            ? <>Ending keeps your <strong>{formatStudyTime(session.elapsedSeconds)}</strong> of {session.subject} on your record and takes you to a short debrief. Discarding throws that time away.</>
            : `Study for at least ${MIN_STUDY_SESSION_MINUTES} minutes to record this session. You can keep studying or discard this start.`}
        </p>
      </Sheet>
    </div>
  );
}
