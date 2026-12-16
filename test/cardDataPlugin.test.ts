// @vitest-environment node
/**
 * The production build hands Mark Bank's generated card files to the bundler as
 * data (vite/cardDataPlugin.ts). What students are given must be the cards as
 * written, to the last character.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { cardFileAsData } from '../vite/cardDataPlugin';

const CARDS = resolve(__dirname, '../components/MarkBank/cards');
/** Runs a converted file the way a browser would. */
const run = (code: string) => {
  const names: string[] = [];
  const body = code.replace(/^export const (\w+) =/gm, (_, name: string) => { names.push(name); return `const ${name} =`; });
  return new Function(`${body}; return { ${names.join(', ')} };`)() as Record<string, unknown>;
};

describe('card files as data', () => {
  it.each(['jc-irish/higher', 'jc-mathematics/ordinary', 'physics/ordinary'])('%s is the same deck, card for card', async deck => {
    const file = `${CARDS}/${deck}.ts`;
    const code = await cardFileAsData(readFileSync(file, 'utf8'), file);
    expect(code).not.toBeNull();
    const written = await import(`../components/MarkBank/cards/${deck.split('/')[0]}/${deck.split('/')[1]}.ts`) as Record<string, unknown>;
    expect(JSON.stringify(run(code!))).toBe(JSON.stringify({ ...written }));
  });

  it('keeps quotes, backslashes, line breaks and every separator', async () => {
    const value = ['it\'s', 'a "quote"', 'back\\slash', 'two\nlines', `sep${String.fromCharCode(0x2028)}${String.fromCharCode(0x2029)}`, '\\u0041', '½ × é'];
    const code = await cardFileAsData(`export const X = ${JSON.stringify(value)};`, 'x.ts');
    expect(run(code!)).toEqual({ X: value });
  });

  it('leaves a file alone when it needs to stay code or would not come back the same', async () => {
    expect(await cardFileAsData("import { f } from './f';\nexport const X = f([1]);", 'x.ts')).toBeNull();
    expect(await cardFileAsData('export function f() { return 1; }', 'x.ts')).toBeNull();
    expect(await cardFileAsData('export const X = [{ a: undefined }];', 'x.ts')).toBeNull();
    expect(await cardFileAsData('export const X = (n: number) => n;', 'x.ts')).toBeNull();
  });
});
