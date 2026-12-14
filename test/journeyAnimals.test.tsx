/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The animal tiles and their tab in the island shop. Students asked for more
 * animals (12 October and 3 December 2026); Alex chose 25 on 4 December 2026:
 * "add to the app all animals in the shop under a new animal tab".
 */
import React from 'react';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { TileShelf } from '../components/journey/paper/MapControls';
import { TilePortrait } from '../components/journey/paper/TileArt';
import { buildable, groupFor, shelfGroups } from '../components/journey/paper/model';
import { islandPieces, parseYearIsland } from '../components/journey/year/yearIslands';
import { publicTiles } from '../functions/src/islandProjection';
import { animals } from '../functions/src/paperAnimals';
import { catalogue, isAnimalKind, tileBase, tileById } from '../functions/src/paperCatalogue';
import { applyPaperCommand, createPaperIsland, paperSavedKind, paperTileKind, type PaperProgress } from '../functions/src/paperIslandModel';

const everyAnimal = catalogue.filter(tile => tile.category === 'Animals');
const animalIds = everyAnimal.map(tile => tile.id);

describe('The animal tiles in the island shop', () => {
  const scrollTo = HTMLElement.prototype.scrollTo;
  beforeAll(() => { HTMLElement.prototype.scrollTo = vi.fn(); });
  afterAll(() => {
    if (scrollTo) HTMLElement.prototype.scrollTo = scrollTo;
    else Reflect.deleteProperty(HTMLElement.prototype, 'scrollTo');
  });

  it('are the capybara and the 25 animals Alex chose, each with its own name and description', () => {
    expect(animals).toHaveLength(25);
    expect(everyAnimal.map(tile => tile.id)).toEqual(['capybara', ...animals.map(tile => tile.id)]);
    expect(animalIds.every(isAnimalKind)).toBe(true);
    expect(animals.slice(0, 6).map(tile => tile.id)).toEqual(['cow', 'hen', 'blackcat', 'duck', 'sheep', 'chihuahua']);
    expect(new Set(catalogue.map(tile => tile.id)).size).toBe(catalogue.length);
    expect(new Set(everyAnimal.map(tile => tile.name)).size).toBe(everyAnimal.length);
    expect(new Set(everyAnimal.map(tile => tile.description)).size).toBe(everyAnimal.length);
    expect(tileById.blackcat.name).toBe('The pouncing black cat');
  });

  it('have a picture each: the source on magenta and the baked tile the island draws', () => {
    for (const tile of everyAnimal) {
      const { container, unmount } = render(<TilePortrait kind={tile.id} />);
      const source = container.querySelector('image')!.getAttribute('href')!;
      expect(source).toBe(`/journey-art/tiles-v2/${tile.id}.webp`);
      expect(existsSync(path.join(process.cwd(), 'public', source)), source).toBe(true);
      expect(existsSync(path.join(process.cwd(), 'public/journey-art/tiles', `${tile.id}.webp`)), tile.id).toBe(true);
      unmount();
    }
  });

  it('sit under their own Animals tab, and nowhere else but All tiles', () => {
    expect(shelfGroups).toContain('Animals');
    for (const tile of everyAnimal) expect(groupFor(tile.id)).toBe('Animals');
    expect(buildable.filter(tile => groupFor(tile.id) === 'Animals')).toHaveLength(26);
    const setGroup = vi.fn();
    const { rerender } = render(<TileShelf title="A little more of your world." line="Choose a tile, tap an open corner, then confirm." balance={300} credits={0} chosen="meadow" onChoose={vi.fn()} group="Little places" setGroup={setGroup} />);
    expect(screen.queryByRole('button', { name: 'Choose The unhurried cow' })).toBeNull();
    expect(screen.queryByRole('button', { name: 'Choose The quiet capybara' })).toBeNull();
    fireEvent.click(within(screen.getByRole('navigation', { name: 'Tile categories' })).getByRole('button', { name: /^Animals/ }));
    expect(setGroup).toHaveBeenCalledWith('Animals');
    const choose = vi.fn();
    rerender(<TileShelf title="A little more of your world." line="Choose a tile, tap an open corner, then confirm." balance={300} credits={0} chosen="meadow" onChoose={choose} group="Animals" setGroup={setGroup} />);
    const shown = screen.getAllByRole('button', { name: /^Choose / });
    expect(shown.map(button => button.getAttribute('aria-label'))).toEqual(
      ['capybara', ...animals.map(tile => tile.id)].map(id => `Choose ${tileById[id].name}`),
    );
    for (const button of shown) expect(button).toHaveTextContent('120 JP');
    fireEvent.click(screen.getByRole('button', { name: 'Choose The pouncing black cat' }));
    expect(choose).toHaveBeenCalledWith('blackcat');
    rerender(<TileShelf title="A little more of your world." line="Choose a tile, tap an open corner, then confirm." balance={300} credits={0} chosen="meadow" onChoose={choose} group="All tiles" setGroup={setGroup} />);
    expect(screen.getByRole('button', { name: 'Choose The unhurried cow' })).toBeInTheDocument();
  });

  it('are each saved as the plain tile they stand on, so an app that has never heard of them still draws that tile', () => {
    for (const id of animalIds) {
      const base = tileBase(id);
      expect(['meadow', 'water']).toContain(base);
      expect(paperSavedKind(id)).toEqual({ kind: base, appearance: id });
      expect(paperTileKind({ kind: base, appearance: id })).toBe(id);
    }
    expect(tileBase('otter')).toBe('water');
    expect(tileBase('cow')).toBe('meadow');
    // Tiles without a standsOn appearance are saved as themselves. Shop category
    // is independent: the reading statue uses an appearance in Little places.
    for (const tile of catalogue.filter(item => !('standsOn' in item))) {
      expect(isAnimalKind(tile.id)).toBe(false);
      expect(paperSavedKind(tile.id)).toEqual({ kind: tile.id });
    }
    // An appearance this app does not know, or one on the wrong plain tile, draws the plain tile.
    expect(paperTileKind({ kind: 'meadow', appearance: 'unicorn' as never })).toBe('meadow');
    expect(paperTileKind({ kind: 'water', appearance: 'cow' })).toBe('water');
    expect(paperTileKind({ kind: 'meadow', appearance: 'meadow' as never })).toBe('meadow');
  });

  it('are bought, kept, swapped and refunded like any other tile', () => {
    const account: PaperProgress = { pointsData: { totalEarned: 500, totalSpent: 0 }, paperIsland: createPaperIsland() };
    const earnedMeadows = applyPaperCommand(account, { action: 'open' }).state.credits;
    const placed = applyPaperCommand(account, { action: 'place', kind: 'cow', q: -2, r: 0, revision: 0, requestId: 'animal-cow-place-001' });
    expect(placed.totalSpent).toBe(120);
    expect(placed.state.tiles.at(-1)).toMatchObject({ kind: 'meadow', appearance: 'cow', q: -2, r: 0, cost: 120 });
    expect(paperTileKind(placed.state.tiles.at(-1)!)).toBe('cow');
    // The cow's meadow was paid for: it is never mistaken for an earned meadow tile.
    expect(earnedMeadows).toBeGreaterThan(0);
    expect(placed.state.credits).toBe(earnedMeadows);
    const saved: PaperProgress = { paperIsland: placed.state, pointsData: { totalEarned: placed.totalEarned, totalSpent: placed.totalSpent } };
    expect(applyPaperCommand(saved, { action: 'open' }).state.tiles).toEqual(placed.state.tiles);
    const swapped = applyPaperCommand(saved, { action: 'replace', tileId: 'animal-cow-place-001', kind: 'otter', revision: 1, requestId: 'animal-otter-swap-001' });
    expect(swapped.state.tiles.at(-1)).toMatchObject({ kind: 'water', appearance: 'otter', cost: 120 });
    expect(swapped.totalSpent).toBe(120);
    const plain = applyPaperCommand(
      { paperIsland: swapped.state, pointsData: { totalEarned: swapped.totalEarned, totalSpent: swapped.totalSpent } },
      { action: 'replace', tileId: 'animal-otter-swap-001', kind: 'water', revision: 2, requestId: 'animal-pond-swap-0001' },
    );
    expect(plain.state.tiles.at(-1)).toMatchObject({ kind: 'water', cost: 90 });
    expect(plain.state.tiles.at(-1)).not.toHaveProperty('appearance');
    expect(plain.totalSpent).toBe(90);
    const undo = applyPaperCommand(saved, { action: 'undo', revision: 1, requestId: 'animal-cow-undo-0001' });
    expect(undo.totalSpent).toBe(0);
    expect(undo.state.tiles).toEqual(account.paperIsland!.tiles);
    const removed = applyPaperCommand(saved, { action: 'remove', tileId: 'animal-cow-place-001', revision: 1, requestId: 'animal-cow-remove-01' });
    expect(removed.totalSpent).toBe(0);
    expect(removed.state.credits).toBe(earnedMeadows);
  });

  it('show on a classmate\'s view of the island, and an animal that view does not know is drawn as its plain tile', () => {
    const { tiles } = publicTiles([
      { q: 0, r: 0, kind: 'home' },
      { q: 1, r: 0, kind: 'meadow', appearance: 'cow', cost: 120, id: 'private-id' },
      { q: 2, r: 0, kind: 'water', appearance: 'otter' },
      { q: 3, r: 0, kind: 'water', appearance: 'cow' },
      { q: 4, r: 0, kind: 'meadow', appearance: 'unicorn' },
    ]);
    expect(tiles).toEqual([
      { q: 0, r: 0, kind: 'home' },
      { q: 1, r: 0, kind: 'meadow', appearance: 'cow' },
      { q: 2, r: 0, kind: 'water', appearance: 'otter' },
      { q: 3, r: 0, kind: 'water' },
      { q: 4, r: 0, kind: 'meadow' },
    ]);
    const island = parseYearIsland('classmate', { schemaVersion: 2, yearGroup: '5th', name: 'Aoife', avatar: 'star-crew:reader', tiles, tileCount: tiles.length })!;
    const drawn = islandPieces(island.tiles).map(piece => piece.kind);
    expect(drawn.slice(0, 5)).toEqual(['home', 'cow', 'otter', 'water', 'meadow']);
  });
});
