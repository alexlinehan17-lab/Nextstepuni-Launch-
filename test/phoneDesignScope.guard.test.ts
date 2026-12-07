/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A laptop layout switched on by window width must not reach a phone-design device.
 *
 * Which design a screen draws is decided by the DEVICE (hooks/useMobileAppDesign.ts: the app, an iPhone,
 * an iPad, an Android device draw the phone design at any width). The side menu and a stylesheet's
 * `@media (min-width: 768px)` go by WINDOW WIDTH. On an iPad held upright (820 wide, a 556pt column beside
 * the side menu) the two disagreed: the phone design was drawn with laptop rules on top of it, and about
 * eight screens broke (headlines one word per line, grade menus over subject names, the bar's label cut
 * off under the side menu). Seen in the iPad simulator, 3 Dec 2026.
 *
 * The rule: index.tsx marks <html> with `app-phone-design` at boot when the device rule says "phone
 * design", and every style rule inside an `@media` block that starts at 768px or wider also requires that
 * mark to be absent, with a zero-specificity scope so the cascade does not change:
 *
 *   @media (min-width: 768px) {
 *     :where(:root:not(.app-phone-design)) .pp7-split { display: grid; ... }
 *   }
 *
 * This guard scans every stylesheet under components/. It is a ratchet: the stylesheets that had unscoped
 * laptop rules when the rule was made, and still draw correctly on an iPad, are listed in
 * test/fixtures/phoneDesignScopeBaseline.json with how many such rules each had. A file may only go down.
 * To record a file going down (or leaving the list), run
 *
 *   PHONE_DESIGN_SCOPE_UPDATE=1 npx vitest run test/phoneDesignScope.guard.test.ts
 *
 * which lowers the baseline and never raises it. A rule that goes by width on every device on purpose
 * (Future Finder's compare bar, fixed to the screen's foot, which would run under the side menu from 768px)
 * stays counted, with a comment beside it saying why. In a component, choose laptop markup with
 * useMobileAppDesign(), as the screens it names do.
 */
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { describe, expect, it } from 'vitest';
import { APP_PHONE_DESIGN_CLASS } from '../hooks/useMobileAppDesign';

const ROOT = process.cwd();
const BASELINE_FILE = join(ROOT, 'test/fixtures/phoneDesignScopeBaseline.json');
const SCAN_DIR = 'components';
const SKIP_DIRS = new Set(['node_modules', 'dist']);
/** The narrowest window that is a laptop layout's (navigation.md: the side menu and the laptop bar start here). */
const LAPTOP_FROM = 768;
const SCOPED = new RegExp(`:not\\(\\s*\\.${APP_PHONE_DESIGN_CLASS}\\s*\\)`);

/** True when an @media prelude switches something on at LAPTOP_FROM px or wider. */
function isLaptopQuery(prelude: string): boolean {
  const query = prelude.toLowerCase();
  const widths = [
    ...query.matchAll(/min-width\s*:\s*([\d.]+)px/g),
    ...query.matchAll(/\bwidth\s*>=?\s*([\d.]+)px/g),
    ...query.matchAll(/([\d.]+)px\s*<=?\s*width\b/g),
  ].map(match => Number(match[1]));
  return widths.some(width => width >= LAPTOP_FROM);
}

/** Splits a selector list at its top-level commas (not those inside :is(), :not(), [attr="a,b"]). */
function selectors(list: string): string[] {
  const out: string[] = [];
  let depth = 0;
  let current = '';
  for (const ch of list) {
    if (ch === '(' || ch === '[') depth += 1;
    if (ch === ')' || ch === ']') depth -= 1;
    if (ch === ',' && depth === 0) { out.push(current.trim()); current = ''; continue; }
    current += ch;
  }
  out.push(current.trim());
  return out.filter(Boolean);
}

/** Comments and strings blanked in one pass (same length, so offsets and line numbers hold). One pass on
 *  purpose: a regular expression for strings backtracks without end on the compiled runtime stylesheet's
 *  escaped selectors (`.md\:pt-\[73px\]`). */
function blankCommentsAndStrings(source: string): string {
  const out = source.split('');
  const blank = (from: number, to: number, fill: string) => { for (let k = from; k < to; k += 1) if (out[k] !== '\n') out[k] = fill; };
  for (let i = 0; i < out.length; i += 1) {
    const ch = out[i];
    if (ch === '\\') { i += 1; continue; }
    if (ch === '/' && out[i + 1] === '*') {
      const end = source.indexOf('*/', i + 2);
      const stop = end < 0 ? out.length : end + 2;
      blank(i, stop, ' ');
      i = stop - 1;
    } else if (ch === '"' || ch === "'") {
      let k = i + 1;
      while (k < out.length && out[k] !== ch && out[k] !== '\n') k += out[k] === '\\' ? 2 : 1;
      blank(i, Math.min(k + 1, out.length), 'x');
      i = k;
    }
  }
  return out.join('');
}

/** Every selector of a style rule inside a laptop @media block that lacks the phone-design scope. */
function unscopedLaptopRules(source: string): { selector: string; line: number }[] {
  const text = blankCommentsAndStrings(source);
  const found: { selector: string; line: number }[] = [];
  const stack: { laptop: boolean; rule: boolean }[] = [];
  let start = 0;
  let counted = 0;
  let line = 1;
  const lineAt = (offset: number) => { for (; counted < offset; counted += 1) if (text[counted] === '\n') line += 1; return line; };
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (ch === '{') {
      const prelude = text.slice(start, i).trim();
      const inLaptop = stack.some(level => level.laptop);
      const inRule = stack.some(level => level.rule);
      if (prelude.startsWith('@')) {
        stack.push({ laptop: prelude.startsWith('@media') && isLaptopQuery(prelude), rule: false });
      } else {
        if (inLaptop && !inRule && !/^(from|to|\d+%)/.test(prelude)) {
          const raw = text.slice(start, i);
          const line = lineAt(start + raw.length - raw.trimStart().length);
          for (const selector of selectors(prelude)) {
            if (!SCOPED.test(selector)) found.push({ selector: selector.replace(/\s+/g, ' '), line });
          }
        }
        stack.push({ laptop: false, rule: true });
      }
      start = i + 1;
    } else if (ch === '}') {
      stack.pop();
      start = i + 1;
    } else if (ch === ';' && !stack.some(level => level.rule)) {
      start = i + 1;
    }
  }
  return found;
}

function walk(dir: string, files: string[]) {
  for (const name of readdirSync(dir)) {
    if (SKIP_DIRS.has(name) || name.startsWith('.')) continue;
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path, files);
    else if (name.endsWith('.css')) files.push(path);
  }
}

function scan(): Record<string, { count: number; first: { selector: string; line: number } }> {
  const files: string[] = [];
  walk(join(ROOT, SCAN_DIR), files);
  const result: Record<string, { count: number; first: { selector: string; line: number } }> = {};
  for (const file of files) {
    const found = unscopedLaptopRules(readFileSync(file, 'utf8'));
    if (found.length) result[relative(ROOT, file).split(sep).join('/')] = { count: found.length, first: found[0] };
  }
  return result;
}

describe('a laptop layout switched on by width does not reach a phone-design device', () => {
  it('reads @media blocks and selectors the way the browser does', () => {
    expect(isLaptopQuery('@media (min-width: 768px)')).toBe(true);
    expect(isLaptopQuery('@media(min-width:1024px) and (max-height:800px)')).toBe(true);
    expect(isLaptopQuery('@media (width >= 900px)')).toBe(true);
    expect(isLaptopQuery('@media (min-width: 640px)')).toBe(false);
    expect(isLaptopQuery('@media (max-width: 767px)')).toBe(false);
    expect(isLaptopQuery('@media (hover: hover) and (pointer: fine)')).toBe(false);
    const css = [
      '.a { color: red; }',
      '/* @media (min-width: 768px) { .comment { } } */',
      '@media (min-width: 768px) {',
      '  .b, .c:is(.d, .e) { display: grid; }',
      '  :where(:root:not(.app-phone-design)) .f, :where(:root:not(.app-phone-design)) .g { display: grid; }',
      '  @supports (display: grid) { .h { display: grid; } }',
      '}',
      '@media (min-width: 640px) { .i { display: grid; } }',
      '@keyframes k { from { opacity: 0; } to { opacity: 1; } }',
    ].join('\n');
    expect(unscopedLaptopRules(css).map(rule => rule.selector)).toEqual(['.b', '.c:is(.d, .e)', '.h']);
    expect(unscopedLaptopRules(css)[0].line).toBe(4);
  });

  it('marks the page at boot from the device rule, beside native-ios', () => {
    const boot = readFileSync(join(ROOT, 'index.tsx'), 'utf8');
    expect(boot).toMatch(/markAppPhoneDesign\(\)/);
    expect(APP_PHONE_DESIGN_CLASS).toBe('app-phone-design');
  });

  it('lets no stylesheet add a laptop rule that a phone-design device would also draw', () => {
    const current = scan();
    const baseline = (JSON.parse(readFileSync(BASELINE_FILE, 'utf8')) as { files: Record<string, number> }).files;
    const grew = Object.entries(current)
      .filter(([path, { count }]) => count > (baseline[path] ?? 0))
      .map(([path, { count, first }]) => `  ${path}: ${count} unscoped (allowed ${baseline[path] ?? 0}); for example line ${first.line}: ${first.selector}`);
    if (process.env.PHONE_DESIGN_SCOPE_UPDATE === '1' && !grew.length) {
      const lowered = Object.fromEntries(Object.keys(baseline).sort()
        .map(path => [path, Math.min(baseline[path], current[path]?.count ?? 0)] as const)
        .filter(([, count]) => count > 0));
      writeFileSync(BASELINE_FILE, `${JSON.stringify({
        about: 'Ratchet for test/phoneDesignScope.guard.test.ts: style rules inside an @media block from 768px up that an iPad (a phone-design device) would also draw, per stylesheet. Counts may only go down.',
        files: lowered,
      }, null, 1)}\n`);
    }
    expect(grew, [
      'A laptop layout here is switched on by window width alone, so an iPad (which draws the phone design,',
      'hooks/useMobileAppDesign.ts) would draw it too, squeezed into the column beside the side menu.',
      'Inside the @media block, start each selector with the phone-design scope:',
      '  :where(:root:not(.app-phone-design)) .your-class { ... }',
      'In a component, choose laptop markup with useMobileAppDesign() rather than useIsMobile, matchMedia or md:/lg: classes.',
      'Stylesheets with new unscoped laptop rules:',
      ...grew,
    ].join('\n')).toEqual([]);
  });

  it('keeps the baseline honest: a file that is now scoped leaves it', () => {
    const current = scan();
    const baseline = (JSON.parse(readFileSync(BASELINE_FILE, 'utf8')) as { files: Record<string, number> }).files;
    const stale = Object.entries(baseline)
      .filter(([path, count]) => (current[path]?.count ?? 0) < count)
      .map(([path, count]) => `  ${path}: baseline ${count}, now ${current[path]?.count ?? 0}`);
    expect(stale, [
      'These stylesheets have fewer unscoped laptop rules than the baseline records. Lower it (it never rises):',
      '  PHONE_DESIGN_SCOPE_UPDATE=1 npx vitest run test/phoneDesignScope.guard.test.ts',
      ...stale,
    ].join('\n')).toEqual([]);
  });
});
