/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A module on a laptop uses the room and opens with its steps hidden (Alex, 29 Nov 2026: "it should be
 * auto toggled to not be there ... this should take up more of the screen on desktop ... when the [steps
 * are] opened we can have it take up the second and third third"; he chose A, "Fill the room").
 */
import React from 'react';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';

vi.mock('@/hooks/useCompactLayout', () => ({ useCompactLayout: () => false }));
vi.mock('@/contexts/NavigationContext', () => ({ useNavigation: () => ({ navigateToStudySession: vi.fn() }), useOptionalNavigation: () => null, useBackStep: () => {} }));

import { ModuleLayout } from '@/components/ModuleLayout';
import { laptopPageWidth } from '@/design/tokens';
import type { ModuleTheme } from '@/types';

const css = readFileSync(join(process.cwd(), 'components/learning/module-reader.css'), 'utf8');
const rule = (selector: string) => {
  const at = css.indexOf(`${selector} {`);
  expect(at, `${selector} has a rule`).toBeGreaterThanOrEqual(0);
  return css.slice(at, css.indexOf('}', at));
};
const icon = () => <svg aria-hidden="true" />;
const sections = [0, 1, 2].map(index => ({ id: `part-${index}`, title: `Part ${index + 1}`, eyebrow: `0${index + 1} // Learn`, icon }));

function openModule() {
  return render(
    <ModuleLayout moduleNumber="04" moduleTitle="Best Possible Self" theme={{} as ModuleTheme} sections={sections}
      onBack={vi.fn()} progress={{ unlockedSection: 1 }} onProgressUpdate={vi.fn()}>
      {index => <h1>Reading part {index + 1}</h1>}
    </ModuleLayout>,
  );
}

describe('a module on a laptop', () => {
  beforeEach(() => { window.scrollTo = vi.fn(); });
  afterEach(cleanup);

  test('opens with its steps hidden, every time, and the one icon brings them out and puts them away', () => {
    for (let visit = 0; visit < 2; visit += 1) {
      const view = openModule();
      const steps = document.getElementById('module-sidebar-content')!;
      const open = screen.getByRole('button', { name: 'Expand module navigation' });
      expect(open).toHaveAttribute('aria-expanded', 'false');
      expect(steps).toHaveAttribute('inert');
      expect(steps).toHaveAttribute('aria-hidden', 'true');
      expect(document.querySelector('.rd-desk')).toHaveAttribute('data-contents', 'false');
      expect(screen.queryByRole('complementary', { name: 'Module navigation' })).not.toBeInTheDocument();

      fireEvent.click(open);
      expect(document.querySelector('.rd-desk')).toHaveAttribute('data-contents', 'true');
      expect(steps).not.toHaveAttribute('inert');
      expect(screen.getByRole('complementary', { name: 'Module navigation' })).toBe(steps);
      const close = screen.getByRole('button', { name: 'Collapse module navigation' });
      expect(close).toHaveAttribute('aria-expanded', 'true');

      fireEvent.click(close);
      expect(steps).toHaveAttribute('inert');
      expect(screen.getByRole('heading', { name: 'Reading part 2' })).toBeInTheDocument();
      view.unmount();
    }
  });

  test('the group is the laptop page: the room less 48px at each side, up to 1280px', () => {
    expect(rule('.rd-dgroup')).toMatch(/width:\s*var\(--page-w\)/);
    expect(css).not.toMatch(/\.rd-dgroup\s*\{[^}]*\d{3}px/);
    // At his window (1440 wide) that is 1080px with the app's sidebar open and the 1280px cap with it closed.
    expect(laptopPageWidth(1440 - 264)).toBe(1080);
    expect(laptopPageWidth(1440 - 64)).toBe(1280);
  });

  test('with the steps out they take the first third and the module the second and third', () => {
    const steps = rule(".rd-desk[data-contents='true'] .rd-dsteps");
    expect(steps).toMatch(/width:\s*calc\(100cqw \/ 3 - var\(--space-12\)\)/);
    expect(steps).toMatch(/margin-right:\s*var\(--space-12\)/);
    expect(rule('.rd-dsteps > *')).toMatch(/width:\s*calc\(100cqw \/ 3 - var\(--space-12\)\)/);
    // The foot's words start at the box's left edge: one third in.
    expect(rule(".rd-desk[data-contents='true'] .rd-dneed")).toMatch(/padding-left:\s*calc\(100cqw \/ 3\)/);
    // The thirds, worked at his window: steps = third - 48, gap 48, box = two thirds.
    const group = laptopPageWidth(1176);
    const stepsWidth = group / 3 - 48;
    expect(group - stepsWidth - 48).toBeCloseTo((group * 2) / 3, 5);
    // One smooth move on the sheet easing, none for reduced motion.
    expect(rule('.rd-dsteps')).toMatch(/transition:[^;]*width var\(--t-step\) var\(--ease-sheet\)/);
    expect(css).toMatch(/@media \(prefers-reduced-motion: reduce\)\s*\{[^}]*\.rd-dsteps/);
  });
});
