/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A reference in a module's text is a small raised grey number, and the module's full list of sources shows the
 * same numbers.
 *
 * Alex, 2 Dec 2026, of the references in a module: "Sometimes it looks like it can blend into text a bit." On
 * 3 Dec 2026 he chose option A, a small number: "Here is my feedback References – A". So `Cite` shows the source's
 * number in the module's own list (its `n`), in the reading type (`t-cite`: ABC Diatype, 12px, tabular, the second
 * ink), raised half a line; `n={[1, 2]}` and two references written together read "1,2"; a tap opens today's
 * source card; a screen reader still hears "Source: <journal>". It left the pixel-style mono (a footnote number is
 * not a measured value), and its look is one block in module-reader.css, beside the key term, where six
 * generations of `.mr-citation` rules used to fight with `!important`.
 */
import { readdirSync, readFileSync } from 'node:fs';
import type { ReactNode } from 'react';
import { resolve } from 'node:path';
import { cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, expect, test } from 'vitest';
import KobraScope from '../components/approved-ui-runtime';
import { Cite, ModuleReferencesProvider, ReferencesModal } from '@/components/ModuleReferences';
import { BIMODAL_BRAIN_REFERENCE_LIST as LIST } from '@/data/references/bimodalBrain';

afterEach(cleanup);

const source = (path: string) => readFileSync(resolve(__dirname, '..', path), 'utf8');
const read = (path: string) => source(path).replace(/\/\*[\s\S]*?\*\//g, '');
const stylesheets = (dir: string): string[] => readdirSync(resolve(__dirname, '..', dir), { withFileTypes: true })
  .flatMap(entry => (entry.isDirectory() ? stylesheets(`${dir}/${entry.name}`) : entry.name.endsWith('.css') ? [`${dir}/${entry.name}`] : []));
const rules = (css: string) => [...css.matchAll(/([^{}]+)\{([^{}]*)\}/g)].map(([, selector, body]) => ({ selector: selector.trim(), body }));

const reader = (children: ReactNode) => render(
  <KobraScope><ModuleReferencesProvider value={LIST}><p>{children}</p></ModuleReferencesProvider></KobraScope>,
);
const marks = (container: HTMLElement) => [...container.querySelectorAll<HTMLElement>('.mr-cite')];

test('a reference shows its number in the module\'s list, hidden from a screen reader, which hears the source', () => {
  const { container } = reader(<>A claim.<Cite n={3} /> More.</>);
  const [mark] = marks(container);
  expect(mark.classList.contains('t-cite')).toBe(true);
  const number = mark.querySelector('.mr-cite-n');
  expect(number?.textContent).toBe('3');
  expect(number?.getAttribute('aria-hidden')).toBe('true');
  expect(screen.getByRole('button', { name: `Source: ${LIST[2].source}` })).toBeInTheDocument();
  expect(container.querySelector('.mr-citation-unavailable')).toBeNull();
});

test('n={[1, 2]} reads "1,2"; two references written together read as one mark; text between keeps them apart', () => {
  const { container } = reader(<>One.<Cite n={[1, 2]} /> Two.<Cite n={1} /><Cite n={2} /> Three.<Cite n={3} /> Four.<Cite n={4} /></>);
  const [both, first, joined, apart, last] = marks(container);
  expect(both.querySelector('.mr-cite-n')?.textContent).toBe('1,2');
  expect(both.hasAttribute('data-joined')).toBe(false);
  expect(first.hasAttribute('data-joined')).toBe(false);
  expect(joined.hasAttribute('data-joined')).toBe(true); // draws its comma: "1,2"
  expect(apart.hasAttribute('data-joined')).toBe(false);
  expect(last.hasAttribute('data-joined')).toBe(false);
  expect(screen.getByRole('button', { name: /^2 sources:/ })).toBeInTheDocument();
});

test('tapping the number opens today\'s source card, with the paper', async () => {
  const user = userEvent.setup();
  reader(<>A claim.<Cite n={2} /></>);
  await user.click(screen.getByRole('button', { name: `Source: ${LIST[1].source}` }));
  const link = screen.getAllByRole('link').find(element => element.textContent?.includes(LIST[1].title));
  expect(link).toHaveAttribute('href', `https://doi.org/${LIST[1].doi}`);
});

test('the full list of sources shows each source\'s number, so "2" in a sentence is "2" in the list', () => {
  render(<KobraScope><ReferencesModal open onClose={() => {}} references={LIST} /></KobraScope>);
  const items = within(screen.getByRole('dialog')).getAllByRole('listitem');
  expect(items).toHaveLength(LIST.length);
  items.forEach((item, index) => {
    const number = item.querySelector('.mr-reference-n');
    expect(number?.textContent).toBe(String(index + 1));
    expect(number?.classList.contains('t-cite')).toBe(true);
    expect(item.textContent).toContain(LIST[index].title);
  });
});

test('the number is the reading type, small, tabular and grey: not the pixel-style mono', () => {
  const style = rules(read('index.css')).filter(({ selector }) => /\.t-cite(?![\w-])/.test(selector));
  expect(style).toHaveLength(1);
  expect(style[0].body).toContain('ABC Diatype');
  expect(style[0].body).not.toContain('Departure Mono');
  expect(style[0].body).toMatch(/font-size:\s*12px/);
  expect(style[0].body).toMatch(/font-variant-numeric:\s*tabular-nums/);
  expect(style[0].body).toMatch(/color:\s*var\(--ink-secondary\)/);
});

test('a reference\'s look is one block in module-reader.css, beside the key term, with no !important', () => {
  const sheets = ['index.css', ...stylesheets('components')].filter(sheet => sheet !== 'components/learning/module-reader.css');
  expect(sheets.length).toBeGreaterThan(10);
  for (const sheet of sheets) {
    expect(rules(read(sheet)).filter(({ selector }) => /\.mr-cit(e|ation)(?![\w-]*-unavailable)/.test(selector)), sheet).toEqual([]);
  }
  const css = read('components/learning/module-reader.css');
  const block = rules(css).filter(({ selector }) => /\.mr-cit(e|ation)/.test(selector));
  expect(block.length).toBeGreaterThan(0);
  expect(block.map(({ body }) => body).join('')).not.toContain('!important');
  const raised = block.find(({ selector }) => selector === '.nsu-kobra .mr-cite');
  expect(raised?.body).toMatch(/top:\s*-0\.5em/);
  expect(raised?.body).toMatch(/white-space:\s*nowrap/);
  // the tap pad: at least 44 x 44
  const pad = block.find(({ selector }) => selector.endsWith('.mr-citation::after'));
  expect(pad?.body).toMatch(/height:\s*44px/);
  expect(pad?.body).toMatch(/width:\s*max\(44px/);
  // defined beside the key term
  const term = css.indexOf('.rd-reader .mr-term {');
  const cite = css.indexOf('.nsu-kobra .mr-cite {');
  expect(term).toBeGreaterThan(-1);
  expect(cite - term).toBeGreaterThan(0);
  expect(cite - term).toBeLessThan(1500);
});
