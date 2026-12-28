/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The signed-out Topic Atlas starts at the subject map unless a specific Biology topic was requested.
 */

import React from 'react';
import type { GlassProps } from './GlassStage';
import PaperTrailGlass from './PaperTrailGlass';

/** Biology's own topics, by the ids the Atlas files questions under. test/landingAtlas.test.ts fails if one stops holding any. */
export const BIOLOGY_TOPICS = {
  ecology: { id: 'bio-3-1', label: 'Ecology' },
  inheritance: { id: 'bio-1-4', label: 'Genetic inheritance' },
  cells: { id: 'bio-1-3', label: 'Cells' },
  enzymes: { id: 'bio-2-1', label: 'Enzymes' },
  biomolecules: { id: 'bio-1-2', label: 'Biomolecules' },
} as const;

export const ATLAS_TOPICS_LIVE = Object.values(BIOLOGY_TOPICS);

// Share the paper viewer so a visitor can open a whole paper and return to the same topic.
const AtlasGlass: React.FC<GlassProps> = props => <PaperTrailGlass {...props} atlas />;

export default AtlasGlass;
