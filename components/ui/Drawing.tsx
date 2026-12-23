/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A picture cut to the drawing's own edges (data/drawingEdges.ts), so drawings stand at one visual weight and line
 * up, whatever room their files leave round them. The artwork stands bare: no tile, no patch (Alex, 25 Nov 2026).
 */
import type { CSSProperties } from 'react';
import { DRAWING_EDGES } from '../../data/drawingEdges';
import { getSubjectStarCrew } from '../../data/subjectStarCrew';
import ThemeArtwork from '../ThemeArtwork';
import './drawing.css';

/** The box keeps this much clear round the drawing, for the fine pale line it carries in dark, and gives it back as a
 * negative margin, so the drawing still takes up exactly its own size. */
const EDGE = 4;

export interface DrawingFit {
  /** `size` squared is the drawing's area in px, so a wide drawing and a tall one look as big as each other. */
  size?: number;
  /** Never wider or taller than this. Give a height alone to stand a drawing at exactly that height. */
  maxWidth?: number;
  maxHeight?: number;
}

export function Drawing({ src, size, maxWidth = Infinity, maxHeight = Infinity, className = '', eager = false }: DrawingFit & { src: string; className?: string; eager?: boolean }) {
  const [fileWidth, fileHeight, left, top, right, bottom] = DRAWING_EDGES[src] ?? [1, 1, 0, 0, 1, 1];
  const [w, h] = [right - left, bottom - top];
  const limit = Math.min(size ? size / Math.sqrt(w * h) : Infinity, maxWidth / w, maxHeight / h);
  const scale = Number.isFinite(limit) ? limit : 48 / Math.max(w, h);
  const box: CSSProperties = { width: Math.round(w * scale) + 2 * EDGE, height: Math.round(h * scale) + 2 * EDGE, margin: -EDGE };
  const picture: CSSProperties = { width: fileWidth * scale, height: fileHeight * scale, left: EDGE - left * scale, top: EDGE - top * scale };
  return (
    <span className={`ui-drawing ${className}`.trim()} style={box} aria-hidden="true">
      <ThemeArtwork src={src} transparentBackground alt="" style={picture} loading={eager ? 'eager' : 'lazy'} decoding="async" draggable={false} />
    </span>
  );
}

/** A subject's Star Crew character, or its first two letters where it has none. */
export function SubjectDrawing({ subject, ...fit }: DrawingFit & { subject: string; className?: string; eager?: boolean }) {
  const artwork = getSubjectStarCrew(subject);
  if (artwork) return <Drawing src={artwork.src} {...fit} />;
  return <span className={`ui-drawing-letters t-row ${fit.className ?? ''}`.trim()} aria-hidden="true">{subject.trim().slice(0, 2).toLocaleUpperCase()}</span>;
}

/** How far along something is, as a few short marks in a row: ink for reached. The words beside it say the same. */
export function StepMarks({ reached, total = 4, className = '' }: { reached: number; total?: number; className?: string }) {
  return (
    <span className={`ui-steps ${className}`.trim()} aria-hidden="true">
      {Array.from({ length: total }, (_, index) => <i key={index} data-on={index < reached ? '' : undefined} />)}
    </span>
  );
}
