/** Which subjects the live capture reads, and whether a comparison covered them. */

/** Every subject the live deck module serves: Leaving Cert, then Junior Cycle.
 * SUBJECTS alone leaves out every Junior Cycle deck. */
export function liveSubjects(deckModule) {
  const { SUBJECTS: senior, JUNIOR_SUBJECTS: junior } = deckModule;
  if (!Array.isArray(senior) || !senior.length) throw new Error('Live Leaving Cert subject list not found');
  if (!Array.isArray(junior) || !junior.length || junior.some(s => !s?.id?.startsWith('jc-'))) {
    throw new Error('Live Junior Cycle subject list not found');
  }
  return [...senior, ...junior];
}

/** A comparison that read no live Junior Cycle deck says nothing about them, so it must not pass.
 * One new deck that is not live yet is ordinary; a whole missing group means the capture skipped it. */
export function groupsNotCaptured(sourceDecks, liveDecks) {
  const isJunior = deck => deck.subjectId.startsWith('jc-');
  return [['Leaving Cert', deck => !isJunior(deck)], ['Junior Cycle', isJunior]]
    .filter(([, inGroup]) => sourceDecks.some(inGroup) && !liveDecks.some(inGroup))
    .map(([name]) => name);
}
