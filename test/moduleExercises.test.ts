/**
 * "3 things to try" on a module's title page (the agreed board for reading a module on a phone, 26 Nov 2026).
 * The number is the module's exercises, named one by one in components/learning/moduleExercises.ts after
 * every module was read on 2 December 2026. This keeps it true: a named exercise must still be in its
 * module's file, every module must be listed (a new one cannot ship without a count), and the essentials
 * reading mode's number leaves out what that mode does not show.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, test } from 'vitest';
import { MODULE_EXERCISES, thingsToTry, thingsToTryLabel } from '../components/learning/moduleExercises';

const ROOT = process.cwd();
const registry = readFileSync(join(ROOT, 'moduleRegistry.ts'), 'utf8');
/** Each module with a file of its own: its id and that file. Subject modules share one template and have no exercises. */
const registered = [...registry.matchAll(/'([a-z0-9-]+-protocol)':\s*lazy\(\(\) => import\('\.\/components\/([A-Za-z]+)'\)\)/g)]
  .map(match => ({ id: match[1], file: match[2] }));
const subjects = [...registry.matchAll(/'(subject-[a-z0-9-]+-protocol)':/g)].map(match => match[1]);

describe('things to try', () => {
  test('every module with its own file is listed, under that file', () => {
    expect(registered.length).toBeGreaterThanOrEqual(54);
    expect(Object.keys(MODULE_EXERCISES).sort()).toEqual(registered.map(module => module.id).sort());
    for (const { id, file } of registered) expect(MODULE_EXERCISES[id].file, id).toBe(file);
  });

  test('subject modules, which have no exercises, are not listed and show no line', () => {
    expect(subjects.length).toBeGreaterThan(0);
    for (const id of subjects) {
      expect(MODULE_EXERCISES[id], id).toBeUndefined();
      expect(thingsToTryLabel(id, false)).toBeNull();
    }
  });

  test('each named exercise is still in its module\'s file, once in the list', () => {
    for (const [id, entry] of Object.entries(MODULE_EXERCISES)) {
      const source = readFileSync(join(ROOT, 'components', `${entry.file}.tsx`), 'utf8');
      expect(new Set(entry.parts).size, `${id}: an exercise is listed twice`).toBe(entry.parts.length);
      for (const part of entry.parts) {
        const rendered = new RegExp(`<${part}[\\s/>]`).test(source) || source.includes(`name="${part}"`);
        expect(rendered, `${id}: ${part} is no longer in components/${entry.file}.tsx`).toBe(true);
      }
      for (const part of entry.fullOnly ?? []) expect(entry.parts, `${id}: ${part} in fullOnly but not in parts`).toContain(part);
    }
  });

  test('the number and its words: the board\'s own module has three; one reads "1 thing"; none reads nothing', () => {
    expect(thingsToTryLabel('agency-architecture-protocol', false)).toBe('3 things to try');
    expect(thingsToTryLabel('best-possible-self-protocol', false)).toBe('1 thing to try');
    expect(thingsToTryLabel('mental-modelling-protocol', false)).toBeNull();
    expect(thingsToTryLabel('no-such-module', false)).toBeNull();
  });

  test('the essentials reading mode counts only what it shows', () => {
    expect(thingsToTry('agency-protocol', false)).toBe(5);
    expect(thingsToTry('agency-protocol', true)).toBe(4);
    expect(thingsToTry('agency-architecture-protocol', true)).toBe(3);
  });
});
