/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Question aliases (single model, M3/M4): an older or duplicate Topic Atlas row that lists a printed question again
 * shows the cards of the question it stands for, under those cards' headings, and each card still opens its one
 * Atlas question. Russian's 203 older numbered rows (scripts/atlas-model/question-aliases/russian.json) and
 * Japanese's part rows inside a whole-section card ('also') are the first. Before 29 Nov 2026 the check credited
 * such rows (or listed them as having no card) while the app showed no card on them.
 */
import { beforeAll, describe, expect, it, vi } from 'vitest';
import React from 'react';
import fs from 'node:fs';
import path from 'node:path';
import { fireEvent, render, screen, within } from '@testing-library/react';
import {
  askRecord, asksForQuestion, atlasLinkForCard, isQuestionAlias, loadAllAtlasModels, markBankLinkForCards,
  englishBooklet, modelTopicsForQuestion,
} from '../components/PaperTrail/atlasModel';
import { browseTopicIdsForQuestion, questionsForTopics, topicsForPaper } from '../components/PaperTrail/topics';
import VaultQuestionCard from '../components/PaperTrail/VaultQuestionCard';
import russianAliases from '../scripts/atlas-model/question-aliases/russian.json';
import mathsAliases from '../scripts/atlas-model/question-aliases/maths.json';
import coveredParents from './fixtures/atlasCoveredParentRows.json';
import { PAPER_TRAIL_INDEX } from '../paperTrailData';

type AliasRow = [string, number, string, string, string, string[]];
const MODEL_DIR = path.join(__dirname, '..', 'data', 'atlasModel');
const modelFiles = fs.readdirSync(MODEL_DIR).filter(f => f.endsWith('.json') && f !== 'headings.json')
  .map(f => JSON.parse(fs.readFileSync(path.join(MODEL_DIR, f), 'utf8')) as { subjectId: string; aliases?: AliasRow[]; translations?: AliasRow[]; sections?: Record<string, string[]> });

beforeAll(async () => {
  vi.stubGlobal('fetch', vi.fn(() => Promise.reject(new Error('no network in jsdom'))));
  await loadAllAtlasModels();
});

const params = (href: string) => new URL(href, 'https://example.test').searchParams;
const ids = (asks: Array<{ cardId: string }>) => asks.map(a => a.cardId);
const row = (atlas: string, year: number, level: string, fileid: string, n: string) => {
  const sibling = questionsForTopics(atlas, null).find(q => q.year === year && q.level === level && q.fileid === fileid && q.n === n)!;
  const paper = topicsForPaper(atlas, year, sibling.level, sibling.lang, fileid)!;
  return { sibling, paper, tag: paper.q.find(q => q.n === n)! };
};

describe('question aliases', () => {
  it('every previously counter-only parent now exposes exactly its reviewed existing cards', () => {
    const parents = coveredParents.rows as AliasRow[];
    expect(parents).toHaveLength(2448);
    expect(parents.reduce((total, parent) => total + parent[5].length, 0)).toBe(11324);
    for (const [atlas, year, level, fileid, n, cardIds] of parents) {
      const where = `${atlas} ${year} ${level} ${fileid} ${n}`;
      expect(isQuestionAlias(atlas, year, level, fileid, n), where).toBe(true);
      expect(ids(asksForQuestion(atlas, year, level, fileid, n)).sort(), where).toEqual(cardIds);
    }
  });

  it('the seventeen obsolete French page-counter rows do not become question aliases', () => {
    for (const [year, last] of [[2015, 9], [2017, 8]]) {
      for (let n = 1; n <= last; n++) {
        expect(isQuestionAlias('french', year, 'ordinary', 'LC010GLP000EV.pdf', String(n))).toBe(false);
      }
    }
  });

  it('an Irish writing container uses its real tasks without creating a story task or moving their own links', () => {
    const asks = asksForQuestion('irish', 2026, 'foundation', 'LC001BLP100IV.pdf', '3');
    expect(ids(asks)).toEqual(['irish-2026-fl-w-4a', 'irish-2026-fl-w-4b', 'irish-2026-fl-w-5a', 'irish-2026-fl-w-5b']);
    expect(new Set(modelTopicsForQuestion('irish', 2026, 'foundation', 'LC001BLP100IV.pdf', '3'))).toEqual(new Set([
      'irish-foundation-scriobh', 'irish-foundation-topic-2', 'irish-foundation-topic-17',
      'irish-foundation-topic-1', 'irish-foundation-topic-3',
    ]));
    expect(asks.map(ask => ask.paperSection)).toEqual(['Scríobh', 'Scríobh', 'Scríobh', 'Scríobh']);
    expect(asks.map(ask => ask.topics.map(topic => topic.title))).toEqual([
      ['Scríobh', 'Caitheamh Aimsire'],
      ['Scríobh', 'Tíortha Eile'],
      ['Scríobh', 'An Scoláire Féin'],
      ['Scríobh', 'Ait Chónaithe'],
    ]);
    for (const ask of asks) {
      expect(params(atlasLinkForCard(ask.cardId)!.href).get('q')).toBe(ask.n);
      expect(ask.n).not.toBe('3');
    }
  });

  it('an older Russian row shows the cards of the question it stands for, under their headings', () => {
    // 2018 Ordinary, Section I A, Text 1: the older row "1" over the parts ir1-i to ir1-vii and the language-awareness
    // task inside it (la1, filed under a heading of its own).
    const text1 = ['ru-2018-ol-ir1-i', 'ru-2018-ol-ir1-ii', 'ru-2018-ol-ir1-iii', 'ru-2018-ol-ir1-iv', 'ru-2018-ol-ir1-v', 'ru-2018-ol-ir1-vi', 'ru-2018-ol-ir1-vii', 'ru-2018-ol-la1'];
    expect(ids(asksForQuestion('russian', 2018, 'ordinary', 'LC099GLP000EV.pdf', '1'))).toEqual(text1);
    expect(isQuestionAlias('russian', 2018, 'ordinary', 'LC099GLP000EV.pdf', '1')).toBe(true);
    const headings = [...new Set(text1.flatMap(id => askRecord(id)!.topics.map(t => t.id)))];
    expect(new Set(modelTopicsForQuestion('russian', 2018, 'ordinary', 'LC099GLP000EV.pdf', '1'))).toEqual(new Set(headings));
    const { paper, tag } = row('russian', 2018, 'ordinary', 'LC099GLP000EV.pdf', '1');
    expect(new Set(browseTopicIdsForQuestion(paper, tag))).toEqual(new Set(['russian-reading-skill', 'russian-1-0']));
    // The part row it stands for is a question of its own, not an alias.
    expect(ids(asksForQuestion('russian', 2018, 'ordinary', 'LC099GLP000EV.pdf', 'ir1-i'))).toEqual(['ru-2018-ol-ir1-i']);
    expect(isQuestionAlias('russian', 2018, 'ordinary', 'LC099GLP000EV.pdf', 'ir1-i')).toBe(false);
  });

  it('each card keeps its one Atlas question and its deep link', () => {
    for (const [id, n] of [['ru-2018-ol-ir1-i', 'ir1-i'], ['ru-2018-ol-la1', 'la1'], ['ru-2010-hl-c1-1', 'c1-1']]) {
      expect(askRecord(id)!.n).toBe(n);
      const link = atlasLinkForCard(id)!;
      expect(params(link.href).get('q')).toBe(n);
      expect(params(link.href).get('topic')).toBe(askRecord(id)!.topics[0].id);
    }
  });

  it('the nine retained Russian card ids open their own first printed part', () => {
    const first: Record<string, [string, string]> = {
      'ru-2011-hl-c2': ['LC099ALP000EV.pdf', 'c2-1'],
      'ru-2019-hl-l1': ['LC099ALPA00BV.pdf', 'l1-1'], 'ru-2019-hl-l2': ['LC099ALPA00BV.pdf', 'l2-1-i'],
      'ru-2019-hl-l3': ['LC099ALPA00BV.pdf', 'l3-1-i'], 'ru-2019-hl-l4': ['LC099ALPA00BV.pdf', 'l4-1-i'],
      'ru-2020-hl-l1': ['LC099ALPA00BV.pdf', 'l1-1'], 'ru-2020-hl-l2': ['LC099ALPA00BV.pdf', 'l2-1-i'],
      'ru-2020-hl-l3': ['LC099ALPA00BV.pdf', 'l3-1'], 'ru-2020-hl-l4': ['LC099ALPA00BV.pdf', 'l4-1-i'],
    };
    for (const [id, [fileid, n]] of Object.entries(first)) {
      const record = askRecord(id)!;
      expect([record.fileid, record.n], id).toEqual([fileid, n]);
      expect(params(atlasLinkForCard(id)!.href).get('q'), id).toBe(n);
      expect(ids(asksForQuestion('russian', record.year, record.level, fileid, n)), id).toContain(id);
    }
  });

  it('every Russian alias of the reviewed list is in the record, with exactly its cards', () => {
    const rows = (russianAliases as { rows: Array<{ year: number; level: string; fileid: string; n: string; cards: string[] }> }).rows;
    expect([rows.length, rows.reduce((k, r) => k + r.cards.length, 0)]).toEqual([203, 350]);
    for (const r of rows) {
      expect(isQuestionAlias('russian', r.year, r.level, r.fileid, r.n), `${r.year} ${r.level} ${r.n}`).toBe(true);
      expect(ids(asksForQuestion('russian', r.year, r.level, r.fileid, r.n)), `${r.year} ${r.level} ${r.n}`).toEqual([...r.cards].sort());
    }
  });

  it('Maths: an older row numbered past the printed questions shows the cards of the option it lists again', () => {
    // 2010 Higher Project Maths Paper 2 prints Questions 1 to 8, then "Question 9A" (page 14) and "Question 9B"
    // (page 16), and no Question 10: the Atlas's older row 10 is the printed Question 9B.
    const rows = (mathsAliases as { rows: Array<{ year: number; level: string; fileid: string; n: string; cards: string[] }> }).rows;
    expect(rows.map(r => [r.year, r.level, r.fileid, r.n].join(' '))).toEqual(['2010 higher LC003ALP230EV.pdf 10']);
    for (const r of rows) {
      expect(isQuestionAlias('mathematics', r.year, r.level, r.fileid, r.n)).toBe(true);
      expect(ids(asksForQuestion('mathematics', r.year, r.level, r.fileid, r.n))).toEqual([...r.cards].sort());
      // Each card keeps its own printed question and deep link.
      for (const id of r.cards) {
        expect(askRecord(id)!.n, id).toBe('9B');
        expect(params(atlasLinkForCard(id)!.href).get('q'), id).toBe('9B');
      }
    }
    expect(isQuestionAlias('mathematics', 2010, 'higher', 'LC003ALP230EV.pdf', '9B')).toBe(false);
  });

  it('Japanese: a part row inside a whole-section card shows that card, under Listening Comprehension', () => {
    expect(ids(asksForQuestion('japanese', 2010, 'higher', 'LC058ALPA00EV.pdf', '1'))).toEqual(['ja-2010-hl-la']);
    const { paper, tag } = row('japanese', 2010, 'higher', 'LC058ALPA00EV.pdf', '1');
    expect(browseTopicIdsForQuestion(paper, tag)).toEqual(['japanese-listening-skill']);
    expect(params(atlasLinkForCard('ja-2010-hl-la')!.href).get('q')).toBe('10');
  });

  it('preserves each reviewed translation, its paper section and the card’s own practice and paper links', () => {
    const translated = modelFiles.filter(file => file.translations);
    expect(translated.length).toBeGreaterThan(0);
    for (const file of translated) {
      for (const [atlas, year, level, fileid, n, cardIds] of file.translations!) {
        const where = [atlas, year, level, fileid, n].join('|');
        const record = PAPER_TRAIL_INDEX[atlas]?.find(entry => entry.year === year
          && entry.level === level && entry.papers.some(paper => paper.doc.f === fileid));
        expect(record, where).toBeDefined();
        expect(topicsForPaper(atlas, year, level as never, record!.lang, fileid)?.q.some(q => q.n === n), where).toBe(true);
        const asks = asksForQuestion(atlas, year, level, fileid, n);
        expect(ids(asks), where).toEqual(cardIds);
        expect(isQuestionAlias(atlas, year, level, fileid, n), where).toBe(true);
        for (const ask of asks) {
          expect([ask.subjectId, ask.atlasSubjectId, ask.year, ask.level, ask.fileid], where)
            .toEqual([file.subjectId, atlas, year, level, englishBooklet(fileid)]);
          expect(askRecord(ask.cardId), where).toBe(ask);
          expect(params(atlasLinkForCard(ask.cardId)!.href).get('q'), where).toBe(ask.n);
          expect(params(markBankLinkForCards([ask.cardId])).get('cards'), where).toBe(ask.cardId);
          if (file.sections) expect(ask.paperSection, where).toBeTruthy();
        }
      }
    }
  });

  it('every alias names an Atlas row with no card of its own, and resolves only to cards of the same subject, year, level and booklet', () => {
    const withAliases = modelFiles.filter(f => f.aliases).map(f => f.subjectId).sort();
    expect(withAliases).toEqual(['accounting', 'agricultural-science', 'french', 'irish', 'japanese', 'maths', 'russian']);
    for (const file of modelFiles) {
      for (const [atlas, year, level, fileid, n, cardIds] of file.aliases ?? []) {
        const where = `${file.subjectId} ${year} ${level} ${fileid} ${n}`;
        expect(cardIds.length, where).toBeGreaterThan(0);
        const indexed = (PAPER_TRAIL_INDEX[atlas] ?? []).find(entry => entry.year === year
          && entry.level === level && entry.papers.some(paper => paper.doc.f === fileid));
        expect(indexed, where).toBeDefined();
        expect(topicsForPaper(atlas, year, level as never, indexed!.lang, fileid)?.q.some(q => q.n === n), where).toBe(true);
        expect(isQuestionAlias(atlas, year, level, fileid, n), where).toBe(true);
        const asks = asksForQuestion(atlas, year, level, fileid, n);
        expect(ids(asks), where).toEqual(cardIds);
        for (const ask of asks) {
          expect([ask.subjectId, ask.atlasSubjectId, ask.year, ask.level, ask.fileid], `${where}: ${ask.cardId}`).toEqual([file.subjectId, atlas, year, level, fileid]);
          expect(ask.n, `${where}: ${ask.cardId} is filed on the alias row itself`).not.toBe(n);
          expect(askRecord(ask.cardId), `${where}: ${ask.cardId}`).toBe(ask);
        }
      }
    }
  });
});

describe('the Topic Atlas question card on a question alias', () => {
  it('leads with the cards filed under this heading, links them to the Mark Bank, and names the other heading', async () => {
    const { sibling } = row('russian', 2018, 'ordinary', 'LC099GLP000EV.pdf', '1');
    render(<VaultQuestionCard sibling={sibling} saved={false} onToggleReview={() => {}} onOpenInPaper={() => {}} topicId="russian-reading-skill" onOpenTopic={() => {}} />);
    const parts = screen.getByTestId('atlas-parts-on-topic');
    expect(parts).toHaveTextContent('On this topic: 7 of 8 parts');
    const here = ['ru-2018-ol-ir1-i', 'ru-2018-ol-ir1-ii', 'ru-2018-ol-ir1-iii', 'ru-2018-ol-ir1-iv', 'ru-2018-ol-ir1-v', 'ru-2018-ol-ir1-vi', 'ru-2018-ol-ir1-vii'];
    const practise = within(parts).getByRole('link', { name: /Practise these 7 parts in the Mark Bank/ });
    expect(practise).toHaveAttribute('href', markBankLinkForCards(here));
    expect(params(practise.getAttribute('href')!).get('cards')).toBe(here.join(','));
    expect(within(parts).getByRole('button', { name: /· 1 part/ })).toBeInTheDocument();
    // The cards themselves, lifted from the Mark Bank.
    expect(await within(parts).findByText('Where is the Hotel «Sputnik»? Give two details.', {}, { timeout: 10_000 })).toBeInTheDocument();
    expect(within(parts).queryByText(/handwritten\/cursive script/)).toBeNull(); // la1 is under its own heading
    expect(screen.getByRole('button', { name: 'Show the whole printed question' })).toBeInTheDocument();
  });

  it('a duplicate row of one part shows that part and its Mark Bank link', () => {
    const { sibling } = row('russian', 2010, 'higher', 'LC099ALP000EV.pdf', '1');
    render(<VaultQuestionCard sibling={sibling} saved={false} onToggleReview={() => {}} onOpenInPaper={() => {}} topicId="russian-reading-skill" onOpenTopic={() => {}} />);
    const parts = screen.getByTestId('atlas-parts-on-topic');
    expect(parts).toHaveTextContent('On this topic: 1 of 1 parts');
    expect(within(parts).getByRole('link', { name: /Practise this part in the Mark Bank/ })).toHaveAttribute('href', markBankLinkForCards(['ru-2010-hl-c1-1']));
  });

  it('a normal single-card question keeps its print and links back to exactly its own practice', () => {
    const { sibling } = row('russian', 2018, 'ordinary', 'LC099GLP000EV.pdf', 'ir1-i');
    render(<VaultQuestionCard sibling={sibling} saved={false} onToggleReview={() => {}} onOpenInPaper={() => {}} topicId="russian-reading-skill" onOpenTopic={() => {}} />);
    expect(screen.queryByTestId('atlas-parts-on-topic')).toBeNull();
    expect(screen.getByRole('link', { name: /Practise this part in the Mark Bank/ }))
      .toHaveAttribute('href', markBankLinkForCards(['ru-2018-ol-ir1-i']));
    expect(screen.queryByRole('button', { name: 'Show the whole printed question' })).toBeNull();
  });

  it('a normal question with every part on one heading keeps its print and practices only those cards', async () => {
    const { sibling } = row('classical-studies', 2026, 'higher', 'LC008ALP000EV.pdf', '1');
    const expected = ['clas-2026-hl-q1a', 'clas-2026-hl-q1b'];
    const asks = asksForQuestion(sibling.subjectId, sibling.year, sibling.level, sibling.fileid, sibling.n);
    expect(ids(asks)).toEqual(expected);
    expect(asks.every(ask => ask.topics.some(topic => topic.id === 'classical-studies-temples'))).toBe(true);
    expect(isQuestionAlias(sibling.subjectId, sibling.year, sibling.level, sibling.fileid, sibling.n)).toBe(false);
    const openPaper = vi.fn();
    // The design's card offers the full paper once it knows whether the print can be drawn: a "Full paper" button
    // beside the print, or the whole row when it cannot be drawn. Here no paper file can be fetched, so it is the row.
    vi.stubGlobal('IntersectionObserver', undefined);
    delete (window as unknown as Record<string, unknown>).IntersectionObserver; // an absent observer shows the card at once
    vi.stubGlobal('fetch', vi.fn(async () => ({ ok: false, json: async () => null })));
    try {
      render(<VaultQuestionCard sibling={sibling} saved={false} onToggleReview={() => {}} onOpenInPaper={openPaper} topicId="classical-studies-temples" />);
      expect(screen.queryByTestId('atlas-parts-on-topic')).toBeNull();
      expect(screen.queryByRole('button', { name: 'Show the whole printed question' })).toBeNull();
      const practice = screen.getAllByRole('link', { name: /Practise these 2 parts in the Mark Bank/ });
      expect(practice).toHaveLength(1);
      expect(practice[0]).toHaveAttribute('href', markBankLinkForCards(expected));
      fireEvent.click(await screen.findByRole('button', { name: /Full paper|open it in the full paper/ }));
      expect(openPaper).toHaveBeenCalledOnce();
      // The link into exactly its own practice stays whichever way the print is shown.
      expect(screen.getAllByRole('link', { name: /Practise these 2 parts in the Mark Bank/ })).toHaveLength(1);
    } finally {
      vi.unstubAllGlobals();
    }
  });

  it('does not offer cards from another heading when the current topic has none', () => {
    const { sibling } = row('classical-studies', 2026, 'higher', 'LC008ALP000EV.pdf', '1');
    render(<VaultQuestionCard sibling={sibling} saved={false} onToggleReview={() => {}} onOpenInPaper={() => {}} topicId="classical-studies-higher-philosophy" />);
    expect(screen.queryByRole('link', { name: /in the Mark Bank/ })).toBeNull();
  });
});
