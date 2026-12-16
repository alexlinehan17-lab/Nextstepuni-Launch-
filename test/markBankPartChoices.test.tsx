import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import PartQuestionChoices from '../components/MarkBank/PartQuestionChoices';
import { splitPartChoices } from '../components/MarkBank/partChoices';
import { builtDecks, loadCards } from '../components/MarkBank/deck';
import { isJuniorDeck } from '../utils/markBankSubjectFamily.mjs';

afterEach(cleanup);
const text = '(a) When was it?\nBefore\nAfter\n(b) During the trip, Bear,\nfell\ngot lost\n(c) What does it mean?\nBefore\nAfter';
const parts = [{ part: 'a', options: ['Before', 'After'] }, { part: 'b', options: ['fell', 'got lost'] }, { part: 'c', options: ['Before', 'After'] }];

describe('tick-box parts that share one mark', () => {
  it('gives each part its own words and its own options, and loses no line', () => {
    const split = splitPartChoices(text, parts);
    expect(split.map(part => part.text)).toEqual(['(a) When was it?', '(b) During the trip, Bear,', '(c) What does it mean?']);
    expect(split.flatMap(part => [part.text, ...part.options]).join('\n')).toBe(text);
  });

  it('keeps each part\'s tick to itself', () => {
    render(<PartQuestionChoices text={text} parts={parts} renderText={value => <p>{value}</p>} />);
    const first = screen.getByRole('group', { name: 'Part (a): select one answer' });
    const third = screen.getByRole('group', { name: 'Part (c): select one answer' });
    fireEvent.click(within(first).getByRole('radio', { name: 'After' }));
    fireEvent.click(within(third).getByRole('radio', { name: 'Before' }));
    expect(within(first).getByRole('radio', { name: 'After' })).toBeChecked();
    expect(within(third).getByRole('radio', { name: 'Before' })).toBeChecked();
    expect(within(first).getByRole('radio', { name: 'Before' })).not.toBeChecked();
  });

  it('every card that carries part choices prints exactly those lines', async () => {
    for (const { subjectId, level } of builtDecks().filter(deck => isJuniorDeck(deck.subjectId))) {
      for (const card of await loadCards(subjectId, level)) {
        if (!card.partChoices) continue;
        expect(splitPartChoices(card.questionText, card.partChoices).flatMap(part => [part.text, ...part.options]).join('\n'), card.id).toBe(card.questionText);
      }
    }
  });
});
