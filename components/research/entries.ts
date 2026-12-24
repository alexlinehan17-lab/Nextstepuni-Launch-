/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * What the Research page lists, newest first. The first entry is shown large;
 * the rest follow as rows. A "Report" is our own analysis; a "Study" is work
 * carried out with a university or another outside body. A Pilot covers a trial.
 *
 * To add one: give it a document of its own (see research-around-the-corner.html
 * and the routes in firebase.json, vite.config.ts and utils/pwaNavigation.ts),
 * then add it at the top of this list.
 */

export type ResearchKind = 'Report' | 'Study' | 'Pilot';

export interface ResearchEntry {
  kind: ResearchKind;
  title: string;
  /** One or two sentences: what it found. */
  deck: string;
  /** Month and year it was published. */
  date: string;
  href: string;
  /**
   * The cover picture. `src` is drawn on white. `darkSrc`, where a report has one, is the same picture with
   * a clear background for the dark theme, so it sits on the page's own colour (ReportCover.tsx). The alt
   * has to be true of both, so it never says which counties are dark or light.
   */
  cover: { src: string; darkSrc?: string; alt: string; width: number; height: number };
}

export const RESEARCH_ENTRIES: ResearchEntry[] = [
  {
    kind: 'Report',
    title: 'The Dropout Equation',
    deck: 'Of 4,465 first-year students missing from Irish higher education rolls the following March, 1,770 had education records in 2024. What helps students stay, switch course or return?',
    date: 'December 2026',
    href: '/research/the-dropout-equation',
    cover: {
      src: '/assets/research/the-dropout-equation/cover.png',
      alt: 'A student with an orange backpack reaches through a trail of stardust for a graduation cap.',
      width: 1122, height: 1402,
    },
  },
  {
    kind: 'Report',
    title: 'The Geography of Ambition',
    deck: 'Two students can earn the same points and put different courses first. How much does the journey from home shape the list?',
    date: 'December 2026',
    href: '/research/the-geography-of-ambition',
    cover: {
      src: '/assets/research/the-geography-of-ambition/cover.png',
      alt: 'A Star Crew explorer strides across a ringed orange planet under a blue sky traced with white contours.',
      width: 1122, height: 1402,
    },
  },
  {
    kind: 'Report',
    title: 'The Choice You Never Had',
    deck: 'Two subjects can appear on the same form and never fit on the same timetable. Explore what that means for Irish students and where schools could share classes.',
    date: 'December 2026',
    href: '/research/the-choice-you-never-had',
    cover: {
      src: '/assets/research/the-choice-you-never-had/cover.jpg',
      alt: 'A Star Crew student with an orange backpack leaps through a blue timetable, holding a folded subject grid.',
      width: 1122, height: 1402,
    },
  },
  {
    kind: 'Report',
    title: 'Around the corner, out of reach',
    deck: 'How far are Irish schools from the nearest grind school? Explore the map and see how fees and distance relate to college progression at DEIS and other schools.',
    date: 'December 2026',
    href: '/research/around-the-corner',
    cover: {
      src: '/assets/research/around-the-corner/cover.jpg',
      // The report's own map in its own dark colours, drawn by scripts/site_cover.cjs in the schools-sheet
      // project (which also writes piece.js). In the dark the furthest counties are the lightest.
      darkSrc: '/assets/research/around-the-corner/cover-dark.png',
      alt: 'A map of Ireland, each county shaded by how far its DEIS schools are from the nearest grind school. The north-west is furthest.',
      width: 960,
      height: 1200,
    },
  },
];
