/** The landing page opens the real Topic Atlas on named topics. A topic that has been renamed or emptied would greet visitors
 *  with nothing to read, so each one has to hold printed questions. */
import { beforeAll, describe, expect, it } from 'vitest';
import { loadAtlasModel } from '@/components/PaperTrail/atlasModel';
import { siblingsFor, topicsForSubject } from '@/components/PaperTrail/topics';
import { ATLAS_TOPICS_LIVE } from '@/components/landing/glass/AtlasGlass';
import { ATLAS_GLIMPSE_TOPIC } from '@/components/landing/glass/Glimpse';

describe('landing page: Topic Atlas', () => {
  beforeAll(() => loadAtlasModel('biology'));

  it.each([...ATLAS_TOPICS_LIVE.map(topic => topic.id), ATLAS_GLIMPSE_TOPIC])('%s holds printed questions', id => {
    expect(topicsForSubject('biology').map(topic => topic.subtopicId)).toContain(id);
    expect(siblingsFor('biology', id).length).toBeGreaterThanOrEqual(10);
  });

  it('offers each topic once', () => {
    expect(new Set(ATLAS_TOPICS_LIVE.map(topic => topic.id)).size).toBe(ATLAS_TOPICS_LIVE.length);
  });
});
