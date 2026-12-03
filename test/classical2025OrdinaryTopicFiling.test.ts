import { expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { libraryCardsForTopic } from '../components/MarkBank/libraryGroups';

it('files the independently reviewed whole tasks by their assessed demand while retaining open evidence choices', () => {
  const entertainment = CARDS.find(card => card.id === 'clas-2025-ol-q12')!;
  const religion = CARDS.find(card => card.id === 'clas-2025-ol-q13')!;
  for (const id of ['classical-studies-1-0', 'classical-studies-1-3']) {
    expect(libraryCardsForTopic(id, [entertainment]).map(card => card.id)).toEqual([entertainment.id]);
  }
  expect(libraryCardsForTopic('classical-studies-3-0', [religion]).map(card => card.id)).toEqual([religion.id]);
  expect(religion.questionText?.replace(/\s+/g, ' ')).toContain('examples from any Strand(s) on your course');
  expect(religion.additionalTopicIds).toBeUndefined();
  expect(libraryCardsForTopic('classical-studies-3-3', [entertainment])).toEqual([]);
  expect(libraryCardsForTopic('classical-studies-1-3', [entertainment, religion])).toEqual([entertainment]);
});
