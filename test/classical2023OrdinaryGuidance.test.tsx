import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { tariffReconciles } from '../types/markBank';
import sources from '../scripts/markbank/authoring/reviews/classical-2023-ordinary-guidance-20261203/section-a/source-records.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);
const find = (key: string) => {
  const c = CARDS.find(card => card.id === (key.startsWith('clas-') ? key : `clas-2023-ol-${key}`));
  if (!c || c.kind !== 'question') throw new Error(`Missing 2023 Ordinary task ${key}`);
  expect(tariffReconciles(c)).toBe(true);
  return c;
};
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();

describe('2023 Ordinary exact questions and complete published guidance', () => {
  it.each(sources)('$id reveals its full own guide without replacing the question', source => {
    const c = find(source.id);
    expect(c.questionText).toBe(source.ownQuestion);
    expect(c.totalMarks).toBe(source.publishedTotal);
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(norm(document.body.textContent ?? '')).not.toContain(norm(source.publishedGuidance));
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(norm(c.rows.map(row => [row.verbatim, row.contextNote].filter(Boolean).join(' ')).join(' '))).toBe(norm(source.publishedGuidance));
    for (const row of c.rows) for (const block of [row.verbatim, row.contextNote].filter(Boolean)) {
      expect(norm(document.body.textContent ?? '')).toContain(norm(block!));
    }
    expect(c.additionalSourceMaterials?.some(s => s.documentKind === 'scheme')).toBe(true);
  });

  it('keeps all chosen images and complete alternative passages', () => {
    expect(find('q1b').stem).toContain('one of Images A, B or C');
    expect(find('q1b').questionFigure?.src).toBe('/exam-figures/classical-studies/2023/ordinary/guidance-images-a-b-c.png');
    expect(find('q5b').questionFigure?.src).toBe('/exam-figures/classical-studies/2023/ordinary/guidance-images-h-i.png');
    expect(find('q8b').questionFigure?.src).toBe('/exam-figures/classical-studies/2023/ordinary/guidance-image-m.png');
    expect(find('q9b').stem).toContain('Text A:');
    expect(find('q9b').stem).toContain('Text B:');
    expect(find('q9b').topicId).toBe('classical-studies-0-3');
    expect(find('q9b').additionalTopicIds).toEqual(['classical-studies-0-4']);
    expect(find('q10b').stem).toContain('Text A:');
    expect(find('q10b').stem).toContain('Text B:');
    expect(find('q10b').questionText).toContain('at least one poem in Horace’s Odes and Epodes');
    expect(find('q10b').rows[0].verbatim).toContain('Discussion of their own views/experiences.');
    expect(find('q4d').stem).toContain('a military event from the campaigns of Alexander the Great or Julius Caesar');
  });

  it('preserves independent detail/explanation and two chosen moments without invented examples', () => {
    const goddess = find('q1b');
    for (const detail of [0, 3]) for (const explanation of [0, 2]) {
      expect(marksClaimed(goddess, { 'response:detail': detail, 'response:explanation': explanation })).toBe(detail + explanation);
    }
    expect(marksClaimed(goddess, { 'response:detail': 1, 'response:explanation': 1 })).toBe(0);
    const moments = find('q8c');
    for (let first = 0; first <= 5; first++) for (let second = 0; second <= 5; second++) {
      expect(marksClaimed(moments, { 'response:moment-1': first, 'response:moment-2': second })).toBe(first + second);
    }
    expect(moments.rows).toHaveLength(1);
    expect(moments.rows[0].parts).toHaveLength(2);
  });

  it.each([['q1d', 3, 6], ['q7c', 2, 7], ['q10b', 2, 10]] as const)('%s keeps the opinion and every explanation-band award', (key, opinion, cap) => {
    const c = find(key);
    for (const mark of [0, opinion]) for (let explanation = 0; explanation <= cap; explanation++) {
      expect(marksClaimed(c, { 'response:opinion': mark, 'response:explanation': explanation })).toBe(mark + explanation);
    }
    const guide = `${c.rows[0].verbatim} ${c.rows[0].contextNote ?? ''}`;
    expect(guide).toContain('Full:');
    expect(guide).toContain('Partial:');
    expect(guide).toContain('Very Basic:');
  });

  it('requires the full Q4(d) reason-count guidance rather than inventing per-reason marks', () => {
    const c = find('q4d');
    expect(c.rows).toHaveLength(1);
    expect(c.rows[0].parts).toBeUndefined();
    expect(c.rows[0].verbatim).toContain('Full (at least two reasons): 7-8');
    expect(c.rows[0].verbatim).toContain('Partial (at least one reason): 4-6');
    expect(find('q4b').rows[0].permittedMarks).toEqual([0, 4]);
    expect(marksClaimed(find('q4b'), { response: 1 })).toBe(0);
  });

  it('keeps Q15’s flexible30+20 and complete overall50 descriptors without the other questions’ subdivision cap', () => {
    const c = find('q15');
    expect(c.topicId).toBe('classical-studies-2-3');
    expect(c.questionText).toBe('Discuss Alexander the Great’s and /or Julius Caesar’s attitude towards the conquered. Support your answer with examples of how the conquered were treated.');
    expect(c.rows.map(row => row.marks)).toEqual([30, 20]);
    expect(c.rows.every(row => row.parts === undefined)).toBe(true);
    expect(c.rows[0].contextNote).toContain('(15 + 15), (10+10+10), (8+8+7+7)');
    expect(c.rows[0].contextNote).toContain('5-7 marks for a basic point');
    const quality = c.rows[1].contextNote!;
    expect(quality).toContain('11-20: Good Quality');
    expect(quality).toContain('1-10: Low Quality');
    expect(quality).toContain('Guidance for the combined total: 50 marks across development and quality.');
    for (const band of ['41-50', '31-40', '21-30', '1-20']) expect(quality).toContain(band);
    expect(quality).toContain('Most or all ideas and/or points lack purpose and relevance.');
    expect(quality).not.toContain('parts a and b');
    for (let development = 0; development <= 30; development++) for (let mark = 0; mark <= 20; mark++) {
      expect(marksClaimed(c, { development, quality: mark })).toBe(development + mark);
    }
  });
});
