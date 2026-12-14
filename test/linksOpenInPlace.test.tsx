/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Links between tools open in place (Alex, 29 Nov 2026): a Mark Bank card's "Open original paper" and
 * "In the Topic Atlas", and a Topic Atlas question's "Practise these parts in the Mark Bank". Inside the
 * Launchpad they no longer open a new tab; the tool they name reads the link as it reads one the app was
 * opened with, once per link; and the practice run the card's link left stays exactly as it was (out of
 * sight, not unmounted) until Back returns to it.
 */
import React from 'react';
import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { OpenInPlaceContext, inPlaceLinkProps } from '../components/launchpad/openInPlace';
import { __resetInPlaceLinkForTest, getLinkParam, holdLinkInPlace, linkOpenedInPlace } from '../utils/inPlaceLink';
import { __resetMarkBankDeepLinkForTest, consumeInitialPracticeLink } from '../components/MarkBank/markBankDeepLink';
import { __resetVaultDeepLinkForTest, consumeInitialVaultLocation, initialVaultFocus } from '../components/PaperTrail/vaultDeepLink';
import { taggedSubjects, topicsForSubject } from '../components/PaperTrail/topics';
import { OverScreen } from '../components/ui/OverScreen';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { loadCards } from '../components/MarkBank/deck';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import type { SecCard } from '../types/markBank';

afterEach(cleanup);
beforeEach(() => { __resetInPlaceLinkForTest(); __resetMarkBankDeepLinkForTest(); __resetVaultDeepLinkForTest(); });

describe('an in-app link', () => {
  it('opens in place when the Launchpad gives an opener, and keeps its new tab when nothing does', () => {
    const open = vi.fn();
    const href = '/?view=innovation-zone&tool=paper-trail&subject=biology&year=2024&level=higher&lang=ev&paper=LC032ALP000EV.pdf';
    const { rerender } = render(<a {...inPlaceLinkProps(href, open)}>Open original paper</a>);
    const link = screen.getByRole('link', { name: 'Open original paper' });
    expect(link).not.toHaveAttribute('target');
    expect(link).toHaveAttribute('href', href);
    fireEvent.click(link);
    expect(open).toHaveBeenCalledWith(href);
    // A new tab asked for with a modifier key is left to the browser.
    fireEvent.click(link, { metaKey: true });
    expect(open).toHaveBeenCalledTimes(1);
    rerender(<a {...inPlaceLinkProps(href, null)}>Open original paper</a>);
    expect(screen.getByRole('link', { name: 'Open original paper' })).toHaveAttribute('target', '_blank');
  });

  it('is read by the tool it names, as a link the app was opened with, once per link', () => {
    expect(linkOpenedInPlace()).toBe(false);
    expect(holdLinkInPlace('/?view=innovation-zone&tool=mark-bank&mbsubject=biology&mblevel=higher&cards=a,b')).toBe('mark-bank');
    expect(linkOpenedInPlace()).toBe(true);
    expect(consumeInitialPracticeLink()).toEqual({ subjectId: 'biology', level: 'higher', ids: ['a', 'b'] });
    expect(consumeInitialPracticeLink()).toBeNull();
    // The same link pressed again is a new link.
    holdLinkInPlace('/?view=innovation-zone&tool=mark-bank&mbsubject=biology&mblevel=higher&cards=a,b');
    expect(consumeInitialPracticeLink()?.ids).toEqual(['a', 'b']);

    const sid = taggedSubjects()[0];
    const tid = topicsForSubject(sid)[0].subtopicId;
    expect(holdLinkInPlace(`/?view=innovation-zone&tool=paper-trail&subject=${sid}&topic=${tid}&year=2024&level=higher&q=3`)).toBe('paper-trail');
    expect(getLinkParam('mbsubject')).toBeNull();
    expect(consumeInitialVaultLocation()).toEqual({ subjectId: sid, subtopicId: tid });
    expect(initialVaultFocus()).toEqual({ year: 2024, level: 'higher', n: '3' });
    expect(consumeInitialVaultLocation()).toBeNull();
    // Anything that is not a Launchpad tool's link is not held.
    expect(holdLinkInPlace('https://example.com/elsewhere')).toBeNull();
  });
});

describe('a screen a link left', () => {
  const Counter = () => {
    const [n, setN] = React.useState(0);
    return <button type="button" onClick={() => setN(v => v + 1)}>Pressed {n}</button>;
  };

  it('stays mounted, hidden and inert, keeps what was in it, and hears no Escape while away', () => {
    const onEscape = vi.fn();
    const { rerender } = render(<OverScreen label="Practice: Biology" onEscape={onEscape}><Counter /></OverScreen>);
    fireEvent.click(screen.getByRole('button', { name: 'Pressed 0' }));
    fireEvent.click(screen.getByRole('button', { name: 'Pressed 1' }));
    rerender(<OverScreen label="Practice: Biology" onEscape={onEscape} away><Counter /></OverScreen>);
    const over = document.querySelector('.ui-over') as HTMLElement;
    expect(over).toHaveAttribute('hidden');
    expect(over).toHaveAttribute('inert');
    expect(over).not.toHaveAttribute('aria-modal');
    fireEvent.keyDown(window, { key: 'Escape' });
    expect(onEscape).not.toHaveBeenCalled();
    rerender(<OverScreen label="Practice: Biology" onEscape={onEscape}><Counter /></OverScreen>);
    expect(over).not.toHaveAttribute('hidden');
    expect(screen.getByRole('button', { name: 'Pressed 2' })).toBeInTheDocument();
    fireEvent.keyDown(window, { key: 'Escape' });
    expect(onEscape).toHaveBeenCalledTimes(1);
  });
});

describe('a Mark Bank practice card', () => {
  let cards: SecCard[] = [];
  beforeAll(async () => {
    await loadAtlasModel('biology');
    cards = (await loadCards('biology', 'higher')).filter(card => !card.audioMaterial && card.kind === 'question' && Boolean(card.paperFileid));
  }, 60000);

  it('opens the paper and the Topic Atlas in place, and its run is as it was when it comes back', () => {
    const open = vi.fn();
    const run = cards.slice(0, 3);
    const session = (away: boolean) => (
      <OpenInPlaceContext.Provider value={open}>
        <SessionScreen paperLayout away={away} cards={run} subjectLabel="Biology" onGrade={() => '3 days'} onFinish={vi.fn()} onExit={vi.fn()} />
      </OpenInPlaceContext.Provider>
    );
    const { rerender } = render(session(false));
    // Card 1 marked, then card 2 on screen with an answer typed.
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    const answer = screen.getByRole('textbox') as HTMLTextAreaElement;
    fireEvent.change(answer, { target: { value: 'My answer on card two' } });
    const where = () => document.querySelector('.mb-practice')?.textContent?.match(/(\d+) \/ 3/)?.[1];
    expect(where()).toBe('2');

    const paper = screen.getByRole('link', { name: /Open original paper/ });
    expect(paper).not.toHaveAttribute('target');
    fireEvent.click(paper);
    expect(open).toHaveBeenLastCalledWith(expect.stringMatching(/^\/\?view=innovation-zone&tool=paper-trail&subject=biology&.*paper=/));
    const atlas = screen.queryByTestId('mb-atlas-link');
    if (atlas) {
      fireEvent.click(atlas);
      expect(open).toHaveBeenLastCalledWith(expect.stringMatching(/tool=paper-trail&subject=biology&topic=/));
    }

    rerender(session(true));
    expect(document.querySelector('.mb-practice')).toHaveAttribute('hidden');
    rerender(session(false));
    expect(document.querySelector('.mb-practice')).not.toHaveAttribute('hidden');
    expect(where()).toBe('2');
    expect((screen.getByRole('textbox') as HTMLTextAreaElement).value).toBe('My answer on card two');
  });
});
