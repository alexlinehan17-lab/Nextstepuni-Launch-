import { fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';
import { archiveTopicIds, expectFiledQuestion } from './atlasFilingAssertions';
import fs from 'node:fs';
import { FRENCH_LISTENING_CARDS as cards } from '../components/MarkBank/cards/french/listening';
import SessionScreen from '../components/MarkBank/SessionScreen';
import VaultQuestionCard from '../components/PaperTrail/VaultQuestionCard';
import { frenchAudioForPaper } from '../components/PaperTrail/frenchAudio';
import { audioPlaybackUrl } from '../components/MarkBank/audioStorage';
import { listeningExerciseKey, visibleSessionExercises, resolveSessionQueue } from '../components/MarkBank/sessionPlanning';
import { tariffReconciles } from '../types/markBank';
import { topicsForPaper } from '../components/PaperTrail/topics';
import { curriculumNodeIdsForExamTopic } from '../data/examTopics/registry';
import { paperRegionFor } from '../components/PaperTrail/paperRegion';
import tasks from '../data/examTopics/french-reviewed-tasks.json';
import audio from '../data/frenchAudio.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
const byId = (suffix: string, year = 2026) => cards.find(card => card.id === `fr-${year}-${suffix}`)!;
// An older letter key: the scheme's printed line, and the paper option it
// names, which the card quotes only in its practice notes.
const letterKeys = (year: number) => cards.filter(card => card.year === year && card.questionChoices).map(card => {
  const note = card.rubric.practiceNotes!.find(text => text.startsWith('The scheme’s answer'))!;
  const [, letter, option] = note.match(/^The scheme’s answer \(([a-d])\) is this option on the paper: “(.*)”$/)!;
  expect(card.questionChoices![letter.charCodeAt(0) - 97]).toBe(option);
  return [card.rubric.answerGuide.join(' / '), option];
});
afterEach(() => vi.unstubAllGlobals());

beforeAll(() => loadAtlasModel('french'));

describe('reviewed French listening tasks', () => {
  it('preserves every priced boundary and the published section totals', () => {
    expect(cards).toHaveLength(715);
    for (const year of [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]) for (const [level, expected] of [['higher', [12, 21, 18, 21, 8]], ['ordinary', [20, 20, 20, 20, 20]]] as const) {
      const group = cards.filter(card => card.level === level && card.year === year);
      expect(group).toHaveLength(level === 'higher' ? (year === 2010 ? 24 : [2011, 2012, 2013, 2014, 2015].includes(year) ? 23 : year === 2022 ? 20 : [2019, 2020, 2023, 2025].includes(year) ? 21 : 22) : 20);
      expect(['LA', 'LB', 'LC', 'LD', 'LE'].map(section => group.filter(card => card.section === section).reduce((sum, card) => sum + card.totalMarks, 0)))
        .toEqual(year === 2010 ? (level === 'higher' ? [16, 18, 17, 21, 8] : [20, 20, 16, 24, 20]) : level === 'higher' && year === 2015 ? [16, 21, 18, 21, 4] : level === 'higher' && year === 2012 ? [12, 18, 21, 21, 8] : expected);
    }
    expect(cards.filter(card => card.questionChoices)).toHaveLength(204);
    for (const card of cards) {
      expect(tariffReconciles(card), card.id).toBe(true);
      expect(card.stem, card.id).toBeTruthy();
      expect(card.audioMaterial.playbackUrl).toBe(audio.find(recording => recording.year === card.year)!.source.playbackUrl);
      expect(card.audioMaterial.secFileid).toBe(card.year === 2012 ? 'LC010ZLPO17EV.mp3' : card.year <= 2021 ? 'LC010ZLP017EV.mp3' : card.year === 2022 ? 'LC010CLP017BV.mp3' : 'LC010CLP017EV.mp3');
      if (card.questionChoices) {
        expect(card.questionChoices).toHaveLength(4);
        expect(card.rubric.criteria[0].permittedMarks).toEqual([0, card.totalMarks]);
      }
    }
  });
  it('applies the 2025 higher-segment rule only to its three named tasks', () => {
    const special = cards.filter(card => card.year === 2025 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => card.id)).toEqual([
      'fr-2025-hl-listening-la-q2', 'fr-2025-hl-listening-lc-q2', 'fr-2025-hl-listening-ld-q1',
    ]);
    expect(special.map(card => card.rubric.criteria[0].permittedMarks)).toEqual([[0, 6], [0, 2, 4, 6], [0, 2, 4, 6]]);
    for (const card of special) {
      expect(card.rubric.practiceNotes).toContain('Give 2 distinct details. Do not count the same information twice.');
      expect(card.rubric.practiceNotes!.join(' ')).toContain('including when the other detail earns 0');
      expect(card.rubric.taskRequirements).toContain('In the following questions, where less than full marks is achieved in either segment, the higher mark is to be awarded to each segment. - A-2; C-2; D-1.');
      expect(card.schemeCitation).toContain('general rules p.17');
    }
    expect(byId('hl-listening-ld-q3', 2025).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3, 5, 6]);
    expect(byId('hl-listening-le-q2', 2025).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3, 4]);
    expect(byId('hl-listening-le-q3', 2025).rubric.answerGuide).toContain('➢ Wrong person = -1 Mark');
    for (const suffix of ['ol-listening-la-q2b', 'ol-listening-ld-q1']) {
      const card = byId(suffix, 2025);
      expect(card.rubric.criteria[0].permittedMarks).toEqual([0, 3, 5]);
      expect(card.rubric.answerGuide).toContain('Any two of the following, award 5 Marks');
      expect(card.schemeCitation).toContain('general rules p.18');
    }
  });
  it('retains the 2024 split tariffs, weekday ladder and year-specific rules', () => {
    const meal = cards.filter(card => card.id.startsWith('fr-2024-hl-listening-lc-q2-'));
    expect(meal.map(card => [card.id, card.totalMarks])).toEqual([
      ['fr-2024-hl-listening-lc-q2-main-course', 3], ['fr-2024-hl-listening-lc-q2-dessert', 3],
    ]);
    for (const card of meal) expect(card.questionText).toBe('What main course and dessert has Florence chosen to eat?');
    expect(meal[0].rubric.practiceNotes).toContain('Answer only the main course part of this printed question. It has its own 3-mark allocation.');
    expect(meal[1].rubric.practiceNotes).toContain('Answer only the dessert part of this printed question. It has its own 3-mark allocation.');
    expect(meal[0].rubric.answerGuide).toEqual(['• (Roast) duck (with honey) — 3 Marks']);
    expect(meal[1].rubric.answerGuide).toEqual(['• (Exotic) fruit (salad) — 3 Marks']);
    expect(byId('hl-listening-la-q2', 2024).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-la-q2', 2024).rubric.answerGuide).toContain('One correct day plus one incorrect day = 1 Mark');
    expect(byId('hl-listening-lc-q1b', 2024).rubric.practiceNotes!.join(' ')).toContain('Florence; the evening is Saturday evening');
    const special = cards.filter(card => card.year === 2024 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2024-hl-listening-la-q3', [0, 4, 6]], ['fr-2024-hl-listening-lb-q3', [0, 6]], ['fr-2024-hl-listening-ld-q1', [0, 2, 4, 6]],
    ]);
    expect(byId('ol-listening-ld-q1', 2024).rubric.taskRequirements.join(' ')).toContain('whole test / whole section');
    expect(byId('ol-listening-ld-q1', 2025).rubric.taskRequirements.join(' ')).not.toContain('whole section');
  });
  it('retains the complete partial-credit and required-detail rules', () => {
    expect(byId('hl-listening-la-q2').rubric.criteria[0].permittedMarks).toEqual([0, 2, 3, 5, 6]);
    expect(byId('hl-listening-ld-q2').rubric.criteria[0].permittedMarks).toEqual([0, 3, 6]);
    expect(byId('hl-listening-lb-q3b').rubric.answerGuide).toHaveLength(7);
    expect(byId('hl-listening-ld-q4a').rubric.answerGuide).toContain('➢ Incorrect year = -1 Mark');
    expect(byId('ol-listening-la-q2b').rubric.answerGuide).toContain('Wrong verb + correct person — 3 Marks');
    expect(byId('ol-listening-le-q2a').rubric.criteria[0].permittedMarks).toEqual([0, 1, 5]);
    expect(byId('ol-listening-le-q2b').rubric.answerGuide).toEqual(['• Gold (1st option) — 5 Marks']);
    expect(byId('ol-listening-ld-q1').rubric.criteria[0].permittedMarks).toEqual([0, 3, 5]);
    expect(byId('ol-listening-lc-q1').questionText).toContain('school?');
    expect(byId('hl-listening-lb-q4b').rubric.practiceNotes!.join(' ')).toContain('street food Marcelle ate in Turkey');
  });
  it('preserves the six 2023 higher-segment tasks and 25% aggregate penalty', () => {
    const special = cards.filter(card => card.year === 2023 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2023-hl-listening-la-q3', [0, 6]], ['fr-2023-hl-listening-lb-q2', [0, 4, 6]],
      ['fr-2023-hl-listening-lb-q3', [0, 2, 4, 6]], ['fr-2023-hl-listening-lc-q2', [0, 4, 6]],
      ['fr-2023-hl-listening-ld-q1', [0, 4, 6]], ['fr-2023-hl-listening-ld-q4', [0, 6]],
    ]);
    for (const card of cards.filter(card => card.year === 2023)) {
      expect(card.rubric.taskRequirements.join(' ')).toMatch(/deduct 25% of [Mm]arks gained/);
      expect(card.rubric.taskRequirements.join(' ')).toContain('whole test / whole section');
      expect(card.rubric.taskRequirements.join(' ')).not.toContain('50%');
    }
    expect(byId('hl-listening-lb-q3', 2023).rubric.practiceNotes!.join(' ')).toContain('before applying the higher-segment rule');
    expect(byId('hl-listening-ld-q2a', 2023).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-lb-q4b', 2023).rubric.practiceNotes!.join(' ')).toContain('accordion');
    expect(byId('ol-listening-la-q1b', 2023).rubric.practiceNotes!.join(' ')).toContain('Grégoire’s area in Paris');
    expect(byId('ol-listening-le-q2b', 2023).rubric.criteria[0].permittedMarks).toEqual([0, 1, 3, 5]);
    expect(byId('ol-listening-le-q2b', 2023).rubric.answerGuide).toHaveLength(5);
  });
  it('uses the 2022 answer rule, special tariffs and actual printed scheme numbers', () => {
    const special = cards.filter(card => card.year === 2022 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2022-hl-listening-lb-q2', [0, 6]], ['fr-2022-hl-listening-lc-q2', [0, 6]], ['fr-2022-hl-listening-ld-q2', [0, 6]],
    ]);
    for (const card of cards.filter(card => card.year === 2022)) {
      expect(card.rubric.taskRequirements.join(' ')).toMatch(/deduct 25% of [Mm]arks gained/);
      if (card.level === 'higher') {
        expect(card.schemeCitation).toContain(`p.${card.schemeRegion!.p - 1}; general rules p.15`);
        expect(card.rubric.taskRequirements.join(' ')).toContain('opening questions until 25%');
      } else {
        expect(card.rubric.taskRequirements).toContain('If both a correct and incorrect answer are given, award 0 marks.');
        expect(card.rubric.taskRequirements.join(' ')).not.toContain('offering more than one');
      }
    }
    expect(byId('hl-listening-lc-q3', 2022).rubric.answerGuide).toContain('➢ One correct fruit + one incorrect fruit = 2 Marks');
    expect(byId('hl-listening-ld-q1b', 2022).questionText).toContain('Amélie');
    expect(byId('ol-listening-lc-q2', 2022).questionText).toContain('Manu’s');
    expect(byId('ol-listening-lb-q3', 2022).rubric.answerGuide).toHaveLength(6);
    expect(byId('ol-listening-le-q2a', 2022).rubric.criteria[0].permittedMarks).toEqual([0, 3, 5]);
  });
  it('retains the 2021 three-mark MCQ and both pages of the complaint answer guide', () => {
    const mcq = byId('hl-listening-lb-q1', 2021);
    expect(mcq.questionChoices).toEqual(['worked as a stagehand', 'saw Luciano Pavarotti in a concert', 'sang in an opera', 'acted in several plays']);
    expect(mcq.totalMarks).toBe(3);
    expect(mcq.rubric.criteria[0].permittedMarks).toEqual([0, 3]);
    const complaint = byId('hl-listening-lc-q2a', 2021);
    expect(complaint.schemeCitation).toContain('pp.18,19; general rules p.16');
    expect(complaint.rubric.answerGuide).toHaveLength(7);
    expect(complaint.rubric.answerGuide).toContain('- (He’s) loud — 2 Marks');
    expect(complaint.rubric.answerGuide).toContain('• Does DIY morning till night / all the time (including Sundays) — 3 Marks');
    expect(byId('hl-listening-lb-q2a', 2021).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3]);
    expect(byId('hl-listening-lb-q4', 2021).rubric.criteria[0].permittedMarks).toEqual([0, 1, 3, 4, 6]);
    expect(byId('hl-listening-ld-q2', 2021).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3, 5, 6]);
    expect(cards.filter(card => card.year === 2021).every(card => !card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')))).toBe(true);
    expect(byId('hl-listening-le-q2b', 2021).rubric.practiceNotes!.join(' ')).toContain('Pierre, named in Q2(a)');
    expect(byId('ol-listening-le-q2a', 2021).rubric.criteria[0].permittedMarks).toEqual([0, 3, 5]);
  });
  it('preserves 2020 page numbering, special scoring and the published ambiguity', () => {
    const special = cards.filter(card => card.year === 2020 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2020-hl-listening-la-q2', [0, 6]], ['fr-2020-hl-listening-lb-q2', [0, 4, 6]], ['fr-2020-hl-listening-lc-q2', [0, 4, 6]],
    ]);
    for (const card of cards.filter(card => card.year === 2020)) {
      const page = card.sourceMaterial!.pages[0];
      expect(card.sourceMaterial!.presentationNote).toContain(`printed page is ${page}; the PDF page is ${page}`);
    }
    expect(byId('hl-listening-ld-q4', 2020).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3, 5, 6]);
    expect(byId('hl-listening-ld-q1', 2020).rubric.criteria[0].permittedMarks).toContain(1);
    expect(byId('hl-listening-le-q2b', 2020).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2]);
    const ambiguous = byId('ol-listening-lb-q1', 2020);
    expect(ambiguous.rubric.answerGuide).toContain('• Primary school teacher / worked in a primary school — 5 Marks');
    expect(ambiguous.rubric.answerGuide).toContain('− Worked in a primary school — 3 Marks');
    expect(ambiguous.rubric.practiceNotes!.join(' ')).toContain('at both 5 and 3 marks');
    expect(byId('hl-listening-lc-q3', 2020).rubric.practiceNotes!.join(' ')).toContain('oral English classes');
  });
  it('preserves the 2019 Roman references, five/one split and level-specific general rules', () => {
    const tram = byId('hl-listening-ld-q3i', 2019);
    const job = byId('hl-listening-ld-q3ii', 2019);
    expect([tram.totalMarks, job.totalMarks]).toEqual([5, 1]);
    expect(tram.questionRef).toBe('2019 HL Section IV Q3(i)');
    expect(job.questionRef).toBe('2019 HL Section IV Q3(ii)');
    expect(job.audioMaterial.label).toBe('Section IV · listening');
    expect(job.audioMaterial.presentationNote).toContain('sections I–V');
    expect(job.sourceMaterial?.title).toContain('Section IV');
    expect(byId('hl-listening-lb-q3', 2019).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3]);
    expect(byId('hl-listening-lc-q3', 2019).rubric.criteria[0].permittedMarks).toEqual([0, 3, 6]);
    const special = cards.filter(card => card.year === 2019 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2019-hl-listening-la-q3', [0, 4, 6]], ['fr-2019-hl-listening-lb-q1', [0, 6]],
      ['fr-2019-hl-listening-lb-q4', [0, 4, 6]], ['fr-2019-hl-listening-lc-q2', [0, 2, 4, 6]],
      ['fr-2019-hl-listening-ld-q2', [0, 4, 6]], ['fr-2019-hl-listening-ld-q4', [0, 4, 6]],
    ]);
    expect(byId('hl-listening-le-q3ii', 2019).rubric.practiceNotes!.join(' ')).toContain('lottery winner');
    expect(byId('ol-listening-lc-q2', 2019).rubric.criteria[0].permittedMarks).toEqual([0, 1, 3, 5]);
    for (const card of cards.filter(card => card.year === 2019)) {
      if (card.level === 'ordinary') {
        expect(card.rubric.taskRequirements.join(' ')).not.toMatch(/%|offering more than one/);
        expect(card.rubric.taskRequirements).toContain('If both a correct and incorrect answer are given, award 0 marks.');
      } else expect(card.rubric.taskRequirements.join(' ')).toContain('deduct 25% of marks gained');
    }
  });
  it('splits the 2018 named parts while retaining combined responses and printed page citations', () => {
    const parts = cards.filter(card => card.id.startsWith('fr-2018-hl-listening-lc-q2-'));
    expect(parts.map(card => [card.id, card.totalMarks, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2018-hl-listening-lc-q2-advantage', 3, [0, 1, 2, 3]],
      ['fr-2018-hl-listening-lc-q2-disadvantage', 3, [0, 1, 3]],
    ]);
    for (const card of parts) expect(card.questionText).toBe('State one advantage and one disadvantage that Nathalie mentions.');
    expect(parts[0].rubric.practiceNotes).toContain('Answer only the advantage part of this printed question. It has its own 3-mark allocation.');
    expect(parts[1].rubric.practiceNotes).toContain('Answer only the disadvantage part of this printed question. It has its own 3-mark allocation.');
    expect(parts[0].schemeCitation).toContain('p.23; general rules p.18');
    expect(parts[0].schemeRegion?.p).toBe(25);
    const dishes = byId('hl-listening-lb-q1', 2018);
    expect(dishes.totalMarks).toBe(3);
    expect(dishes.rubric.answerGuide).toHaveLength(8);
    expect(dishes.rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-ld-q4', 2018).rubric.criteria[0].permittedMarks).toEqual([0, 1, 3, 4, 6]);
    expect(byId('hl-listening-lc-q3i', 2018).rubric.answerGuide).toContain('➢ Any incorrect day included = 0 Marks');
    expect(byId('hl-listening-lc-q3ii', 2018).rubric.practiceNotes!.join(' ')).toContain('grandparents');
    const cooks = byId('ol-listening-lb-q4', 2018);
    expect(cooks.rubric.criteria[0].permittedMarks).toEqual([0, 1, 5]);
    expect(cooks.rubric.answerGuide).toEqual(['- They hadn’t a lot of experience 5 marks', '* They lacked experience 1 mark']);
    for (const card of cards.filter(card => card.year === 2018)) {
      expect(card.rubric.taskRequirements.join(' ')).not.toContain('Special rule');
      expect(card.schemeCitation).toContain(`p.${card.schemeRegion!.p - 2};`);
      if (card.level === 'ordinary') expect(card.rubric.taskRequirements.join(' ')).not.toContain('%');
    }
  });
  it('resolves every 2017 letter key and keeps the parents under their shared scoring rule', () => {
    const mcqs = cards.filter(card => card.year === 2017 && card.questionChoices);
    expect(mcqs).toHaveLength(letterKeys(2017).length);
    expect(letterKeys(2017)).toEqual([
      ['(c) 5 marks', 'funny'], ['(d) 5 marks', 'having a snowball fight.'],
      ['(b) 5 marks', 'Daniel’s family moved house.'], ['(d) 5 marks', 'They are fed four times a day.'],
      ['(a) 5 marks', 'She meets other farmers.'], ['(b) 5 marks', 'He broke a back window.'],
      ['(c) 5 marks', 'Under the stairs.'], ['(a) 5 marks', 'A list of things to do.'],
      ['(d) 5 marks', 'remove their shoes before entering a house.'], ['(a) 5 marks', 'It will be raining.'],
      ['(b) 5 marks', 'He punctured the tyres.'], ['(c) 5 marks', 'A sofa.'],
    ]);
    const special = cards.filter(card => card.year === 2017 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => card.id)).toEqual(['fr-2017-hl-listening-la-q2', 'fr-2017-hl-listening-lb-q2', 'fr-2017-hl-listening-lc-q2', 'fr-2017-hl-listening-ld-q2']);
    for (const card of special) expect(card.rubric.criteria[0].permittedMarks).toEqual([0, 2, 4, 6]);
    const parents = byId('hl-listening-lc-q2', 2017);
    expect(parents.totalMarks).toBe(6);
    expect(parents.rubric.practiceNotes!.join(' ')).toContain('(a) Father and (b) Mother');
    expect(parents.rubric.practiceNotes!.join(' ')).toContain('one answer for his father and one for his mother');
    expect(parents.rubric.answerGuide).toHaveLength(8);
    const subjects = byId('hl-listening-ld-q3ii', 2017);
    expect(subjects.totalMarks).toBe(3);
    expect(subjects.rubric.criteria[0].permittedMarks).toEqual([0, 2, 3]);
    expect(byId('hl-listening-lc-q3ii', 2017).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3]);
    expect(byId('ol-listening-lc-q2', 2017).rubric.criteria[0].permittedMarks).toEqual([0, 1, 3, 5]);
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2017, fileid: 'LC010GLPA00EV.pdf' })?.playbackUrl).toContain('/2017/');
  });
  it('preserves the unusual 2010 one/four/seven/eight-mark allocations', () => {
    const special = cards.filter(card => card.year === 2010 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2010-hl-listening-lb-q2', [0, 2, 4, 6]], ['fr-2010-hl-listening-lb-q3', [0, 2, 4, 6]],
      ['fr-2010-hl-listening-ld-q2', [0, 8]], ['fr-2010-hl-listening-ld-q3', [0, 4, 6]],
    ]);
    for (const suffix of ['lb-q4i', 'lb-q4ii', 'lc-q3i', 'ld-q1']) expect(byId(`hl-listening-${suffix}`, 2010).totalMarks).toBe(1);
    expect(byId('hl-listening-lb-q4ii', 2010).rubric.answerGuide).toContain('Note: No penalty for incorrect number of years.');
    expect(byId('hl-listening-lc-q2i', 2010).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-lc-q2ii', 2010).rubric.answerGuide).toContain('* Or any other incorrect workplace.');
    expect(byId('ol-listening-la-q2ii', 2010).totalMarks).toBe(2);
    expect(byId('ol-listening-lb-q4', 2010).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2]);
    expect(byId('ol-listening-lc-q2', 2010).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3, 4]);
    expect(letterKeys(2010)).toEqual([
      ['(c) 8 marks', 'a surfing shop'], ['(a) 5 marks', 'her parents make her do so'],
      ['(b) 5 marks', 'he goes out in the evenings'], ['(d) 8 marks', 'Castles of the Middle Ages.'],
      ['(b) 5 marks', 'have to live with other members of the team'], ['(d) 4 marks', 'The owner increased the rent.'],
      ['(a) 4 marks', 'The floors.'], ['(b) 5 marks', 'bottles of wine'],
      ['(a) 7 marks', 'Refuse to buy an object.'], ['(b) 7 marks', 'The Americans.'],
      ['(b) 5 marks', 'The Minister for Health.'], ['(c) 5 marks', 'The remote control.'],
    ]);
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2010, fileid: 'LC010ALPA00EV.pdf' })?.playbackUrl).toContain('/2010/LC010ZLP017EV.mp3');
  });
  it('preserves the 2011 ten-percent rule, nested priced task and moon-landing deductions', () => {
    const special = cards.filter(card => card.year === 2011 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2011-hl-listening-la-q2', [0, 2, 4, 6]], ['fr-2011-hl-listening-lb-q2i', [0, 4, 6]],
      ['fr-2011-hl-listening-lb-q4', [0, 4, 6]], ['fr-2011-hl-listening-lc-q2', [0, 2, 4, 6]],
      ['fr-2011-hl-listening-ld-q3', [0, 2, 4, 6]],
    ]);
    expect(byId('hl-listening-lb-q2i', 2011).totalMarks).toBe(6);
    expect(byId('hl-listening-lb-q2ii', 2011).totalMarks).toBe(3);
    for (const card of cards.filter(card => card.year === 2011 && card.level === 'higher')) expect(card.rubric.taskRequirements.join(' ')).toContain('deduct 10% of marks gained');
    expect(byId('hl-listening-ld-q1ii', 2011).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3]);
    expect(byId('hl-listening-ld-q2i', 2011).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-ld-q2i', 2011).rubric.answerGuide).toContain('Note: If words “when she saw” are omitted, minus 1 mark.');
    expect(byId('hl-listening-ld-q2i', 2011).rubric.answerGuide).toContain('If word “first” omitted, minus 1 mark.');
    expect(byId('hl-listening-la-q2', 2011).questionText).toContain('Roselyne');
    expect(byId('ol-listening-la-q2ii', 2011).questionText).toContain('Roselyn');
    expect(letterKeys(2011)).toEqual([
      ['(a) 5 marks', 'aggressive'], ['(c) 5 marks', 'a night club'],
      ['(d) 5 marks', 'In the mountains.'], ['(b) 5 marks', 'English'],
      ['(a) 5 marks', 'By phone.'], ['(a) 5 marks', 'go back home'],
      ['(a) 5 marks', 'angry'], ['(b) 5 marks', 'pay for the repairs'],
      ['(c) 5 marks', 'broke his arm'], ['(b) 5 marks', 'At a press conference.'],
      ['(d) 5 marks', '90 minutes.'], ['(b) 5 marks', '2,400 travellers'],
      ['(c) 5 marks', 'By the roadside.'],
    ]);
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2011, fileid: 'LC010ALPA00EV.pdf' })?.playbackUrl).toContain('/2011/LC010ZLP017EV.mp3');
  });
  it('uses the 2012 twenty-percent rule, original audio filename and local injury deductions', () => {
    const special = cards.filter(card => card.year === 2012 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2012-hl-listening-la-q2', [0, 6]], ['fr-2012-hl-listening-lb-q2', [0, 4, 6]],
      ['fr-2012-hl-listening-lc-q2', [0, 2, 4, 6]], ['fr-2012-hl-listening-lc-q4', [0, 2, 4, 6]],
      ['fr-2012-hl-listening-ld-q3', [0, 2, 4, 6]],
    ]);
    for (const card of cards.filter(card => card.year === 2012 && card.level === 'higher')) {
      expect(card.rubric.taskRequirements.join(' ')).toContain('deduct 20% of marks gained');
      expect(card.rubric.taskRequirements.join(' ')).not.toContain('25%');
    }
    expect(byId('hl-listening-lb-q3ii', 2012).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-le-q3i', 2012).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2]);
    expect(byId('hl-listening-le-q3ii', 2012).rubric.answerGuide).toContain('Note: Injured his leg, etc. = 1 mark.');
    expect(byId('hl-listening-le-q3ii', 2012).rubric.answerGuide).toContain('Broke his leg, etc. = 0 marks.');
    expect(letterKeys(2012)).toEqual([
      ['(b) 5 marks', 'for three weeks'], ['(d) 5 marks', 'the mother was unpleasant.'],
      ['(c) 5 marks', 'She used gestures.'], ['(a) 5 marks', 'was not working enough at school'],
      ['(d) 5 marks', 'spend time with their children.'], ['(c) 5 marks', 'Chemistry'],
      ['(a) 5 marks', 'Her guidance counsellor.'], ['(b) 5 marks', 'physically difficult'],
      ['(d) 5 marks', 'He published a book.'], ['(c) 5 marks', 'He had frozen food in the boot.'],
      ['(b) 5 marks', 'tell the truth'], ['(b) 5 marks', '340 grammes.'],
      ['(a) 5 marks', 'He injured his back.'],
    ]);
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2012, fileid: 'LC010ALPA00EV.pdf' })?.playbackUrl).toContain('/2012/LC010ZLPO17EV.mp3');
  });
  it('preserves the 2013 independent pair, pronoun deductions and third Ordinary scheme page', () => {
    const special = cards.filter(card => card.year === 2013 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2013-hl-listening-la-q3', [0, 2, 4, 6]], ['fr-2013-hl-listening-lb-q4', [0, 2, 4, 6]],
      ['fr-2013-hl-listening-lc-q3', [0, 2, 4, 6]], ['fr-2013-hl-listening-ld-q4', [0, 4, 6]],
    ]);
    expect(byId('hl-listening-lb-q2', 2013).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3, 4, 5, 6]);
    expect(byId('hl-listening-lb-q3ii', 2013).rubric.answerGuide).toContain('If “They” offered instead of “He” / “Guy”, award 2 Marks.');
    expect(byId('hl-listening-lb-q4', 2013).rubric.answerGuide).toContain('• He was (very) grateful to his neighbours for helping him / for saving animals — 3 Marks');
    expect(byId('hl-listening-lb-q4', 2013).rubric.answerGuide).toContain('- He was (very) grateful — 1 Mark');
    expect(byId('hl-listening-lc-q1ii', 2013).rubric.answerGuide).toContain('Note: If two jobs offered, award 0 Marks.');
    expect(byId('ol-listening-le-q3', 2013).schemeRegion!.p).toBe(18);
    expect(byId('ol-listening-le-q3', 2013).schemeCitation).toContain('p.16; general rules p.14');
    expect(letterKeys(2013)).toEqual([
      ['(b) 5 marks', 'sold their car'], ['(c) 5 marks', 'shy'],
      ['(a) 5 marks', 'leave her friends'], ['(a) 5 marks', 'the hours are long'],
      ['(d) 5 marks', 'snowfalls.'], ['(d) 5 marks', 'A civil servant.'],
      ['(c) 5 marks', 'go hunting'], ['(a) 5 marks', 'It broke a vase.'],
      ['(b) 5 marks', 'a motorbike accident'], ['(c) 5 marks', 'She cried on the podium.'],
      ['(a) 5 marks', 'She gives talks in schools.'], ['(b) 5 marks', 'China.'],
      ['(c) 5 marks', '40,000.'],
    ]);
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2013, fileid: 'LC010ALPA00EV.pdf' })?.playbackUrl).toContain('/2013/');
  });
  it('retains the 2014 grouped details, deductions and misnumbered Ordinary answers', () => {
    const special = cards.filter(card => card.year === 2014 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2014-hl-listening-la-q2', [0, 2, 4, 6]], ['fr-2014-hl-listening-lb-q2', [0, 2, 4, 6]],
      ['fr-2014-hl-listening-lb-q4', [0, 2, 4, 6]], ['fr-2014-hl-listening-lc-q2', [0, 2, 4, 6]],
      ['fr-2014-hl-listening-ld-q4', [0, 4, 6]],
    ]);
    expect(byId('hl-listening-la-q2', 2014).rubric.answerGuide).toContain('Two of (i.e. one from “Luggage” and one from “Late plane”)');
    expect(byId('hl-listening-lc-q1i', 2014).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-ld-q3i', 2014).rubric.answerGuide).toContain('- (It’s) not affected by the recession / economic crisis — 0 Marks');
    expect(byId('ol-listening-lb-q1', 2014).rubric.answerGuide).toEqual(['Twenty-five years ago / 1989 5 marks']);
    expect(byId('ol-listening-lb-q3', 2014).rubric.answerGuide).toEqual(['The water is (too / very) cold 5 marks', '* It’s (too / very) cold 3 marks']);
    expect(letterKeys(2014)).toEqual([
      ['(a) 5 marks', 'Brussels.'], ['(b) 5 marks', 'Four hours.'],
      ['(d) 5 marks', 'they had got on the wrong train.'], ['(c) 5 marks', 'Watch the sunrise.'],
      ['(b) 5 marks', 'Produce an album for children.'], ['(b) 5 marks', 'a criminal gang'],
      ['(d) 5 marks', 'it will be his first time on stage.'], ['(c) 5 marks', 'Waiter.'],
      ['(a) 5 marks', 'The rents are cheaper.'], ['(b) 5 marks', 'The postal service.'],
      ['(d) 5 marks', 'Because of a flood.'], ['(c) 5 marks', 'In a rubbish bin.'],
    ]);
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2014, fileid: 'LC010ALPA00EV.pdf' })?.playbackUrl).toContain('/2014/');
  });
  it('retains the 2015 eight-mark pair, one-mark news and coupled advantage/disadvantage', () => {
    const special = cards.filter(card => card.year === 2015 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2015-hl-listening-la-q2', [0, 8]], ['fr-2015-hl-listening-lb-q2', [0, 2, 4, 6]],
      ['fr-2015-hl-listening-lc-q2', [0, 4, 6]], ['fr-2015-hl-listening-ld-q1', [0, 2, 4, 6]],
      ['fr-2015-hl-listening-ld-q4', [0, 2, 4, 6]],
    ]);
    const pair = byId('hl-listening-ld-q4', 2015);
    expect(pair.questionText).toContain('(a) one advantage and (b) one disadvantage');
    expect(pair.rubric.answerGuide).toContain('(a)');
    expect(pair.rubric.answerGuide).toContain('(b)');
    expect(byId('hl-listening-la-q3', 2015).rubric.criteria[0].permittedMarks).toEqual([0, 2, 3, 4]);
    expect(byId('hl-listening-ld-q1', 2015).rubric.practiceNotes!.join(' ')).toContain('before applying the higher-segment rule');
    for (const q of ['1', '2i', '2ii', '3']) expect(byId(`hl-listening-le-q${q}`, 2015).totalMarks).toBe(1);
    for (const suffix of ['lc-q1i', 'ld-q2', 'le-q2i', 'le-q3']) expect(byId(`ol-listening-${suffix}`, 2015).rubric.criteria[0].permittedMarks).toEqual([0, 4, 5]);
    expect(letterKeys(2015)).toEqual([
      ['(a) 5 marks', 'In a bakery.'], ['(d) 5 marks', 'He walked home.'],
      ['(d) 5 marks', 'Winter.'], ['(b) 5 marks', 'She didn’t have a lot of success.'],
      ['(a) 5 marks', 'She can swim in front of her house.'], ['(a) 5 marks', 'Hairstyles.'],
      ['(c) 5 marks', 'It must be easy to find in search engines.'], ['(d) 5 marks', 'It’s on the sixth floor.'],
      ['(d) 5 marks', 'Paris is an expensive city.'], ['(c) 5 marks', 'fill up the fridge'],
      ['(c) 5 marks', 'A parking spot.'], ['(b) 5 marks', 'They were taken hostage.'],
    ]);
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2015, fileid: 'LC010ALPA00EV.pdf' })?.playbackUrl).toContain('/2015/');
  });
  it('preserves the 2016 local deductions and all thirteen letter-key answers', () => {
    const special = cards.filter(card => card.year === 2016 && card.rubric.practiceNotes!.some(rule => rule.startsWith('Special rule')));
    expect(special.map(card => [card.id, card.rubric.criteria[0].permittedMarks])).toEqual([
      ['fr-2016-hl-listening-la-q3', [0, 2, 4, 6]], ['fr-2016-hl-listening-lb-q3', [0, 4, 6]],
      ['fr-2016-hl-listening-lc-q2', [0, 4, 6]], ['fr-2016-hl-listening-ld-q1', [0, 2, 4, 6]],
      ['fr-2016-hl-listening-ld-q3', [0, 4, 6]],
    ]);
    expect(byId('hl-listening-lb-q4i', 2016).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-lb-q4i', 2016).rubric.answerGuide).toContain('Note: One correct month = 2 marks.');
    expect(byId('hl-listening-ld-q4', 2016).rubric.criteria[0].permittedMarks).toEqual([0, 1, 2, 3]);
    expect(byId('hl-listening-ld-q4', 2016).rubric.answerGuide).toContain('Note: One or two items of rubbish missing, minus 1 mark.');
    expect(byId('hl-listening-le-q3ii', 2016).questionText).toBe('Where exactly in Falaise was this object discovered?');
    expect(byId('hl-listening-le-q3ii', 2016).rubric.answerGuide).toContain('Note: Incorrect preposition (e.g. near) + city / town hall = 0 marks.');
    expect(letterKeys(2016)).toEqual([
      ['(a) 5 marks', 'In the mountains.'], ['(d) 5 marks', 'The drums.'],
      ['(b) 5 marks', 'He has a salary.'], ['(c) 5 marks', 'He eats three hours beforehand.'],
      ['(d) 5 marks', 'His daughter was born in September.'], ['(d) 5 marks', 'Parking is impossible.'],
      ['(b) 5 marks', 'The bedrooms are dirty.'], ['(a) 5 marks', 'It only takes him five minutes.'],
      ['(c) 5 marks', 'A microwave oven.'], ['(b) 5 marks', 'Gloves.'],
      ['(c) 5 marks', '28,000.'], ['(b) 5 marks', 'a bomb'],
      ['(c) 5 marks', 'The town hall.'],
    ]);
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2016, fileid: 'LC010ALPA00EV.pdf' })?.playbackUrl).toContain('/2016/');
  });
  it('links each task to the aural booklet and its exact canonical Atlas topic', () => {
    for (const card of cards) {
      const task = tasks.find(task => task.cardId === card.id)!;
      expect(task.paperKey).toBe('aural');
      const paper = topicsForPaper('french', card.year, card.level, 'ev', task.fileid)!;
      const question = paper.q.find(q => q.n === task.n)!;
      expectFiledQuestion(paper, question, card.id);
      expect(archiveTopicIds(paper, question), card.id).toEqual(task.topicIds);
      expect(task.topicIds.flatMap(curriculumNodeIdsForExamTopic)).toContain(card.topicId);
      const map = JSON.parse(fs.readFileSync(`public/paper-anchors/${card.year}/${task.fileid}.json`, 'utf8'));
      expect(paperRegionFor(map.q, task.n, map.maxCropPages)?.map(region => region.p)).toEqual(task.pages);
      expect(card.sourceMaterial?.pages).toEqual(task.pages);
    }
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2026, fileid: 'LC010ALPA00BV.pdf' })).not.toBeNull();
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2026, fileid: 'LC010GLPA00BV.pdf' })).not.toBeNull();
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2026, fileid: 'LC010ALP000BV.pdf' })).toBeNull();
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2025, fileid: 'LC010ALPA00BV.pdf' })?.playbackUrl).toContain('/2025/');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2025, fileid: 'LC010GLPA00BV.pdf' })?.playbackUrl).toContain('/2025/');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2024, fileid: 'LC010ALPA00BV.pdf' })?.playbackUrl).toContain('/2024/');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2024, fileid: 'LC010GLPA00BV.pdf' })?.playbackUrl).toContain('/2024/');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2023, fileid: 'LC010ALPA00BV.pdf' })?.playbackUrl).toContain('/2023/');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2023, fileid: 'LC010GLPA00BV.pdf' })?.playbackUrl).toContain('/2023/');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2022, fileid: 'LC010ALPA00BV.pdf' })?.playbackUrl).toContain('/2022/LC010CLP017BV.mp3');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2022, fileid: 'LC010GLPA00BV.pdf' })?.playbackUrl).toContain('/2022/LC010CLP017BV.mp3');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2021, fileid: 'LC010ALPA00BV.pdf' })?.playbackUrl).toContain('/2021/LC010ZLP017EV.mp3');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2021, fileid: 'LC010GLPA00BV.pdf' })?.playbackUrl).toContain('/2021/LC010ZLP017EV.mp3');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2020, fileid: 'LC010ALPA00BV.pdf' })?.playbackUrl).toContain('/2020/LC010ZLP017EV.mp3');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2020, fileid: 'LC010GLPA00BV.pdf' })?.playbackUrl).toContain('/2020/LC010ZLP017EV.mp3');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2018, fileid: 'LC010ALPA00EV.pdf' })?.playbackUrl).toContain('/2018/');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2018, fileid: 'LC010GLPA00EV.pdf' })?.playbackUrl).toContain('/2018/');
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2018, fileid: 'LC010ALPA00BV.pdf' })).toBeNull();
    expect(frenchAudioForPaper({ subjectId: 'french', year: 2009, fileid: 'LC010ALPA00EV.pdf' })).toBeNull();
  });
  it('keeps all independently assessed tasks reachable in a French session', () => {
    expect(cards.every(card => listeningExerciseKey(card) === null)).toBe(true);
    expect(visibleSessionExercises(cards)).toHaveLength(715);
    expect(resolveSessionQueue(cards, {}, Date.UTC(2026, 9, 7))).toHaveLength(12);
  });
  it('plays on the question side, selects an MCQ, and grades only the current task', () => {
    const first = byId('ol-listening-la-q1');
    const next = byId('ol-listening-la-q2a');
    const onGrade = vi.fn();
    const { baseElement } = render(<SessionScreen cards={[first, next]} subjectLabel="French" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(baseElement.querySelector('audio')).toHaveAttribute('src', audioPlaybackUrl(audio[0].source));
    expect(screen.getAllByRole('radio')).toHaveLength(4);
    expect(screen.queryByText('Camping (3rd option)')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('radio', { name: 'camping' }));
    expect(screen.getByRole('radio', { name: 'camping' })).toBeChecked();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    // The scheme's "• Camping (3rd option) — 5 Marks" is a row the student claims, not prose.
    fireEvent.click(screen.getByRole('button', { name: 'Camping (3rd option) · 5m' }));
    expect(screen.getByRole('button', { name: 'Camping (3rd option) · 5m' })).toHaveAttribute('aria-pressed', 'true');
    fireEvent.canPlay(document.querySelector('audio')!);
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledTimes(1);
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ cardId: first.id, marksClaimed: 5, marksAvailable: 5 }));
    expect(screen.getByRole('radio', { name: 'bar' })).not.toBeChecked();
    expect(screen.queryByText('SEC French marking scheme')).not.toBeInTheDocument();
  });
  it.each([
    ['french', 'LC010GLPA00BV.pdf', 'LC010CLP017EV.mp3'],
    ['japanese', 'LC058ALPA00BV.pdf', 'LC058ZLP017BV.mp3'],
    ['russian', 'LC099ALPA00BV.pdf', 'LC099ZLP017BV.mp3'],
  ] as const)('keeps the official %s playback and recovery link available in Topic Atlas', (subjectId, fileid, recording) => {
    vi.stubGlobal('IntersectionObserver', class {
      constructor(private callback: (entries: { isIntersecting: boolean }[]) => void) {}
      observe() { this.callback([{ isIntersecting: true }]); }
      disconnect() {}
    });
    const level = subjectId === 'french' ? 'ordinary' : 'higher';
    // Audio must be available before the question crop or its anchor loads.
    const n = subjectId === 'french' ? 'LA-Q1' : '1';
    const { container } = render(<VaultQuestionCard sibling={{ subjectId, level, lang: 'ev', year: 2026, fileid, paperKey: 'aural', n }} saved={false} onToggleReview={vi.fn()} onOpenInPaper={vi.fn()} />);
    const player = container.querySelector('audio')!;
    const recordingUrl = `https://www.examinations.ie/archive/exampapers/2026/${recording}`;
    // The player loads the hosted copy where one is verified; the link stays the SEC's.
    expect(player).toHaveAttribute('src', audioPlaybackUrl({ canonicalUrl: recordingUrl, playbackUrl: recordingUrl }));
    fireEvent.error(player);
    expect(screen.getByRole('link', { name: 'Open the SEC recording' })).toHaveAttribute('href', recordingUrl);
    expect(within(container).queryByText('Camping (3rd option)')).not.toBeInTheDocument();
  });
});
