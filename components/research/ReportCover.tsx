/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A report's cover picture, on the Research page and wherever else a report is linked from.
 *
 * A cover drawn on white is a white patch on the dark page, so a report can carry a second drawing for the
 * dark theme: the same picture with a clear background, which sits on the page's own colour. The theme's
 * class on <html> picks the one that shows (report-cover.css), the same switch every colour on the public
 * pages follows. Both are lazy, so the one that is not shown is never fetched.
 */
import React from 'react';
import type { ResearchEntry } from './entries';
import './report-cover.css';

interface ReportCoverProps {
  cover: ResearchEntry['cover'];
  /** Leave out to describe the picture; pass '' where the words beside it already name the report. */
  alt?: string;
  width?: number;
  height?: number;
}

export function ReportCover({ cover, alt = cover.alt, width = cover.width, height = cover.height }: ReportCoverProps) {
  if (!cover.darkSrc) return <img loading="lazy" src={cover.src} alt={alt} width={width} height={height} />;
  return (
    <>
      <img className="report-cover-light" loading="lazy" src={cover.src} alt={alt} width={width} height={height} />
      <img className="report-cover-dark" loading="lazy" src={cover.darkSrc} alt={alt} width={width} height={height} />
    </>
  );
}
