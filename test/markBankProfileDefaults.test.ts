import { describe, expect, it } from 'vitest';

import { archiveCycle } from '../components/PaperTrail/atlasModel';
import { LCA_SUBJECTS } from '../components/subjectData';
import { markBankSubjectsForCycle } from '../components/MarkBank/deck';
import { profileDeckChoice } from '../components/MarkBank/MarkBank';

describe('Mark Bank profile defaults', () => {
  it('keeps the Foundation level selected in an Irish profile', () => {
    expect(profileDeckChoice([{ subjectName: 'Irish', level: 'Foundation' }]))
      .toEqual({ subjectId: 'irish', level: 'foundation' });
  });
  it('opens on the first supported subject and saved level in the student profile', () => {
    expect(profileDeckChoice([
      { subjectName: 'English', level: 'higher' },
      { subjectName: 'Chemistry', level: 'ordinary' },
    ])).toEqual({ subjectId: 'english', level: 'higher' });
  });

  it('understands common profile aliases and newly available decks', () => {
    expect(profileDeckChoice([{ subjectName: 'Maths', level: 'Higher' }]))
      .toEqual({ subjectId: 'maths', level: 'higher' });
    expect(profileDeckChoice([{ subjectName: 'English', level: 'Higher' }]))
      .toEqual({ subjectId: 'english', level: 'higher' });
  });
});

describe('Applied subjects in Mark Bank', () => {
  const subjects = markBankSubjectsForCycle('lca');
  const choose = (subjectName: string) => profileDeckChoice([{ subjectName, level: 'Ordinary' }], subjects);

  it('resolves every written course and keeps the established exams separate', () => {
    const written = LCA_SUBJECTS.filter(s => !s.noWrittenExam);
    expect(subjects.map(s => s.title).sort()).toEqual(written.map(s => s.name).sort());
    for (const course of written) {
      const current = choose(course.name);
      expect(current, course.name).toBeTruthy();
      expect(archiveCycle(current!.subjectId)).toBe(course.establishedSubject ? 'lc' : 'lca');
      if (!course.establishedSubject) expect(current!.level).toBe('common');
      for (const alias of course.aliases ?? []) expect(choose(alias), alias).toEqual(current);
    }
    expect(choose('French')).toEqual({ subjectId: 'lca-french', level: 'common' });
    expect(choose('Leaving Cert French')).toEqual({ subjectId: 'french', level: 'ordinary' });
    expect(choose('Leaving Cert Maths')).toEqual({ subjectId: 'maths', level: 'ordinary' });
    expect(choose('Science')).toBeNull();
  });
});
