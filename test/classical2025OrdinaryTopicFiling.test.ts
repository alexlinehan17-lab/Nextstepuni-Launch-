import { expect, it } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { libraryCardsForTopic } from '../components/MarkBank/libraryGroups';

it('keeps the printed broad essay choices reachable from every relevant canonical library heading', () => {
  const entertainment = CARDS.find(card => card.id === 'clas-2025-ol-q12')!;
  const religion = CARDS.find(card => card.id === 'clas-2025-ol-q13')!;
  for (const id of ['classical-studies-1-0', 'classical-studies-1-3']) {
    expect(libraryCardsForTopic(id, [entertainment]).map(card => card.id)).toEqual([entertainment.id]);
  }
  for (const id of ['classical-studies-3-0', 'classical-studies-0-0', 'classical-studies-1-0', 'classical-studies-1-3', 'classical-studies-2-0', 'classical-studies-3-1', 'classical-studies-3-2', 'classical-studies-3-3']) {
    expect(libraryCardsForTopic(id, [religion]).map(card => card.id)).toEqual([religion.id]);
  }
  expect(libraryCardsForTopic('classical-studies-3-3', [entertainment])).toEqual([]);
  expect(libraryCardsForTopic('classical-studies-1-3', [entertainment, religion])).toHaveLength(2);
});
