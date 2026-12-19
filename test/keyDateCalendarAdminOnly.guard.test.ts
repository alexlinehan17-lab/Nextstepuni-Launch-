/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The admin's key date calendar is for the admin alone. The database rule is what keeps its dates private
 * (test/rules/firebaseRules.test.ts). This guard keeps the screen itself out of everybody else's reach:
 *
 *   1. only the admin dashboard loads the calendar, its storage or its month grid;
 *   2. the admin dashboard is drawn in one place, behind the admin sign-in;
 *   3. the service worker never installs the calendar's files on a visitor's device.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';

const ROOT = resolve(__dirname, '..');
const SCAN_DIRS = ['components', 'hooks', 'contexts', 'utils', 'data'];

function sourceFiles(dir: string): string[] {
  const out: string[] = [];
  const walk = (d: string) => {
    for (const entry of readdirSync(d)) {
      if (entry === 'node_modules' || entry.startsWith('.')) continue;
      const full = join(d, entry);
      if (statSync(full).isDirectory()) walk(full);
      else if (/\.tsx?$/.test(entry)) out.push(full);
    }
  };
  walk(join(ROOT, dir));
  return out;
}

const ROOT_FILES = readdirSync(ROOT).filter(f => /\.tsx?$/.test(f)).map(f => join(ROOT, f));
const FILES = SCAN_DIRS.flatMap(sourceFiles).concat(ROOT_FILES);

/** The files, by path from the repo root, that import a module whose path matches `name`. */
function importersOf(name: string): string[] {
  const pattern = new RegExp(`(?:from\\s+|import\\s*\\(\\s*)['"][^'"]*/${name}(?:\\.[a-z]+)?['"]`);
  return FILES.filter(file => pattern.test(readFileSync(file, 'utf8'))).map(file => relative(ROOT, file)).sort();
}

describe("The admin's key date calendar is reachable by the admin alone", () => {
  it('is loaded only by the admin dashboard (and its own dev page)', () => {
    expect(importersOf('AdminKeyDateCalendar')).toEqual(['components/AdminDashboard.tsx', 'key-dates-dev.tsx']);
  });

  it('keeps its storage and its month grid to itself', () => {
    // The dashboard reads the store too, for the count on its Overview row.
    expect(importersOf('keyDateStore')).toEqual(['components/AdminDashboard.tsx', 'components/AdminKeyDateCalendar.tsx', 'key-dates-dev.tsx']);
    expect(importersOf('kobra-calendar-runtime')).toEqual(['components/AdminKeyDateCalendar.tsx']);
  });

  it('sits in a dashboard that is drawn in one place, behind the admin sign-in', () => {
    expect(importersOf('AdminDashboard')).toEqual(['components/AppRouter.tsx']);
    const router = readFileSync(join(ROOT, 'components/AppRouter.tsx'), 'utf8');
    const drawn = [...router.matchAll(/<AdminDashboard\b/g)];
    expect(drawn).toHaveLength(1);
    const before = router.slice(Math.max(0, (drawn[0].index ?? 0) - 240), drawn[0].index);
    expect(before).toMatch(/if \(user\.isAdmin\) \{\s*return <Suspense[^\n]*$/);
  });

  it('is left out of the files the service worker installs for every visitor', () => {
    const config = readFileSync(join(ROOT, 'vite.config.ts'), 'utf8');
    const ignores = config.slice(config.indexOf('const PRECACHE_IGNORES'), config.indexOf('const PRECACHE_MAX_BYTES'));
    expect(ignores).toContain("'**/AdminKeyDateCalendar*'");
  });
});
