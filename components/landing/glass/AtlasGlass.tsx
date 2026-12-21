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
export const ATLAS_TOPICS_LIVE: { id: string; label: string }[] = [
  { id: 'biology-higher-new-course-31-ecology-ecosystems-and-biodiversity', label: 'Ecology' },
  { id: 'biology-higher-new-course-14-information-of-life-genetic-inheritance', label: 'Genetics' },
  { id: 'biology-higher-new-course-12-dna-rna-and-the-genetic-code', label: 'DNA & RNA' },
  { id: 'biology-higher-new-course-21-enzymes', label: 'Enzymes' },
  { id: 'biology-higher-new-course-12-chemicals-of-life-biomolecules', label: 'Biomolecules' },
];

// Share the paper viewer so a visitor can open a whole paper and return to the same topic.
const AtlasGlass: React.FC<GlassProps> = props => <PaperTrailGlass {...props} atlas />;

export default AtlasGlass;
