/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The code of the places a student goes most from Home, loaded on demand. The router's lazy() views,
 * the Launchpad's lazy() Mark Bank and the idle prefetch (utils/prefetchViews.ts) share these exact
 * import() calls, so a chunk the prefetch has loaded is the chunk the screen asks for.
 */

export const loadStudySessionView = () => import('./study/StudySessionView');
export const loadDashboardView = () => import('./DashboardView');
export const loadJourneyView = () => import('./journey/JourneyView');
export const loadInnovationZone = () => import('./InnovationZone');
export const loadMarkBank = () => import('./MarkBank/MarkBank');
