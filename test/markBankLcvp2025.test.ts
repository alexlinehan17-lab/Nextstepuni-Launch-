import { readFileSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import { expectFiledAndGetArchiveIds } from './atlasFilingAssertions';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { CARDS } from '../components/MarkBank/cards/lcvp/common';
import { tariffReconciles } from '../types/markBank';
import review from '../scripts/markbank/authoring/lcvp/2025-cl-main-review.json';
import anchors from '../scripts/paper-trail/answers/2025/LC462CLP000EV.pdf.json';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import { curriculumNodeIdsForExamTopic } from '../data/examTopics/registry';
// Large review JSON is read at run time, not imported, so the test typecheck stays within its heap.
const local = JSON.parse(readFileSync(`${__dirname}/../data/examTopics/link-modules-local-crosswalk.json`, 'utf8'));

const all = CARDS.filter(c => c.id.startsWith('lcvp-2025-cl-') && !c.id.includes('-deferred-'));
const get = (suffix: string) => {
  const card = all.find(c => c.id === `lcvp-2025-cl-${suffix}`);
  if (!card || card.kind !== 'question') throw new Error(suffix);
  return card;
};

beforeAll(() => loadAtlasModel('lcvp'));

describe('LCVP 2025: original task boundaries and allocations', () => {
  it('preserves the original review and covers all 52 independently counted asks', () => {
    expect(review.manualOriginalLeaves).toBe(46);
    expect(review.manualSectionLeaves).toEqual({ A: 9, B: 7, C: 30 });
    expect(all).toHaveLength(52);
    expect(['a', 'b', 'c'].map(s => all.filter(c => c.id.startsWith(`lcvp-2025-cl-${s}`)).length)).toEqual([9, 8, 35]);
    expect(all.reduce((sum, c) => sum + c.totalMarks, 0)).toBe(235);
    expect(all.map(c => c.id).sort()).toEqual([...review.tasks.map(c => c.id), 'lcvp-2025-cl-b3ii-2', 'lcvp-2025-cl-c2aii', 'lcvp-2025-cl-c2b-2', 'lcvp-2025-cl-c2d-2', 'lcvp-2025-cl-c4a-2', 'lcvp-2025-cl-c4d-2', 'lcvp-2025-cl-c6c-2'].sort());
    expect(get('a6ii').totalMarks).toBe(4);
    expect(get('c2a').totalMarks).toBe(2);
    expect(['c4d', 'c4d-2'].map(s => get(s).totalMarks)).toEqual([3, 6]);
    for (const c of all) {
      if (c.kind !== 'question') throw new Error(c.id);
      expect(tariffReconciles(c), c.id).toBe(true);
      expect(c.questionText + c.stem).not.toMatch(/Leaving Certificate Vocational Programme 2025|Link Modules Examination/);
    }
  });

  it('keeps the nine AV tasks bound to the original video and A2 whole-response 0/2 ladder', () => {
    const video = get('a1').videoMaterial;
    expect(video?.kind).toBe('source-video');
    expect(video?.canonicalUrl).toBe('https://www.examinations.ie/archive/exampapers/2025/LC462CLP031EV.mov');
    expect(video?.secFileid).toBe('LC462CLP031EV.mov');
    for (const c of all.filter(c => c.id.startsWith('lcvp-2025-cl-a'))) {
      if (c.kind !== 'question') throw new Error(c.id);
      expect(c.videoMaterial).toEqual(video);
      expect(c.audioMaterial).toBeUndefined();
      expect(c.additionalSourceMaterials?.[0].pages).toEqual([3]);
    }
    expect(review.media.fullFileDownloaded).toBe(false);
    expect(get('a6i').questionText).toBe('What resources are needed for the presentation?');
    expect(get('a6i').rows[0].group?.options).toEqual(['Laptop', 'Data projector', 'USB', 'Notes']);
    expect(get('a2').tariffModel.kind).toBe('fixed');
    expect(get('a2').rows[0].permittedMarks).toEqual([0, 2]);
    expect(get('a2').rows[0].verbatim).toContain('going back into the local community');
    expect(get('a2').rows[0].verbatim).toContain('already had people in from local businesses');
    expect(get('a2').rows[0].contextNote).toContain('going back into the local community');
    expect(get('a2').rows[0].contextNote).toContain('already had people in from local businesses');
    expect(get('a8').stem ?? '').not.toContain('Glenhale');
  });

  it('retains the four required SWOT categories and literal unresolved allocation without guessing weights', () => {
    const c = get('b1');
    expect(c.totalMarks).toBe(6);
    expect(c.tariffModel.kind).toBe('questionTotal');
    expect(c.rows.map(r => r.marks)).toEqual([null, null, null, null]);
    expect(c.rows.map(r => r.verbatim.split(':')[0])).toEqual(['Strength', 'Weakness', 'Opportunity', 'Threat']);
    expect(c.rows[0].contextNote).toContain('6 marks (2+2+1+1)');
    expect(c.rows[0].contextNote).toContain('allocation ambiguity');
    expect(c.rows[0].contextNote).toContain('ONE strength, ONE weakness, ONE opportunity and ONE threat');
    expect(c.rows[2].verbatim).toContain('apprenticeships');
    expect(c.rows[3].verbatim).toContain('uncertain economic conditions');
    expect(all.filter(c => c.kind === 'question' && c.tariffModel.kind === 'questionTotal').map(c => c.id)).toEqual(review.heldNumericScoring);
  });

  it('carries the complete case and dependent asks while paying action-plan content instead of headings', () => {
    for (const c of all.filter(c => c.id.startsWith('lcvp-2025-cl-b'))) {
      if (c.kind !== 'question') throw new Error(c.id);
      expect(c.stem).toContain('a market town');
      expect(c.stem).toContain('sustain and revive the town centre');
      expect(c.sourceMaterial?.pages).toEqual([9]);
    }
    expect(get('b2iii').stem).toContain(get('b2ii').questionText);
    expect(get('b2iii').rows[0].group?.claimMax).toBe(3);
    expect(get('b2iii').rows[0].group?.options).toHaveLength(9);
    expect(get('b3ii').totalMarks).toBe(1);
    expect(get('b3ii').rows[0].contextNote).toContain('Relocate the schools outside the town');
    const plan = get('b3ii-2');
    expect(plan.totalMarks).toBe(5);
    expect(plan.rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 5, unprinted: true });
    expect(plan.rows[0].parts?.map(p => p.marks)).toEqual([1, 1, 1, 1, 1]);
    expect(plan.rows[0].contextNote).toContain('NO MARKS FOR HEADINGS');
    for (const h of ['Aims/Objectives', 'Research methods', 'Analysis of research', 'Resources/action steps', 'Schedule of time', 'Costings/finance', 'Evaluation methods']) expect(plan.rows[0].contextNote).toContain(h);
  });

  it('requires the complete questionnaire, matched subject profiles and source-description-reason profiles', () => {
    expect(get('c1c').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 8, unprinted: true });
    expect(get('c1c').rows[0].parts?.map(p => p.marks)).toEqual(Array(8).fill(1));
    expect(get('c1c').rows[0].parts?.map(p => p.verbatim)).toEqual(['Heading', 'variety of question styles', 'instructions', 'Question 1', 'Question 2', 'Question 3', 'Question 4', 'Question 5']);
    expect(get('c1d').stem).toContain(get('c1c').questionText);
    expect(get('c2a').questionText).toContain('(i) Name two Leaving Certificate subjects');
    expect(get('c2aii').questionText).toContain('(ii) Outline how these subjects');
    expect(['c2a', 'c2aii'].map(s => get(s).rows[0].parts?.map(p => p.marks))).toEqual([[1, 1], [1, 1]]);
    for (const suffix of ['c2a', 'c2aii']) expect(get(suffix).rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 2, unprinted: true });
    expect(get('c2aii').rows[0].contextNote).toContain('the two Leaving Certificate subjects named in (i)');
    expect(get('c2d').rows.slice(0, 3).map(r => r.parts?.map(p => p.verbatim))).toEqual(Array(3).fill(['Source', 'Description']));
    expect(get('c2d-2').rows.slice(0, 3).map(r => [r.verbatim, r.marks])).toEqual(Array(3).fill(['Reason', 1]));
    for (const suffix of ['c2d', 'c2d-2']) expect(get(suffix).rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });
    expect(get('c2d').rows[0].contextNote).toContain('Self-assessment/aptitude tests');
  });

  it('keeps coherent visited-business and challenge profiles, with the complete eight-cell table', () => {
    expect(['c4a', 'c4a-2'].map(s => get(s).rows[0].permittedMarks)).toEqual([[0, 2], [0, 2]]);
    for (const suffix of ['c4a', 'c4a-2']) expect(get(suffix).rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 2, unprinted: true });
    expect(get('c4a-2').rows[0].contextNote).toContain('the same visited business');
    expect(get('c4b').rows[0].parts).toHaveLength(4);
    expect(get('c4b').rows[0].contextNote).toContain('No marks for headings');
    expect(get('c4b').rows[0].contextNote).toContain('Production/Manufacturing process');
    const challenge = get('c4d');
    expect(challenge.rows.map(r => r.marks)).toEqual([1, 1, 1]);
    expect(get('c4d-2').rows.map(r => r.marks)).toEqual([2, 2, 2]);
    expect(get('c4d-2').rows.map(r => r.permittedMarks)).toEqual([[0, 1, 2], [0, 1, 2], [0, 1, 2]]);
    const profiles = challenge.rows[0].contextNote!.split('Way(s) to overcome 2m (1+1) ')[1].split(/ (?=[1-8]\. )/);
    expect(profiles).toHaveLength(8);
    expect(profiles.map(p => p.split(' ')[0])).toEqual(['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.']);
    expect(profiles[0]).toContain('Funding cashflow/securing funding/managing debt');
    expect(profiles[0]).toMatch(/make workers redundant$/);
    expect(profiles[1]).toMatch(/necessary skills$/);
    expect(profiles[2]).toMatch(/services option$/);
    expect(profiles[3]).toMatch(/other countries$/);
    expect(profiles[4]).toContain('Brexit/ U.S. Tariffs');
    expect(profiles[4]).toMatch(/locally where possible$/);
    expect(profiles[5]).toMatch(/more efficient$/);
    expect(profiles[6]).toMatch(/good customer service$/);
    expect(profiles[7]).toMatch(/stay informed$/);
  });

  it('restores the Agenda heading and retains required category quotas and historical source guidance', () => {
    expect(get('c5a').totalMarks).toBe(4);
    expect(get('c5a').rows.map(r => r.marks)).toEqual([1, 3]);
    expect(get('c5a').rows[1].group?.claimMax).toBe(3);
    expect(get('c5a').rows[1].group?.options).toHaveLength(10);
    expect([get('c5c').totalMarks, get('c5d').totalMarks]).toEqual([9, 8]);
    expect(['c6c', 'c6c-2'].map(s => get(s).rows[0].verbatim)).toEqual(['Advantages', 'Disadvantages']);
    expect(['c6c', 'c6c-2'].map(s => get(s).totalMarks)).toEqual([4, 4]);
    expect(['c6c', 'c6c-2'].map(s => get(s).rows[0].parts?.map(p => p.permittedMarks))).toEqual([[[0, 1, 2], [0, 1, 2]], [[0, 1, 2], [0, 1, 2]]]);
    expect(get('c6c').rows[0].contextNote).toContain('Saving money/fuel cost/childcare cost/lunch costs');
    expect(get('c6c-2').rows[0].contextNote).toContain('Cost of equipment and infrastructure/potential energy bill');
    expect(get('c3d').rows[0].contextNote).toContain('€9.45');
    expect(get('c7ai').rows[0].permittedMarks).toEqual([0, 1, 2]);
    expect(get('c7aii').rows[0].group?.claimMax).toBe(1);
    expect(get('c7aii').rows[0].group?.perOption).toBe(2);
    expect(get('c7aii').rows[0].group?.options).toHaveLength(6);
  });

  it('retains all original 18 Atlas identities, complete ranges and canonical subject topics', () => {
    expect(anchors.q.map(q => q.n)).toEqual(Array.from({ length: 18 }, (_, i) => String(i + 1)));
    expect(anchors.q.slice(11).map(q => [q.pP, q.endP])).toEqual([[16, 18], [19, 21], [22, 24], [25, 27], [28, 30], [31, 33], [34, 36]]);
    expect(anchors.q.find(q => q.n === '9')?.region.map(r => r.p)).toEqual([6]);
    expect(anchors.q.find(q => q.n === '15')?.region.map(r => r.p)).toEqual([13, 14]);
    expect(anchors.q.find(q => q.n === '17')?.region.map(r => r.p)).toEqual([16, 17, 18]);
    expect(local.reviewedEnglish2025.markBankMappings).toHaveLength(45);
    const paper = PAPER_TOPIC_TAGS.find(p => p.subjectId === 'link-modules' && p.year === 2025 && p.lang === 'ev')!;
    expect(paper.q).toHaveLength(18);
    for (const mapping of local.reviewedEnglish2025.markBankMappings) {
      const topics = expectFiledAndGetArchiveIds(paper, paper.q.find(q => q.n === mapping.n)!, mapping.id);
      expect(topics, mapping.id).toEqual(expect.arrayContaining(mapping.atlasTopicIds));
      expect(topics.some(t => curriculumNodeIdsForExamTopic(t).includes(mapping.topicId)), mapping.id).toBe(true);
    }
  });
});
