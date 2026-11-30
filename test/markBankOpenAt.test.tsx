import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SourceMaterialReader from '../components/MarkBank/SourceMaterialReader';
import { SUBJECTS, levelsFor, loadCards } from '../components/MarkBank/deck';
import { loadOpenAt, withOpenAt } from '../components/MarkBank/openAt';
import { OPEN_AT_FILES } from '../components/MarkBank/openAt/index';
import PAGE_ONE_KEPT from '../components/MarkBank/openAt/_page-one-kept.json';
import type { CardSourceMaterial, SecCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div>Official PDF page</div> }));

afterEach(() => { cleanup(); vi.clearAllMocks(); });

/** Attachments that are whole printed pages (the kinds scripts/markbank/attach_open_at.py reads). */
const WHOLE = new Set(['source-question', 'exam-material', 'source-data', 'source-text', 'source-table', 'source-illustration', 'source-paper']);
const sameFile = (a?: string, b?: string) => (a ?? '').replace(/\.pdf$/i, '') === (b ?? '').replace(/\.pdf$/i, '');

const source = (extra: Partial<CardSourceMaterial> = {}): CardSourceMaterial => ({
  kind: 'source-illustration', label: 'ORIGINAL QUESTION 2', title: 'Safety culture', pages: [1, 2],
  attribution: 'SEC', presentationNote: 'Original sketch retained.', ...extra,
});

describe('where an attached page opens (openAt)', () => {
  it('every entry belongs to a live card, names a page that card attaches, and is joined on when the deck loads', async () => {
    let entries = 0;
    for (const subjectId of Object.keys(OPEN_AT_FILES)) {
      const table = (await loadOpenAt(subjectId))!;
      const cards = new Map<string, SecCard>();
      for (const level of levelsFor(subjectId)) for (const card of await loadCards(subjectId, level)) cards.set(card.id, card);
      for (const [id, entry] of Object.entries(table)) {
        const card = cards.get(id);
        expect(card, `${subjectId}: ${id} is not a card`).toBeTruthy();
        const material = card!.sourceMaterial!;
        expect(WHOLE.has(material.kind), `${id}: not whole pages`).toBe(true);
        expect(material.regions?.length ?? 0, `${id}: already cut to a box`).toBe(0);
        expect(material.pages, `${id}: page ${entry[0]} is not attached`).toContain(entry[0]);
        if (entry.length > 1) {
          // A landing in the top tenth is the top; one below 0.97 would open on the page's foot.
          expect(entry[1]).toBeGreaterThan(0.1);
          expect(entry[1]).toBeLessThan(0.97);
        }
        expect(material.openAt).toEqual(entry.length > 1 ? { page: entry[0], y: entry[1] } : { page: entry[0] });
        entries += 1;
      }
    }
    // The count only moves when the script is re-run on new cards; a floor, not a pin.
    expect(entries).toBeGreaterThanOrEqual(3300);
  }, 240_000);

  it('no card opens on the cover of its own paper', async () => {
    const kept = new Set(PAGE_ONE_KEPT as string[]);
    const onCover: string[] = [];
    let firstPageIsPageOne = 0;
    for (const subject of SUBJECTS) {
      for (const level of levelsFor(subject.id)) {
        for (const card of await loadCards(subject.id, level)) {
          const material = card.sourceMaterial;
          if (!material || !WHOLE.has(material.kind) || material.regions?.length) continue;
          const ownPaper = !material.sourceFileid || sameFile(material.sourceFileid, card.paperFileid);
          if (material.pages[0] !== 1 || material.pages.length < 2 || !ownPaper) continue;
          firstPageIsPageOne += 1;
          // Page 1 is allowed only where the script found the card's own words on it (a paper with no cover).
          if ((material.openAt?.page ?? 1) === 1 && !kept.has(card.id)) onCover.push(card.id);
        }
      }
    }
    expect(firstPageIsPageOne).toBeGreaterThan(1300);   // every Construction Studies card attaches [cover, question page]
    expect(onCover).toEqual([]);
  }, 480_000);

  it('joins an entry only where it still fits the card, and hands back the same cards on a second load', () => {
    const base = { id: 'a', sourceMaterial: source() } as unknown as SecCard;
    const boxed = { id: 'b', sourceMaterial: source({ regions: [[0, 0, 1, 1], [0, 0.2, 1, 0.6]] }) } as unknown as SecCard;
    const moved = { id: 'c', sourceMaterial: source({ pages: [4, 5] }) } as unknown as SecCard;
    const bare = { id: 'd' } as unknown as SecCard;
    const cards = [base, boxed, moved, bare];
    const table = { a: [2, 0.31], b: [2, 0.31], c: [2, 0.31], d: [2] };
    const out = withOpenAt(cards, table);
    expect(out[0].sourceMaterial!.openAt).toEqual({ page: 2, y: 0.31 });
    expect(out[0]).not.toBe(base);               // the deck's own card is never changed
    expect(base.sourceMaterial!.openAt).toBeUndefined();
    expect(out[1]).toBe(boxed);                  // a box has been cut since: the box decides
    expect(out[2]).toBe(moved);                  // the card no longer attaches that page
    expect(out[3]).toBe(bare);
    expect(withOpenAt(cards, table)).toBe(out);
    expect(withOpenAt(cards, null)).toBe(cards);
  });

  it('the reader opens on the page the entry names, not on the first attached page', async () => {
    render(<SourceMaterialReader source={source({ openAt: { page: 2, y: 0.31 } })} subjectId="construction-studies" year={2016} paperFileid="LC029ALP000EV" />);
    fireEvent.click(screen.getByRole('button', { name: /Read ORIGINAL QUESTION 2/ }));
    await screen.findAllByText('Official PDF page');
    expect(screen.getByRole('button', { name: 'Go to source page 2' }).getAttribute('aria-current')).toBe('page');
    expect(screen.getByRole('button', { name: 'Go to source page 1' }).getAttribute('aria-current')).toBeNull();
    expect(screen.getByRole('link', { name: /Open the original/ }).getAttribute('href')).toContain('#page=2');
    // The cover is still one step back: nothing is taken away.
    expect(screen.getByRole('button', { name: 'Previous source page' }).hasAttribute('disabled')).toBe(false);
    fireEvent.click(screen.getByRole('button', { name: 'Previous source page' }));
    expect(screen.getByRole('button', { name: 'Go to source page 1' }).getAttribute('aria-current')).toBe('page');
  });

  it('without an entry the reader opens on the first attached page, as before, and opens there again each time', async () => {
    render(<SourceMaterialReader source={source()} subjectId="construction-studies" year={2016} paperFileid="LC029ALP000EV" />);
    const trigger = screen.getByRole('button', { name: /Read ORIGINAL QUESTION 2/ });
    fireEvent.click(trigger);
    await screen.findAllByText('Official PDF page');
    expect(screen.getByRole('button', { name: 'Go to source page 1' }).getAttribute('aria-current')).toBe('page');
    fireEvent.click(screen.getByRole('button', { name: 'Next source page' }));
    fireEvent.keyDown(document.body, { key: 'Escape' });
    fireEvent.click(trigger);
    expect(screen.getByRole('button', { name: 'Go to source page 1' }).getAttribute('aria-current')).toBe('page');
  });

  it('an entry whose page the card does not attach is ignored by the reader', async () => {
    render(<SourceMaterialReader source={source({ openAt: { page: 9 } })} subjectId="construction-studies" year={2016} paperFileid="LC029ALP000EV" />);
    fireEvent.click(screen.getByRole('button', { name: /Read ORIGINAL QUESTION 2/ }));
    await screen.findAllByText('Official PDF page');
    expect(screen.getByRole('button', { name: 'Go to source page 1' }).getAttribute('aria-current')).toBe('page');
  });

  it('the zoom buttons are in every subject\'s reader, and enlarging lifts the reading-width limit', async () => {
    render(<SourceMaterialReader source={source()} subjectId="economics" year={2013} paperFileid="LC034ALP000EV" />);
    fireEvent.click(screen.getByRole('button', { name: /Read ORIGINAL QUESTION 2/ }));
    await screen.findAllByText('Official PDF page');
    const paper = document.querySelector<HTMLElement>('.mb-source-reader-paper')!;
    expect(paper.style.width).toBe('100%');
    expect(paper.style.maxWidth).toBe('');
    fireEvent.click(screen.getByRole('button', { name: 'Zoom in' }));
    expect(document.querySelector<HTMLElement>('.mb-source-reader-paper')!.style.width).toBe('125%');
    expect(document.querySelector<HTMLElement>('.mb-source-reader-paper')!.style.maxWidth).toBe('none');
    // On a laptop the buttons used to be hidden for every subject but Accounting and Maths.
    const css = readFileSync(resolve(process.cwd(), 'index.css'), 'utf8');
    expect(css).not.toMatch(/\.mb-source-reader-tools\s*\{\s*display:\s*none/);
  });
});
