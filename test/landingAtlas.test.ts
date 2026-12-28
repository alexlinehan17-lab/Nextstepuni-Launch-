/** The landing page opens the real Topic Atlas on named topics. A topic that has been renamed or emptied would greet visitors
 *  with nothing to read, so each one has to hold printed questions. */
import { beforeAll, describe, expect, it } from 'vitest';
import { loadAtlasModel } from '@/components/PaperTrail/atlasModel';
import { siblingsFor, topicsForSubject } from '@/components/PaperTrail/topics';
import { ATLAS_TOPICS_LIVE, isAtlasDemoTopic } from '@/components/landing/glass/AtlasGlass';
import { ATLAS_GLIMPSE_TOPIC } from '@/components/landing/glass/Glimpse';

describe('landing page: Topic Atlas', () => {
  beforeAll(() => loadAtlasModel('biology'));

  it.each([...ATLAS_TOPICS_LIVE.map(topic => topic.id), ATLAS_GLIMPSE_TOPIC])('%s holds printed questions', id => {
    expect(isAtlasDemoTopic(id)).toBe(true);
    expect(topicsForSubject('biology').map(topic => topic.subtopicId)).toContain(id);
    expect(siblingsFor('biology', id).length).toBeGreaterThanOrEqual(10);
  });

  it.each([
    'biology-higher-new-course-31-ecology-ecosystems-and-biodiversity',
    'biology-higher-new-course-14-information-of-life-genetic-inheritance',
    'biology-higher-new-course-12-dna-rna-and-the-genetic-code',
    'biology-higher-new-course-21-enzymes',
    'biology-higher-new-course-12-chemicals-of-life-biomolecules',
  ])('keeps the original question set for the old demo link %s', id => {
    expect(isAtlasDemoTopic(id)).toBe(true);
    expect(siblingsFor('biology', id).length).toBeGreaterThan(0);
  });

  it('leaves unknown modes, empty selections and other subjects on the topic map', () => {
    for (const id of ['no-such-topic', 'jc-science-0-1', 'constructor', 'biology-ordinary-new-course-12-transfer-molecules']) {
      expect(isAtlasDemoTopic(id)).toBe(false);
    }
  });

  it('offers each topic once', () => {
    expect(new Set(ATLAS_TOPICS_LIVE.map(topic => topic.id)).size).toBe(ATLAS_TOPICS_LIVE.length);
  });
});
