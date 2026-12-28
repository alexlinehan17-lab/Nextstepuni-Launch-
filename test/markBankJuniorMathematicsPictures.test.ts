/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Junior Cycle Maths pictures in Mark Bank: no picture is cut through its own print
 * (jc/terminals/DESK-NOTES.md, 15 Dec 2026). A table or drawing ends on white paper with its
 * last line whole.
 *
 * The build (scripts/markbank/authoring/jc_mathematics/jcm_layout.py `settle`) refuses a crop
 * whose edge runs through print, against the paper itself, so a later year cannot bring a cut
 * back. This file checks what that build wrote, from the pictures alone: every question
 * picture's outermost rows and columns of pixels are white paper, and a marking-scheme row's
 * edge is white or one of the scheme's own rules, never a word cut through.
 */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { inflateSync } from 'node:zlib';
import { CARDS as HIGHER } from '../components/MarkBank/cards/jc-mathematics/higher';
import figures from '../components/MarkBank/figures-jc-mathematics.json';

const ROOT = resolve(__dirname, '..', 'public');
const INK = 200;          // darker than this is print
const STUB = 4;           // a column rule meeting a row's top or bottom shows as a run this short

type Picture = { width: number; height: number; grey: Uint8Array };

/** A PNG's pixels as grey, 8-bit (the builder writes greyscale, RGB or RGBA). */
function decode(file: string): Picture {
  const buf = readFileSync(file);
  let pos = 8, width = 0, height = 0, depth = 0, colour = 0;
  const data: Buffer[] = [];
  while (pos < buf.length) {
    const len = buf.readUInt32BE(pos);
    const type = buf.toString('ascii', pos + 4, pos + 8);
    const body = buf.subarray(pos + 8, pos + 8 + len);
    if (type === 'IHDR') {
      width = body.readUInt32BE(0); height = body.readUInt32BE(4); depth = body[8]; colour = body[9];
    } else if (type === 'IDAT') data.push(body);
    else if (type === 'IEND') break;
    pos += 12 + len;
  }
  const channels = ({ 0: 1, 2: 3, 4: 2, 6: 4 } as Record<number, number>)[colour];
  if (depth !== 8 || !channels) throw new Error(`${file}: ${depth}-bit colour type ${colour}`);
  const raw = inflateSync(Buffer.concat(data));
  const stride = width * channels;
  const px = new Uint8Array(height * stride);
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)];
    const line = y * (stride + 1) + 1;
    for (let x = 0; x < stride; x++) {
      const a = x >= channels ? px[y * stride + x - channels] : 0;
      const b = y > 0 ? px[(y - 1) * stride + x] : 0;
      const c = x >= channels && y > 0 ? px[(y - 1) * stride + x - channels] : 0;
      let v = raw[line + x];
      if (filter === 1) v += a;
      else if (filter === 2) v += b;
      else if (filter === 3) v += (a + b) >> 1;
      else if (filter === 4) {
        const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
        v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
      }
      px[y * stride + x] = v & 255;
    }
  }
  const grey = new Uint8Array(width * height);
  for (let i = 0; i < width * height; i++) {
    const o = i * channels;
    grey[i] = channels < 3 ? px[o] : Math.round(0.299 * px[o] + 0.587 * px[o + 1] + 0.114 * px[o + 2]);
  }
  return { width, height, grey };
}

type Edge = 'top' | 'bottom' | 'left' | 'right';
const EDGES: Edge[] = ['top', 'bottom', 'left', 'right'];

/** The runs of print along one edge's outermost line of pixels, as lengths. */
function runs({ width, height, grey }: Picture, edge: Edge): { runs: number[]; length: number } {
  const length = edge === 'top' || edge === 'bottom' ? width : height;
  const at = (i: number) =>
    edge === 'top' ? grey[i] : edge === 'bottom' ? grey[(height - 1) * width + i]
      : edge === 'left' ? grey[i * width] : grey[i * width + width - 1];
  const out: number[] = [];
  let run = 0;
  for (let i = 0; i < length; i++) {
    if (at(i) < INK) run++;
    else if (run) { out.push(run); run = 0; }
  }
  if (run) out.push(run);
  return { runs: out, length };
}

const entries = Object.entries(figures as Record<string, { src: string }>);
const questions = entries.filter(([id]) => id.includes('-ask-'));
const schemes = entries.filter(([id]) => id.includes('-scheme-'));

describe('Junior Cycle Maths pictures are not cut through their own print', () => {
  it('separates the Venn diagram instructions from the two equations under part (b)', () => {
    const lines = HIGHER.find(c => c.id === 'jc-mathematics-2026-hl-q7-a-ii-b-i')!.questionText.split('\n');
    expect(lines[1]).toMatch(/^\(b\)\(i\) #/);
    expect(lines.slice(-2)).toEqual(['3x + y = 18', 'x + 2y = 11']);
  });

  it('has every question and scheme picture of 2022 to 2026, both levels', () => {
    expect(questions.length).toBe(308);
    expect(schemes.length).toBe(308);
  });

  it('ends every question picture on white paper, all four edges', () => {
    const cut: string[] = [];
    for (const [id, { src }] of questions) {
      const pic = decode(resolve(ROOT, `.${src}`));
      for (const edge of EDGES) if (runs(pic, edge).runs.length) cut.push(`${id} ${edge}`);
    }
    expect(cut).toEqual([]);
  }, 120_000);

  it('ends every scheme row on white paper or one of the scheme\'s own rules', () => {
    const cut: string[] = [];
    for (const [id, { src }] of schemes) {
      const pic = decode(resolve(ROOT, `.${src}`));
      for (const edge of EDGES) {
        const { runs: found, length } = runs(pic, edge);
        const print = found.reduce((s, n) => s + n, 0);
        // a rule along the edge covers most of it; a column rule meeting it is a short stub;
        // anything else is print cut through (a word, a numeral, a drawing's stroke)
        const rule = print >= length / 2;
        const stubs = (edge === 'top' || edge === 'bottom') && found.every(n => n <= STUB);
        if (found.length && !rule && !stubs) cut.push(`${id} ${edge} ${found.join(',')}`);
      }
    }
    expect(cut).toEqual([]);
  }, 120_000);
});
