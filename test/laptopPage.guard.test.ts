/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * One laptop page (index.css --page-w / --page-max; the skill's tokens.md, "The laptop page").
 *
 * Alex, 29 November 2026, shown every student laptop screen today and spread out: "I think wow, amazing
 * they all look better in the Spread out view, so implement that". The rule: a laptop screen uses the room
 * beside the sidebar less 48px at each side, sidebar open or closed, and stops at 1280px on a very wide
 * window. Before it, each screen typed its own width (936px, 1040px, 1140px, ...), which is why each
 * screen sat in its own narrow column. This guard fails when a stylesheet types a NEW laptop-sized width
 * (a `width` or `max-width` of 880 to 1279px, bare or as the first number of a `min()`): use
 * `width: var(--page-w)` (or `max-width: var(--page-max)` with `padding-inline: var(--page-m)`).
 *
 * Dialogs and a few legacy places still type one, so it is a ratchet: test/fixtures/laptopPageBaseline.json
 * records how many each file has, and a file may only go down. To record a file going down, run
 *
 *   LAPTOP_PAGE_UPDATE=1 npx vitest run test/laptopPage.guard.test.ts
 *
 * which lowers the baseline and never raises it.
 *
 * A component types a width too: a Tailwind class of 880 to 1279px (`max-w-[1140px]`, `w-[min(936px,...)]`),
 * the named classes that land there (`max-w-4xl` 896px, `max-w-5xl` 1024px, `max-w-6xl` 1152px) or an inline
 * style (`maxWidth: 1240`). The Launchpad's tool frame typed two of these and so decided how wide every tool
 * was; on a laptop it now takes `.frame-laptop-page` (components/ui/frame.css). The same ratchet counts them.
 */
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { describe, expect, it } from 'vitest';
import { LAPTOP_PAGE, laptopPageWidth } from '../design/tokens';

const ROOT = process.cwd();
const BASELINE_FILE = join(ROOT, 'test/fixtures/laptopPageBaseline.json');
const SKIP_DIRS = new Set(['node_modules', 'dist', 'capture-harness', 'landing']);
/** Compiled third-party CSS, not ours to write. */
const SKIP_FILES = new Set(['components/approved-ui-runtime.css']);

/** A width or max-width DECLARATION (not a media query's condition) of 880 to 1279px. */
const TYPED_WIDTH = /(?<![(\w-])(?:max-)?width\s*:\s*(?:min\(\s*)?(?:8[89]\d|9\d\d|1[01]\d\d|12[0-7]\d)px/g;

function countTypedWidths(css: string): number {
  return (css.replace(/\/\*[\s\S]*?\*\//g, ' ').match(TYPED_WIDTH) ?? []).length;
}

/** The same widths typed in a component: a Tailwind width class, a named one that lands there, an inline style. */
const TYPED_IN_CODE = /(?<![\w-])(?:max-)?w-\[(?:min\(\s*)?(?:8[89]\d|9\d\d|1[01]\d\d|12[0-7]\d)px|(?<![\w-])max-w-(?:4xl|5xl|6xl)(?![\w-])|(?<![\w-])(?:maxWidth|width)\s*:\s*['"]?(?:8[89]\d|9\d\d|1[01]\d\d|12[0-7]\d)(?:px)?(?!\d)/g;

function countTypedWidthsInCode(code: string): number {
  const bare = code.replace(/\/\*[\s\S]*?\*\//g, ' ').replace(/(^|[^:'"`\\])\/\/.*$/gm, '$1');
  return (bare.match(TYPED_IN_CODE) ?? []).length;
}

function walk(dir: string, files: string[]) {
  for (const name of readdirSync(dir)) {
    if (SKIP_DIRS.has(name) || name.startsWith('.')) continue;
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path, files);
    else if (name.endsWith('.css') || name.endsWith('.tsx')) files.push(path);
  }
}

function scan(): Record<string, number> {
  const files: string[] = [join(ROOT, 'index.css')];
  walk(join(ROOT, 'components'), files);
  const result: Record<string, number> = {};
  for (const file of files) {
    const path = relative(ROOT, file).split(sep).join('/');
    if (SKIP_FILES.has(path)) continue;
    const text = readFileSync(file, 'utf8');
    const n = path.endsWith('.tsx') ? countTypedWidthsInCode(text) : countTypedWidths(text);
    if (n) result[path] = n;
  }
  return result;
}

describe('one laptop page width', () => {
  it('catches a typed laptop width and leaves media queries, small widths and the token alone', () => {
    expect(countTypedWidths('.a { width: min(936px, 100% - 48px); } .b{max-width:1140px} .c { width: 1040px }')).toBe(3);
    expect(countTypedWidths('@media (max-width: 1099px) { .a { width: 560px } } @media(min-width:1000px){.b{max-width:320px}}')).toBe(0);
    expect(countTypedWidths('.a { width: var(--page-w); } .b { max-width: var(--page-max); } /* width: 936px */')).toBe(0);
  });

  it('catches a typed laptop width in a component, and leaves small widths, comments and the frame class alone', () => {
    expect(countTypedWidthsInCode('<main className={`w-full ${wide ? "max-w-[1140px]" : "max-w-4xl"}`} style={{ maxWidth: 1240 }} />')).toBe(3);
    expect(countTypedWidthsInCode('<div className="w-[min(936px,100%)] md:max-w-5xl" />')).toBe(2);
    expect(countTypedWidthsInCode('<div className="frame-laptop-page max-w-3xl w-[640px]" style={{ maxWidth: 620, width: 12800 }} />')).toBe(0);
    expect(countTypedWidthsInCode('// max-w-[1140px] was the frame\n{/* max-w-4xl */}<a href="https://x.test/a" className="max-w-xl" />')).toBe(0);
  });

  it('the page rule: the room less 48px at each side, up to 1280px', () => {
    expect(LAPTOP_PAGE).toEqual({ capPx: 1280, marginPx: 48 });
    expect(laptopPageWidth(1176)).toBe(1080); // 1440 window, sidebar open
    expect(laptopPageWidth(1376)).toBe(1280); // 1440 window, sidebar closed
    expect(laptopPageWidth(1016)).toBe(920); // 1280 window, sidebar open
    expect(laptopPageWidth(1664)).toBe(1280); // 1728 window, sidebar closed: the cap
    const css = readFileSync(join(ROOT, 'index.css'), 'utf8');
    expect(css).toMatch(/--page-cap:\s*1280px;/);
    expect(css).toMatch(/--page-m:\s*var\(--space-12\);/);
    expect(css).toMatch(/--page-w:\s*min\(var\(--page-cap\),\s*100% - 2 \* var\(--page-m\)\);/);
  });

  it('no stylesheet types a new laptop page width (a ratchet: counts only go down)', () => {
    const current = scan();
    if (!existsSync(BASELINE_FILE) && process.env.LAPTOP_PAGE_UPDATE === '1') {
      writeFileSync(BASELINE_FILE, `${JSON.stringify({ files: current }, null, 2)}\n`);
    }
    const baseline = (JSON.parse(readFileSync(BASELINE_FILE, 'utf8')) as { files: Record<string, number> }).files;
    const grew = Object.entries(current)
      .filter(([path, n]) => n > (baseline[path] ?? 0))
      .map(([path, n]) => `${path}: ${n} typed laptop widths (baseline ${baseline[path] ?? 0}); use var(--page-w) or var(--page-max)`);
    expect(grew).toEqual([]);
    if (process.env.LAPTOP_PAGE_UPDATE === '1') {
      const lowered = Object.fromEntries(Object.keys(baseline).sort()
        .filter(path => (current[path] ?? 0) > 0)
        .map(path => [path, Math.min(baseline[path], current[path] ?? 0)]));
      writeFileSync(BASELINE_FILE, `${JSON.stringify({ files: lowered }, null, 2)}\n`);
    }
  });
});
