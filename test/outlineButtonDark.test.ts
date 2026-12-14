/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The kit's outline button in dark (area 11, piece 12; build/evidence/final-1440/FOUND.md, "Home's Continue
 * learning in dark"). The system has no grey-filled button: in dark an outline button is the paper surface with
 * its line, like every other second button (the shared .ui-btn), never the kit's 30% grey (bg-input/30), which
 * read as disabled. jsdom draws no ::before, so this pins the rules; build/evidence/area-11-answers/pairs/12-*
 * show the result in every place a student meets the kind.
 */
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

const theme = readFileSync('components/approved-ui-theme.css', 'utf8');
const rule = (selectorPart: string) => {
  const at = theme.indexOf(selectorPart);
  expect(at, selectorPart).toBeGreaterThan(-1);
  return theme.slice(at, theme.indexOf('}', at) + 1);
};

describe('the outline button in dark', () => {
  it('is the paper surface with its line: the kit outline kind, the ink outline and the plan card quiet button', () => {
    const fill = rule('.dark .nsu-kobra [data-slot=button][data-variant=outline]:before,');
    expect(fill).toContain('.dark .nsu-kobra .nsu-ink-outline:before');
    expect(fill).toContain('.dark .nsu-kobra .nsu-plan-card [data-variant=default]:before');
    expect(fill).toMatch(/\{background:var\(--surface-paper\);border-color:var\(--input\)\}$/);
  });

  it('is pressed or hovered with the shared hover tint over the paper, not a lighter grey', () => {
    const hover = rule('.dark .nsu-kobra [data-slot=button][data-variant=outline]:hover:before');
    expect(hover).toContain('background:linear-gradient(var(--hover-tint),var(--hover-tint)),var(--surface-paper)');
  });

  it('keeps no grey fill for the ink outline in dark', () => {
    expect(theme).not.toMatch(/\.dark \.nsu-kobra \.nsu-ink-outline:before[^{]*\{background:color-mix\(in oklab,var\(--input\) 30%/);
  });
});
