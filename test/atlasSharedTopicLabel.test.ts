import { beforeAll, describe, expect, it } from 'vitest';
import { atlasHeadingGroups, loadAtlasModel, modelHeadingGroups } from '../components/PaperTrail/atlasModel';
import { strandsFor, topicsForSubject } from '../components/PaperTrail/topics';

beforeAll(() => Promise.all(['japanese', 'link-modules'].map(loadAtlasModel)));

describe('shared topic lists and actual examination levels', () => {
  it('uses the same neutral Japanese heading in Atlas and both Mark Bank levels', () => {
    const topics = topicsForSubject('japanese').map(topic => topic.subtopicId);
    const groups = strandsFor('japanese', topics);
    expect(groups.map(group => group.name)).toEqual(['Topics']);
    expect(groups.flatMap(group => group.subtopicIds).sort()).toEqual([...topics].sort());
    for (const level of ['higher', 'ordinary']) {
      expect(modelHeadingGroups('japanese', level).map(group => group.label)).toEqual(['Topics']);
    }
    // Display labels never rewrite the canonical topic taxonomy or its identities.
    expect(atlasHeadingGroups('japanese')?.map(group => group.label)).toEqual(['Common Level']);
  });

  it('keeps Common Level for the actual Link Modules Common examination', () => {
    const topics = topicsForSubject('link-modules').map(topic => topic.subtopicId);
    expect(topics.length).toBeGreaterThan(0);
    expect(strandsFor('link-modules', topics).map(group => group.name)).toEqual(['Common Level']);
    expect(modelHeadingGroups('lcvp', 'common').map(group => group.label)).toEqual(['Common Level']);
  });
});
