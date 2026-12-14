/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * "Add an exam result" on My Progress opens Points Passport at the form where the grades go in, not at the
 * tool's first screen (Alex, 2 Dec 2026: "That button does not currently bring students to a page also where
 * they can add their mock grades."). The ask is held here for the moment between the press and Points Passport
 * mounting: read on mount (a pure read, so a double mount in development reads the same thing), then cleared.
 */
let asked = false;

/** My Progress: the student pressed "Add an exam result". */
export const askToRecordExam = (): void => { asked = true; };
/** Points Passport, as it mounts: was it opened to record an exam? */
export const recordExamAsked = (): boolean => asked;
/** Points Passport, once mounted: the ask has been taken. */
export const clearRecordExamAsk = (): void => { asked = false; };
