/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank's generated card files, handed to the bundler as data.
 *
 * Each subject's deck is a TypeScript file holding one large array. Parsed as
 * code, 120 MB of them took the production build to 7.2 GB of its 8 GB limit
 * (16 Dec 2026), and every new subject adds more. As one JSON.parse('…') string
 * a deck costs the bundler a single literal, and browsers read it faster too.
 *
 * Build only: the dev server and the tests load the files as written. A file is
 * converted only when it imports nothing but types and its exports come back
 * from JSON exactly as they went in, checked here for every file on every
 * build; any other file goes through untouched.
 */
import { deepStrictEqual } from 'node:assert/strict';
import { runInThisContext } from 'node:vm';
import { transformWithEsbuild, type Plugin } from 'vite';

const CARD_FILE = /\/components\/MarkBank\/cards\/.+\.ts$/;
/** An import or export that needs the file to stay code. */
const NEEDS_CODE = /^import (?!type\b)|^export (?:\{|\*|default\b|type\b|interface\b|function\b|async\b|class\b|enum\b)/m;

const evaluate = (js: string): Record<string, unknown> => {
  const module = { exports: {} as Record<string, unknown> };
  (runInThisContext(`(function (module, exports) {${js}\n})`) as (m: typeof module, e: object) => void)(module, module.exports);
  return module.exports;
};

/** A JavaScript string literal holding exactly this text. */
const literal = (text: string) => `'${text
  .replace(/[\\']/g, '\\$&')
  .replace(/[\u2028\u2029]/g, separator => `\\u${separator.charCodeAt(0).toString(16)}`)}'`;

/** The file as data, or null where it has to stay code. */
export async function cardFileAsData(source: string, file: string): Promise<string | null> {
  if (NEEDS_CODE.test(source)) return null;
  const { code } = await transformWithEsbuild(source, file, { loader: 'ts', format: 'cjs', sourcemap: false });
  const entries = Object.entries(evaluate(code));
  if (!entries.length) return null;
  const lines: string[] = [];
  for (const [name, value] of entries) {
    const text = JSON.stringify(value);
    if (text === undefined) return null;
    const back: unknown = JSON.parse(text);
    try { deepStrictEqual(back, value); } catch { return null; }
    lines.push(`export const ${name} = /* @__PURE__ */ JSON.parse(${literal(text)});`);
  }
  return `${lines.join('\n')}\n`;
}

export function cardDataPlugin(): Plugin {
  let converted = 0;
  let characters = 0;
  return {
    name: 'mark-bank-card-data',
    apply: 'build',
    enforce: 'pre',
    async transform(source, id) {
      if (!CARD_FILE.test(id)) return null;
      const code = await cardFileAsData(source, id);
      if (code === null) return null;
      converted += 1;
      characters += source.length;
      return { code, map: { mappings: '' } };
    },
    buildEnd(error) {
      if (!error) this.info(`${converted} card files bundled as data (${Math.round(characters / 1e6)} MB of source)`);
    },
  };
}
