/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Launchpad's line drawings show a white line in dark mode, their orange as drawn (Alex, 7 Dec 2026:
 * "White line is the best"). Every other picture keeps the fine pale edge, and light mode is untouched.
 */
import React from 'react';
import { readFileSync, existsSync } from 'node:fs';
import { cleanup, render } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import IllustrationTheme from '../components/IllustrationTheme';
import { LINE_DRAWINGS, ToolArtwork } from '../components/launchpad/ToolMasthead';
import type { ToolIconKey } from '../components/ToolIconBlob';

afterEach(cleanup);

const THIRTEEN = [
  'coursework-companion', 'planner', 'paper-trail', 'future-finder-revamped', 'mark-bank', 'listening-studio',
  'war-room', 'comeback', 'points-passport', 'college-compass', 'topic-atlas', 'command-word-reflex',
  'how-they-did-it',
];

const classOf = (tool: string) => {
  const { container } = render(<ToolArtwork tool={tool as ToolIconKey} />);
  const svg = container.querySelector('svg.lp-artwork');
  const cls = svg?.getAttribute('class') ?? '';
  cleanup();
  return cls;
};

describe('tool drawings in dark mode', () => {
  it('names exactly the thirteen Launchpad line drawings, each with its picture file', () => {
    expect([...LINE_DRAWINGS].sort()).toEqual([...THIRTEEN].sort());
    for (const id of THIRTEEN) expect(existsSync(`public/assets/tools/${id}.png`)).toBe(true);
  });

  it('gives the white-line class to the line drawings and to the old CAO address that borrows one', () => {
    for (const id of [...THIRTEEN, 'cao-simulator']) expect(classOf(id)).toContain('tool-line-art');
  });

  it('leaves older pictures on the pale edge', () => {
    for (const id of ['catch-up-lane', 'future-finder', 'syllabus-xray', 'meet-tools', 'journey']) {
      const cls = classOf(id);
      expect(cls).toContain('theme-filled-art');
      expect(cls).not.toContain('tool-line-art');
    }
  });

  it('defines the white-line filter beside the pale edge', () => {
    const { container } = render(<IllustrationTheme />);
    expect(container.querySelector('filter#nsu-tool-line-art')).not.toBeNull();
    expect(container.querySelector('filter#nsu-filled-illustration')).not.toBeNull();
  });

  it('applies the filter only in dark mode and never on the explicitly light entry screens', () => {
    const css = readFileSync('index.css', 'utf8');
    const rule = css.split('\n').find(line => line.includes('url(#nsu-tool-line-art)')) ?? '';
    expect(rule.startsWith('.dark .tool-line-art')).toBe(true);
    expect(rule).toContain(':not(:is(.account-entry, .setup-flow, .landing-page) *)');
    expect(css.split('\n').filter(line => line.includes('nsu-tool-line-art'))).toHaveLength(1);
  });
});
