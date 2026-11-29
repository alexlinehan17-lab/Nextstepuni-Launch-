/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Which Paper Trail subject a Mark Bank card's documents are filed under
 * (atlasModel.archiveSubjectId), read by the page reader and by "Open original
 * paper".
 *
 * The reader asked Storage for papers/lc/home-economics/… and, for an Early
 * Modern History paper, papers/lc/history/…; the archive files them under
 * home-economics-s-and-s and history-early-modern, so every attached page on
 * 1,541 Home Economics cards and 1,170 Early Modern History cards said "That
 * page did not load". "Open original paper" sent the deck id as Paper Trail's
 * subject, so Home Economics, Link Modules, Maths, Applied Maths, DCG and Early
 * Modern History cards opened Paper Trail's front page, and it always asked
 * for the English edition, so Irish cards opened the Irish paper list.
 */
import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, test, vi } from 'vitest';
import SourceMaterialReader from '@/components/MarkBank/SourceMaterialReader';
import SessionScreen, { originalPaperHref } from '@/components/MarkBank/SessionScreen';
import { archiveSubjectId } from '@/components/PaperTrail/atlasModel';
import { findIndexedItem } from '@/components/PaperTrail/indexLookup';
import { paperStoragePath, paperUrl } from '@/components/PaperTrail/storage';
import { vaultPdf } from '@/components/PaperTrail/vaultDocs';
import { isPointCard, isRubricCard, type SecCard } from '@/types/markBank';
import { CARDS as HOME_ECONOMICS_HIGHER } from '@/components/MarkBank/cards/home-economics/higher';
import { CARDS as HISTORY_HIGHER } from '@/components/MarkBank/cards/history/higher';
import { CARDS as LCVP_COMMON } from '@/components/MarkBank/cards/lcvp/common';
import { CARDS as BIOLOGY_HIGHER } from '@/components/MarkBank/cards/biology/higher';

vi.mock('@/components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

afterEach(() => { cleanup(); vi.clearAllMocks(); });

const live = (cards: SecCard[], id: string) => {
  const card = cards.find(candidate => candidate.id === id);
  if (!card) throw new Error(`no card ${id}`);
  return card;
};

/** Open a card's attached pages as SessionScreen does, and return the document the reader asked for. */
const requested = (card: SecCard) => {
  const source = card.sourceMaterial!;
  render(<SourceMaterialReader source={source} subjectId={card.subjectId} questionRef={card.questionRef}
    year={card.year!} paperFileid={source.sourceFileid ?? card.paperFileid!} />);
  fireEvent.click(screen.getByRole('button', { name: new RegExp(source.label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')) }));
  expect(vaultPdf).toHaveBeenCalledTimes(1);
  return vi.mocked(vaultPdf).mock.calls[0][0];
};
const stored = (subject: string, year: number, kind: 'paper' | 'scheme', fileid: string) =>
  paperUrl(paperStoragePath('lc', subject, year, kind, fileid));
const opens = (href: string) => {
  const q = new URLSearchParams(href.slice(2));
  return findIndexedItem(q.get('subject')!, Number(q.get('year')), q.get('level'), q.get('lang'), q.get('paper'));
};

describe('archiveSubjectId', () => {
  test('the deck ids the archive files under another name, and every other id unchanged', () => {
    expect(['home-economics', 'lcvp', 'maths', 'applied-maths', 'dcg', 'history', 'biology', 'irish', 'french']
      .map(id => archiveSubjectId(id))).toEqual(['home-economics-s-and-s', 'link-modules', 'mathematics',
      'applied-mathematics', 'design-and-communication-graphics', 'history', 'biology', 'irish', 'french']);
    // An id that is Paper Trail's already comes back as it is (the Topic Atlas passes its own).
    for (const id of ['home-economics-s-and-s', 'link-modules', 'mathematics', 'history-early-modern']) {
      expect(archiveSubjectId(id)).toBe(id);
    }
  });

  test('History: an Early Modern paper is filed apart; the one History scheme is under history', () => {
    const ref = '2010 HL Early Modern Section 1 Q1(a)';
    expect(archiveSubjectId('history', { questionRef: ref })).toBe('history-early-modern');
    expect(archiveSubjectId('history', { questionRef: ref, scheme: true })).toBe('history');
    expect(archiveSubjectId('history', { questionRef: '2010 HL Section 1 Q1(a)' })).toBe('history');
  });
});

describe('the attached pages load from where the archive files them', () => {
  test('he-2024-hl-sa-q5 asks for home-economics-s-and-s (it asked for home-economics)', () => {
    const card = live(HOME_ECONOMICS_HIGHER, 'he-2024-hl-sa-q5');
    expect(requested(card)).toBe(stored('home-economics-s-and-s', 2024, 'paper', 'LC098ALP014EV.pdf'));
  });

  test('hist-2010-hl-em-s1-q1a asks for history-early-modern (it asked for history)', () => {
    const card = live(HISTORY_HIGHER, 'hist-2010-hl-em-s1-q1a');
    expect(card.questionRef).toMatch(/Early Modern/);
    expect(requested(card)).toBe(stored('history-early-modern', 2010, 'paper', 'LC096ALP000EV.pdf'));
  });

  test('the review screen passes the citation: hist-2010-hl-em-s1-q1a in a session asks for history-early-modern', () => {
    const card = live(HISTORY_HIGHER, 'hist-2010-hl-em-s1-q1a');
    render(<SessionScreen cards={[card]} subjectLabel="Mark Bank" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: new RegExp(card.sourceMaterial!.label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')) }));
    expect(vi.mocked(vaultPdf).mock.calls.at(-1)?.[0]).toBe(stored('history-early-modern', 2010, 'paper', 'LC096ALP000EV.pdf'));
  });

  test('an Early Modern essay\'s marking scheme is still read from history', () => {
    const card = HISTORY_HIGHER.find(c => /Early Modern/.test(c.questionRef) && isRubricCard(c) && 'schemeFileid' in c.rubric);
    if (!card || !isRubricCard(card) || !('schemeFileid' in card.rubric)) throw new Error('no Early Modern essay card');
    const rubric = card.rubric as { schemeFileid: string; schemePages: number[] };
    render(<SourceMaterialReader subjectId={card.subjectId} year={card.year!} paperFileid={rubric.schemeFileid} documentKind="scheme"
      source={{ kind: 'source-data', label: 'the official scheme', title: card.questionRef, pages: rubric.schemePages, attribution: '', presentationNote: '' }} />);
    fireEvent.click(screen.getByRole('button', { name: /the official scheme/ }));
    expect(vi.mocked(vaultPdf).mock.calls[0][0]).toBe(stored('history', card.year!, 'scheme', `${rubric.schemeFileid}.pdf`));
  });

  test('a Later Modern History card and a Biology card ask for the same path as before', () => {
    const later = HISTORY_HIGHER.find(c => !/Early Modern/.test(c.questionRef) && c.sourceMaterial && !c.sourceMaterial.sourceFileid)!;
    expect(requested(later)).toBe(stored('history', later.year!, 'paper', `${later.paperFileid}.pdf`));
    cleanup(); vi.clearAllMocks();
    const biology = BIOLOGY_HIGHER.find(c => c.sourceMaterial && !c.sourceMaterial.sourceFileid && isPointCard(c))!;
    expect(requested(biology)).toBe(stored('biology', biology.sourceMaterial!.sourceYear ?? biology.year!, 'paper', `${biology.paperFileid}.pdf`));
  });
});

describe('"Open original paper" opens the paper itself', () => {
  test.each([
    [HOME_ECONOMICS_HIGHER, 'he-2024-hl-sa-q5', 'home-economics-s-and-s'],
    [LCVP_COMMON, 'lcvp-2018-cl-a6', 'link-modules'],
    [HISTORY_HIGHER, 'hist-2010-hl-em-s1-q1a', 'history-early-modern'],
  ])('%#: %s opens %s in Paper Trail', (cards, id, subject) => {
    const card = live(cards as SecCard[], id as string);
    const href = originalPaperHref(card)!;
    expect(new URLSearchParams(href.slice(2)).get('subject')).toBe(subject);
    expect(opens(href)?.item.doc.f).toBe(`${card.paperFileid}.pdf`);
  });

  test('an Irish booklet is opened in its Irish edition', () => {
    const href = originalPaperHref({ subjectId: 'irish', questionRef: '2023 HL Paper 2 Prose 1A', year: 2023, level: 'higher', paperFileid: 'LC001ALP200IV' })!;
    expect(new URLSearchParams(href.slice(2)).get('lang')).toBe('iv');
    expect(opens(href)?.item.doc.f).toBe('LC001ALP200IV.pdf');
  });

  test('a Biology card\'s link is exactly what it was', () => {
    const card = BIOLOGY_HIGHER.find(c => c.paperFileid)!;
    expect(originalPaperHref(card)).toBe(`/?view=innovation-zone&tool=paper-trail&subject=biology&year=${card.year}&level=${card.level}&lang=ev&paper=${encodeURIComponent(`${card.paperFileid}.pdf`)}`);
    expect(opens(originalPaperHref(card)!)).not.toBeNull();
  });
});
