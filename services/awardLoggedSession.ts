/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The one place a logged session ("Already studied? Log it") is saved and its
 * Journey Points given. It uses the timed session's path (the outbox in
 * studySessionStore: record and points in one write, kept until Firestore has
 * it), so the Journey Points build can move the award to the server here and
 * nowhere else.
 *
 * Saving is in two steps so Undo costs nothing: `holdLoggedSession` when the
 * student presses Log (the record waits in the outbox, so a reload still saves
 * it), `awardLoggedSession` when the sheet closes, `undoLoggedSession` if they
 * press Undo first. Points only ever go up, so nothing is taken back.
 */
import { dropQueuedStudySession, queueStudySession, recordStudySession } from './studySessionStore';
import type { StudySessionRecord } from '../studySessionData';

export interface LoggedSessionAward { record: StudySessionRecord; points: number }

export function holdLoggedSession(uid: string, award: LoggedSessionAward): void {
  queueStudySession(uid, award);
}

export function undoLoggedSession(uid: string, id: string): void {
  dropQueuedStudySession(uid, id);
}

/** Write the session and add its points. Resolves false if the write failed; it stays queued. */
export function awardLoggedSession(uid: string, award: LoggedSessionAward): Promise<boolean> {
  return recordStudySession(uid, award);
}
