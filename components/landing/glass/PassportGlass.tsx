/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The real Points Passport (components/PointsPassport) with locally editable sample grades
 * and a What-If Explorer. It
 * runs with an empty uid, which every hook underneath treats as "nobody":
 * nothing is loaded from or written to Firestore.
 */

import React, { Suspense } from 'react';
import { ProgressProvider } from '../../../contexts/ProgressContext';
import { InnovationDataProvider } from '../../../contexts/InnovationDataContext';
import { GlassStage, type GlassProps } from './GlassStage';
import { isFree, useDemoStudent } from './demoProfile';

const PointsPassport = React.lazy(() => import('../../PointsPassport'));

export const PASSPORT_MODES_LIVE: { id: string; label: string }[] = [];

const PassportGlass: React.FC<GlassProps> = ({ active, height = 720, logicalWidth }) => {
  const { profile, setProfile } = useDemoStudent();
  return (
  <GlassStage canSelectSubject={isFree} active={active} height={height} logicalWidth={logicalWidth}>
    {active && (
      <ProgressProvider>
        <InnovationDataProvider uid={undefined} subjectProfile={profile}>
        <Suspense fallback={null}>
          <div className="landing-glass-pad landing-glass-pad--airy">
            <p className="t-meta mb-5">Try different grades in Biology and Maths. Five sample grades stay fixed so you can see which six count.</p>
            <PointsPassport uid="" profile={profile} onProfileChange={setProfile} initialTab="overview" lockSimulatorOverview />
          </div>
        </Suspense>
        </InnovationDataProvider>
      </ProgressProvider>
    )}
  </GlassStage>
  );
};

export default PassportGlass;
