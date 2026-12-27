import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import SessionScreen from '../components/MarkBank/SessionScreen';
import { tariffReconciles } from '../types/markBank';
import { askRecord, askInTopic, asksForQuestion, atlasLinkForCard, loadAtlasModel, markBankLinkForCards } from '../components/PaperTrail/atlasModel';
import proposals from '../scripts/markbank/authoring/reviews/classical-2011-higher-athens-allocations-20261203/cards.json';
import filings from '../scripts/markbank/authoring/reviews/classical-2011-higher-athens-allocations-20261203/filings.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const find = (part: string) => {
  const c = CARDS.find(card => card.id === (part.startsWith('clas-') ? part : `clas-2011-hl-${part}`));
  if (!c || c.kind !== 'question') throw new Error(`Missing 2011 Athens task ${part}`);
  return c;
};
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();
describe('2011 Higher Athens published allocations canonical source and routes', () => {
  it.each(proposals)('$id keeps the exact source task, guidance and source readers', async source => {
    const c = find(source.id);
    expect(tariffReconciles(c)).toBe(true);
    for (const [key, value] of Object.entries(source)) {
      if (key === 'coversAsks') expect(c).not.toHaveProperty(key);
      else expect(c).toHaveProperty(key, value);
    }
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect((screen.getByTestId('mark-bank-question-text').textContent ?? '').replace(/\s+/g, ''))
      .toBe(source.questionText.replace(/\s+/g, ''));
    expect(screen.queryByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    reveal();
    for (const row of c.rows) for (const text of [row.verbatim, row.contextNote].filter(Boolean)) {
      expect(norm(document.body.textContent ?? '')).toContain(norm(text!));
    }
    fireEvent.click(screen.getByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ }));
    const scheme = c.additionalSourceMaterials!.find(s => s.documentKind === 'scheme')!;
    await waitFor(() => expect(screen.getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(scheme.pages.map(page => JSON.stringify(scheme.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
  });

  it.each(filings)('$id reaches its own Atlas and Practice links in both directions', async filing => {
    await loadAtlasModel('classical-studies');
    const c = find(filing.id), ask = askRecord(c.id)!;
    for (const previous of filing.headings) expect(askInTopic(ask, previous)).toBe(true);
    const headings = ['former-classical-studies-a'];
    expect(ask.topics.map(topic => topic.id)).toEqual(headings);
    expect(ask.year).toBe(2011); expect(ask.level).toBe('higher'); expect(ask.n).toBe('1');
    const link = atlasLinkForCard(c.id, c.questionRef)!;
    expect(link.heading.id).toBe(headings[0]);
    const sameQuestion = asksForQuestion(ask.atlasSubjectId, ask.year, ask.level, ask.fileid, ask.n)
      .filter(record => record.topics.some(topic => headings.includes(topic.id)));
    expect(sameQuestion.map(record => record.cardId)).toContain(c.id);
    expect(new URL(markBankLinkForCards(sameQuestion.map(record => record.cardId)), 'https://example.test')
      .searchParams.get('cards')!.split(',')).toContain(c.id);
  });

});
