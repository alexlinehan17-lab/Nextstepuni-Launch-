/** Which subjects the live capture reads, and whether a comparison covered them. */

/** Every subject the live deck module serves: Leaving Cert, Junior Cycle, then Applied.
 * SUBJECTS alone leaves out every Junior Cycle deck. */
export function liveSubjects(deckModule) {
  const { SUBJECTS: senior, JUNIOR_SUBJECTS: junior } = deckModule;
  if (!Array.isArray(senior) || !senior.length) throw new Error('Live Leaving Cert subject list not found');
  if (!Array.isArray(junior) || !junior.length || junior.some(s => !s?.id?.startsWith('jc-'))) {
    throw new Error('Live Junior Cycle subject list not found');
  }
  // Established subjects that LCA students can also take are already
  // counted above. A course awaiting its first deck remains paper-only.
  const applied = deckModule.markBankSubjectsForCycle?.('lca') ?? [];
  return [...senior, ...junior, ...applied.filter(s => s.id.startsWith('lca-'))];
}

/** A comparison that read no live Junior Cycle deck says nothing about them, so it must not pass.
 * One new deck that is not live yet is ordinary; a whole missing group means the capture skipped it. */
export function groupsNotCaptured(sourceDecks, liveDecks, subjectsWithoutDecks = []) {
  // Before the first Applied release the live catalogue has these courses
  // with no advertised decks. Only a positive sighting of the paper-only
  // entry in that catalogue can account for a missing practice deck.
  const paperOnly = new Set(subjectsWithoutDecks.map(s => s.id));
  const isJunior = deck => deck.subjectId.startsWith('jc-');
  const isApplied = deck => deck.subjectId.startsWith('lca-');
  return [['Leaving Cert', deck => !isJunior(deck) && !isApplied(deck)],
    ['Junior Cycle', isJunior], ['Leaving Certificate Applied', deck => isApplied(deck) && !paperOnly.has(deck.subjectId)]]
    .filter(([, inGroup]) => sourceDecks.some(inGroup) && !liveDecks.some(inGroup))
    .map(([name]) => name);
}
