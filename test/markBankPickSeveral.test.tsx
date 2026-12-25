/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A question whose paper lets the student tick more than one box, and proof that every one-pick set is drawn as before.
 */
import { useId, useState } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import FrenchQuestionChoices from '../components/MarkBank/FrenchQuestionChoices';
import SessionScreen from '../components/MarkBank/SessionScreen';
import StudioSitting from '../components/ListeningStudio/StudioSitting';
import { listeningSittings, type ListeningCard } from '../components/ListeningStudio/model';
import { builtDecks, loadCards } from '../components/MarkBank/deck';

vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
beforeEach(() => {
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockImplementation(() => Promise.resolve());
  vi.spyOn(HTMLMediaElement.prototype, 'pause').mockImplementation(() => {});
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

/** The one-pick set as it stood on 24 December 2026, before a set could take several. */
function Before({ options, legend = 'Select one answer', compact = false }: { options: string[]; legend?: string; compact?: boolean }) {
  const group = useId();
  const [selected, setSelected] = useState<number | null>(null);
  return <fieldset className={compact ? 'mb-french-choices mb-french-choices--compact' : 'mb-french-choices'}>
    <legend>{legend}</legend>
    {options.map((option, index) => <label key={option} className="mb-french-choice" data-selected={selected === index}>
      <input type="radio" name={group} value={index} checked={selected === index} onChange={() => setSelected(index)} />
      <span>{option}</span>
    </label>)}
  </fieldset>;
}
// React names a group by where it stands in the tree; the name itself is not drawn.
const drawn = (html: string) => html.replace(/ name="[^"]*"/g, ' name=""');

describe('a question that takes several ticks', () => {
  const options = ['Madraí', 'Capaill', 'Éin', 'Caoirigh'];
  const box = (name: string) => screen.getByRole('checkbox', { name });

  it('takes the number the paper asks for, and a second press takes a pick off', () => {
    render(<FrenchQuestionChoices options={options} pick={2} />);
    expect(screen.getByRole('group', { name: 'Select two answers' })).toBeInTheDocument();
    fireEvent.click(box('Madraí'));
    fireEvent.click(box('Capaill'));
    expect(box('Madraí')).toBeChecked();
    expect(box('Capaill')).toBeChecked();
    expect(box('Éin')).toBeDisabled();
    fireEvent.click(box('Capaill'));
    expect(box('Capaill')).not.toBeChecked();
    fireEvent.click(box('Éin'));
    expect(options.map(name => (box(name) as HTMLInputElement).checked)).toEqual([true, false, true, false]);
  });

  it('gives no number away where the paper does not say how many', () => {
    render(<FrenchQuestionChoices options={options} pick={4} />);
    expect(screen.getByRole('group', { name: 'Select one or more answers' })).toBeInTheDocument();
    for (const name of options) fireEvent.click(box(name));
    for (const name of options) expect(box(name)).toBeChecked();
  });

  it('Irish 2024 Ordinary Question 1(b): two boxes in Mark Bank and in Listening Studio, five marks for each right one', async () => {
    const deck = await loadCards('jc-irish', 'ordinary');
    const card = deck.find(one => one.id === 'jc-irish-2024-ol-q1-b')!;
    expect(card.totalMarks).toBe(10);
    expect(card.kind === 'question' && card.rows.map(row => row.marks)).toEqual([5, 5]);
    render(<SessionScreen cards={[card]} subjectLabel="Irish" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    const set = screen.getByRole('group', { name: 'Select two answers' });
    expect(within(set).getAllByRole('checkbox')).toHaveLength(4);
    for (const name of options) expect(screen.getAllByText(name)).toHaveLength(1);
    cleanup();
    const paper = listeningSittings(deck as ListeningCard[]).find(one => one.year === 2024)!;
    const section = paper.sections.find(one => one.cards.some(part => part.id === card.id))!;
    render(<StudioSitting subjectLabel="Irish" sittingLabel={paper.title} section={section} onGrade={vi.fn()} onClose={vi.fn()} />);
    const press = (name: string) => fireEvent.click(screen.getByRole('checkbox', { name }));
    press('Éin'); press('Capaill'); press('Capaill'); press('Madraí');
    expect(box('Madraí')).toHaveAttribute('aria-checked', 'true');
    expect(box('Éin')).toHaveAttribute('aria-checked', 'true');
    expect(box('Capaill')).toBeDisabled();
  });
});

describe('every card that takes several ticks', () => {
  it('shows its boxes on the card screen, also where a picture prints the question', async () => {
    let seen = 0;
    for (const { subjectId, level } of builtDecks()) {
      for (const card of await loadCards(subjectId, level)) {
        if (!card.questionChoicesPick) continue;
        seen += 1;
        render(<SessionScreen cards={[card]} subjectLabel={subjectId} onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
        const boxes = screen.getAllByRole('checkbox').map(box => box.closest('label')!.textContent);
        expect(boxes, card.id).toEqual(card.questionChoices);
        cleanup();
      }
    }
    expect(seen).toBeGreaterThanOrEqual(17);
  }, 120_000);
});

describe('every other card with printed choices', () => {
  it('draws each one-pick set exactly as before', async () => {
    let sets = 0;
    const several: string[] = [];
    for (const { subjectId, level } of builtDecks()) {
      for (const card of await loadCards(subjectId, level)) {
        if (card.questionChoicesPick) { several.push(card.id); continue; }
        const all = [...(card.questionChoices ? [card.questionChoices] : []), ...(card.partChoices ?? []).map(part => part.options)].filter(one => one.length);
        for (const options of all) {
          sets += 1;
          for (const compact of [false, true]) {
            const now = drawn(renderToStaticMarkup(<FrenchQuestionChoices options={options} compact={compact} />));
            if (now !== drawn(renderToStaticMarkup(<Before options={options} compact={compact} />))) throw new Error(`${card.id} is drawn differently`);
          }
        }
      }
    }
    expect(sets).toBeGreaterThan(1500);
    // Every card that takes more than one tick today: all of them listening questions.
    expect([...new Set(several)].sort()).toEqual([
      'jc-irish-2024-ol-q1-b',
      'jc-italian-2023-cl-q7-b',
      'jc-italian-2024-cl-q4-b',
      'jc-italian-2024-cl-q6-ci',
      'mus-2014-ol-l-q5-x2-i',
      'mus-2017-hl-l-q6-x1-iv',
      'mus-2018-ol-l-q3-i',
      'mus-2018-ol-l-q5-x2-ii',
      'mus-2018-ol-l-q6-x1-ii',
      'mus-2019-hl-l-q6-h',
      'mus-2021-hl-l-q1-a-i',
      'mus-2023-hl-l-q5-a-b',
      'mus-2026-ol-l-q4-e',
      'por-2024-ol-la-4',
      'por-2026-ol-lc-3',
      'por-2026-ol-ld-5',
      'por-2026-ol-le-2',
    ]);
  }, 120_000);
});
