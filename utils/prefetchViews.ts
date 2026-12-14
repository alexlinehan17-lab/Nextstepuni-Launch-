/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * After Home has drawn and the device is idle, quietly load the code of the places a student opens
 * next (the Study room, Mark Bank and the Launchpad it sits in, My Progress, the island), so the
 * first tap on one shows it without waiting for its chunk. One chunk per idle moment, in order,
 * once per visit; a chunk that fails to load is simply loaded again when the screen asks for it.
 *
 * Paper Trail is left out on purpose: its first screen imports the exam-topic data
 * (components/PaperTrail/topics.ts, data/examTopics, data/paperTrail/topicTags.ts: megabytes),
 * which the prefetch must not pull in.
 *
 * Production only: in development each import would make Vite transform hundreds of modules,
 * and tests must not load whole screens behind their back.
 */
import {
  loadDashboardView, loadInnovationZone, loadJourneyView, loadMarkBank, loadStudySessionView,
} from '../components/viewLoaders';

/** Most likely first. */
const QUEUE: Array<() => Promise<unknown>> = [
  loadStudySessionView,
  loadInnovationZone,
  loadMarkBank,
  loadDashboardView,
  loadJourneyView,
];

/** Where there is no requestIdleCallback (Safari, so the iPhone and iPad app), wait this long. */
const FALLBACK_DELAY_MS = 2500;
/** The longest an idle callback may wait before it runs anyway. */
const IDLE_TIMEOUT_MS = 5000;

let started = false;

const whenIdle = (run: () => void): (() => void) => {
  if (typeof window.requestIdleCallback === 'function') {
    const id = window.requestIdleCallback(run, { timeout: IDLE_TIMEOUT_MS });
    return () => window.cancelIdleCallback(id);
  }
  const id = window.setTimeout(run, FALLBACK_DELAY_MS);
  return () => window.clearTimeout(id);
};

/** Start the prefetch (once per visit). Returns a cancel for the step not yet begun. */
export function prefetchMainViews(): () => void {
  if (started || !import.meta.env.PROD || typeof window === 'undefined') return () => {};
  const connection = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection;
  if (connection?.saveData) return () => {};
  started = true;
  let next = 0;
  let cancel = () => {};
  let stopped = false;
  const step = () => {
    if (stopped || next >= QUEUE.length) return;
    const load = QUEUE[next++];
    load().catch(() => undefined).finally(() => { if (!stopped) cancel = whenIdle(step); });
  };
  cancel = whenIdle(step);
  return () => {
    stopped = true;
    cancel();
    // Not finished: a later Home may take it up again.
    if (next < QUEUE.length) started = false;
  };
}
