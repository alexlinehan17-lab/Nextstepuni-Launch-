import { readFileSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import { expectFiledAndGetArchiveIds } from './atlasFilingAssertions';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { CARDS } from '../components/MarkBank/cards/lcvp/common';
import { tariffReconciles } from '../types/markBank';
import review from '../scripts/markbank/authoring/lcvp/2024-cl-main-review.json';
import anchors from '../scripts/paper-trail/answers/2024/LC462CLP000EV.pdf.json';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import { curriculumNodeIdsForExamTopic } from '../data/examTopics/registry';
// Large review JSON is read at run time, not imported, so the test typecheck stays within its heap.
const local = JSON.parse(readFileSync(`${__dirname}/../data/examTopics/link-modules-local-crosswalk.json`, 'utf8'));

const all = CARDS.filter(c => c.id.startsWith('lcvp-2024-cl-') && !c.id.includes('-deferred-'));
const get = (suffix: string) => {
  const card = all.find(c => c.id === `lcvp-2024-cl-${suffix}`);
  if (!card || card.kind !== 'question') throw new Error(suffix);
  return card;
};

beforeAll(() => loadAtlasModel('lcvp'));

describe('LCVP 2024: complete source tasks and required components', () => {
  it('preserves the original review and covers all 52 independently counted asks', () => {
    expect(review.manualOriginalLeaves).toBe(47);
    expect(review.manualSectionLeaves).toEqual({ A: 8, B: 6, C: 33 });
    expect(all).toHaveLength(52);
    expect(['a', 'b', 'c'].map(s => all.filter(c => c.id.startsWith(`lcvp-2024-cl-${s}`)).length)).toEqual([8, 7, 37]);
    expect(all.reduce((sum, c) => sum + c.totalMarks, 0)).toBe(235);
    expect(all.map(c => c.id).sort()).toEqual([...review.tasks.map(c => c.id), 'lcvp-2024-cl-b3iii-2', 'lcvp-2024-cl-c1bi-2', 'lcvp-2024-cl-c2aii', 'lcvp-2024-cl-c2d-2', 'lcvp-2024-cl-c3d-2', 'lcvp-2024-cl-c5c-2', 'lcvp-2024-cl-c7ai'].sort());
    expect(['b3iii', 'c1bi', 'c1bii', 'c1ci', 'c2a', 'c6a'].map(s => get(s).totalMarks)).toEqual([1, 1, 2, 2, 2, 4]);
    for (const c of all) {
      if (c.kind !== 'question') throw new Error(c.id);
      expect(tariffReconciles(c), c.id).toBe(true);
      expect(c.tariffModel.kind).toBe('fixed');
      expect(c.questionText + c.stem).not.toMatch(/Leaving Certificate Vocational Programme 2024|Link Modules Examination/);
    }
  });

  it('binds all eight AV tasks to the original video and preserves expanded-response 0/2 rules', () => {
    const video = get('a1').videoMaterial;
    expect(video?.canonicalUrl).toBe('https://www.examinations.ie/archive/exampapers/2024/LC462CLP031EV.mov');
    expect(video?.kind).toBe('source-video');
    for (const c of all.filter(c => c.id.startsWith('lcvp-2024-cl-a'))) {
      if (c.kind !== 'question') throw new Error(c.id);
      expect(c.videoMaterial).toEqual(video);
      expect(c.audioMaterial).toBeUndefined();
      expect(c.additionalSourceMaterials?.[0].pages).toEqual([3]);
    }
    expect(review.media.fullFileDownloaded).toBe(false);
    for (const suffix of ['a6', 'a7']) {
      const row = get(suffix).rows[0];
      expect(row.group?.claimMax).toBe(3);
      expect(row.group?.perOption).toBe(2);
      expect(row.contextNote).toContain('(0/2), expansion needed');
      expect(row.contextNote).toContain('no 1-mark step');
    }
    expect(get('a6').rows[0].group?.options).toHaveLength(7);
    expect(get('a7').rows[0].group?.options).toHaveLength(4);
    expect(get('a5').rows[0].parts?.map(p => p.permittedMarks)).toEqual([[0, 1, 2], [0, 1, 2]]);
  });

  it('keeps both complete business options and matches the separate reasons to the chosen option', () => {
    for (const c of all.filter(c => c.id.startsWith('lcvp-2024-cl-b'))) {
      if (c.kind !== 'question') throw new Error(c.id);
      expect(c.stem).toContain('Sandra');
      expect(c.stem).toContain('Babyboo');
      expect(c.stem).toContain('Zebra');
      expect(c.sourceMaterial?.pages).toEqual([9]);
    }
    const c = get('b3iii');
    expect(c.totalMarks).toBe(1);
    expect(c.rows.map(r => r.marks)).toEqual([1]);
    expect(get('b3iii-2').totalMarks).toBe(3);
    expect(c.rows[0].contextNote).toContain('ONE of the two');
    expect(get('b3iii-2').rows[0].parts?.map(p => p.permittedMarks)).toEqual([[0, 1], [0, 1], [0, 1]]);
    const pools = get('b3iii-2').rows[0].printedAnswer!.split(/\n(?=Option 2 - )/);
    expect(pools).toHaveLength(2);
    expect(pools[0]).toContain('Sell Babyboo to Zebra');
    expect(pools[0]).toContain('€1 million');
    expect(pools[0]).not.toContain('baby products');
    expect(pools[1]).toContain('Expand into the Department store');
    expect(pools[1]).toContain('baby products');
    expect(pools[1]).toContain('established customer base');
  });

  it('retains the complete growth table and separate research and promotion asks', () => {
    expect(['c1bi', 'c1bi-2'].map(s => get(s).totalMarks)).toEqual([1, 3]);
    expect(get('c1bi').rows[0].verbatim).toContain('Desk/Secondary');
    expect(get('c1bi-2').rows[0].parts).toHaveLength(3);
    for (const suffix of ['c1bi', 'c1bi-2', 'c1bii']) {
      expect(get(suffix).sourceMaterial?.pages).toEqual([16]);
      expect(get(suffix).stem).toContain('www.centralbank.ie, 2023');
    }
    expect(get('c1bii').rows[0].permittedMarks).toEqual([0, 1, 2]);
    expect(get('c1bii').rows[0].contextNote).toContain('MUST refer to the table years or percentages');
    expect(get('c1bii').rows[0].verbatim).toContain('Slowdown in the economy');
    expect(get('c1bii').rows[0].verbatim).toContain('Decrease forecasted');
    for (const suffix of ['c1ci', 'c1cii']) expect(get(suffix).stem).toContain('Promotion is one of the 4Ps');
    expect([get('c1ci').totalMarks, get('c1cii').totalMarks]).toEqual([2, 4]);
  });

  it('requires election of officers and matching visit-in profiles instead of interchangeable categories', () => {
    expect(['c2a', 'c2aii'].map(s => get(s).rows[0].permittedMarks)).toEqual([[0, 2], [0, 2]]);
    for (const suffix of ['c2a', 'c2aii']) expect(get(suffix).rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 2, unprinted: true });
    expect(get('c2aii').rows[0].contextNote).toContain('the same business enterprise invited to school in (i)');
    expect(get('c2b').rows.map(r => r.marks)).toEqual([1, 1, 4]);
    expect(get('c2b').rows[0].verbatim).toBe('AGENDA');
    expect(get('c2b').rows[1].verbatim).toContain('Election of Officers');
    expect(get('c2b').rows[1].contextNote).toContain('COMPULSORY');
    expect(get('c2b').rows[2].group?.claimMax).toBe(4);
    expect(get('c2b').rows[2].group?.options).toHaveLength(7);
    expect(get('c2b').rows[2].group?.options.some(option => option.includes('Election of Officers'))).toBe(false);
    expect(get('c2d').rows.map(r => r.parts?.map(p => p.marks))).toEqual([[1, 1], [1, 1], [1, 1]]);
    expect(get('c2d-2').rows.map(r => r.marks)).toEqual([1, 1, 1]);
    expect(['c2d', 'c2d-2'].map(s => get(s).totalMarks)).toEqual([6, 3]);
    for (const suffix of ['c2d', 'c2d-2']) expect(get(suffix).rows[0].contextNote).toContain('No repetition of reasons');
  });

  it('preserves the complete local-area tables and two matching solutions for every selected issue', () => {
    expect(get('c3a').rows[0].group?.options).toHaveLength(17);
    expect(get('c3a').rows[0].group?.claimMax).toBe(4);
    expect(get('c3a').rows[0].group?.options).toContain('Principal economic activities');
    expect(get('c3a').rows[0].group?.options).toContain('Healthcare');
    expect(get('c3a').rows[0].group?.options).toContain('Arts/Culture/Entertainment');
    expect(get('c3a').rows[0].group?.options).toContain('Geographical aspects');
    expect(get('c3b').stem).toContain(get('c3a').questionText);
    expect(get('c3b').rows[0].parts?.map(p => p.permittedMarks)).toEqual([[0, 2], [0, 2], [0, 2]]);
    expect(get('c3b').rows[0].contextNote).toContain('ONE aspect');
    expect(get('c3d').rows.map(r => [r.verbatim, r.marks])).toEqual(Array(3).fill(['Challenge/Issue', 1]));
    expect(get('c3d-2').totalMarks).toBe(6);
    expect(get('c3d-2').rows.slice(0, 3).map(r => r.parts?.map(p => [p.verbatim, p.marks]))).toEqual(Array(3).fill([['First way to overcome', 1], ['Second way to overcome', 1]]));
    expect(get('c3d-2').rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });
    expect(get('c3d-2').rows.at(-1)?.contextNote).toContain('For Education/school places the only model is Contact Dept. of Education to increase places. A second way is not printed.');
    expect(get('c3d').rows[0].printedAnswer).toContain('Housing/homelessness\nDiscussion with council/politicians');
    expect(get('c3d').rows[0].printedAnswer).toContain('Any other relevant point');
    expect(get('c3d').rows[0].contextNote).toContain('do not automatically count the slash as two independent actions');
    expect(get('c3b').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });
  });

  it('keeps compulsory diary, full career pool, inclusive-workplace components and separate activity asks', () => {
    expect(get('c4c').rows[0].group?.claimMax).toBe(6);
    expect(get('c4dii').rows.map(r => r.marks)).toEqual([2, 4, 0]);
    expect(get('c4dii').rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });
    expect(get('c4dii').rows[0].contextNote).toContain('COMPULSORY');
    expect(get('c4dii').rows[1].parts).toHaveLength(2);
    for (const word of ['home', 'school', 'community']) expect(get('c4dii').rows[1].printedAnswer).toContain(word);
    expect(get('c5a').rows[0].group?.options).toHaveLength(18);
    expect(get('c5a').rows[0].group?.options).toContain('Carpentry');
    expect(get('c5c').rows.map(r => r.marks)).toEqual([1, 1, 1]);
    expect(get('c5c-2').rows.map(r => r.marks)).toEqual([1, 1, 1, 0]);
    expect(get('c5c-2').rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });
    expect(get('c5c').rows[0].contextNote).toContain('Any reason must relate to the Apprenticeship Fair');
    expect(get('c6a').rows.map(r => r.marks)).toEqual([1, 3]);
    expect(get('c6a').rows[0].verbatim).toBe('Mix of people');
    expect(get('c6a').rows[0].printedAnswer).toContain('An inclusive workplace is one whereby');
    expect(get('c6a').rows[0].contextNote).not.toContain('An inclusive workplace');
    expect(get('c6a').rows[1].printedAnswer?.split('\n')).toHaveLength(3);
    expect(get('c6a').rows[1].parts).toHaveLength(3);
    expect(get('c7aii').conceptId).toBe('brief-overview-role-activity');
    expect(get('c7aii').questionRef).toContain('Q7(a)');
    expect(['c7ai', 'c7aii'].map(s => get(s).totalMarks)).toEqual([2, 2]);
    for (const suffix of ['c7ai', 'c7aii']) {
      expect(get(suffix).rows[0].permittedMarks).toEqual([0, 2]);
      expect(get(suffix).rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 2, unprinted: true });
    }
    expect(get('c7ai').questionText).toBe('(i) Name one LCVP team activity in which you participated.');
    expect(get('c7aii').questionText).toBe('(ii) Give a brief overview of your role in this activity.');
    expect(get('c7aii').rows[0].contextNote).toContain('the same LCVP team activity selected in (i)');
  });

  it('preserves all 18 original Atlas identities and complete multi-page source regions', () => {
    expect(anchors.q.map(q => q.n)).toEqual(Array.from({ length: 18 }, (_, i) => String(i + 1)));
    expect(anchors.q.slice(11).map(q => [q.pP, q.endP])).toEqual([[16, 18], [19, 21], [22, 24], [25, 27], [28, 30], [31, 33], [34, 36]]);
    expect(anchors.q.find(q => q.n === '11')?.region.map(r => r.p)).toEqual([4, 5]);
    expect(anchors.q.find(q => q.n === '13')?.region.map(r => r.p)).toEqual([7, 8, 9]);
    expect(local.reviewedEnglish2024.markBankMappings).toHaveLength(45);
    const paper = PAPER_TOPIC_TAGS.find(p => p.subjectId === 'link-modules' && p.year === 2024 && p.lang === 'ev')!;
    for (const mapping of local.reviewedEnglish2024.markBankMappings) {
      const topics = expectFiledAndGetArchiveIds(paper, paper.q.find(q => q.n === mapping.n)!, mapping.id);
      expect(topics, mapping.id).toEqual(expect.arrayContaining(mapping.atlasTopicIds));
      expect(topics.some(t => curriculumNodeIdsForExamTopic(t).includes(mapping.topicId)), mapping.id).toBe(true);
    }
  });
});
