/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Alex, 11 December 2026: "Statue 03 is the best. Just 03."
 */
import React from 'react';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fireEvent, render, screen } from '@testing-library/react';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { TileShelf } from '../components/journey/paper/MapControls';
import { TilePortrait } from '../components/journey/paper/TileArt';
import { groupFor } from '../components/journey/paper/model';
import { islandPieces, parseYearIsland } from '../components/journey/year/yearIslands';
import { publicTiles } from '../functions/src/islandProjection';
import { catalogue, tileById } from '../functions/src/paperCatalogue';
import { applyPaperCommand, createPaperIsland, paperTileKind, type PaperProgress } from '../functions/src/paperIslandModel';

describe('The chosen reading statue', () => {
  const scrollTo = HTMLElement.prototype.scrollTo;
  beforeAll(() => { HTMLElement.prototype.scrollTo = vi.fn(); });
  afterAll(() => {
    if (scrollTo) HTMLElement.prototype.scrollTo = scrollTo;
    else Reflect.deleteProperty(HTMLElement.prototype, 'scrollTo');
  });

  it('can be selected in Little places for 120 JP, without a sunken statue', () => {
    expect(groupFor('statue')).toBe('Little places');
    expect(catalogue.filter(tile => tile.id.includes('statue')).map(tile => tile.id)).toEqual(['statue']);
    expect(tileById.statue.description).toBe('A stone scholar, a patch of daisies, and one scarf somebody knitted for it.');
    const choose = vi.fn();
    const { rerender } = render(<TileShelf title="A little more of your world." line="Choose a tile, tap an open corner, then confirm." balance={300} credits={0} chosen="meadow" onChoose={choose} group="Little places" setGroup={vi.fn()} />);
    const statue = screen.getByRole('button', { name: 'Choose The reading statue' });
    expect(statue).toHaveTextContent('120 JP');
    fireEvent.click(statue);
    expect(choose).toHaveBeenCalledWith('statue');
    rerender(<TileShelf title="A little more of your world." line="Choose a tile, tap an open corner, then confirm." balance={300} credits={0} chosen="meadow" onChoose={choose} group="Animals" setGroup={vi.fn()} />);
    expect(screen.queryByRole('button', { name: 'Choose The reading statue' })).toBeNull();
  });

  it('keeps the approved source and baked picture unchanged', () => {
    const sha = (file: string) => createHash('sha256').update(readFileSync(file)).digest('hex');
    expect(sha('public/journey-art/tiles/statue.webp')).toBe('a445a1bf78bc515490b9d9451f3764a9c0c40f8716f43bb91652947641b16f84');
    expect(sha('public/journey-art/tiles-v2/statue.webp')).toBe('5080c0fe621780e1f11945cb9d58a43f41c1d8421dfea1b5aa1d2c1870e93c58');
    const { container } = render(<TilePortrait kind="statue" />);
    expect(container.querySelector('image')?.getAttribute('href')).toBe('/journey-art/tiles-v2/statue.webp');
  });

  it('charges for the statue, saves a meadow appearance, and preserves it when reopened or shared', () => {
    const account: PaperProgress = { pointsData: { totalEarned: 500, totalSpent: 0 }, paperIsland: createPaperIsland() };
    const earnedMeadows = applyPaperCommand(account, { action: 'open' }).state.credits;
    const placed = applyPaperCommand(account, { action: 'place', kind: 'statue', q: -2, r: 0, revision: 0, requestId: 'statue-place-0001' });
    const statue = placed.state.tiles.at(-1)!;
    expect(placed.totalSpent).toBe(120);
    expect(placed.state.credits).toBe(earnedMeadows);
    // The durable kind is understood by every installed app, even before statue existed.
    expect(statue).toMatchObject({ kind: 'meadow', appearance: 'statue', cost: 120, q: -2, r: 0 });
    expect(paperTileKind(statue)).toBe('statue');
    expect(paperTileKind({ kind: statue.kind })).toBe('meadow');
    const saved: PaperProgress = { paperIsland: placed.state, pointsData: { totalEarned: placed.totalEarned, totalSpent: placed.totalSpent } };
    expect(applyPaperCommand(saved, { action: 'open' }).state.tiles).toEqual(placed.state.tiles);
    const projected = publicTiles(placed.state.tiles);
    expect(projected.tiles.find(tile => tile.q === -2 && tile.r === 0)).toEqual({ q: -2, r: 0, kind: 'meadow', appearance: 'statue', edge: statue.edge });
    const peer = parseYearIsland('demo-student', { schemaVersion: 2, yearGroup: '5th', name: 'Demo Student', avatar: 'star-crew:maker', ...projected })!;
    expect(islandPieces(peer.tiles).some(tile => tile.kind === 'statue')).toBe(true);
    const removed = applyPaperCommand(saved, { action: 'remove', tileId: statue.id, revision: 1, requestId: 'statue-remove-01' });
    expect(removed.totalSpent).toBe(0);
    expect(removed.state.credits).toBe(earnedMeadows);
    expect(removed.state.tiles).toEqual(account.paperIsland!.tiles);
  });
});
