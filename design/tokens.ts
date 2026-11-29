/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Design tokens — the TypeScript mirror of the token home (the :root and
 * .dark blocks of index.css) for colour hex strings used in
 * places Tailwind classes can't reach: inline `style={{}}` props, SVG
 * `fill=` / `stroke=` attributes, Framer Motion values, and any other
 * runtime-dynamic hex literal.
 *
 * For Tailwind-class consumers see `tailwind.config.ts` (`accent`,
 * `accentDark`, `accentTint`, `success`, etc.).
 *
 * For CSS-variable consumers (e.g., `bg-[var(--accent-hex)]`) see the
 * `:root` block in `index.css`.
 *
 * All three layers must stay in sync. When changing a colour, update all
 * three — and update CLAUDE.md's design system section.
 *
 * Pivot history:
 *  - teal → the retired orange
 *  - introduced `success` (green) as a distinct semantic — orange does
 *    NOT carry "good/correct/complete" semantics.
 *  - the retired orange → #eb692a (Oct 2026): one orange, the Kobra theme's
 *    --nsu-orange, also on :root in index.css.
 */

export const COLORS = {
  accent: '#eb692a',
  accentDark: '#B54D14',
  accentTint: '#FDEEDF',
  accentDarkText: '#8C3A0E',
  success: '#3A8D5F',
  successTint: '#E8F2EC',
  successDarkText: '#1F5F3E',
  border: '#1A1A1A',
} as const;

export type ColorToken = keyof typeof COLORS;

/** Motion durations for Web Animations, which cannot read a CSS variable's time: the mirror of
 *  index.css --t-step (a flow's step sliding in) and --t-move (the box gliding to its new height). */
export const MOTION = { stepMs: 320, moveMs: 260 } as const;

/** The laptop page, the mirror of index.css --page-cap and --page-m: the room beside the sidebar less
 *  48px at each side, up to 1280px, centred. `laptopPageWidth(room)` is the width a laptop page takes. */
export const LAPTOP_PAGE = { capPx: 1280, marginPx: 48 } as const;
export const laptopPageWidth = (roomPx: number): number => Math.min(LAPTOP_PAGE.capPx, roomPx - 2 * LAPTOP_PAGE.marginPx);

/** The one orange at an alpha, for places a CSS variable cannot reach (SVG
 *  presentation attributes, canvas). In CSS write rgba(var(--nsu-orange-rgb), a). */
export const accentRgba = (alpha: number): string => `rgba(235, 105, 42, ${alpha})`;
