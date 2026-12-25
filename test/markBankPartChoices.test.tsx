import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import PartQuestionChoices from '../components/MarkBank/PartQuestionChoices';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { choicesAreBareLetters, isTableRow, partStarts, sourcesBeforeParts, splitPartChoices } from '../components/MarkBank/partChoices';
import { builtDecks, loadCards } from '../components/MarkBank/deck';
import { isJuniorDeck } from '../utils/markBankSubjectFamily.mjs';

// The printed page is never fetched here: the order on the card is what these tests read.
vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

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

  it('knows when the choices are only letters, so the table that names them can come first', () => {
    const letters = { part: 'a', options: ['A', 'B', 'C'] };
    expect(choicesAreBareLetters([letters, { ...letters, part: 'b' }])).toBe(true);
    expect(choicesAreBareLetters([letters, { part: 'b', options: ['Before', 'After'] }])).toBe(false);
    expect(choicesAreBareLetters([letters, { part: 'b', options: [] }])).toBe(false);
    expect(choicesAreBareLetters(parts)).toBe(false);
    expect(choicesAreBareLetters([])).toBe(false);
    expect(choicesAreBareLetters(undefined)).toBe(false);
  });

  it('a part with nothing to tick keeps its words and offers no options', () => {
    const drawn = '(a) Which position?\nPosition 1\nPosition 2\n(b) Which diagram below shows the Moon?\n(c) Which effect?\nOne\nTwo';
    const drawnParts = [{ part: 'a', options: ['Position 1', 'Position 2'] }, { part: 'b', options: [] }, { part: 'c', options: ['One', 'Two'] }];
    expect(splitPartChoices(drawn, drawnParts).flatMap(part => [part.text, ...part.options]).join('\n')).toBe(drawn);
    render(<PartQuestionChoices text={drawn} parts={drawnParts} renderText={value => <p>{value}</p>} />);
    expect(screen.getByText('(b) Which diagram below shows the Moon?')).toBeInTheDocument();
    expect(screen.queryByRole('group', { name: 'Part (b): select one answer' })).toBeNull();
    expect(screen.getAllByRole('group')).toHaveLength(2);
  });

  it("gives a sub-part its own options, with its letter's lead-in on the first sub-part", () => {
    const nested = '(a) (i) Which particle orbits?\nElectron\nProton\n(ii) Which particle has no charge?\nElectron\nNeutron\n(b) Element X reacts.\n(i) Which element is X?\nLithium\nNitrogen\n(ii) Name compound Y.';
    const nestedParts = [{ part: 'a-i', options: ['Electron', 'Proton'] }, { part: 'a-ii', options: ['Electron', 'Neutron'] },
      { part: 'b-i', options: ['Lithium', 'Nitrogen'] }, { part: 'b-ii', options: [] }];
    const split = splitPartChoices(nested, nestedParts);
    expect(split.map(part => part.text)).toEqual(['(a) (i) Which particle orbits?', '(ii) Which particle has no charge?',
      '(b) Element X reacts.\n(i) Which element is X?', '(ii) Name compound Y.']);
    expect(split.flatMap(part => [part.text, ...part.options]).join('\n')).toBe(nested);
    render(<PartQuestionChoices text={nested} parts={nestedParts} renderText={value => <p>{value}</p>} />);
    const second = screen.getByRole('group', { name: 'Part (a)(ii): select one answer' });
    fireEvent.click(within(second).getByRole('radio', { name: 'Neutron' }));
    expect(within(second).getByRole('radio', { name: 'Neutron' })).toBeChecked();
    expect(within(screen.getByRole('group', { name: 'Part (a)(i): select one answer' })).getByRole('radio', { name: 'Electron' })).not.toBeChecked();
    expect(screen.queryByRole('group', { name: 'Part (b)(ii): select one answer' })).toBeNull();
    expect(screen.getAllByRole('group')).toHaveLength(3);
  });

  it('gives each row of a printed tick table its own options, and names a picture row by its place', () => {
    const table = 'Target market is a group of customers.\nTrue\nFalse\nMarket research is buying on impulse.\nTrue\nFalse';
    const rows = [{ part: '1', options: ['True', 'False'] }, { part: '2', options: ['True', 'False'] }];
    const split = splitPartChoices(table, rows);
    expect(split.map(row => row.text)).toEqual(['Target market is a group of customers.', 'Market research is buying on impulse.']);
    expect(split.flatMap(row => [row.text, ...row.options]).join('\n')).toBe(table);
    render(<PartQuestionChoices text={table} parts={rows} renderText={value => <p>{value}</p>} />);
    fireEvent.click(within(screen.getByRole('group', { name: 'Row 2: select one answer' })).getByRole('radio', { name: 'False' }));
    expect(within(screen.getByRole('group', { name: 'Row 2: select one answer' })).getByRole('radio', { name: 'False' })).toBeChecked();
    expect(within(screen.getByRole('group', { name: 'Row 1: select one answer' })).getByRole('radio', { name: 'False' })).not.toBeChecked();
    cleanup();
    const logos = 'Social\nCultural\nSocial\nCultural';
    const logoRows = [{ part: '1', options: ['Social', 'Cultural'] }, { part: '2', options: ['Social', 'Cultural'] }];
    expect(splitPartChoices(logos, logoRows).map(row => row.text)).toEqual(['', '']);
    render(<PartQuestionChoices text={logos} parts={logoRows} renderText={value => <p>{value}</p>} />);
    expect(screen.getByText('Row 1')).toBeInTheDocument();
    expect(screen.getAllByRole('group')).toHaveLength(2);
  });

  it('starts a card that holds only later sub-parts at its own "(iii)" line: no "(a)" line is printed', () => {
    const later = '(iii) Which mechanism is shown?\nCam\nCrank\n(iv) Name one use of it.';
    const laterParts = [{ part: 'a-iii', options: ['Cam', 'Crank'] }, { part: 'a-iv', options: [] }];
    expect(partStarts(later.split('\n'), ['a-iii', 'a-iv'])).toEqual([0, 3]);
    const split = splitPartChoices(later, laterParts);
    expect(split.map(part => part.text)).toEqual(['(iii) Which mechanism is shown?', '(iv) Name one use of it.']);
    expect(split.flatMap(part => [part.text, ...part.options]).join('\n')).toBe(later);
    // Only the card's first part may open inside a letter: a later letter with no line of its own is still a fault.
    expect(partStarts(['(a) (i) One?', '(ii) Two?', '(i) Three?'], ['a-i', 'a-ii', 'b-i'])).toEqual([0, 1, -1]);
  });

  it('finds where every lettered part starts, on every junior card', async () => {
    let seen = 0;
    for (const { subjectId, level } of builtDecks().filter(deck => isJuniorDeck(deck.subjectId))) {
      for (const card of await loadCards(subjectId, level)) {
        if (!card.partChoices || card.partChoices.every(({ part }) => isTableRow(part))) continue;
        seen += 1;
        const starts = partStarts(card.questionText.split('\n'), card.partChoices.map(({ part }) => part));
        expect(starts[0], card.id).toBe(0);
        expect(starts.every((at, index) => index === 0 || at > starts[index - 1]), card.id).toBe(true);
      }
    }
    expect(seen).toBeGreaterThan(0);
  });

  it('every card that carries part choices prints exactly those lines', async () => {
    for (const { subjectId, level } of builtDecks().filter(deck => isJuniorDeck(deck.subjectId))) {
      for (const card of await loadCards(subjectId, level)) {
        if (!card.partChoices) continue;
        // A picture row (Business Studies' logos) prints no words of its own: its text is empty.
        expect(splitPartChoices(card.questionText, card.partChoices).flatMap(part => [part.text, ...part.options]).filter(Boolean).join('\n'), card.id).toBe(card.questionText);
      }
    }
  });
});

/** Alex, 23 December 2026: "picture first". On a phone a student scrolled past 36 tick buttons before reaching the
 *  numbered picture they were about (Engineering 2022 Q3(e)(i)). */
describe('what the ticks are about comes before the ticks', () => {
  const rows = [{ part: '1', options: ['True', 'False'] }, { part: '2', options: ['True', 'False'] }];
  const lettered = [{ part: 'a', options: ['Before', 'After'] }, { part: 'b', options: [] }];

  it('puts everything drawn on the card ahead of a printed tick table', () => {
    expect(sourcesBeforeParts(rows, 'Tick true or false.', 1)).toBe(1);
    expect(sourcesBeforeParts(rows, 'Tick true or false.', 2)).toBe(2);
  });

  it('puts only the first picture ahead of lettered parts: a later one belongs to a later part', () => {
    expect(sourcesBeforeParts(lettered, 'The diagram below shows a circuit.', 1)).toBe(1);
    expect(sourcesBeforeParts(lettered, 'The diagram below shows a circuit.', 3)).toBe(1);
  });

  it('always puts the table that names bare letters first', () => {
    const letters = [{ part: '1', options: ['A', 'B', 'C'] }, { part: '2', options: ['A', 'B', 'C'] }];
    expect(sourcesBeforeParts(letters, undefined, 2)).toBe(2);
  });

  it('keeps the words first on a card with no opening words, and on one with nothing to tick', () => {
    expect(sourcesBeforeParts(lettered, undefined, 1)).toBe(0);
    expect(sourcesBeforeParts(lettered, '  ', 1)).toBe(0);
    expect(sourcesBeforeParts([{ part: 'a', options: [] }, { part: 'b', options: [] }], 'The graph below shows it.', 2)).toBe(0);
    expect(sourcesBeforeParts(undefined, 'Opening words.', 1)).toBe(0);
    expect(sourcesBeforeParts(rows, 'Opening words.', 0)).toBe(0);
  });

  const follows = (earlier: Element, later: Element) => Boolean(earlier.compareDocumentPosition(later) & Node.DOCUMENT_POSITION_FOLLOWING);
  async function drawCard(subjectId: string, id: string) {
    const card = (await loadCards(subjectId, 'common')).find(one => one.id === id)!;
    expect(card, id).toBeTruthy();
    render(<SessionScreen cards={[card]} subjectLabel="Junior Cycle" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    // The card screen is drawn over the page, straight under the body.
    return {
      pictures: [...document.body.querySelectorAll('section.mb-printed-source')],
      parts: [...document.body.querySelectorAll('.mb-part-choices')],
    };
  }

  it('Engineering 2022 Q3(e)(i): the words, then the numbered picture, then the 36 tick buttons', async () => {
    const { pictures, parts } = await drawCard('jc-engineering', 'jc-engineering-2022-cl-q3-e-i');
    expect(pictures).toHaveLength(1);
    expect(parts).toHaveLength(6);
    expect(follows(screen.getByText(/Match the number to the correct electronic component/), pictures[0])).toBe(true);
    expect(follows(pictures[0], parts[0])).toBe(true);
  });

  it('Science 2026 Q13: the diagram the opening words introduce comes first, part (d)\'s diagrams stay under the parts', async () => {
    const { pictures, parts } = await drawCard('jc-science', 'jc-science-2026-cl-q13-a-b-c-d');
    expect(pictures).toHaveLength(2);
    expect(follows(pictures[0], parts[0])).toBe(true);
    expect(follows(parts[parts.length - 1], pictures[1])).toBe(true);
  });

  it('Engineering 2025 Q2(e)(i)(ii) has no opening words: its own words stay first', async () => {
    const { pictures, parts } = await drawCard('jc-engineering', 'jc-engineering-2025-cl-q2-e-i-ii');
    expect(pictures).toHaveLength(1);
    expect(follows(parts[parts.length - 1], pictures[0])).toBe(true);
  });
});

describe('a listening card with tick-box parts', () => {
  it('draws the printed choices as buttons under the recording, not as lines of text', async () => {
    // The card is a real listening card with a two-part question put on it, so the test needs no particular deck.
    const listening = (await loadCards('jc-irish', 'ordinary')).find(one => one.audioMaterial && !one.questionChoices)!;
    const card = { ...listening, stem: 'Answer the questions.', questionText: '(b) (i) When?\n(ii) How much?\n€95\n€159',
      partChoices: [{ part: 'b-i', options: [] }, { part: 'b-ii', options: ['€95', '€159'] }] } as typeof listening;
    render(<SessionScreen cards={[card]} subjectLabel="Irish" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.getByRole('group', { name: 'Part (b)(ii): select one answer' })).toBeTruthy();
    expect(screen.getAllByRole('radio')).toHaveLength(2);
    expect(document.querySelector('audio')).not.toBeNull();
  });
});
