import { beforeAll, expect, it } from 'vitest';
import { builtDecks, deckSize, levelsFor, loadCards } from '../components/MarkBank/deck';
import { isShownDeck } from '../components/MarkBank/juniorRelease';
import { askRecord, atlasLinkForCard, loadAtlasModel, modelHeadingGroups } from '../components/PaperTrail/atlasModel';
import { markBankCurriculumMenu, menuTopicIds } from '../components/MarkBank/curriculumMenu';
import { LISTENING_SUBJECT_IDS, listeningSittings } from '../components/ListeningStudio/model';

beforeAll(() => loadAtlasModel('japanese'));

it('Japanese shares its topic headings while retaining separate Higher and Ordinary question decks', async () => {
  expect(levelsFor('japanese')).toEqual(['higher', 'ordinary']);
  expect(deckSize('japanese', 'common')).toBe(0);
  for (const level of ['higher', 'ordinary'] as const) {
    const cards = (await loadCards('japanese', level)).filter(card => !card.audioMaterial);
    const menu = markBankCurriculumMenu('japanese', level, '2027-06-09', cards);
    expect(menu.model).toBe(true);
    expect(menu.strands.flatMap(group => group.topics).map(topic => topic.title)).toEqual(expect.arrayContaining([
      'Reading Comprehension', 'Written Production', 'Learning about language from target language material', 'Exploring meaning',
    ]));
    expect(menu.strands.some(group => /Common Level/.test(group.title + group.label))).toBe(false);
    expect(cards.every(card => card.level === level)).toBe(true);
  }
  expect(modelHeadingGroups('lcvp', 'common').length).toBeGreaterThan(0);
  expect(levelsFor('lcvp')).toEqual(['common']);
});

it('every shipped card has a route through its actual Mark Bank menu or Listening Studio', async () => {
  const missing: string[] = [];
  const fallback: string[] = [];
  for (const { subjectId, level } of builtDecks()) {
    const cards = await loadCards(subjectId, level);
    await loadAtlasModel(subjectId);
    const written = cards.filter(card => !card.audioMaterial);
    const menu = markBankCurriculumMenu(subjectId, level, '2027-06-09', written);
    // A Junior Cycle deck is served once its subject is released, and must be on the single model by then; until
    // then (juniorRelease.ts) its cards are still routed below but it may read its curriculum list.
    if (!menu.model && isShownDeck(subjectId)) fallback.push(`${subjectId}/${level}`);
    const topics = new Set(menu.strands.flatMap(group => group.topics.map(topic => topic.id)));
    for (const card of written) {
      if (!menuTopicIds(card, menu).some(id => topics.has(id))) missing.push(`${subjectId}/${level}: ${card.id}`);
      const ask = askRecord(card.id);
      if (ask?.fileid && ask.n && ask.topics.length) {
        const link = atlasLinkForCard(card.id);
        const params = new URL(link!.href, 'https://app.example').searchParams;
        if (params.get('fileid') !== ask.fileid || params.get('q') !== ask.n) missing.push(`Atlas booklet: ${card.id}`);
      }
    }
    const audio = cards.filter(card => card.audioMaterial);
    const studioIds = new Set(listeningSittings(cards).flatMap(sitting => sitting.sections.flatMap(section => section.cards.map(card => card.id))));
    for (const card of audio) {
      if (!(LISTENING_SUBJECT_IDS as readonly string[]).includes(subjectId) || !studioIds.has(card.id)) {
        missing.push(`Listening Studio ${subjectId}/${level}: ${card.id}`);
      }
    }
  }
  expect(fallback, 'a served subject silently fell back to a different topic list').toEqual([]);
  expect(missing, 'published questions absent from the student-facing routes').toEqual([]);
}, 180000);
