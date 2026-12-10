/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Build on My Island, a screen of its own (Alex, 3 Dec 2026: "For Build a screen of it's own – Yes A is the best,
 * Shop, then island"; review-20261202 s24-build-screen, option A). Two steps: the tiles, a page in place under the
 * island's bar; then the whole island with one slim bar to place the chosen tile, with Change tile back to the tiles
 * as they were left. The drawer is gone on a laptop and a phone, and with it every way to resize it (his notes 22
 * and 23 of 2 Dec were about that drawer: "It's possible to extend and contract it so it looks like this - Which just
 * looks bad", "The small button makes it look like this, which just looks awful"). Each tile card says in words
 * what it means for the student: "Save 35 more JP", "On your island", "Earned · yours to place".
 */
import React from 'react';
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterAll, afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import type * as Firestore from 'firebase/firestore';

const device = vi.hoisted(() => ({ phone: false }));
vi.mock('@/hooks/useMobileAppDesign', () => ({ useMobileAppDesign: () => device.phone, isMobileAppDesign: () => device.phone }));
vi.mock('firebase/firestore', async original => ({
  ...(await original<typeof Firestore>()),
  collection: (_db: unknown, path: string) => ({ collection: path }),
  doc: (_db: unknown, ...path: string[]) => ({ path: path.join('/') }),
  where: (field: string, op: string, value: unknown) => ({ where: [field, op, value] }),
  limit: (n: number) => ({ limit: n }),
  query: (source: unknown, ...constraints: unknown[]) => ({ source, constraints }),
  getDoc: vi.fn(), getDocs: vi.fn(), setDoc: vi.fn(),
}));
vi.mock('@/utils/logError', () => ({ logError: vi.fn() }));

import ProgressContext from '@/contexts/ProgressContext';
import { NavigationProvider } from '@/contexts/NavigationContext';
import JourneyView from '@/components/journey/JourneyView';
import { buildable } from '@/components/journey/paper/model';
import { DEMO_STUDENT_UID } from '@/data/devStudent';
import { createPaperIsland } from '@/functions/src/paperIslandModel';

const scrollTo = HTMLElement.prototype.scrollTo;
beforeAll(() => { HTMLElement.prototype.scrollTo = vi.fn(); });
afterAll(() => { if (scrollTo) HTMLElement.prototype.scrollTo = scrollTo; else Reflect.deleteProperty(HTMLElement.prototype, 'scrollTo'); });
beforeEach(() => { device.phone = false; window.history.replaceState(null, '', '/?view=my-journey'); });
afterEach(cleanup);

/** The pictures' student: the island as the app makes it, one visitor's gift claimed, 185 JP to spend. */
function Journey() {
  const [doc, setDoc] = React.useState<Record<string, unknown>>(() => ({
    pointsData: { totalEarned: 6240, totalSpent: 6055 },
    paperIsland: { ...createPaperIsland(), claimedVisitors: ['luma'] },
  }));
  const update = React.useCallback((updater: (current: Record<string, unknown>) => Record<string, unknown>) => setDoc(current => updater(current)), []);
  const reload = React.useCallback(() => {}, []);
  const value = React.useMemo(() => ({ rawProgressDoc: doc, updateDemoProgress: update, reloadProgress: reload }) as unknown as NonNullable<React.ContextType<typeof ProgressContext>>, [doc, update, reload]);
  return (
    <NavigationProvider><ProgressContext.Provider value={value}>
      <JourneyView user={{ uid: DEMO_STUDENT_UID, name: 'Demo Student', avatar: 'star-crew:maker', school: 'marino', yearGroup: '5th' }}
        hasSeenWelcome onDismissWelcome={vi.fn()} onBack={vi.fn()} northStar={null} onOpenNorthStar={vi.fn()} pointsBalance={0} onPointsReload={vi.fn()} />
    </ProgressContext.Provider></NavigationProvider>
  );
}

const tiles = () => screen.getByRole('region', { name: 'Tile collection' });
const card = (name: string) => within(tiles()).getByRole('button', { name: `Choose ${name}` });
const kind = (name: string) => within(within(tiles()).getByRole('navigation', { name: 'Tile categories' })).getByRole('button', { name: new RegExp(`^${name}`) });
const described = (element: HTMLElement) => document.getElementById(element.getAttribute('aria-describedby')!)!.textContent;
const bar = () => screen.getByRole('complementary', { name: 'Your selected tile' });
async function openBuild() {
  render(<Journey />);
  fireEvent.click(await screen.findByRole('radio', { name: 'Build' }));
}

describe.each([['a laptop', false], ['a phone', true]])('Build on %s', (_device, phone) => {
  beforeEach(() => { device.phone = phone; });

  it('opens on a page of tiles under the island\'s bar, with no drawer and nothing to resize', async () => {
    await openBuild();
    const page = tiles();
    expect(page).toHaveClass('jm-page');
    expect(page).not.toHaveAttribute('inert');
    expect(within(page).getByRole('heading', { name: 'A little more of your world.' })).toBeInTheDocument();
    expect(within(page).getByText('Choose a tile, tap an open corner, then confirm.')).toBeInTheDocument();
    expect(within(page).getByRole('searchbox', { name: 'Search tiles' })).toBeInTheDocument();
    expect(within(page).getAllByRole('button', { name: /^Choose / })).toHaveLength(buildable.length);
    // The drawer and its resizing are gone: no grab line, no Smaller or Expand, no drawer at all.
    expect(screen.queryByRole('slider')).toBeNull();
    expect(screen.queryByRole('button', { name: /build drawer|^Smaller$|^Expand$/i })).toBeNull();
    expect(document.querySelector('.coast-build-tray, .resizable-build-tray, [class*="build-drawer"]')).toBeNull();
    // Until a tile is chosen there is no bar.
    expect(screen.queryByRole('complementary', { name: 'Your selected tile' })).toBeNull();
  });

  it('says in words what each tile means for the student, worked out from their balance', async () => {
    await openBuild();
    // The turning mill costs 220 JP; the student has 185.
    expect(described(card('The turning mill'))).toBe('220 JP Save 35 more JP');
    expect(within(card('The turning mill')).getByText('Save 35 more JP')).not.toHaveClass('is-quiet');
    expect(within(card('Little woodland')).getByText('On your island')).toHaveClass('is-quiet');
    expect(within(card('The pumpkin patch')).queryByText(/Save|On your island/)).toBeNull();
    expect(within(card('The pumpkin patch')).getByText('85 JP')).toHaveClass('ui-readout');
    fireEvent.click(kind('Wonder tiles'));
    expect(described(card('The Crescent Lantern'))).toBe('Earned · yours to place');
  });

  it('finds one tile, or none, and says so', async () => {
    await openBuild();
    fireEvent.change(within(tiles()).getByRole('searchbox', { name: 'Search tiles' }), { target: { value: 'turning' } });
    expect(within(tiles()).getAllByRole('button', { name: /^Choose / }).map(b => b.getAttribute('aria-label'))).toEqual(['Choose The turning mill']);
    expect(within(tiles()).getByText('1 tile')).toBeInTheDocument();
    fireEvent.change(within(tiles()).getByRole('searchbox', { name: 'Search tiles' }), { target: { value: 'castle' } });
    expect(within(tiles()).getByText('No tiles match. Try another name or category.')).toBeInTheDocument();
    expect(within(tiles()).getByText('0 tiles')).toBeInTheDocument();
  });

  it('a tile chosen gives the whole island back with the slim bar; Change tile returns to the tiles as they were left', async () => {
    await openBuild();
    fireEvent.click(kind('Buildings'));
    fireEvent.change(within(tiles()).getByRole('searchbox', { name: 'Search tiles' }), { target: { value: 'mill' } });
    fireEvent.click(card('The turning mill'));
    // The tiles step out of the way (kept drawn, out of reach) and the bar holds the tile.
    expect(tiles()).toHaveAttribute('inert');
    expect(tiles()).toHaveClass('is-away');
    expect(within(bar()).getByRole('heading', { name: 'The turning mill' })).toHaveFocus();
    expect(within(bar()).getByText('220 JP')).toBeInTheDocument();
    expect(within(bar()).getByText('Save 35 more JP to place it.')).toBeInTheDocument();
    expect(within(bar()).getByRole('button', { name: 'Place this tile' })).toHaveAttribute('aria-disabled', 'true');
    expect(document.querySelectorAll('[data-open-corner]').length).toBeGreaterThan(0);
    fireEvent.click(within(bar()).getByRole('button', { name: 'Change tile' }));
    expect(tiles()).not.toHaveAttribute('inert');
    expect(kind('Buildings')).toHaveAttribute('aria-pressed', 'true');
    expect(within(tiles()).getByRole('searchbox', { name: 'Search tiles' })).toHaveValue('mill');
    expect(card('The turning mill')).toHaveAttribute('aria-pressed', 'true');
    expect(card('The turning mill')).toHaveFocus();
    expect(screen.queryByRole('complementary', { name: 'Your selected tile' })).toBeNull();
  });

  it('places a tile it can afford on an open corner: the app\'s own notice and the new balance', async () => {
    await openBuild();
    fireEvent.click(kind('Terrain'));
    fireEvent.click(card('The pumpkin patch'));
    expect(within(bar()).getByText('Select a spot on your island')).toBeInTheDocument();
    fireEvent.click(document.querySelector('[data-open-corner="1,1"]')!);
    expect(within(bar()).getByText('100 JP left after placing')).toBeInTheDocument();
    await act(async () => { fireEvent.click(within(bar()).getByRole('button', { name: 'Place this tile' })); });
    expect(await screen.findByText('The pumpkin patch added.')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Your balance: 100 Journey Points' })).toBeInTheDocument();
    expect(within(bar()).getByRole('button', { name: 'Undo last change' })).not.toHaveAttribute('aria-disabled');
  });

  it('a placed tile tapped in Build: the bar holds it, to swap for the tile in hand or remove it', async () => {
    await openBuild();
    fireEvent.click(kind('Terrain'));
    fireEvent.click(card('The pumpkin patch'));
    fireEvent.click(screen.getAllByRole('button', { name: /^Swap or remove / })[0]);
    const editor = screen.getByRole('complementary', { name: /^Change / });
    expect(within(editor).getByRole('button', { name: /^Swap for The pumpkin patch/ })).toBeInTheDocument();
    expect(within(editor).getByRole('button', { name: /^Remove tile\s*· / })).toBeInTheDocument();
    expect(within(editor).getByRole('button', { name: 'Change tile' })).toBeInTheDocument();
    // Change tile from here chooses which tile to swap in, and comes back to the same placed tile.
    fireEvent.click(within(editor).getByRole('button', { name: 'Change tile' }));
    expect(within(tiles()).getByRole('heading', { name: 'Make room for something new.' })).toBeInTheDocument();
    fireEvent.click(card('Little woodland'));
    expect(within(screen.getByRole('complementary', { name: /^Change / })).getByRole('button', { name: /^Swap for Little woodland/ })).toBeInTheDocument();
  });
});

describe('every other way into Build lands on the island, holding its tile', () => {
  it('the Fieldbook\'s "Show me the way": the island, its corner chosen, the bar holding Wild meadow', async () => {
    render(<Journey />);
    fireEvent.click(await screen.findByRole('radio', { name: 'Fieldbook' }));
    fireEvent.click(screen.getAllByText('Show me the way')[0].closest('button')!);
    expect(screen.getByRole('radio', { name: 'Build' })).toHaveAttribute('aria-checked', 'true');
    expect(tiles()).toHaveAttribute('inert');
    expect(within(bar()).getByRole('heading', { name: 'Wild meadow' })).toBeInTheDocument();
    expect(document.querySelector('[data-placement-preview]')).not.toBeNull();
  });

  it('a tile\'s card, "Build another": the island holding that tile', async () => {
    render(<Journey />);
    fireEvent.click((await screen.findAllByRole('button', { name: /^Inspect Little woodland/ }))[0]);
    fireEvent.click(await screen.findByRole('button', { name: /^Build another · / }));
    expect(tiles()).toHaveAttribute('inert');
    expect(within(bar()).getByRole('heading', { name: 'Little woodland' })).toBeInTheDocument();
  });

  it('the points card, "Find your next tile": the tiles, to find one', async () => {
    render(<Journey />);
    fireEvent.click(await screen.findByRole('button', { name: /^Your balance: / }));
    fireEvent.click(await screen.findByRole('button', { name: 'Find your next tile' }));
    expect(tiles()).not.toHaveAttribute('inert');
    expect(screen.queryByRole('complementary', { name: 'Your selected tile' })).toBeNull();
  });
});
