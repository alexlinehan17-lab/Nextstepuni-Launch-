import { listeningSittings } from '../components/ListeningStudio/model';
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { PAPER_TOPIC_TAGS } from '../data/paperTrail/topicTags';
import { attemptNs, allMarks, setMark } from '../components/PaperTrail/attemptStore';
import { browseTopicIdsForQuestion, topicsForSubject } from '../components/PaperTrail/topics';
import { masteryForSubject } from '../components/PaperTrail/topicMastery';
import { evidenceForCurriculumNode } from '../components/PaperTrail/topicEvidence';
import { resolveCurriculumSpecification, resolveSubjectId } from '../curriculumRegistry';
import { SUBJECTS, loadCards, levelsFor } from '../components/MarkBank/deck';
import { cardsForMenuTopic, markBankCurriculumMenu } from '../components/MarkBank/curriculumMenu';
import { LC_SUBJECTS, JC_SUBJECTS } from '../components/subjectData';
import { loadAllAtlasModels as loadAtlasModelsForTest } from '../components/PaperTrail/atlasModel';
// The single model: subjects' filings load when they open; these checks read every one.
beforeAll(() => loadAtlasModelsForTest());

beforeEach(() => localStorage.clear());
describe('topic connections', () => {
  it('makes the Accounting 2020 Q1 score visible in the actual Atlas rows', () => {
    const paper = PAPER_TOPIC_TAGS.find(item => item.subjectId === 'accounting' && item.year === 2020 && item.level === 'higher' && item.lang === 'ev' && item.q.some(question => question.n === '1'))!;
    const question = paper.q.find(item => item.n === '1')!;
    const browseIds = browseTopicIdsForQuestion(paper, question);
    const visibleIds = new Set(topicsForSubject('accounting').map(item => item.subtopicId));
    setMark(attemptNs('audit', paper.subjectId, paper.year, paper.level, paper.lang, paper.fileid), '1', { score: 8, max: 10, ts: 123 });
    expect(browseIds.length).toBeGreaterThan(0);
    expect(browseIds.every(id => visibleIds.has(id))).toBe(true);
    for (const id of browseIds) expect(masteryForSubject('audit', 'accounting').find(item => item.subtopicId === id)?.accuracy).toBe(80);
    const evidence = evidenceForCurriculumNode('audit', resolveCurriculumSpecification('Accounting', 2027)!);
    expect(evidence.marks).toHaveLength(1);
    expect(evidence.accuracy).toBe(80);
    expect(allMarks('audit')).toHaveLength(1);
  });
  it('consolidates subject choices without losing saved aliases', () => {
    expect(resolveSubjectId('Politics & Society')).toBe('politics-and-society');
    expect(resolveSubjectId('Design & Communication Graphics')).toBe('design-and-communication-graphics');
    expect(LC_SUBJECTS.filter(item => resolveSubjectId(item.name) === 'design-and-communication-graphics')).toHaveLength(1);
    for (const id of ['accounting', 'music', 'politics-and-society', 'physics-and-chemistry']) expect(SUBJECTS.some(subject => subject.id === id)).toBe(true);
    for (const name of ['Latin', 'Ancient Greek', 'Arabic', 'Climate Action and Sustainable Development', 'Drama, Film and Theatre Studies', 'Physics & Chemistry']) {
      expect(LC_SUBJECTS.some(item => item.name === name)).toBe(true);
      expect(resolveCurriculumSpecification(name, 2027)?.status).toBe('verified');
    }
    for (const name of ['Climate Action and Sustainable Development', 'Drama, Film and Theatre Studies']) expect(JC_SUBJECTS.some(item => item.name === name)).toBe(false);
  });
  it('keeps every Latin card accessible beside the 2027 syllabus menu', async () => {
    const cards = await loadCards('latin', 'higher');
    const menu = markBankCurriculumMenu('latin', 'higher', '2027-06-02', cards);
    expect(menu.spec?.id).toBe('latin:2027');
    // Latin is in the single model: its menu is the one heading list (no separate original-paper strand).
    expect(menu.model).toBe(true);
    const reachable = new Set(menu.strands.flatMap(strand => strand.topics.flatMap(topic => cardsForMenuTopic(topic.id, cards, menu).map(card => card.id))));
    expect(reachable.size).toBe(cards.length);
  });
  // Keep the complete corpus sweep, with a timeout per subject rather than one
  // shared deadline for every deck as the published corpus grows.
  it.each(SUBJECTS)('keeps all original $id card IDs reachable in cohort menus or Listening Studio', async subject => {
    for (const level of levelsFor(subject.id)) {
      const cards = await loadCards(subject.id, level);
      const written = cards.filter(card => !card.audioMaterial);
      const studio = new Set(listeningSittings(cards).flatMap(sitting =>
        sitting.sections.flatMap(section => section.cards.map(card => card.id))));
      for (const year of [2026, 2027, 2029]) {
        const menu = markBankCurriculumMenu(subject.id, level, `${year}-06-02`, written);
        const reachable = new Set(menu.strands.flatMap(strand => strand.topics.flatMap(topic => cardsForMenuTopic(topic.id, written, menu).map(card => card.id))));
        expect(cards.filter(card => card.audioMaterial ? !studio.has(card.id) : !reachable.has(card.id)).map(card => card.id), `${subject.id}/${level}/${year}`).toEqual([]);
      }
    }
  }, 120000);
  it('joins the Home Economics archive identity through its curriculum metadata', () => {
    const spec = resolveCurriculumSpecification('Home Economics', 2027)!;
    const evidence = evidenceForCurriculumNode('audit', spec, undefined, 'higher');
    expect(evidence.practiceSubjectId).toBe('home-economics-s-and-s');
    expect(evidence.topics.some(topic => topic.count > 0)).toBe(true);
  });

});
