import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { archiveTopicIds, expectFiledQuestion } from './atlasFilingAssertions';
import { CARDS as ORDINARY_DECK } from '../components/MarkBank/cards/maths/ordinary';
import { CARDS as HIGHER_DECK } from '../components/MarkBank/cards/maths/higher';
import type { SecQuestionCard } from '../types/markBank';
import { questionsForTopics, topicsForPaper } from '../components/PaperTrail/topics';
import { examTopicIdsForQuestion } from '../data/examTopics/registry';
import { isAnswerMap, preferredAnswersUrl } from '../components/PaperTrail/vaultResolve';
import { paperRegionFor, schemeRegionFor } from '../components/PaperTrail/paperRegion';
import type { PaperAnswerMap } from '../types/paperTrail';
import review from '../scripts/markbank/mathematics/reviews/2025-ordinary-p1-deferred.json';
import reviewP2 from '../scripts/markbank/mathematics/reviews/2025-ordinary-p2-deferred.json';
import reviewHL1 from '../scripts/markbank/mathematics/reviews/2025-higher-p1-deferred.json';
import reviewHL2 from '../scripts/markbank/mathematics/reviews/2025-higher-p2-deferred.json';

import review2024HL1 from '../scripts/markbank/mathematics/reviews/2024-higher-p1-deferred.json';
import review2024HL2 from '../scripts/markbank/mathematics/reviews/2024-higher-p2-deferred.json';

import review2023HL1 from '../scripts/markbank/mathematics/reviews/2023-higher-p1-deferred.json';

// The Mathematics decks hold question cards only; typed so, the tests read their point-card fields.
const CARDS = ORDINARY_DECK as SecQuestionCard[];
const HIGHER_CARDS = HIGHER_DECK as SecQuestionCard[];
const prefix = 'maths-2025-ol-deferred-p1-q';
const cards = CARDS.filter(c => c.id.startsWith(prefix));


beforeAll(() => loadAtlasModel('maths'));

describe('2024 Higher deferred Paper 2', () => {
  const prefix='maths-2024-hl-deferred-p2-q';
  const cards=HIGHER_CARDS.filter(c=>c.id.startsWith(prefix));
  it('covers all 380 offered marks at the 41 published task boundaries', () => {
    expect(cards).toHaveLength(41);
    expect(cards.map(c=>c.id).sort()).toEqual(review2024HL2.cards.map(c=>c.id).sort());
    expect(cards.reduce((s,c)=>s+c.totalMarks,0)).toBe(380);
    for(const [n,marks] of Object.entries(review2024HL2.printedQuestionMarks))
      expect(cards.filter(c=>c.questionRef.match(/Q(\d+)/)?.[1]===n).reduce((s,c)=>s+c.totalMarks,0),n).toBe(marks);
    for(const [id,marks] of [['1-a-i-ii',15],['5-a-i-ii',10],['7-c-i-ii',10],['7-d-i-ii',10],['9-b-i-ii',10],['9-d-i-ii',10],['10-a-i-ii',15]] as const)
      expect(cards.find(c=>c.id===prefix+id)?.totalMarks,id).toBe(marks);
    const choice=cards.filter(c=>c.id.startsWith(prefix+'9-a-i') && !c.id.endsWith('-ii'));
    expect(choice).toHaveLength(1);
    expect(choice[0].questionText).toContain('0·4, −0·3, 0·9, −0·8');
    expect(choice[0].questionText).toContain('Justify your answer');
    expect(cards.filter(c=>c.id.startsWith(prefix+'2-b'))).toHaveLength(1);
  });
  it('preserves exact scales and provides missing or corrected worked examples', () => {
    expect(cards.find(c=>c.id===prefix+'10-b')?.mathematicsScale).toMatchObject({code:'5A',marks:[0,5]});
    expect(cards.find(c=>c.id===prefix+'6-b')?.mathematicsScale).toMatchObject({code:'15C',marks:[0,6,8,15]});
    for(const id of ['3-a','4-b-i','7-c-i-ii','9-a-ii','10-a-i-ii']) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.attribution).toContain('Worked example: NextStepUni');
    }
    for(const [id,note] of [['7-c-i-ii','true population proportion'],['3-c','∠AOE'],['8-c','length 120 cm'],['10-a-i-ii','0–0·8 seconds']]) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.sourceNote).toContain(note);
    }
  });
  it('exposes every card in Atlas with the exact deferred booklet, full images and hosted answer regions', () => {
    const paper=topicsForPaper('mathematics',2024,'higher','ev',review2024HL2.paperFileid)!;
    expect(paper).toBeDefined();
    const url=preferredAnswersUrl('mathematics',2024,review2024HL2.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2024/${review2024HL2.paperFileid}.json`);
    const hosted=readFileSync('public'+url,'utf8');
    expect(hosted).toBe(readFileSync(`scripts/paper-trail/answers/2024/${review2024HL2.paperFileid}.json`,'utf8'));
    const map:PaperAnswerMap=JSON.parse(hosted);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(review2024HL2.schemeFileid);
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for(const task of review2024HL2.cards) {
      const c=cards.find(c=>c.id===task.id)!;
      expect(c.paperFileid).toBe('LC003ALP200EV-deferred');
      expect(c.questionFigure?.solution).not.toBe(true);
      expect('figure' in c && c.figure?.solution).toBe(true);
      for(const f of [c.questionFigure,'figure' in c?c.figure:undefined]) {
        expect(f,task.id).toBeDefined();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),task.id).toBe(f!.srcHash);
      }
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper.q.find(q=>q.n===n)!;
      const filedTopics = expectFiledQuestion(paper, q, task.id);
      expect(archiveTopicIds(paper, q), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(map.q.find(q=>q.n===n)!).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
      for (const topic of filedTopics) {
        if(!feeds.has(topic))feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2024,level:'higher',lang:'ev',paperKey:'p2',fileid:review2024HL2.paperFileid,n});
      }
    }
  });
});

describe('2023 Higher deferred Paper 1', () => {
  const prefix='maths-2023-hl-deferred-p1-q';
  const cards=HIGHER_CARDS.filter(c=>c.id.startsWith(prefix));
  it('retains shared allocations and every independently reviewed task', () => {
    expect(cards).toHaveLength(44);
    expect(cards.map(c=>c.id).sort()).toEqual(review2023HL1.cards.map(c=>c.id).sort());
    expect(cards.reduce((s,c)=>s+c.totalMarks,0)).toBe(380);
    for(const [n,marks] of Object.entries(review2023HL1.printedQuestionMarks))
      expect(cards.filter(c=>c.questionRef.match(/Q(\d+)/)?.[1]===n).reduce((s,c)=>s+c.totalMarks,0),n).toBe(marks);
    for(const id of ['5-a-i-ii','9-a-i-ii'])
      expect(cards.find(c=>c.id===prefix+id)?.totalMarks,id).toBe(15);
    expect(cards.some(c=>c.id===prefix+'5-a-ii')).toBe(false);
    expect(cards.some(c=>c.id===prefix+'9-a-ii')).toBe(false);
    expect(cards.find(c=>c.id===prefix+'8-b-i')?.questionText).toContain('find the roots');
  });
  it('preserves the task-specific scale and makes the comparison independently practicable', () => {
    expect(cards.find(c=>c.id===prefix+'6-a')?.mathematicsScale).toMatchObject({code:'15D',marks:[0,5,8,12,15]});
    expect(cards.find(c=>c.id===prefix+'1-a')?.mathematicsScale).toMatchObject({code:'15D',marks:[0,4,8,12,15]});
    expect(cards.find(c=>c.id===prefix+'9-a-iv')?.mathematicsScale).toMatchObject({code:'5C',marks:[0,2,3,5]});
    expect(cards.find(c=>c.id===prefix+'9-a-iv')?.mathematicsScale?.markingNote).toContain('no substitute official allocation');
    const comparison=cards.find(c=>c.id===prefix+'9-b-iii')!;
    expect(comparison.questionFigure?.solution).not.toBe(true);
    expect(comparison.questionFigure?.attribution).toContain('Context diagram: NextStepUni');
    expect(comparison.questionFigure?.alt).toContain('two printed trout models');
    expect('figure' in comparison && comparison.figure?.sourceNote).toContain('confuses population size with growth rate');
    expect('figure' in comparison && comparison.figure?.attribution).toContain('Worked example: NextStepUni');
    for(const [id,note] of [['3-c','(π/3 + 2nπ)/3'],['4-b-i','k³ − k³'],['7-d-i','Subtract 1'],['9-a-i-ii','−0.814 × 10 = −8.14']]) {
      const card=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in card && card.figure?.sourceNote,id).toContain(note);
    }
  });
  it('exposes every card in Atlas with the exact deferred booklet, full images and hosted answer regions', () => {
    const paper=topicsForPaper('mathematics',2023,'higher','ev',review2023HL1.paperFileid)!;
    expect(paper).toBeDefined();
    const url=preferredAnswersUrl('mathematics',2023,review2023HL1.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2023/${review2023HL1.paperFileid}.json`);
    const hosted=readFileSync('public'+url,'utf8');
    expect(hosted).toBe(readFileSync(`scripts/paper-trail/answers/2023/${review2023HL1.paperFileid}.json`,'utf8'));
    const map:PaperAnswerMap=JSON.parse(hosted);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(review2023HL1.schemeFileid);
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for(const task of review2023HL1.cards) {
      const c=cards.find(c=>c.id===task.id)!;
      expect(c.paperFileid).toBe('LC003ALP100EV-deferred');
      expect(c.questionFigure?.solution).not.toBe(true);
      expect('figure' in c && c.figure?.solution).toBe(true);
      for(const f of [c.questionFigure,'figure' in c?c.figure:undefined]) {
        expect(f,task.id).toBeDefined();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),task.id).toBe(f!.srcHash);
      }
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper.q.find(q=>q.n===n)!;
      const filedTopics = expectFiledQuestion(paper, q, task.id);
      expect(archiveTopicIds(paper, q), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(map.q.find(q=>q.n===n)!).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
      for (const topic of filedTopics) {
        if(!feeds.has(topic))feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2023,level:'higher',lang:'ev',paperKey:'p1',fileid:review2023HL1.paperFileid,n});
      }
    }
  });
});
describe('2024 Higher deferred Paper 1', () => {
  const prefix='maths-2024-hl-deferred-p1-q';
  const cards=HIGHER_CARDS.filter(c=>c.id.startsWith(prefix));
  it('preserves every printed task at its published boundary and all 380 offered marks', () => {
    expect(cards).toHaveLength(40);
    expect(cards.map(c=>c.id).sort()).toEqual(review2024HL1.cards.map(c=>c.id).sort());
    expect(cards.reduce((s,c)=>s+c.totalMarks,0)).toBe(380);
    for(const [n,marks] of Object.entries(review2024HL1.printedQuestionMarks))
      expect(cards.filter(c=>c.questionRef.match(/Q(\d+)/)?.[1]===n).reduce((s,c)=>s+c.totalMarks,0),n).toBe(marks);
    for(const [id,marks] of [['6-b-i-ii',10],['7-a-i-ii',10],['7-b-i-ii',20],['8-e-i-ii',10]] as const)
      expect(cards.find(c=>c.id===prefix+id)?.totalMarks,id).toBe(marks);
    expect(cards.some(c=>c.id===prefix+'7-b-ii')).toBe(false);
    expect(cards.find(c=>c.id===prefix+'8-e-i-ii')?.questionText).toContain('one possible value');
    expect(cards.find(c=>c.id===prefix+'9-d')?.stem).toContain('1·5 ≤ x ≤ 2');
  });
  it('retains numeric awards while explicitly correcting inconsistent printed scale labels', () => {
    for(const [id,code,marks,printed] of [
      ['7-d','10D',[0,3,5,7,10],'10C'],['8-d','5B',[0,2,5],'5C'],
      ['9-d','10C',[0,4,6,10],'10D'],['10-c','5B',[0,2,5],'5C'],
    ] as const) {
      const scale=cards.find(c=>c.id===prefix+id)?.mathematicsScale;
      expect(scale).toMatchObject({code,marks});
      expect(scale?.markingNote).toContain('scheme prints '+printed);
      expect(scale?.markingNote).toContain('every published numeric award is retained');
    }
    expect(cards.find(c=>c.id===prefix+'7-b-i-ii')?.mathematicsScale).toMatchObject({code:'20D',marks:[0,8,11,13,20]});
  });
  it('supplies missing diagrams and explains verified answer corrections', () => {
    for(const id of ['1-c','4-b','7-a-i-ii','8-e-i-ii']) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.attribution).toContain('Worked example: NextStepUni');
    }
    for(const [id,note] of [['1-c','(4, −23/2)'],['7-a-i-ii','+925'],['6-b-i-ii','0 < a < 3'],['9-d','25/24'],['10-d-i','|BC|']]) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.sourceNote).toContain(note);
    }
  });
  it('exposes every card in Atlas with the exact deferred booklet, full images and hosted answer regions', () => {
    const paper=topicsForPaper('mathematics',2024,'higher','ev',review2024HL1.paperFileid)!;
    expect(paper).toBeDefined();
    const url=preferredAnswersUrl('mathematics',2024,review2024HL1.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2024/${review2024HL1.paperFileid}.json`);
    const hosted=readFileSync('public'+url,'utf8');
    expect(hosted).toBe(readFileSync(`scripts/paper-trail/answers/2024/${review2024HL1.paperFileid}.json`,'utf8'));
    const map:PaperAnswerMap=JSON.parse(hosted);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(review2024HL1.schemeFileid);
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for(const task of review2024HL1.cards) {
      const c=cards.find(c=>c.id===task.id)!;
      expect(c.paperFileid).toBe('LC003ALP100EV-deferred');
      expect(c.questionFigure?.solution).not.toBe(true);
      expect('figure' in c && c.figure?.solution).toBe(true);
      for(const f of [c.questionFigure,'figure' in c?c.figure:undefined]) {
        expect(f,task.id).toBeDefined();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),task.id).toBe(f!.srcHash);
      }
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper.q.find(q=>q.n===n)!;
      const filedTopics = expectFiledQuestion(paper, q, task.id);
      expect(archiveTopicIds(paper, q), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(map.q.find(q=>q.n===n)!).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
      for (const topic of filedTopics) {
        if(!feeds.has(topic))feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2024,level:'higher',lang:'ev',paperKey:'p1',fileid:review2024HL1.paperFileid,n});
      }
    }
  });
});

describe('2025 Higher deferred Paper 2', () => {
  const prefix='maths-2025-hl-deferred-p2-q';
  const cards=HIGHER_CARDS.filter(c=>c.id.startsWith(prefix));
  it('retains all printed tasks at their own allocations, keeping shared marks together', () => {
    expect(cards).toHaveLength(43);
    expect(cards.map(c=>c.id).sort()).toEqual(reviewHL2.cards.map(c=>c.id).sort());
    expect(cards.reduce((s,c)=>s+c.totalMarks,0)).toBe(380);
    for(const [n,marks] of Object.entries(reviewHL2.printedQuestionMarks))
      expect(cards.filter(c=>c.questionRef.match(/Q(\d+)/)?.[1]===n).reduce((s,c)=>s+c.totalMarks,0),n).toBe(marks);
    for(const [id,marks] of [['2-a-i-ii',15],['3-a-i-ii',10],['3-b-i-ii',10],['4-a-b',10],['9-b-i-ii',10]] as const)
      expect(cards.find(c=>c.id===prefix+id)?.totalMarks,id).toBe(marks);
    expect(cards.some(c=>c.id===prefix+'4-b')).toBe(false);
    expect(cards.find(c=>c.id===prefix+'7-a')?.questionText).toContain('construction lines');
    expect(cards.find(c=>c.id===prefix+'10-c-iii')?.questionText).toContain('different committee');
  });

  it('uses Paper 2 awards and flags source errors without inventing official guidance', () => {
    expect(cards.find(c=>c.id===prefix+'1-a-i')?.mathematicsScale).toMatchObject({code:'10C',marks:[0,4,7,10]});
    expect(cards.find(c=>c.id===prefix+'2-a-i-ii')?.mathematicsScale).toMatchObject({code:'15D',marks:[0,4,7,11,15]});
    expect(cards.find(c=>c.id===prefix+'9-c-ii')?.mathematicsScale).toMatchObject({code:'5D',marks:[0,2,3,4,5]});
    for(const [id,note] of [['4-a-b','√3/2 − (−1/2)'],['10-a-i','74·75%'],['10-a-ii','P(Z ≤ z) = 0·5918']]) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.sourceNote).toContain(note);
    }
    expect(cards.find(c=>c.id===prefix+'10-a-i')?.mathematicsScale?.markingNote).toContain('no substitute official criterion');
  });

  it('exposes every card through the exact deferred Atlas feed with complete source regions and verified images', () => {
    const paper=topicsForPaper('mathematics',2025,'higher','ev',reviewHL2.paperFileid)!;
    expect(paper).toBeDefined();
    const url=preferredAnswersUrl('mathematics',2025,reviewHL2.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2025/${reviewHL2.paperFileid}.json`);
    const hosted=readFileSync('public'+url,'utf8');
    expect(hosted).toBe(readFileSync(`scripts/paper-trail/answers/2025/${reviewHL2.paperFileid}.json`,'utf8'));
    const map:PaperAnswerMap=JSON.parse(hosted);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(reviewHL2.schemeFileid);
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for(const task of reviewHL2.cards) {
      const c=cards.find(c=>c.id===task.id)!;
      expect(c.paperFileid).toBe('LC003ALP200EV-deferred');
      expect(c.questionFigure?.solution).not.toBe(true);
      expect('figure' in c && c.figure?.solution).toBe(true);
      for(const f of [c.questionFigure,'figure' in c?c.figure:undefined]) {
        expect(f,task.id).toBeDefined();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),task.id).toBe(f!.srcHash);
      }
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper.q.find(q=>q.n===n)!;
      const filedTopics = expectFiledQuestion(paper, q, task.id);
      expect(archiveTopicIds(paper, q), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(map.q.find(q=>q.n===n)!).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
      for (const topic of filedTopics) {
        if(!feeds.has(topic))feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2025,level:'higher',lang:'ev',paperKey:'p2',fileid:reviewHL2.paperFileid,n});
      }
    }
  });
});

describe('2025 Higher deferred Paper 1', () => {
  const prefix='maths-2025-hl-deferred-p1-q';
  const cards=HIGHER_CARDS.filter(c=>c.id.startsWith(prefix));
  it('retains every printed part at its published allocation, including grouped parts and choices', () => {
    expect(cards).toHaveLength(40);
    expect(cards.map(c=>c.id).sort()).toEqual(reviewHL1.cards.map(c=>c.id).sort());
    expect(cards.reduce((s,c)=>s+c.totalMarks,0)).toBe(380);
    for(const [n,marks] of Object.entries(reviewHL1.printedQuestionMarks))
      expect(cards.filter(c=>c.questionRef.match(/Q(\d+)/)?.[1]===n).reduce((s,c)=>s+c.totalMarks,0),n).toBe(marks);
    expect(cards.find(c=>c.id===prefix+'6-c-i-ii')?.totalMarks).toBe(10);
    expect(cards.find(c=>c.id===prefix+'7-a-b')?.totalMarks).toBe(10);
    expect(cards.some(c=>c.id===prefix+'7-b')).toBe(false);
    for(const id of ['4-b','7-d']) {
      const pool=cards.filter(c=>c.id.startsWith(prefix+id));
      expect(pool).toHaveLength(1);
      expect(pool[0].questionText).toContain('Tick one box only');
      expect(pool[0].questionText).toContain('Justify your answer');
    }
  });

  it('retains the printed numeric bands and explains inconsistent source notation', () => {
    expect(cards.find(c=>c.id===prefix+'2-b-i')?.mathematicsScale)
      .toMatchObject({code:'5D',marks:[0,2,3,4,5]});
    expect(cards.find(c=>c.id===prefix+'10-a-iv')?.mathematicsScale)
      .toMatchObject({code:'10B',marks:[0,5,10]});
    const average=cards.find(c=>c.id===prefix+'10-a-iii')!;
    expect(average.mathematicsScale).toMatchObject({code:'10C',marks:[0,4,6,10]});
    expect(average.mathematicsScale?.markingNote).toContain('without assigning a separate mark');
    const graph=cards.find(c=>c.id===prefix+'10-a-i')!;
    expect('figure' in graph && graph.figure?.attribution).toContain('Worked example: NextStepUni');
    expect('figure' in graph && graph.figure?.alt).toContain('0 to 32 seconds');
    expect('figure' in graph && graph.figure?.sourceNote).toContain('clipped at its right edge');
    for(const [id,note] of [['7-a-b','two decimal places'],['9-b-ii','−1·35'],['4-b','local maximum']]) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.sourceNote).toContain(note);
    }
  });

  it('exposes every card in Atlas with the exact deferred booklet, full images and hosted answer regions', () => {
    const paper=topicsForPaper('mathematics',2025,'higher','ev',reviewHL1.paperFileid)!;
    expect(paper).toBeDefined();
    const url=preferredAnswersUrl('mathematics',2025,reviewHL1.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2025/${reviewHL1.paperFileid}.json`);
    const hosted=readFileSync('public'+url,'utf8');
    expect(hosted).toBe(readFileSync(`scripts/paper-trail/answers/2025/${reviewHL1.paperFileid}.json`,'utf8'));
    const map:PaperAnswerMap=JSON.parse(hosted);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(reviewHL1.schemeFileid);
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for(const task of reviewHL1.cards) {
      const c=cards.find(c=>c.id===task.id)!;
      expect(c.paperFileid).toBe('LC003ALP100EV-deferred');
      expect(c.questionFigure?.solution).not.toBe(true);
      expect('figure' in c && c.figure?.solution).toBe(true);
      for(const f of [c.questionFigure,'figure' in c?c.figure:undefined]) {
        expect(f,task.id).toBeDefined();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),task.id).toBe(f!.srcHash);
      }
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper.q.find(q=>q.n===n)!;
      const filedTopics = expectFiledQuestion(paper, q, task.id);
      expect(archiveTopicIds(paper, q), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(map.q.find(q=>q.n===n)!).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
      for (const topic of filedTopics) {
        if(!feeds.has(topic))feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2025,level:'higher',lang:'ev',paperKey:'p1',fileid:reviewHL1.paperFileid,n});
      }
    }
  });
});

describe('2025 Ordinary deferred Paper 1', () => {
  it('retains every reviewed scale and every printed question, including unattempted exam choices', () => {
    expect(cards).toHaveLength(41);
    expect(cards.map(c => c.id).sort()).toEqual(review.cards.map(c => c.id).sort());
    expect(cards.reduce((total,c) => total+c.totalMarks,0)).toBe(380);
    for (const [q,marks] of Object.entries(review.printedQuestionMarks)) {
      expect(cards.filter(c => c.questionRef.match(/Q(\d+)/)?.[1] === q)
        .reduce((total,c) => total+c.totalMarks,0),q).toBe(marks);
    }
    const grouped = cards.find(c => c.id === prefix+'9-b-i-ii')!;
    expect(grouped.totalMarks).toBe(10);
    expect(grouped.questionText).toContain('366·43');
    expect(grouped.questionText).toContain('5·31');
    expect(grouped.stem).toContain('2000 m');
    expect(cards.some(c => c.id === prefix+'9-b-ii')).toBe(false);
  });

  it('uses the task-specific credit award when the general table disagrees', () => {
    const c = cards.find(c => c.id === prefix+'1-c')!;
    expect(c.mathematicsScale).toMatchObject({code:'10D',marks:[0,3,5,7,10]});
    expect(c.mathematicsScale?.markingNote).toContain('differs from the general');
    expect(cards.find(c => c.id === prefix+'2-c')!.mathematicsScale)
      .toMatchObject({code:'10D',marks:[0,3,5,8,10]});
  });

  it('binds distinct deferred sources and inspected typeset images, keeping answers behind the reveal', () => {
    for (const c of cards) {
      expect(c.paperFileid,c.id).toBe('LC003GLP100EV-deferred');
      expect(c.mathematicsScale?.schemeFileid,c.id).toBe(review.schemeFileid);
      expect(c.sourceMaterial?.sourceFileid,c.id).toBe(review.paperFileid);
      expect(c.questionFigure?.solution,c.id).not.toBe(true);
      expect('figure' in c && c.figure?.solution,c.id).toBe(true);
      const figures=[c.questionFigure,'figure' in c ? c.figure : undefined];
      for(const f of figures) {
        expect(f,c.id).toBeTruthy();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),c.id).toBe(f!.srcHash);
      }
    }
  });

  it('exposes every card in the actual Topic Atlas feed under its reviewed topics', () => {
    const paper=topicsForPaper('mathematics',2025,'ordinary','ev',review.paperFileid);
    expect(paper).toBeDefined();
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for (const task of review.cards) {
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper!.q.find(q => q.n === n);
      expect(q,task.id).toBeDefined();
      const filedTopics = expectFiledQuestion(paper!, q!, task.id);
      expect(archiveTopicIds(paper!, q!), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(examTopicIdsForQuestion('mathematics','ordinary',2025,'deferred',n,'p1','ev',review.paperFileid),task.id)
        .toEqual(expect.arrayContaining(task.examTopicIds));
      for (const topic of filedTopics) {
        if(!feeds.has(topic)) feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2025,level:'ordinary',lang:'ev',paperKey:'p1',fileid:review.paperFileid,n});
      }
    }
  });

  it('keeps June and deferred questions separate in the topic feed', () => {
    const all=questionsForTopics('mathematics',null).filter(q=>q.year===2025&&q.level==='ordinary'&&q.paperKey==='p1'&&q.n==='1');
    expect(new Set(all.map(q=>q.fileid))).toEqual(new Set(['LC003GLP100EV.pdf','LC003GLP100EV-deferred.pdf']));
  });

  it('ships usable deferred question and solution anchors without depending on a Storage upload', () => {
    const url=preferredAnswersUrl('mathematics',2025,review.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2025/${review.paperFileid}.json`);
    const hosted=readFileSync('public'+url,'utf8');
    expect(hosted).toBe(readFileSync(`scripts/paper-trail/answers/2025/${review.paperFileid}.json`,'utf8'));
    const map: PaperAnswerMap=JSON.parse(hosted);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(review.schemeFileid);
    expect(map.q.map(q=>q.n)).toEqual(Object.keys(review.printedQuestionMarks));
    for(const task of review.cards) {
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=map.q.find(q=>q.n===n)!;
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(q).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
    }
  });
});

describe('2025 Ordinary deferred Paper 2', () => {
  const prefix='maths-2025-ol-deferred-p2-q';
  const cards=CARDS.filter(c=>c.id.startsWith(prefix));
  it('retains all 45 reviewed tasks, shared allocations, printed choices and 380 offered marks', () => {
    expect(cards.map(c=>c.id).sort()).toEqual(reviewP2.cards.map(c=>c.id).sort());
    expect(cards).toHaveLength(45);
    expect(cards.reduce((sum,c)=>sum+c.totalMarks,0)).toBe(380);
    for(const [n,marks] of Object.entries(reviewP2.printedQuestionMarks))
      expect(cards.filter(c=>c.questionRef.match(/Q(\d+)/)?.[1]===n).reduce((s,c)=>s+c.totalMarks,0),n).toBe(marks);
    expect(cards.find(c=>c.id===prefix+'4-a-i-ii-iii')?.totalMarks).toBe(15);
    expect(cards.find(c=>c.id===prefix+'5-a-i-ii')?.totalMarks).toBe(10);
    expect(cards.find(c=>c.id===prefix+'10-a-ii-iii')?.totalMarks).toBe(10);
    const choice=cards.filter(c=>c.id.startsWith(prefix+'3-d'));
    expect(choice).toHaveLength(1);
    for(const option of ['Option 1','Option 2','Option 3']) expect(choice[0].questionText).toContain(option);
  });

  it('keeps task-specific marks and makes omissions or contradictions in the scheme explicit', () => {
    for(const id of ['7-a-ii','7-b-i']) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect(c.mathematicsScale).toMatchObject({code:'10C',marks:[0,3,7,10]});
      expect(c.mathematicsScale?.markingNote).toContain('general Paper 2');
    }
    const tree=cards.find(c=>c.id===prefix+'10-b-i')!;
    expect('figure' in tree && tree.figure?.attribution).toContain('Worked example: NextStepUni');
    expect('figure' in tree && tree.figure?.alt).toContain('0.1625');
    expect('figure' in tree && tree.figure?.sourceNote).toContain('model tree blank');
    const rain=cards.find(c=>c.id===prefix+'10-b-iii')!;
    expect('figure' in rain && rain.figure?.sourceNote).toContain('0·0469');
    expect('figure' in rain && rain.figure?.sourceNote).toContain('0·0129');
    // Independent reference arithmetic: the paper conditions on rain already.
    expect((1/4)*(1/4)*(3/4)).toBe(3/64);
    expect((3/64).toFixed(4)).toBe('0.0469');
  });

  it('pairs every card with its inspected source images and a working Atlas question/answer link', () => {
    const paper=topicsForPaper('mathematics',2025,'ordinary','ev',reviewP2.paperFileid)!;
    expect(paper).toBeDefined();
    const url=preferredAnswersUrl('mathematics',2025,reviewP2.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2025/${reviewP2.paperFileid}.json`);
    const content=readFileSync('public'+url,'utf8');
    expect(content).toBe(readFileSync(`scripts/paper-trail/answers/2025/${reviewP2.paperFileid}.json`,'utf8'));
    const map: PaperAnswerMap=JSON.parse(content);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(reviewP2.schemeFileid);
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for(const task of reviewP2.cards) {
      const c=cards.find(c=>c.id===task.id)!;
      expect(c.paperFileid).toBe('LC003GLP200EV-deferred');
      expect(c.questionFigure?.solution).not.toBe(true);
      expect('figure' in c && c.figure?.solution).toBe(true);
      for(const f of [c.questionFigure,'figure' in c?c.figure:undefined]) {
        expect(f,task.id).toBeDefined();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),task.id).toBe(f!.srcHash);
      }
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper.q.find(q=>q.n===n)!;
      const filedTopics = expectFiledQuestion(paper, q, task.id);
      expect(archiveTopicIds(paper, q), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(map.q.find(q=>q.n===n)!).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
      for (const topic of filedTopics) {
        if(!feeds.has(topic))feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2025,level:'ordinary',lang:'ev',paperKey:'p2',fileid:reviewP2.paperFileid,n});
      }
    }
  });
});

describe('2024 Ordinary deferred Paper 1', () => {
  const review=JSON.parse(readFileSync('scripts/markbank/mathematics/reviews/2024-ordinary-p1-deferred.json','utf8')) as typeof reviewP2;
  const prefix='maths-2024-ol-deferred-p1-q';
  const cards=CARDS.filter(c=>c.id.startsWith(prefix));
  it('covers every question, shared mark allocation and printed response choice', () => {
    expect(cards).toHaveLength(42);
    expect(cards.map(c=>c.id).sort()).toEqual(review.cards.map(c=>c.id).sort());
    expect(cards.reduce((s,c)=>s+c.totalMarks,0)).toBe(380);
    for(const [n,marks] of Object.entries(review.printedQuestionMarks))
      expect(cards.filter(c=>c.questionRef.match(/Q(\d+)/)?.[1]===n).reduce((s,c)=>s+c.totalMarks,0),n).toBe(marks);
    for(const id of ['1-a-i-ii','1-b-i-ii','4-a-i-ii','5-a-i-ii','6-a-i-ii','7-b-i-ii','7-d-i-ii','8-a-ii-iii','9-a-i-ii','10-d-i-ii'])
      expect(cards.find(c=>c.id===prefix+id)?.totalMarks,id).toBe(15);
    for(const id of ['2-a-i-ii','8-b-i-ii','9-d-ii-iii'])
      expect(cards.find(c=>c.id===prefix+id)?.totalMarks,id).toBe(10);
    const choice=cards.filter(c=>c.id.startsWith(prefix+'7-a-iii'));
    expect(choice).toHaveLength(1);
    for(const word of ['Increases','Decreases','Stays the same','reason'])expect(choice[0].questionText).toContain(word);
    expect(cards.filter(c=>c.id.startsWith(prefix+'6-b'))).toHaveLength(1);
    expect(cards.find(c=>c.id===prefix+'6-b')?.questionText).toContain('match every function');
  });

  it('preserves detailed awards, explains source errors and supplies the missing graphical working', () => {
    expect(cards.find(c=>c.id===prefix+'5-a-iii')?.mathematicsScale).toMatchObject({code:'5C',marks:[0,2,3,5]});
    for(const [id,word] of [['5-a-iii','summary'],['1-a-i-ii','exponent'],['7-a-i','40 to 50'],['7-d-i-ii','20.3007'],['9-c-ii','2⁶⁰'],['8-a-ii-iii','overlap']]) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.sourceNote,id).toContain(word);
    }
    for(const [id,word] of [['8-a-iv','9.1 seconds'],['9-d-ii-iii','during 2027']]) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.sourceNote,id).toContain(word);
      expect('figure' in c && c.figure?.attribution,id).toContain('Worked example: NextStepUni');
      expect('figure' in c && c.figure?.attribution,id).toContain('Original credit notes: SEC');
    }
  });

  it('puts every card into the real Atlas feed with exact deferred sources and complete inspected images', () => {
    const paper=topicsForPaper('mathematics',2024,'ordinary','ev',review.paperFileid)!;
    expect(paper).toBeDefined();
    const url=preferredAnswersUrl('mathematics',2024,review.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2024/${review.paperFileid}.json`);
    const hosted=readFileSync('public'+url,'utf8');
    expect(hosted).toBe(readFileSync(`scripts/paper-trail/answers/2024/${review.paperFileid}.json`,'utf8'));
    const map:PaperAnswerMap=JSON.parse(hosted);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(review.schemeFileid);
    expect(map.q.map(q=>q.n)).toEqual(Object.keys(review.printedQuestionMarks));
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for(const task of review.cards) {
      const c=cards.find(c=>c.id===task.id)!;
      expect(c.paperFileid).toBe('LC003GLP100EV-deferred');
      expect(c.sourceMaterial?.sourceFileid).toBe(review.paperFileid);
      expect(c.mathematicsScale?.schemeFileid).toBe(review.schemeFileid);
      expect(c.questionFigure?.solution).not.toBe(true);
      expect('figure' in c && c.figure?.solution).toBe(true);
      for(const f of [c.questionFigure,'figure' in c?c.figure:undefined]) {
        expect(f,task.id).toBeDefined();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),task.id).toBe(f!.srcHash);
      }
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper.q.find(q=>q.n===n)!;
      const filedTopics = expectFiledQuestion(paper, q, task.id);
      expect(archiveTopicIds(paper, q), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(examTopicIdsForQuestion('mathematics','ordinary',2024,'deferred',n,'p1','ev',review.paperFileid),task.id)
        .toEqual(expect.arrayContaining(task.examTopicIds));
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(map.q.find(q=>q.n===n)!).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
      for (const topic of filedTopics) {
        if(!feeds.has(topic))feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2024,level:'ordinary',lang:'ev',paperKey:'p1',fileid:review.paperFileid,n});
      }
    }
  });
});


describe('2024 Ordinary deferred Paper 2', () => {
  const review=JSON.parse(readFileSync('scripts/markbank/mathematics/reviews/2024-ordinary-p2-deferred.json','utf8')) as typeof reviewP2;
  const prefix='maths-2024-ol-deferred-p2-q';
  const cards=CARDS.filter(c=>c.id.startsWith(prefix));
  it('covers every question, shared allocation and finite response choice once', () => {
    expect(cards).toHaveLength(50);
    expect(cards.map(c=>c.id).sort()).toEqual(review.cards.map(c=>c.id).sort());
    expect(cards.reduce((s,c)=>s+c.totalMarks,0)).toBe(380);
    for(const [n,marks] of Object.entries(review.printedQuestionMarks))
      expect(cards.filter(c=>c.questionRef.match(/Q(\d+)/)?.[1]===n).reduce((s,c)=>s+c.totalMarks,0),n).toBe(marks);
    for(const id of ['3-a-ii-iii','4-a-i-ii','5-b-i-ii','8-b-i-ii'])
      expect(cards.find(c=>c.id===prefix+id)?.totalMarks,id).toBe(10);
    expect(cards.find(c=>c.id===prefix+'4-b-i-ii')?.totalMarks).toBe(15);
    expect(cards.find(c=>c.id===prefix+'7-c-i-ii')?.totalMarks).toBe(5);
    const chooseTwo=cards.filter(c=>c.id.startsWith(prefix+'9-c-ii') && !c.id.startsWith(prefix+'9-c-iii'));
    expect(chooseTwo).toHaveLength(1);
    expect(chooseTwo[0].questionText).toContain('four solutions');
    expect(chooseTwo[0].questionText).toContain('List two solutions');
    const choices=cards.find(c=>c.id===prefix+'7-a-iii')!;
    for(const choice of ['0.2','−0.8','0.8','−0.2'])expect(choices.questionText).toContain(choice);
    expect(cards.filter(c=>c.id.startsWith(prefix+'6-b-'))).toHaveLength(2);
  });

  it('uses Paper 2 numeric awards and explains source errors without inventing marks', () => {
    expect(cards.find(c=>c.id===prefix+'1-a-i')?.mathematicsScale).toMatchObject({code:'10C',marks:[0,4,5,10]});
    expect(cards.find(c=>c.id===prefix+'4-b-i-ii')?.mathematicsScale).toMatchObject({code:'15D',marks:[0,4,6,8,15]});
    expect(cards.find(c=>c.id===prefix+'7-a-ii')?.mathematicsScale).toMatchObject({code:'10B',marks:[0,4,10]});
    expect(cards.find(c=>c.id===prefix+'9-c-i')?.mathematicsScale).toMatchObject({code:'5C',marks:[0,2,3,5]});
    for(const [id,word] of [['7-a-ii','typo'],['9-c-i','no separate numeric award'],['7-c-iii','17.4%'],['10-a-iii','part (ii)'],['10-b','137.5°']]) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.sourceNote,id).toContain(word);
    }
    for(const id of ['1-a-iii','7-c-iii']) {
      const c=cards.find(c=>c.id===prefix+id)!;
      expect('figure' in c && c.figure?.attribution,id).toContain('Worked example: NextStepUni');
      expect('figure' in c && c.figure?.attribution,id).toContain('Original credit notes: SEC');
    }
  });

  it('puts every card into the real Atlas feed with exact deferred sources and complete inspected images', () => {
    const paper=topicsForPaper('mathematics',2024,'ordinary','ev',review.paperFileid)!;
    expect(paper).toBeDefined();
    const url=preferredAnswersUrl('mathematics',2024,review.paperFileid,'https://storage/map.json');
    expect(url).toBe(`/paper-answers/2024/${review.paperFileid}.json`);
    const hosted=readFileSync('public'+url,'utf8');
    expect(hosted).toBe(readFileSync(`scripts/paper-trail/answers/2024/${review.paperFileid}.json`,'utf8'));
    const map:PaperAnswerMap=JSON.parse(hosted);
    expect(isAnswerMap(map)).toBe(true);
    expect(map.schemeFileid).toBe(review.schemeFileid);
    expect(map.q.map(q=>q.n)).toEqual(Object.keys(review.printedQuestionMarks));
    const feeds=new Map<string,ReturnType<typeof questionsForTopics>>();
    for(const task of review.cards) {
      const c=cards.find(c=>c.id===task.id)!;
      expect(c.paperFileid).toBe('LC003GLP200EV-deferred');
      expect(c.sourceMaterial?.sourceFileid).toBe(review.paperFileid);
      expect(c.mathematicsScale?.schemeFileid).toBe(review.schemeFileid);
      expect(c.questionFigure?.solution).not.toBe(true);
      expect('figure' in c && c.figure?.solution).toBe(true);
      for(const f of [c.questionFigure,'figure' in c?c.figure:undefined]) {
        expect(f,task.id).toBeDefined();
        expect(createHash('md5').update(readFileSync('public'+f!.src)).digest('hex'),task.id).toBe(f!.srcHash);
      }
      const n=task.printedParts[0].match(/^Q(\d+)/)![1];
      const q=paper.q.find(q=>q.n===n)!;
      const filedTopics = expectFiledQuestion(paper, q, task.id);
      expect(archiveTopicIds(paper, q), task.id).toEqual(expect.arrayContaining(task.examTopicIds));
      expect(examTopicIdsForQuestion('mathematics','ordinary',2024,'deferred',n,'p2','ev',review.paperFileid),task.id)
        .toEqual(expect.arrayContaining(task.examTopicIds));
      expect(paperRegionFor(map.q,n)?.map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.sourcePages));
      expect(schemeRegionFor(map.q.find(q=>q.n===n)!).map(r=>r.p),task.id).toEqual(expect.arrayContaining(task.schemePages));
      for (const topic of filedTopics) {
        if(!feeds.has(topic))feeds.set(topic,questionsForTopics('mathematics',[topic]));
        expect(feeds.get(topic),task.id).toContainEqual({subjectId:'mathematics',year:2024,level:'ordinary',lang:'ev',paperKey:'p2',fileid:review.paperFileid,n});
      }
    }
  });
});
