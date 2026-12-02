import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { reviewedRussianJointTask, verifyRussianJointAnchors } from '../scripts/markbank/russianJointTasks.mjs';
const read = (path: string) => JSON.parse(readFileSync(path,'utf8'));
const cards = read('components/MarkBank/cards/russian/reviewed.json');
const sources = read('scripts/markbank/authoring/russian-reviewed-sources.json');
const card = cards.find((c: {id:string}) => c.id === 'ru-2011-hl-c2');
const source = sources.find((c: {id:string}) => c.id === card?.id);
const map = read('scripts/paper-trail/answers/2011/LC099ALP000EV.pdf.json');
const summaries = [1, 2, 3, 4].map(n => {
  const id = n === 1 ? 'ru-2011-hl-c2' : `ru-2011-hl-c2-${n}`;
  return { n, card: cards.find((c: {id:string}) => c.id === id),
    source: sources.find((s: {id:string}) => s.id === id) };
});

describe('reviewed Russian shared-question coverage and Atlas identities', () => {
  it.each(summaries)('resolves summary $n to its own approved card and passage', ({ n, card, source }) => {
    expect(card).toBeDefined();
    expect(source).toBeDefined();
    const questions = reviewedRussianJointTask(source,card);
    if (n === 1) {
      expect(questions.map((q: {n:string}) => q.n)).toEqual(['c2-1']);
      expect(() => verifyRussianJointAnchors(source,card,map)).not.toThrow();
    } else {
      // Newly split IDs use the normal source/anchor path. Only the retained
      // first ID carries the old joint manifest's explicit question identity.
      expect(questions).toBeNull();
    }
    // Common instructions are on p6; paragraph 4 is on p8 before its p9 ask.
      expect(card.sourceMaterial.pages).toEqual({1:[6],2:[6,7],3:[6,8],4:[6,8,9]}[n]);
    expect(source.questionPages).toEqual([n + 5]);
    const anchors = map.q.filter((q: {n:string}) => q.n === `c2-${n}`);
    expect(anchors).toHaveLength(1);
    if (n === 1) expect(anchors[0].markBankCardId).toBe(card.id);
    expect(anchors[0]).toMatchObject({n:`c2-${n}`,label:`Section C2 Q${n}`,pP:n + 5,
      paperRegion:[{p:n + 5,r:[0,0,1,1]}],region:[{p:8,r:[0,0,1,1]},{p:9,r:[0,0,1,1]}]});
    const tags = read('scripts/paper-trail/topic-tags/tags/russian.json').find((p: {year:number;fileid:string;level:string}) => p.year === 2011 && p.level === 'higher' && p.fileid === 'LC099ALP000EV.pdf');
    expect(tags.q.filter((q: {n:string}) => q.n === `c2-${n}`)).toHaveLength(1);
    // The hosted answer map (served by HOSTED_ANSWER_OVERRIDES) is the source map; the release does not
    // bring Codex's paper-anchors copies, which claimed a scheme a paper-only sidecar must not.
    expect(read('public/paper-answers/2011/LC099ALP000EV.pdf.json')).toEqual(map);
  });
  it.each(['coveredQuestionRefs','atlasQuestions','questionPages','paperPages','schemePages'])('rejects omitted source evidence: %s', key => {
    const changed = structuredClone(source); delete changed[key];
    expect(() => reviewedRussianJointTask(changed,card)).toThrow();
  });
  it('rejects unknown, duplicate, mismatched and incomplete original questions', () => {
    for (const change of [
      (s: typeof source) => {s.coveredQuestionRefs[1] = s.coveredQuestionRefs[0];},
      (s: typeof source) => {s.coveredQuestionRefs[0] = '2011 HL Section C2 Q5';},
      (s: typeof source) => {s.year = 2012;},
      (s: typeof source) => {s.level = 'ordinary';},
      (s: typeof source) => {s.atlasQuestions[0].n = 'c2-new';},
      (s: typeof source) => {s.atlasQuestions[0].questionText = '';},
      (s: typeof source) => {s.atlasQuestions[0].questionPages = [7];},
      (s: typeof source) => {s.atlasQuestions[0].schemePages = [10];},
      (s: typeof source) => {s.atlasQuestions.pop();},
    ]) {
      const changed = structuredClone(source); change(changed);
      expect(() => reviewedRussianJointTask(changed,card)).toThrow();
    }
    expect(() => reviewedRussianJointTask({...source,id:'ru-2011-hl-invented'},card)).toThrow();
    expect(() => reviewedRussianJointTask(source,{...card,section:'C1'})).toThrow();
    expect(() => reviewedRussianJointTask(source,{...card,questionText:''})).toThrow();
  });
  it('rejects missing or duplicate anchors, wrong targets and lost pages for the retained joint-manifest identity', () => {
    const key = 'c2-1';
    for (const change of [
      (m: typeof map) => {m.q = m.q.filter((q:{n:string}) => q.n !== key);},
      (m: typeof map) => {m.q.push(structuredClone(m.q.find((q:{n:string}) => q.n === key)));},
      (m: typeof map) => {m.q.find((q:{n:string}) => q.n === key).markBankCardId = 'ru-2011-hl-c1-1-i';},
      (m: typeof map) => {m.q.find((q:{n:string}) => q.n === key).paperRegion.pop();},
      (m: typeof map) => {m.q.find((q:{n:string}) => q.n === key).region[0].p = 10;},
    ]) {
      const changed = structuredClone(map); change(changed);
      expect(() => verifyRussianJointAnchors(source,card,changed)).toThrow();
    }
  });
  it('preserves every original 2011 reading anchor identity and coordinate', () => {
    const originals = read('test/fixtures/russian2011OriginalAnchors.json');
    expect(originals).toHaveLength(8);
    for (const old of originals) expect(map.q.find((q: {n:string}) => q.n === old.n)).toEqual(old);
  });
  it('leaves ordinary source records without joint metadata on their existing path', () => {
    const original = sources.find((s: {id:string}) => s.id === 'ru-2012-hl-gr');
    expect(reviewedRussianJointTask(original,cards.find((c: {id:string}) => c.id === original.id))).toBeNull();
  });
});
