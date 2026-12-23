/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A report's cover on the public pages. A cover drawn on white was a white patch on the dark page (Alex,
 * 22 Dec 2026: "the white just doesn't fit when in dark mode"), so a report carries a second drawing with a
 * clear background and the theme picks which one shows.
 */
import React from 'react';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { RESEARCH_ENTRIES } from '../components/research/entries';
import { ReportCover } from '../components/research/ReportCover';

const inPublic = (src: string) => resolve(__dirname, '..', 'public', '.' + src);

describe('a report\'s cover', () => {
  it('draws one picture for each theme, and fetches neither until it is shown', () => {
    const { container } = render(<ReportCover cover={{ src: '/light.jpg', darkSrc: '/dark.png', alt: 'A map', width: 960, height: 1200 }} />);
    const [light, dark] = [...container.querySelectorAll('img')];
    expect(container.querySelectorAll('img')).toHaveLength(2);
    expect(light).toHaveClass('report-cover-light');
    expect(light).toHaveAttribute('src', '/light.jpg');
    expect(dark).toHaveClass('report-cover-dark');
    expect(dark).toHaveAttribute('src', '/dark.png');
    for (const img of [light, dark]) {
      expect(img).toHaveAttribute('loading', 'lazy');
      expect(img).toHaveAttribute('alt', 'A map');
      expect(img).toHaveAttribute('width', '960');
    }
  });

  it('shows only the page\'s own drawing: the theme class on <html> hides the other', () => {
    const css = readFileSync(resolve(__dirname, '..', 'components/research/report-cover.css'), 'utf8').replace(/\s+/g, ' ');
    expect(css).toContain(':root.dark .report-cover-light, :root:not(.dark) .report-cover-dark { display: none; }');
  });

  it('is a single picture when a report has no dark drawing', () => {
    const { container } = render(<ReportCover cover={{ src: '/light.jpg', alt: 'A map', width: 960, height: 1200 }} alt="" width={90} height={113} />);
    const imgs = container.querySelectorAll('img');
    expect(imgs).toHaveLength(1);
    expect(imgs[0]).toHaveAttribute('alt', '');
    expect(imgs[0]).toHaveAttribute('width', '90');
    expect(imgs[0].className).toBe('');
  });

  it('has every listed cover on disk, and each dark cover has a clear background', () => {
    for (const { title, cover } of RESEARCH_ENTRIES) {
      expect(existsSync(inPublic(cover.src)), `${title}: ${cover.src}`).toBe(true);
      // Words that are true of both drawings: in the dark the shading runs the other way.
      expect(cover.alt, title).not.toMatch(/\b(dark|light)(er|est)?\b/i);
      if (!cover.darkSrc) continue;
      expect(cover.darkSrc, title).toMatch(/\.png$/);
      const png = readFileSync(inPublic(cover.darkSrc));
      // A PNG's header names its colour type at byte 25: 3 is a palette (clear through a tRNS chunk), 4 and 6 carry alpha.
      expect([3, 4, 6], title).toContain(png[25]);
      if (png[25] === 3) expect(png.includes(Buffer.from('tRNS')), `${title}: no clear colour in the palette`).toBe(true);
      expect(png.readUInt32BE(16) / png.readUInt32BE(20), title).toBeCloseTo(cover.width / cover.height, 5);
    }
  });
});
