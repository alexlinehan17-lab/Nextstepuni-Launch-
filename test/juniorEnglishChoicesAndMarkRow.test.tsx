import { cleanup, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { textBeforeChoices } from '../components/MarkBank/SessionScreen';
import FrenchRubricPanel from '../components/MarkBank/FrenchRubricPanel';
import { CARDS as JC_ENGLISH_ORDINARY } from '../components/MarkBank/cards/jc-english/ordinary';
import { CARDS as JC_IRISH_HIGHER } from '../components/MarkBank/cards/jc-irish/higher';
import { CARDS as JC_IRISH_ORDINARY } from '../components/MarkBank/cards/jc-irish/ordinary';
import { FRENCH_READING_CARDS } from '../components/MarkBank/cards/french/reading';
import type { FrenchCriterion, FrenchRubric, SecRubricCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

type Grid = SecRubricCard & { rubric: FrenchRubric };
const session = (card: SecRubricCard | (typeof JC_ENGLISH_ORDINARY)[number]) =>
  render(<SessionScreen cards={[card]} subjectLabel="English" onGrade={vi.fn()} onExit={vi.fn()} onFinish={vi.fn()} />);

describe('tick-box options on Junior Cycle English cards', () => {
  it('keeps every line printed before the options and draws the options as choices', () => {
    const card = JC_ENGLISH_ORDINARY.find(c => c.id === 'jc-english-2026-ol-q7-a')!;
    const options = card.questionChoices!;
    expect(options).toEqual(['simile', 'end rhyme', 'sibilance']);
    expect(textBeforeChoices(card.questionText, options))
      .toBe('‘To lay a carpet, rich and rare,\nBeneath the trees without a care’');
    session(card);
    expect(screen.getByText(/To lay a carpet, rich and rare/)).toBeInTheDocument();
    expect(screen.getByText(/Beneath the trees without a care/)).toBeInTheDocument();
    const choices = screen.getByRole('group', { name: 'Select one answer' });
    expect(within(choices).getAllByRole('radio')).toHaveLength(3);
    // Each option is printed once, as a choice, never run on from the question.
    for (const option of options) expect(screen.getAllByText(option)).toHaveLength(1);
  });

  it('leaves a text with no trailing option lines whole', () => {
    expect(textBeforeChoices('Is this true?\nTrue\nFalse', ['True', 'False'])).toBe('Is this true?');
    expect(textBeforeChoices('One line only', ['True', 'False'])).toBe('One line only');
  });
});

describe('tick-box options on Junior Cycle Irish cards', () => {
  const ticks = [...JC_IRISH_HIGHER, ...JC_IRISH_ORDINARY].filter(card => card.questionChoices && !card.questionChoicesPick);

  it('draws the options of every tick question as choices, each printed once', () => {
    expect(ticks.length).toBeGreaterThanOrEqual(27);
    for (const card of ticks) {
      const options = card.questionChoices!;
      const asked = textBeforeChoices(card.questionText, options).split('\n');
      expect(card.questionText.split('\n').length - asked.length, card.id).toBe(options.length);
      session(card);
      const choices = screen.getByRole('group', { name: 'Select one answer' });
      expect(within(choices).getAllByRole('radio'), card.id).toHaveLength(options.length);
      for (const option of options) expect(within(choices).getAllByText(option), card.id).toHaveLength(1);
      for (const option of options) expect(asked, card.id).not.toContain(option);
      cleanup();
    }
  });
});

describe('Leaving Cert French choice cards draw exactly as before', () => {
  it('shows the first line of the question, then the options', () => {
    const card = FRENCH_READING_CARDS.find(c => c.id === 'fr-2026-hl-reading-a1-q4-b')!;
    const options = card.questionChoices!;
    expect(card.questionText.split('\n').length).toBeGreaterThan(1);
    session(card);
    expect(screen.getByText(card.questionText.split('\n')[0])).toBeInTheDocument();
    const choices = screen.getByRole('group', { name: 'Select one answer' });
    expect(within(choices).getAllByRole('radio')).toHaveLength(options.length);
    for (const option of options) expect(screen.getAllByText(option)).toHaveLength(1);
  });
});

describe('the mark row of a marking grid', () => {
  const criterion = (label: string, maxMarks: number): FrenchCriterion =>
    ({ id: label, label, maxMarks, permittedMarks: Array.from({ length: maxMarks + 1 }, (_, i) => i), guidance: [] });
  const grid = (criteria: FrenchCriterion[]): Grid => ({ id: 'synthetic-grid', subjectId: 'music',
    totalMarks: criteria.reduce((n, c) => n + c.maxMarks, 0),
    rubric: { system: 'french', taskRequirements: [], criteria, markingGuideNote: '' } } as unknown as Grid);

  it('reads "Your mark" when the label is a whole sentence, and names the marks by the sentence alone', () => {
    const sentence = 'Mark Ex 5 marks in line with the table below.';
    render(<FrenchRubricPanel card={grid([criterion('Content', 6), criterion(sentence, 5)])} scores={{}} onScore={() => undefined} />);
    expect(screen.getByText('Your mark')).toBeInTheDocument();
    expect(screen.queryByText(`${sentence} mark`)).not.toBeInTheDocument();
    expect(screen.getByRole('group', { name: sentence })).toBeInTheDocument();
    // A short label keeps its row exactly as before.
    expect(screen.getByText('Content mark')).toBeInTheDocument();
    expect(screen.getByRole('group', { name: 'Content mark' })).toBeInTheDocument();
  });

  it('reads "Your mark" when the scheme leaves the full stop off', () => {
    const sentence = 'Mark by impression Ex 16 marks';
    render(<FrenchRubricPanel card={grid([criterion(sentence, 16)])} scores={{}} onScore={() => undefined} />);
    expect(screen.getByText('Your mark')).toBeInTheDocument();
    expect(screen.queryByText(`${sentence} mark`)).not.toBeInTheDocument();
  });

  it.each(['Mark', 'Mark by impression Ex 10', 'Mark by impression Ex 10 x 3', 'P3 Qu’est-ce que tu aimes manger ?'])('never doubles the word: "%s" reads "Your mark"', label => {
    render(<FrenchRubricPanel card={grid([criterion(label, 10)])} scores={{}} onScore={() => undefined} />);
    expect(screen.getByText('Your mark')).toBeInTheDocument();
    expect(screen.queryByText(`${label} mark`)).not.toBeInTheDocument();
    expect(screen.getByRole('group', { name: label })).toBeInTheDocument();
  });

  it('reads "Your mark" on both scene grids of the joined 2026 Ordinary Q2 card', () => {
    const card = JC_ENGLISH_ORDINARY.find(c => c.id === 'jc-english-2026-ol-q2')! as Grid;
    expect(card.totalMarks).toBe(20);
    expect(card.rubric.criteria.map(c => c.maxMarks)).toEqual([2, 9, 9]);
    render(<FrenchRubricPanel card={card} scores={{}} onScore={() => undefined} />);
    expect(screen.getAllByText('Your mark')).toHaveLength(2);
    expect(screen.getByText('Name of film mark')).toBeInTheDocument();
    expect(screen.getAllByRole('group', { name: 'Mark each scene by impression Ex 9 marks.' })).toHaveLength(2);
  });
});
