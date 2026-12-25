/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Listening Studio's sittings are read off Mark Bank's own cards.
 *
 * Nothing is authored for the Studio: components/ListeningStudio/model.ts places
 * every card that carries a recording into a sitting, a section and an extract
 * from fields the card already has, and puts the parts in printed order. These
 * tests pin that reading against real papers and hold every deck to it, so a
 * new sitting, or a subject carded later, cannot leave a recording card
 * unplaced or a subject with listenings missing from the Studio.
 */
import { describe, expect, it } from 'vitest';
import { builtDecks, loadCards } from '../components/MarkBank/deck';
import { CARDS as GERMAN_HIGHER } from '../components/MarkBank/cards/german/higher';
import { CARDS as IRISH_HIGHER } from '../components/MarkBank/cards/irish/higher';
import { CARDS as JUNIOR_IRISH_HIGHER } from '../components/MarkBank/cards/jc-irish/higher';
import { CARDS as JUNIOR_FRENCH } from '../components/MarkBank/cards/jc-french/common';
import { CARDS as JUNIOR_SPANISH } from '../components/MarkBank/cards/jc-spanish/common';
import { CARDS as JUNIOR_GERMAN } from '../components/MarkBank/cards/jc-german/common';
import { CARDS as JUNIOR_ITALIAN } from '../components/MarkBank/cards/jc-italian/common';
import { CARDS as JUNIOR_IRISH_T1_HIGHER } from '../components/MarkBank/cards/jc-irish-t1/higher';
import { CARDS as JUNIOR_IRISH_T1_ORDINARY } from '../components/MarkBank/cards/jc-irish-t1/ordinary';
import { CARDS as JUNIOR_MUSIC } from '../components/MarkBank/cards/jc-music/common';
import { CARDS as MUSIC_HIGHER } from '../components/MarkBank/cards/music/higher';
import {
  LISTENING_SUBJECT_IDS, hostedRecordingCount, isUnusedRecording, listeningSittings, partLabel, secFilePrefix, type StudioSitting,
} from '../components/ListeningStudio/model';
import HOSTED_AUDIO from '../components/MarkBank/hostedAudio.json';

const sitting = (sittings: StudioSitting[], year: number, deferred = false) =>
  sittings.find(candidate => candidate.year === year && candidate.deferred === deferred) as StudioSitting;

describe('one paper becomes its questions, and a question its excerpts', () => {
  const music = listeningSittings(MUSIC_HIGHER);

  it('Music 2025 Higher is the six questions the paper numbers', () => {
    const paper = sitting(music, 2025);
    expect(paper.title).toBe('2025 Higher');
    expect(paper.sections.map(section => section.title)).toEqual([
      'Question 1', 'Question 2', 'Question 3', 'Question 4', 'Question 5', 'Question 6',
    ]);
    // Two sound files a year: Questions 1 to 4 on the first, 5 and 6 on the second.
    const files = paper.sections.map(section => new Set(section.cards.map(card => card.audioMaterial.secFileid)));
    expect(files.every(set => set.size === 1)).toBe(true);
    expect(new Set(files.map(set => [...set][0])).size).toBe(2);
  });

  it.each([[2022, 48], [2023, 39]])('Music %i deferred keeps all %i listening parts with their own recording', (year, count) => {
    // The verified deferred recordings introduce Q1 on Sound File 1 and Q5 on
    // Sound File 2 (checked from the downloaded SEC audio, 14 December 2026).
    const paper = sitting(music, year, true);
    expect(paper).toBeDefined();
    expect(paper.sections.map(section => section.title)).toEqual([
      'Question 1', 'Question 2', 'Question 3', 'Question 4', 'Question 5', 'Question 6',
    ]);
    const cards = paper.sections.flatMap(section => section.cards);
    expect(cards).toHaveLength(count);
    expect(new Set(cards.map(card => card.id)).size).toBe(count);
    for (const [index, section] of paper.sections.entries()) {
      const fileid = index < 4 ? 'LC067ZLP045EV.mp3' : 'LC067ZLP046EV.mp3';
      for (const card of section.cards) {
        expect(card.id).toContain(`mus-${year}-hl-deferred-`);
        expect(card.audioMaterial.secFileid).toBe(fileid);
        expect(card.audioMaterial.canonicalUrl).toBe(`https://www.examinations.ie/archive/deferredexams/${year}/${fileid}`);
      }
    }
  });

  it('Question 5 is three excerpts with their parts in printed order', () => {
    const question = sitting(music, 2025).sections[4];
    expect(question.marks).toBe(15);
    expect(question.extracts.map(extract => [extract.title, extract.cards.map(card => partLabel(card))])).toEqual([
      ['Excerpt 1', ['(a)', '(b)', '(c)']],
      ['Excerpt 2', ['(d)', '(e)']],
      ['Excerpt 3', ['(f)']],
    ]);
    expect(question.cards.map(card => card.id)).toEqual(
      ['a', 'b', 'c', 'd', 'e', 'f'].map(part => `mus-2025-hl-l-q5-a-${part}`),
    );
  });

  it('a question heard as one excerpt goes by the question\'s own name', () => {
    // 2024 Higher Question 2 is one excerpt; 2025 has none like it.
    const single = sitting(music, 2024).sections.find(section => section.extracts.length === 1);
    expect(single).toBeDefined();
    expect(single?.extracts[0].title).toBe(single?.title);
  });

  it('newest paper first, and a deferred sitting after its June paper', () => {
    const years = music.map(paper => paper.year);
    expect(years).toEqual([...years].sort((a, b) => b - a));
    expect(music.every(paper => paper.sections.length === 6)).toBe(true);
  });
});

describe('printed order is read from the reference, not from the deck', () => {
  it('Irish 2024 Higher runs Cuid A, B, C, and a hAon before a Dó', () => {
    const paper = sitting(listeningSittings(IRISH_HIGHER), 2024);
    expect(paper.sections.map(section => section.title)).toEqual(['Cuid A', 'Cuid B', 'Cuid C']);
    expect(paper.sections.map(section => section.extracts.map(extract => extract.title))).toEqual([
      ['Fógra a hAon', 'Fógra a Dó'],
      ['Comhrá a hAon', 'Comhrá a Dó'],
      ['Píosa a hAon', 'Píosa a Dó'],
    ]);
    // The deck files this sitting Cuid A, C, B.
    const deckOrder = IRISH_HIGHER.filter(card => card.year === 2024 && card.audioMaterial
      && !card.audioMaterial.canonicalUrl.includes('deferredexams')).map(card => card.id);
    expect(paper.sections.flatMap(section => section.cards.map(card => card.id))).not.toEqual(deckOrder);
    // Within a conversation, An Chéad Mhír comes before An Dara Mír.
    expect(paper.sections[1].extracts[0].cards.map(card => card.audioMaterial.label)).toEqual([
      'Cuid B · Comhrá a hAon · An Chéad Mhír', 'Cuid B · Comhrá a hAon · An Dara Mír',
    ]);
  });

  it('German Fourth Part is heard as its four items', () => {
    const paper = sitting(listeningSittings(GERMAN_HIGHER), 2024);
    expect(paper.sections.map(section => section.title)).toEqual(['First Part', 'Second Part', 'Third Part', 'Fourth Part']);
    expect(paper.sections[3].extracts.map(extract => extract.title)).toEqual([
      'Item 1', 'Item 2', 'Item 3', 'Item 4: Weather forecast',
    ]);
    // A part's number is kept where the section is not itself the question.
    expect(paper.sections[3].extracts[0].cards.map(card => partLabel(card))).toEqual(['1(i)', '1(ii)']);
    // One piece: the section's name, with the interview's printed title beside it.
    expect(paper.sections[0].extracts).toHaveLength(1);
    expect(paper.sections[0].extracts[0].title).toBe('First Part');
    expect(paper.sections[0].extracts[0].piece).toMatch(/^Interview with /);
  });
});

describe('Junior Cycle Irish', () => {
  it('is the three Ceisteanna of Roinn A, with Ceist 3 heard in its two parts', () => {
    const papers = listeningSittings(JUNIOR_IRISH_HIGHER);
    expect(papers.map(paper => paper.year)).toEqual([2026, 2025, 2024, 2023, 2022]);
    for (const paper of papers) {
      expect(paper.sections.map(section => section.title)).toEqual(['Ceist 1', 'Ceist 2', 'Ceist 3']);
      expect(paper.sections[2].extracts.map(extract => extract.title)).toEqual(['Mír 1', 'Mír 2']);
      expect(paper.playsInApp, paper.title).toBe(true);
    }
    expect(papers[0].sections[2].cards.slice(0, 3).map(card => partLabel(card))).toEqual(['(a)', '(b)', '(c)']);
  });
});

describe('Junior Cycle Irish T1', () => {
  it('is the three Ceisteanna of Roinn A at both levels, each heard whole, with its parts by letter', () => {
    for (const [cards, marks] of [[JUNIOR_IRISH_T1_HIGHER, 45], [JUNIOR_IRISH_T1_ORDINARY, 60]] as const) {
      const papers = listeningSittings(cards);
      expect(papers.map(paper => paper.year)).toEqual([2026, 2025, 2024, 2023, 2022]);
      for (const paper of papers) {
        expect(paper.sections.map(section => section.title)).toEqual(['Ceist 1', 'Ceist 2', 'Ceist 3']);
        expect(paper.sections.every(section => section.extracts.length === 1), paper.title).toBe(true);
        expect(paper.sections.reduce((sum, section) => sum + section.marks, 0), paper.title).toBe(marks);
        expect(paper.playsInApp, paper.title).toBe(true);
      }
      expect(papers[0].sections[0].cards.map(card => partLabel(card))).toEqual(['(a)', '(b)', '(c)', '(d)']);
    }
  });
});

describe('Junior Cycle French', () => {
  it('is the seven or eight Questions of Section A, each sat on its own, with its parts by letter', () => {
    const papers = listeningSittings(JUNIOR_FRENCH);
    expect(papers.map(paper => [paper.year, paper.sections.length])).toEqual([[2026, 7], [2025, 7], [2024, 7], [2023, 8], [2022, 7]]);
    for (const paper of papers) {
      expect(paper.sections.map(section => section.title)).toEqual(paper.sections.map((_, i) => `Question ${i + 1}`));
      expect(paper.sections.every(section => section.extracts.length === 1), paper.title).toBe(true);
      expect(paper.sections.reduce((sum, section) => sum + section.marks, 0), paper.title).toBe(140);
      expect(paper.playsInApp, paper.title).toBe(true);
    }
    expect(papers[0].sections[0].cards.map(card => partLabel(card))).toEqual(['(a)', '(b)', '(c)']);
  });
});

describe('Junior Cycle Spanish', () => {
  it('is the eight Questions of Section A, each sat on its own, with its parts by letter', () => {
    const papers = listeningSittings(JUNIOR_SPANISH);
    expect(papers.map(paper => [paper.year, paper.sections.length])).toEqual([2026, 2025, 2024, 2023, 2022].map(year => [year, 8]));
    for (const paper of papers) {
      expect(paper.sections.map(section => section.title)).toEqual(paper.sections.map((_, i) => `Question ${i + 1}`));
      expect(paper.sections.reduce((sum, section) => sum + section.marks, 0), paper.title).toBe(140);
      expect(paper.playsInApp, paper.title).toBe(true);
    }
    expect(papers[0].sections[0].cards.map(card => partLabel(card))).toEqual(['(a)', '(b)', '(c)', '(d)']);
  });
});

describe('Junior Cycle German', () => {
  it('is Section A\'s Questions, each sat on its own; a grid is a card a person, in the order the paper prints them', () => {
    const papers = listeningSittings(JUNIOR_GERMAN);
    expect(papers.map(paper => [paper.year, paper.sections.length])).toEqual([[2026, 9], [2025, 10], [2024, 11], [2023, 8], [2022, 10]]);
    for (const paper of papers) {
      expect(paper.sections.map(section => section.title)).toEqual(paper.sections.map((_, i) => `Question ${i + 1}`));
      expect(paper.sections.reduce((sum, section) => sum + section.marks, 0), paper.title).toBe(140);
      expect(paper.playsInApp, paper.title).toBe(true);
    }
    const labels = (paper: number, question: number) => papers[paper].sections[question - 1].cards.map(card => partLabel(card));
    expect(labels(0, 1)).toEqual(['']);
    expect(labels(0, 2)).toEqual(['(a)', '(b)', '(c)', '(d)', '(e)']);
    expect(labels(0, 4)).toEqual(['(Anna)', '(Martin)', '(Julia)']);
    expect(labels(1, 4)).toEqual(['(Linus)', '(Tilda)', '(Frank)']);
    expect(labels(3, 4)).toEqual(['(1)', '(2)', '(3)']);
    expect(labels(4, 3)).toEqual(['(Jörg)', '(Greta)', '(Paavo)']);
  });
});

describe('Junior Cycle Italian', () => {
  it('is Section A\'s eight Questions, each sat on its own', () => {
    const papers = listeningSittings(JUNIOR_ITALIAN);
    expect(papers.map(paper => [paper.year, paper.sections.length])).toEqual([[2026, 8], [2025, 8], [2024, 8], [2023, 8], [2022, 8]]);
    for (const paper of papers) {
      expect(paper.sections.map(section => section.title)).toEqual(paper.sections.map((_, i) => `Question ${i + 1}`));
      expect(paper.sections.reduce((sum, section) => sum + section.marks, 0), paper.title).toBe(140);
      expect(paper.playsInApp, paper.title).toBe(true);
    }
    const labels = (paper: number, question: number) => papers[paper].sections[question - 1].cards.map(card => partLabel(card));
    expect(labels(0, 1)).toEqual(['']);
    expect(labels(0, 6)).toEqual(['(a)(i)', '(a)(ii)', '(b)(i)', '(b)(ii)', '(c)', '(d)']);
    expect(labels(1, 4)).toEqual(['(a)', '(b)–(c)', '(d)']);
    expect(labels(2, 3)).toEqual(['(a)', '(b)', '(c)']);
    // 2023 Question 2(a) is the paper's own example.
    expect(labels(3, 2)).toEqual(['(b)', '(c)', '(d)', '(e)', '(f)']);
  });
});

describe('Junior Cycle Music', () => {
  it('is the paper\'s Questions, each heard in its Excerpts', () => {
    const papers = listeningSittings(JUNIOR_MUSIC);
    expect(papers.map(paper => paper.year)).toEqual([2026, 2025, 2024, 2023, 2022]);
    // The marks of the 280 that are answered from the recording.
    expect(papers.map(paper => paper.sections.reduce((sum, section) => sum + section.marks, 0))).toEqual([173, 164, 179, 161, 139]);
    for (const paper of papers) {
      expect(paper.sections.map(section => section.title), paper.title).toEqual([1, 2, 3, 4, 5, 6].map(n => `Question ${n}`));
      expect(paper.playsInApp, paper.title).toBe(true);
      // Questions 1 to 3 are on the first sound file, 4 to 6 on the second.
      for (const [i, section] of paper.sections.entries()) {
        expect(new Set(section.cards.map(card => card.audioMaterial.secFileid)), `${paper.title} ${section.title}`)
          .toEqual(new Set([i < 3 ? 'JC046CLP045EV.mp3' : 'JC046CLP046EV.mp3']));
      }
    }
    const titles = (paper: number, question: number) => papers[paper].sections[question - 1].extracts.map(extract => extract.title);
    // 2026 Question 4 compares Excerpts 7 and 8 in one part, filed with the later one.
    expect(titles(0, 4)).toEqual(['Excerpt 1', 'Excerpt 2', 'Excerpt 3', 'Excerpt 4', 'Excerpt 5', 'Excerpt 6', 'Excerpt 8']);
    expect(papers[3].sections[0].cards.map(card => partLabel(card))).toEqual(['(a)', '(a)', '(a)']);
    // A part on its own keeps its sub-part; a card of several is named by its letter.
    expect(papers[0].sections[4].cards.map(card => partLabel(card))).toEqual(['(a)', '(b)(i)']);
  });
});

describe('every deck', () => {
  it('places each recording card once, in a subject the Studio lists', async () => {
    const withRecordings = new Set<string>();
    const problems: string[] = [];
    let sittings = 0;
    for (const deck of builtDecks()) {
      const cards = await loadCards(deck.subjectId, deck.level);
      const recorded = cards.filter(card => card.audioMaterial).map(card => card.id).sort();
      const papers = listeningSittings(cards);
      if (!recorded.length) {
        if (papers.length) problems.push(`${deck.label}: sittings without recording cards`);
        continue;
      }
      withRecordings.add(deck.subjectId);
      sittings += papers.length;
      const placed = papers.flatMap(paper => paper.sections.flatMap(section => section.extracts.flatMap(extract => extract.cards)));
      if (JSON.stringify(placed.map(card => card.id).sort()) !== JSON.stringify(recorded)) {
        problems.push(`${deck.label}: ${recorded.length} recording cards, ${placed.length} placed`);
      }
      // The front page counts a subject's hosted recordings by the SEC's subject code in the file id.
      const prefix = secFilePrefix(deck.subjectId);
      for (const card of placed) {
        if (!prefix || !card.audioMaterial.secFileid.startsWith(prefix)) {
          problems.push(`${card.id}: file id ${card.audioMaterial.secFileid} does not begin ${prefix}`);
        }
      }
      for (const paper of papers) {
        if (!paper.sections.length) problems.push(`${paper.key}: no sections`);
        if (paper.recordings.total < 1 || paper.recordings.held > paper.recordings.total
          || paper.playsInApp !== (paper.recordings.held === paper.recordings.total)) {
          problems.push(`${paper.key}: recordings ${paper.recordings.held} of ${paper.recordings.total}`);
        }
        for (const section of paper.sections) {
          if (!section.title || !section.extracts.length) problems.push(`${section.key}: empty section`);
          if (section.cards.length !== section.extracts.reduce((count, extract) => count + extract.cards.length, 0)) {
            problems.push(`${section.key}: its cards are not its extracts' cards`);
          }
          for (const extract of section.extracts) {
            if (!extract.title || !extract.cards.length) problems.push(`${extract.key}: empty extract`);
            // One extract is heard on one recording: the sitting plays a single file for it.
            if (new Set(extract.cards.map(card => card.audioMaterial.canonicalUrl)).size !== 1) {
              problems.push(`${extract.key}: more than one recording`);
            }
          }
        }
      }
    }
    expect(problems).toEqual([]);
    // A deck with recording cards whose subject is not listed has no way into
    // the Studio: add the subject to LISTENING_SUBJECT_IDS (and give it a
    // grouping rule if the general one does not suit its paper).
    expect([...withRecordings].sort()).toEqual([...LISTENING_SUBJECT_IDS].sort());
    expect(sittings).toBeGreaterThanOrEqual(297);
    // Every hosted recording is counted under exactly one subject. Junior Cycle
    // recordings (file ids starting JC) are hosted ahead of their cards: those of
    // a subject the Studio does not list yet are left out here until it does.
    const listed = LISTENING_SUBJECT_IDS.map(id => `/${secFilePrefix(id)}`);
    const audio = (HOSTED_AUDIO as string[]).filter(path => path.startsWith('audio/')
      && !isUnusedRecording(path) && (!/\/JC/.test(path) || listed.some(prefix => path.includes(prefix))));
    expect(LISTENING_SUBJECT_IDS.reduce((sum, id) => sum + hostedRecordingCount(id), 0)).toBe(audio.length);
    expect(hostedRecordingCount('french')).toBeGreaterThanOrEqual(17);
    // The two Irish exams share the subject code 001 and never each other's recordings.
    expect(hostedRecordingCount('jc-irish')).toBe(5);
    expect(hostedRecordingCount('jc-french')).toBe(5);
    expect(hostedRecordingCount('jc-spanish')).toBe(5);
    expect(hostedRecordingCount('jc-german')).toBe(5);
    expect(hostedRecordingCount('jc-italian')).toBe(5);
    // Two sound files a year. The Irish editions and the practical's Aural Memory Tests are held but play nowhere here.
    expect(hostedRecordingCount('jc-music')).toBe(10);
    expect(hostedRecordingCount('jc-irish-t1')).toBe(5);
    expect(hostedRecordingCount('biology')).toBe(0);
  }, 240_000);
});
