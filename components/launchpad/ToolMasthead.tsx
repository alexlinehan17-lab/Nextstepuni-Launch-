import React, { createContext, useContext, useEffect, useState } from 'react';
import { X } from 'lucide-react';
import type { ToolIconKey } from '../ToolIconBlob';
import ThemeArtwork from '../ThemeArtwork';
import './launchpad.css';

/** The mobile shell owns the introduction, so nested tools don't repeat it. */
export const ToolIntroductionContext = createContext(false);

export function ToolIntroduction({ tool, title, eyebrow, subtitle, uid }: {
  tool: ToolIconKey; title: string; eyebrow: string; subtitle: string; uid?: string;
}) {
  const key = `nsu:tool-introduction:v1:${uid ?? 'guest'}:${tool}`;
  const [open, setOpen] = useState(() => {
    try { return localStorage.getItem(key) !== 'seen'; } catch { return true; }
  });
  useEffect(() => {
    // Viewing once is enough, even if the student leaves without pressing X.
    try { localStorage.setItem(key, 'seen'); } catch { /* Storage may be unavailable. */ }
  }, [key]);
  return open ? <section className="lp-first-introduction" aria-label={`${title} introduction`}>
    <ToolMasthead headingAs="h2" tool={tool} title={title} eyebrow={eyebrow} subtitle={subtitle} />
    <button className="lp-introduction-close" type="button" aria-label={`Dismiss ${title} introduction`} onClick={() => setOpen(false)}><X size={18} /></button>
  </section> : null;
}

/** The Launchpad's line drawings (4 Dec 2026): a black line and one orange shape, nothing else. In dark mode
 * their line turns white and the orange stays as drawn (Alex, 7 Dec 2026: "White line is the best"); any
 * other picture keeps the fine pale edge. */
export const LINE_DRAWINGS: ReadonlySet<string> = new Set([
  'coursework-companion', 'planner', 'paper-trail', 'future-finder-revamped', 'mark-bank', 'listening-studio',
  'war-room', 'comeback', 'points-passport', 'college-compass', 'topic-atlas', 'command-word-reflex',
  'how-they-did-it',
]);

/** Where each line drawing begins and ends in its 1254px square file: left, top, right, bottom. The files leave
 * different room round each drawing, so a box that must line drawings up needs the drawing's own edges. */
const DRAWING_FILE_SIZE = 1254;
export const DRAWING_EDGES: Readonly<Record<string, readonly [number, number, number, number]>> = {
  'mark-bank': [230, 212, 1022, 1041],
  'paper-trail': [225, 322, 1028, 932],
  'listening-studio': [226, 333, 1029, 920],
  'topic-atlas': [318, 213, 936, 1041],
  'command-word-reflex': [225, 262, 1028, 991],
  planner: [242, 314, 1036, 913],
  'war-room': [197, 282, 1010, 951],
  comeback: [225, 387, 1028, 866],
  'coursework-companion': [225, 273, 1028, 980],
  'future-finder-revamped': [243, 213, 1010, 1042],
  'college-compass': [226, 213, 1027, 1041],
  'points-passport': [322, 213, 931, 1040],
  'how-they-did-it': [225, 314, 1028, 939],
};

/** The drawing alone at one visual weight: `size` squared is its area in px, so a wide graph and a tall stamp look
 * as big as each other, kept within the widest and tallest given. */
export interface ToolArtworkFit { size: number; maxWidth?: number; maxHeight?: number }
function fitDrawing(asset: string, { size, maxWidth = Infinity, maxHeight = Infinity }: ToolArtworkFit) {
  const edges = DRAWING_EDGES[asset];
  if (!edges) return null;
  const [left, top, right, bottom] = edges;
  const [w, h] = [right - left, bottom - top];
  const scale = Math.min(size / Math.sqrt(w * h), maxWidth / w, maxHeight / h);
  const unit = 1024 / DRAWING_FILE_SIZE;
  return {
    viewBox: [left, top, w, h].map(value => (value * unit).toFixed(1)).join(' '),
    style: { width: Math.round(w * scale), height: Math.round(h * scale) },
  };
}

/** A tool's own drawing. Dark mode: white line for the Launchpad line drawings, a fine pale edge otherwise. */
export function ToolArtwork({
  tool,
  dark = false,
  className = '',
  fit,
}: {
  tool: ToolIconKey;
  dark?: boolean;
  className?: string;
  /** Cut to the drawing's own edges and sized by area (the phone's Launchpad); else the stylesheet's square. */
  fit?: ToolArtworkFit;
}) {
  // Listening Studio (the cassette) and Topic Atlas (the desk globe) have their own drawings since
  // 4 Dec 2026 (Alex's picks, design references/decisions.md); only the old CAO Simulator address borrows one.
  const asset = tool === 'cao-simulator' ? 'points-passport' : tool;
  const fitted = fit ? fitDrawing(asset, fit) : null;
  return (
    <svg
      className={`lp-artwork theme-filled-art ${LINE_DRAWINGS.has(asset) ? 'tool-line-art' : ''} ${dark ? 'filled-art-on-dark' : ''} ${className}`}
      viewBox={fitted?.viewBox ?? '100 100 824 824'}
      style={fitted?.style}
      aria-hidden="true"
    >
      <image
        href={`/assets/tools/${asset}.png`}
        width="1024"
        height="1024"
      />
    </svg>
  );
}

export default function ToolMasthead({
  tool,
  eyebrow,
  title,
  subtitle,
  children,
  mascot = false,
  headingAs: Heading = 'h1',
}: {
  tool: ToolIconKey;
  eyebrow: string;
  title: string;
  subtitle: string;
  children?: React.ReactNode;
  mascot?: boolean;
  headingAs?: 'h1' | 'h2';
}) {
  const introductionInShell = useContext(ToolIntroductionContext);
  if (introductionInShell) return children ? <>{children}</> : null;
  return (
    <header className="lp-masthead">
      <div className="lp-masthead-copy">
        <p className="lp-eyebrow">{eyebrow}</p>
        <Heading>{title}</Heading>
        <p className="lp-masthead-subtitle">{subtitle}</p>
        {children}
      </div>
      {mascot ? (
        <ThemeArtwork
          src="/assets/landing/starguy-512.png"
          alt=""
          darkSurface
          className="lp-artwork lp-mascot"
        />
      ) : (
        <ToolArtwork tool={tool} dark />
      )}
    </header>
  );
}
