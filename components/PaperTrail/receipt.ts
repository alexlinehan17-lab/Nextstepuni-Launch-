/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — end-of-loop receipt. A compact, shareable summary of one Full
 * Loop session: date, paper, questions worked, time, average self-mark, gaps
 * flagged. Anonymous by construction — no name, no uid, ever.
 *
 * composeReceipt() is a pure layout function (unit-tested in
 * test/ptReceipt.test.ts); drawReceipt() paints that layout onto a canvas in the
 * system's look (one typeface, ink on white, figures in the mono, the wordmark) —
 * no external libraries.
 */

import { type GapKind } from './attemptStore';
import { COLORS } from '../../design/tokens';

export interface LoopReceiptStats {
  /** ISO date of the session, e.g. "2026-07-07". */
  dateIso: string;
  /** e.g. "Biology · 2023". */
  paperTitle: string;
  /** e.g. "Paper One · Higher". */
  paperDetail?: string;
  questionsWorked: number;
  questionsTotal: number;
  /** Whole-loop time in seconds (0 = unknown). */
  totalSec: number;
  /** Average self-mark percentage, or null when nothing was marked. */
  avgPct: number | null;
  gaps: Partial<Record<GapKind, number>>;
}

export interface ReceiptLayout {
  header: string;
  date: string;
  title: string;
  detail?: string;
  /** The hero number, e.g. "72%" (or "—" when nothing was marked). */
  score: string;
  /** true → the hero renders in success green; false → accent orange. */
  scoreIsGood: boolean;
  rows: { label: string; value: string }[];
  footer: string;
}

const GAP_SHORT: Record<GapKind, string> = {
  content: 'content',
  process: 'method',
  careless: 'careless',
  timing: 'timing',
};

/** "2026-07-07" → "7 July 2026" (falls back to the raw string). */
export function prettyDate(dateIso: string): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(dateIso);
  if (!m) return dateIso;
  const months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const month = months[Number(m[2]) - 1];
  return month ? `${Number(m[3])} ${month} ${m[1]}` : dateIso;
}

export function formatDuration(totalSec: number): string {
  if (!Number.isFinite(totalSec) || totalSec <= 0) return '—';
  const mins = Math.round(totalSec / 60);
  if (mins < 1) return 'under a minute';
  if (mins < 60) return `${mins} min`;
  const h = Math.floor(mins / 60);
  const m = mins % 60;
  return m ? `${h} h ${m} min` : `${h} h`;
}

export function formatGaps(gaps: Partial<Record<GapKind, number>>): string {
  const parts = (Object.entries(gaps) as [GapKind, number][])
    .filter(([, n]) => n > 0)
    .sort((a, b) => b[1] - a[1])
    .map(([g, n]) => `${n}× ${GAP_SHORT[g]}`);
  return parts.length ? parts.join(', ') : 'none flagged';
}

/** Pure layout: the exact text the receipt carries, with no student identity. */
export function composeReceipt(stats: LoopReceiptStats): ReceiptLayout {
  return {
    header: 'THE FULL LOOP · RECEIPT',
    date: prettyDate(stats.dateIso),
    title: stats.paperTitle,
    ...(stats.paperDetail ? { detail: stats.paperDetail } : {}),
    score: stats.avgPct == null ? '—' : `${stats.avgPct}%`,
    scoreIsGood: stats.avgPct != null && stats.avgPct >= 66,
    rows: [
      { label: 'Questions worked', value: `${stats.questionsWorked} of ${stats.questionsTotal}` },
      { label: 'Time', value: formatDuration(stats.totalSec) },
      { label: 'Average self-mark', value: stats.avgPct == null ? '—' : `${stats.avgPct}%` },
      { label: 'Gaps flagged', value: formatGaps(stats.gaps) },
    ],
    footer: 'Self-marked against the official SEC marking scheme · Paper Trail',
  };
}

// ─── canvas rendering (the system's look, before-building 2) ───────────
// One typeface (ABC Diatype), ink on white, figures in the mono (Departure Mono), the wordmark with its
// orange full stop, a 1px line round the edge. The score is ink: it no longer turns green or orange
// (scoreIsGood stays in the layout, unused here). Values from the agreed picture (.bb-rc in gen.py).

const SANS = '"ABC Diatype", "DM Sans", system-ui, sans-serif';
const MONO = '"Departure Mono", ui-monospace, Menlo, monospace';
const INK = '#171717';
const INK_2 = '#575757';
const INK_3 = '#6b6b6b';
const HAIRLINE = '#e5e5e5';
const LINE = '#d6d6d6';
const ORANGE = COLORS.accent;

const W = 640;
const SCALE = 2; // retina-crisp PNG
const PAD = 40;

/** The faces the picture is drawn in; a canvas draws a web font only once it has loaded. */
export async function loadReceiptFonts(): Promise<void> {
  const fonts = typeof document !== 'undefined' ? document.fonts : undefined;
  if (!fonts?.load) return;
  await Promise.all([`400 29px ${SANS}`, `700 19px ${SANS}`, `400 13px ${MONO}`].map(font => fonts.load(font).catch(() => [])));
}

/** Text with CSS-style tracking (px): the canvas's own letterSpacing where it has one, else letter by letter. */
function fillTracked(ctx: CanvasRenderingContext2D, text: string, x: number, y: number, tracking: number, align: 'left' | 'right') {
  const spaced = ctx as CanvasRenderingContext2D & { letterSpacing?: string };
  const width = measureTracked(ctx, text, tracking);
  let at = align === 'right' ? x - width : x;
  ctx.textAlign = 'left';
  if (!tracking) { ctx.fillText(text, at, y); return; }
  if (typeof spaced.letterSpacing === 'string') {
    spaced.letterSpacing = `${tracking}px`;
    ctx.fillText(text, at, y);
    spaced.letterSpacing = '0px';
    return;
  }
  for (const ch of text) { ctx.fillText(ch, at, y); at += ctx.measureText(ch).width + tracking; }
}

function measureTracked(ctx: CanvasRenderingContext2D, text: string, tracking: number): number {
  return ctx.measureText(text).width + tracking * [...text].length;
}

/** The baseline of a line box `lineHeight` tall whose top is `top`, as CSS places it (half-leading). */
function baselineIn(ctx: CanvasRenderingContext2D, top: number, lineHeight: number, size: number): number {
  const m = ctx.measureText('Hg');
  const ascent = m.fontBoundingBoxAscent || size * 0.8;
  const descent = m.fontBoundingBoxDescent || size * 0.2;
  return top + (lineHeight - (ascent + descent)) / 2 + ascent;
}

/** Paint the composed layout onto a canvas. Exported for reuse/preview. */
export function drawReceipt(canvas: HTMLCanvasElement, layout: ReceiptLayout): boolean {
  const rowH = 46; // 12 + 20 + 13, and its hairline
  const height = PAD + 16 + 28 + 33 + (layout.detail ? 4 + 21 : 0) + 22 + 56 + 26 + 1 + layout.rows.length * rowH + 22 + 20 + 27;
  canvas.width = W * SCALE;
  canvas.height = height * SCALE;
  const ctx = canvas.getContext('2d');
  if (!ctx) return false;
  ctx.scale(SCALE, SCALE);
  ctx.textBaseline = 'alphabetic';

  // White, with a 1px line round the edge.
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, W, height);
  ctx.strokeStyle = LINE;
  ctx.lineWidth = 1;
  ctx.strokeRect(0.5, 0.5, W - 1, height - 1);

  const left = PAD;
  const right = W - PAD;
  let top = PAD;

  // The label (small capitals) and the date in the mono, on one baseline.
  ctx.font = `400 12px ${SANS}`;
  ctx.fillStyle = INK_3;
  const labelBase = baselineIn(ctx, top, 16, 12);
  fillTracked(ctx, layout.header.toUpperCase(), left, labelBase, 1.2, 'left');
  ctx.font = `400 13px ${MONO}`;
  ctx.fillStyle = INK_2;
  fillTracked(ctx, layout.date, right, labelBase, 0.26, 'right');
  top += 16 + 28;

  // The paper, and its detail.
  ctx.font = `400 29px ${SANS}`;
  ctx.fillStyle = INK;
  fillTracked(ctx, layout.title, left, baselineIn(ctx, top, 33, 29), -1.16, 'left');
  top += 33;
  if (layout.detail) {
    top += 4;
    ctx.font = `400 15px ${SANS}`;
    ctx.fillStyle = INK_2;
    fillTracked(ctx, layout.detail, left, baselineIn(ctx, top, 21, 15), 0, 'left');
    top += 21;
  }
  top += 22;

  // The score, in ink; its % small beside it on the same baseline.
  const pct = layout.score.endsWith('%');
  const figure = pct ? layout.score.slice(0, -1) : layout.score;
  ctx.font = `400 56px ${SANS}`;
  ctx.fillStyle = INK;
  const scoreBase = baselineIn(ctx, top, 56, 56);
  fillTracked(ctx, figure, left, scoreBase, -3.08, 'left');
  if (pct) {
    const after = left + measureTracked(ctx, figure, -3.08) + 3;
    ctx.font = `400 24px ${SANS}`;
    fillTracked(ctx, '%', after, scoreBase, 0, 'left');
  }
  top += 56 + 26;

  // The rows, ruled by hairlines: the label at the left, the figure in the mono at the right.
  ctx.fillStyle = HAIRLINE;
  ctx.fillRect(left, top, right - left, 1);
  top += 1;
  for (const row of layout.rows) {
    ctx.font = `400 15px ${SANS}`;
    ctx.fillStyle = INK_2;
    const base = baselineIn(ctx, top + 12, 20, 15);
    fillTracked(ctx, row.label, left, base, 0, 'left');
    ctx.font = `400 14px ${MONO}`;
    ctx.fillStyle = INK;
    fillTracked(ctx, row.value, right, base, 0.28, 'right');
    top += 45;
    ctx.fillStyle = HAIRLINE;
    ctx.fillRect(left, top, right - left, 1);
    top += 1;
  }
  top += 22;

  // The foot: the line at the left, the wordmark (with its orange full stop) at the right.
  ctx.font = `400 13px ${SANS}`;
  ctx.fillStyle = INK_3;
  const footBase = baselineIn(ctx, top, 20, 13);
  fillTracked(ctx, layout.footer, left, footBase, 0, 'left');
  ctx.font = `700 19px ${SANS}`;
  const dotWidth = measureTracked(ctx, '.', -0.817);
  const wordWidth = measureTracked(ctx, 'nextstepuni', -0.817);
  ctx.fillStyle = INK;
  fillTracked(ctx, 'nextstepuni', right - dotWidth - wordWidth, footBase, -0.817, 'left');
  ctx.fillStyle = ORANGE;
  fillTracked(ctx, '.', right - dotWidth, footBase, -0.817, 'left');
  return true;
}

/** Compose, draw and download the receipt PNG, once its faces have loaded. Resolves false when the
 *  canvas pipeline is unavailable (the caller shows a quiet failure line). */
export async function downloadReceipt(stats: LoopReceiptStats): Promise<boolean> {
  try {
    await loadReceiptFonts();
    const layout = composeReceipt(stats);
    const canvas = document.createElement('canvas');
    if (!drawReceipt(canvas, layout)) return false;
    const trigger = (url: string, revoke: boolean) => {
      const a = document.createElement('a');
      a.href = url;
      a.download = `full-loop-receipt-${stats.dateIso}.png`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      if (revoke) setTimeout(() => URL.revokeObjectURL(url), 5000);
    };
    if (canvas.toBlob) {
      canvas.toBlob(blob => {
        if (blob) trigger(URL.createObjectURL(blob), true);
      }, 'image/png');
    } else {
      trigger(canvas.toDataURL('image/png'), false);
    }
    return true;
  } catch {
    return false;
  }
}
