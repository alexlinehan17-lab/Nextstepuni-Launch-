/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A subject's topic map: its topics under their headings, in the chosen order, at the chosen level. One reading of it
 * for the laptop's map and the phone's, and for the phone's sheet, which counts a choice before it is made.
 */
import { examTopicTaxonomyFor } from '../../data/examTopics/registry';
import { atlasHeadings, offeredAtLevel } from './atlasModel';
import { strandsFor, type SubjectTopic } from './topics';

export type TopicOrder = 'reference' | 'busiest' | 'frequent';
export const ORDER_WORD: Record<TopicOrder, string> = { reference: 'Course order', busiest: 'Most asked', frequent: 'Most recurrent' };

/** The levels a subject's topic headings can be filed under, in reading order. */
const LEVEL_KEYS = ['higher', 'ordinary', 'foundation', 'common'] as const;
export const LEVEL_WORD: Record<string, string> = { higher: 'Higher', ordinary: 'Ordinary', foundation: 'Foundation', common: 'Common' };

/** The default is the shared menu order. A student can still sort by usage. */
export const defaultOrder = (subjectId: string | null): TopicOrder => (subjectId && (atlasHeadings(subjectId) || examTopicTaxonomyFor(subjectId)) ? 'reference' : 'busiest');

export function topicMap(subjectId: string, topics: SubjectTopic[], level: string | null, order: TopicOrder) {
  const referenceIds = atlasHeadings(subjectId)?.map(t => t.id)
    ?? examTopicTaxonomyFor(subjectId)?.groups.flatMap(group => group.topicIds);
  const allStrands = strandsFor(subjectId, topics.map(t => t.subtopicId));
  // A level is chosen where the subject's topics are filed under level headings.
  const strandLevel = (name: string) => LEVEL_KEYS.find(key => name.startsWith(LEVEL_WORD[key] + ' Level')) ?? null;
  const levelOptions = LEVEL_KEYS.filter(key => allStrands.some(s => strandLevel(s.name) === key));
  const activeLevel: string | null = levelOptions.length > 1 ? (levelOptions.find(key => key === level) ?? levelOptions[0]) : null;
  const strands = activeLevel ? allStrands.filter(s => { const l = strandLevel(s.name); return !l || l === activeLevel; }) : allStrands;
  const topicById = new Map(topics.map(t => [t.subtopicId, t]));
  const orders: TopicOrder[] = [...(referenceIds ? ['reference'] as const : []), 'busiest', 'frequent'];
  const referenceOrder = new Map(referenceIds?.map((id, index) => [id, index]) ?? []);
  const orderedByStrand = strands
    .map(strand => {
      const strandTopics = strand.subtopicIds
        .filter(id => !activeLevel || offeredAtLevel(subjectId, id, activeLevel))
        .map(id => topicById.get(id))
        .filter((t): t is SubjectTopic => !!t);
      const ordered = [...strandTopics].sort((a, b) =>
        order === 'reference'
          ? (referenceOrder.get(a.subtopicId) ?? Number.MAX_SAFE_INTEGER) - (referenceOrder.get(b.subtopicId) ?? Number.MAX_SAFE_INTEGER)
          : order === 'busiest'
          ? b.count - a.count || b.years - a.years || a.label.localeCompare(b.label)
          : b.years - a.years || b.count - a.count || a.label.localeCompare(b.label));
      return { strand, ordered };
    })
    .filter(entry => entry.ordered.length > 0);
  return { levelOptions, activeLevel, orders, orderedByStrand };
}
