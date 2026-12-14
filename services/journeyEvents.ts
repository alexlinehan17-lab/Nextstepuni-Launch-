/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Journey Points: the app says what happened, never how many points it is worth.
 * Each event is one document in progress/{uid}/journeyEvents; the onJourneyEvent
 * function applies functions/src/journeyRules.ts and adds the points
 * (Alex, 4 Dec 2026). Use the context's sendJourneyEvent, which also predicts
 * the outcome for the screen; this is the write underneath it.
 */
import { addDoc, collection, serverTimestamp } from 'firebase/firestore';
import { db } from '../firebase';
import { journeyKey, type JOURNEY_EVENT_KINDS } from '../functions/src/journeyRules';

export type JourneyEventKind = (typeof JOURNEY_EVENT_KINDS)[number];
export type JourneyEventData = Record<string, string | number | boolean>;

export function writeJourneyEvent(uid: string, kind: JourneyEventKind, ref: string, data: JourneyEventData = {}): Promise<void> {
  return addDoc(collection(db, 'progress', uid, 'journeyEvents'), {
    kind,
    ref: journeyKey(ref),
    data,
    createdAt: serverTimestamp(),
    v: 1,
  }).then(
    () => undefined,
    (error: unknown) => {
      // Points are motivation, not a record a student depends on: never block a screen on them.
      console.warn(`[journey] ${kind} event was not saved`, error);
    },
  );
}
