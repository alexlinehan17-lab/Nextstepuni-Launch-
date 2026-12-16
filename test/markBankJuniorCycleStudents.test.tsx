/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A junior student is offered the released Junior Cycle subjects in Mark Bank, Listening Studio and Topic Atlas,
 * and nothing else; a senior student sees exactly what they saw before. "Mathematics" and "English" name a subject
 * in both cycles, so every path that turns a profile name, a saved choice or a link into a deck is checked here
 * with both cycles (jc/JC-LANE.md, 15 Dec 2026). While the released list is empty a junior student's tools are
 * exactly as before.
 */
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen, waitFor } from '@testing-library/react';
import type { SecCard } from '../types/markBank';

const release = vi.hoisted(() => ({ ids: [] as string[] }));
const loads = vi.hoisted(() => [] as string[]);
const boot = vi.hoisted(() => ({ params: {} as Record<string, string> }));
const atlas = vi.hoisted(() => ({ subjects: [] as string[] }));

vi.mock('../components/MarkBank/juniorRelease', async importOriginal => {
  const actual = await importOriginal<Record<string, unknown>>();
  return { ...actual, get JUNIOR_RELEASED_SUBJECT_IDS() { return release.ids; } };
});
// Two built Junior Cycle decks, as a subject lane's build would record them.
vi.mock('../components/MarkBank/cards/sizes.json', async importOriginal => {
  const actual = await importOriginal<{ default: Record<string, Record<string, number>> }>();
  return { default: { ...actual.default, 'jc-mathematics': { higher: 3, ordinary: 2 }, 'jc-english': { higher: 2, ordinary: 2 } } };
});
// Which deck the tool opens is the observable: record it, and load nothing.
vi.mock('../components/MarkBank/deck', async importOriginal => {
  const actual = await importOriginal<Record<string, unknown>>();
  return { ...actual, loadCards: (subjectId: string, level: string): Promise<SecCard[]> => { loads.push(`${subjectId}/${level}`); return Promise.resolve([]); } };
});
vi.mock('../utils/bootParams', () => ({ getBootParam: (name: string) => boot.params[name] ?? null }));
vi.mock('../components/PaperTrail/ReviseByTopic', () => ({
  default: ({ subjects }: { subjects: Array<{ id: string }> }) => { atlas.subjects = subjects.map(s => s.id); return <p>Topic browser</p>; },
}));
vi.mock('../components/PaperTrail/archiveHealth', () => ({ archiveHealth: () => Promise.resolve('ok') }));
vi.mock('../contexts/AuthContext', () => ({ useAuth: () => ({ user: { uid: 'student-1' }, authResolved: true }) }));
vi.mock('../contexts/ProgressContext', () => ({ useOptionalProgress: () => null, useProgress: () => ({ updateDemoProgress: () => {} }) }));

import MarkBank, { profileDeckChoice } from '../components/MarkBank/MarkBank';
import { SUBJECTS, markBankSubjectsForCycle, releasedJuniorSubjects } from '../components/MarkBank/deck';
import { juniorToolOpen } from '../components/MarkBank/juniorRelease';
import { atlasSubjectFor } from '../scripts/atlas-model/checks';
import { addressContext, atlasAddress } from '../scripts/atlas-model/cardAtlasAddress';
import { browseTopicIdsForQuestion, topicsForPaper } from '../components/PaperTrail/topics';
import { evidenceForCurriculumNode } from '../components/PaperTrail/topicEvidence';
import { resolveCurriculumSpecification } from '../curriculumRegistry';
import { loadQuiz } from '../components/study/quiz/studyQuizPlan';
import PaperTrail from '../components/PaperTrail';
import { NavigationProvider } from '../contexts/NavigationContext';

const BOTH = ['jc-mathematics', 'jc-english'];
const PROFILE = [{ subjectName: 'Mathematics', level: 'Ordinary' }, { subjectName: 'English', level: 'Higher' }];
const opened = async () => { await waitFor(() => expect(loads.length).toBeGreaterThan(0)); return loads[0]; };

beforeEach(() => { release.ids = []; loads.length = 0; boot.params = {}; atlas.subjects = []; localStorage.clear(); });
afterEach(() => cleanup());

describe('which subjects a student is offered', () => {
  it('a senior student is offered the Leaving Certificate list, released or not', () => {
    expect(markBankSubjectsForCycle('senior')).toBe(SUBJECTS);
    expect(markBankSubjectsForCycle('senior', BOTH)).toBe(SUBJECTS);
  });

  it('a junior student is offered only released Junior Cycle subjects, and nothing changes while none is', () => {
    expect(markBankSubjectsForCycle('junior', [])).toBe(SUBJECTS);
    expect(markBankSubjectsForCycle('junior', ['jc-mathematics']).map(s => s.id)).toEqual(['jc-mathematics']);
    expect(markBankSubjectsForCycle('junior', BOTH).map(s => s.id)).toEqual(BOTH);
  });

  it('the Launchpad opens the tools to junior students only once a subject is released', () => {
    for (const tool of ['mark-bank', 'topic-atlas', 'listening-studio'] as const) expect(juniorToolOpen(tool, [], [])).toBe(false);
    expect(juniorToolOpen('mark-bank', ['jc-mathematics'], [])).toBe(true);
    expect(juniorToolOpen('topic-atlas', ['jc-mathematics'], [])).toBe(true);
    // Listening Studio waits for a released subject with listening cards (Maths and English have none).
    expect(juniorToolOpen('listening-studio', ['jc-mathematics'], [])).toBe(false);
    expect(juniorToolOpen('listening-studio', ['jc-french'], ['jc-french'])).toBe(true);
  });
});

describe('a profile name resolves in the student\'s own cycle', () => {
  it('reads "Mathematics" and "English" as Junior Cycle subjects for a junior list, never as Leaving Certificate ones', () => {
    const junior = releasedJuniorSubjects(BOTH);
    expect(profileDeckChoice([{ subjectName: 'Mathematics', level: 'Ordinary' }], junior)).toEqual({ subjectId: 'jc-mathematics', level: 'ordinary' });
    expect(profileDeckChoice([{ subjectName: 'Maths', level: 'Higher' }], junior)).toEqual({ subjectId: 'jc-mathematics', level: 'higher' });
    expect(profileDeckChoice([{ subjectName: 'English', level: 'Higher' }], junior)).toEqual({ subjectId: 'jc-english', level: 'higher' });
    expect(profileDeckChoice([{ subjectName: 'Biology', level: 'Higher' }], junior)).toBeNull();
  });

  it('reads them as Leaving Certificate subjects for the senior list, as before', () => {
    expect(profileDeckChoice([{ subjectName: 'Mathematics', level: 'Ordinary' }])).toEqual({ subjectId: 'maths', level: 'ordinary' });
    expect(profileDeckChoice([{ subjectName: 'English', level: 'Higher' }])).toEqual({ subjectId: 'english', level: 'higher' });
  });
});

describe('the deck Mark Bank opens', () => {
  it('a junior student with released subjects opens their Junior Cycle deck', async () => {
    release.ids = BOTH;
    render(<MarkBank cycle="junior" studentSubjects={PROFILE} />);
    expect(await opened()).toBe('jc-mathematics/ordinary');
    expect(loads.every(deck => deck.startsWith('jc-'))).toBe(true);
  });

  it('names the Junior Cycle specification, never a Leaving Certificate cohort, under the practice button', async () => {
    release.ids = BOTH;
    render(<MarkBank cycle="junior" studentSubjects={PROFILE} />);
    expect(await screen.findByText(/^Your syllabus: Junior Cycle \w+ specification\./)).toBeInTheDocument();
    expect(screen.queryByText(/cohort map|Archived topics/)).toBeNull();
  });
  it('a senior student opens the Leaving Certificate deck even with Junior Cycle subjects released', async () => {
    release.ids = BOTH;
    render(<MarkBank studentSubjects={PROFILE} />);
    expect(await opened()).toBe('maths/ordinary');
  });

  it('a junior student sees no change while nothing is released', async () => {
    render(<MarkBank cycle="junior" studentSubjects={PROFILE} />);
    expect(await opened()).toBe('maths/ordinary');
  });

  it('a junior student\'s remembered Leaving Certificate deck is not reopened', async () => {
    release.ids = BOTH;
    localStorage.setItem('mb:choice:anon', JSON.stringify({ subjectId: 'maths', level: 'higher' }));
    render(<MarkBank cycle="junior" studentSubjects={PROFILE} />);
    expect(await opened()).toBe('jc-mathematics/ordinary');
  });

  it('a link to a Leaving Certificate deck does not open it for a junior student', async () => {
    release.ids = BOTH;
    boot.params = { tool: 'mark-bank', mbsubject: 'maths', mblevel: 'higher', cards: 'maths-2025-hl-p1-q1-a' };
    render(<MarkBank cycle="junior" studentSubjects={PROFILE} />);
    expect(await opened()).toBe('jc-mathematics/ordinary');
  });
});

describe('Topic Atlas', () => {
  const renderAtlas = (props: Partial<React.ComponentProps<typeof PaperTrail>>) => render(<NavigationProvider>
    <PaperTrail initialView="revise" studentSubjects={['Mathematics']} studentLevels={[{ name: 'Mathematics', level: 'Higher' }]} {...props} />
  </NavigationProvider>);

  it('lists only the released Junior Cycle subjects for a junior student', async () => {
    renderAtlas({ studentCycle: 'junior-cycle', atlasSubjectIds: ['jc-mathematics'] });
    await screen.findByText('Topic browser');
    expect(atlas.subjects).toEqual(['jc-mathematics']);
  });

  it('lists the student\'s cycle as before when no list is given', async () => {
    renderAtlas({ studentCycle: 'leaving-cert' });
    await screen.findByText('Topic browser');
    expect(atlas.subjects).toContain('mathematics');
    expect(atlas.subjects.some(id => id.startsWith('jc-'))).toBe(false);
  });

  it('files a Junior Cycle card under the Junior Cycle archive and finds its tagged question', () => {
    expect(atlasSubjectFor('jc-mathematics')).toBe('jc-mathematics');
    expect(atlasSubjectFor('jc-english')).toBe('jc-english');
    expect(atlasSubjectFor('maths')).toBe('mathematics');
    expect(atlasSubjectFor('english')).toBe('english');
    const card = { id: 'jc-mathematics-2025-hl-q2-a', subjectId: 'jc-mathematics', year: 2025, level: 'higher',
      questionRef: '2025 HL Q2(a)', paperFileid: 'JC003ALP000EV' } as unknown as SecCard;
    const address = atlasAddress(card, 'jc-mathematics', addressContext([card]));
    expect(address).toMatchObject({ fileid: 'JC003ALP000EV.pdf', cands: ['2'] });
    const paper = topicsForPaper('jc-mathematics', 2025, 'higher', 'ev', 'JC003ALP000EV.pdf');
    const question = paper?.q.find(q => q.n === '2');
    expect(question && browseTopicIdsForQuestion(paper!, question).every(id => id.startsWith('jc-mathematics-'))).toBe(true);
  });

  it('a Junior Cycle specification reads its own archive subject\'s evidence', () => {
    const spec = resolveCurriculumSpecification('jc-mathematics', 2026);
    expect(spec?.subjectId).toBe('jc-mathematics');
    expect(evidenceForCurriculumNode(undefined, spec!).practiceSubjectId).toBe('jc-mathematics');
    expect(evidenceForCurriculumNode(undefined, resolveCurriculumSpecification('maths', 2026)!).practiceSubjectId).toBe('mathematics');
  });
});

describe('hand-offs', () => {
  it('a study session\'s quiz never hands a junior student a Leaving Certificate deck', async () => {
    release.ids = BOTH;
    const spec = resolveCurriculumSpecification('jc-mathematics', 2026)!;
    const topicId = spec.groups[0].topics[0].id;
    const quiz = await loadQuiz({ uid: 'jc-student', subjectName: 'Mathematics', now: 0, profileSubjects: PROFILE,
      topicSelection: { subjectId: 'jc-mathematics', topicIds: [topicId] } as never });
    expect(quiz).toBeNull();
    expect(loads.some(deck => deck.startsWith('maths/'))).toBe(false);
  });
});
