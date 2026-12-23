/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Paper Trail search, archive and recent papers share the same subject boundary.
 */

import React, { Suspense } from 'react';
import { ProgressProvider } from '../../../contexts/ProgressContext';
import { GlassStage, type AutoStep, type GlassLocks, type GlassProps } from './GlassStage';
import { DEMO_LEVELS, DEMO_SUBJECT_NAMES, PAPER_TRAIL_OPEN_SUBJECT, isFree } from './demoProfile';
import { openDemo } from './demoEvent';

const PaperTrail = React.lazy(() => import('../../PaperTrail'));

export const PAPERTRAIL_MODES_LIVE: { id: string; label: string }[] = [];

const LOCKS: GlassLocks = { names: ['All subjects', 'Browse all subjects'] };

const AUTO: AutoStep[] = [{ text: PAPER_TRAIL_OPEN_SUBJECT, before: 1800, hold: 60000, then: 'top' }];

const PaperTrailGlass: React.FC<GlassProps & { atlas?: boolean }> = ({ atlas, sub, active, height = 720, logicalWidth }) => (
  <GlassStage active={active} height={height} logicalWidth={logicalWidth} locks={LOCKS} canSelectSubject={isFree} auto={atlas ? undefined : AUTO}>
    {active && (
      <ProgressProvider>
      <Suspense fallback={null}>
        <div className="landing-glass-pad">
          <PaperTrail
            uid={undefined}
            initialView={atlas ? 'revise' : undefined}
            initialTopic={atlas && sub ? { subjectId: 'biology', subtopicId: sub } : undefined}
            studentSubjects={[...DEMO_SUBJECT_NAMES]}
            studentLevels={DEMO_LEVELS}
            studentCycle="leaving-cert"
            disableExaminer
            onOpenTool={id => { if (id === 'command-word-reflex') openDemo('reflex'); }}
          />
        </div>
      </Suspense>
      </ProgressProvider>
    )}
  </GlassStage>
);

export default PaperTrailGlass;
