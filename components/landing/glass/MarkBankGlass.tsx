/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The real Mark Bank board (components/MarkBank), signed out. Biology
 * and Mathematics are open; the other subjects show with a
 * lock. No uid means the board keeps its choices in localStorage and never
 * touches Firestore.
 */

import React from 'react';
import MarkBank from '../../MarkBank/MarkBank';
import { GlassStage, type GlassLocks, type GlassProps } from './GlassStage';
import { FREE_SUBJECTS, STUDY_PROFILE, LOCKED_SUBJECTS, isFree } from './demoProfile';

export const MARKBANK_SUBJECTS_LIVE: { id: string; label: string }[] = FREE_SUBJECTS.map(s => ({ id: s, label: s }));

const LOCKS: GlassLocks = { names: LOCKED_SUBJECTS };

const MarkBankGlass: React.FC<GlassProps> = ({ sub, active, height = 700, logicalWidth }) => {
  const subjects = sub === 'Mathematics' ? [...STUDY_PROFILE.subjects].reverse() : STUDY_PROFILE.subjects;
  return (
    <GlassStage active={active} height={height} logicalWidth={logicalWidth} locks={LOCKS} canSelectSubject={isFree}>
      {active && (
        <div className="landing-glass-pad">
          <MarkBank key={sub} uid={undefined} studentSubjects={subjects} />
        </div>
      )}
    </GlassStage>
  );
};

export default MarkBankGlass;
