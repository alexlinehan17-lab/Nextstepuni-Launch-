/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Topic Vault deep links — build a shareable URL + restore from the boot
 * snapshot. Pure logic (no history/popstate), so it's fully unit-testable; the
 * boot-param source is mocked. Validation runs against the REAL committed tags.
 */
import { describe, it, expect, beforeEach, vi } from 'vitest';

import { askRecord, loadAtlasModel } from '../components/PaperTrail/atlasModel';

let bootParams: Record<string, string> = {};
vi.mock('@/utils/bootParams', () => ({ getBootParam: (k: string) => bootParams[k] ?? null }));

import {
  buildVaultLink,
  topicForVaultFocus,
  hasInitialVaultTopic,
  consumeInitialVaultLocation,
  __resetVaultDeepLinkForTest,
  initialVaultFocus,
  prioritiseVaultFocus,
} from '@/components/PaperTrail/vaultDeepLink';
import { taggedSubjects, topicsForSubject } from '@/components/PaperTrail/topics';

const sid = taggedSubjects()[0];
const tid = topicsForSubject(sid)[0].subtopicId;

beforeEach(() => {
  bootParams = {};
  __resetVaultDeepLinkForTest();
});

describe('vault deep link', () => {
  it('accepts a retired subject heading at boot before lazy question data arrives', () => {
    const topic = 'biology-higher-new-course-11-viruses-classification-and-the-domains-of-life';
    bootParams = { subject: 'biology', topic };
    expect(hasInitialVaultTopic()).toBe(true);
    expect(consumeInitialVaultLocation()).toEqual({ subjectId: 'biology', subtopicId: topic });
  });

  it('distinguishes June and deferred questions with the same year, level and number', () => {
    const june = { year:2023, level:'common', n:'1', fileid:'LC462CLP000EV.pdf' };
    const deferred = { ...june, fileid:'LC462CLP000EV-deferred.pdf' };
    bootParams = { year:'2023', level:'common', q:'1', fileid:deferred.fileid };
    expect(initialVaultFocus()).toEqual(deferred);
    expect(prioritiseVaultFocus([june,deferred],initialVaultFocus())).toEqual([deferred,june]);
    expect(prioritiseVaultFocus([june,deferred],{year:2023,level:'common',n:'1'})).toEqual([june,deferred]);
    expect(prioritiseVaultFocus([june,deferred],{...deferred,fileid:'missing.pdf'})).toEqual([june,deferred]);
  });

  it('builds a shareable URL carrying the app nav params + subject/topic', () => {
    const url = buildVaultLink(sid, tid, 'https://app.example', '/');
    const u = new URL(url);
    expect(u.searchParams.get('view')).toBe('innovation-zone');
    expect(u.searchParams.get('tool')).toBe('paper-trail');
    expect(u.searchParams.get('subject')).toBe(sid);
    expect(u.searchParams.get('topic')).toBe(tid);
  });

  it('build → parse round-trips a real (subject, topic)', () => {
    const url = buildVaultLink(sid, tid, 'https://app.example', '/');
    const q = new URL(url).searchParams;
    bootParams = { subject: q.get('subject')!, topic: q.get('topic')! };
    expect(hasInitialVaultTopic()).toBe(true);
    expect(consumeInitialVaultLocation()).toEqual({ subjectId: sid, subtopicId: tid });
  });

  it('consumes the location only once per load', () => {
    bootParams = { subject: sid, topic: tid };
    expect(consumeInitialVaultLocation()).toEqual({ subjectId: sid, subtopicId: tid });
    expect(consumeInitialVaultLocation()).toBeNull(); // second read is null
  });

  it('rejects an unknown subject or a topic that is not on the subject', () => {
    bootParams = { subject: 'not-a-subject', topic: tid };
    expect(hasInitialVaultTopic()).toBe(false);
    bootParams = { subject: sid, topic: 'not-a-real-topic' };
    expect(hasInitialVaultTopic()).toBe(false);
    expect(consumeInitialVaultLocation()).toBeNull();
  });

  it('with no params, restores nothing (normal vault home)', () => {
    expect(hasInitialVaultTopic()).toBe(false);
    expect(consumeInitialVaultLocation()).toBeNull();
  });
});

it('follows a corrected filing without rewriting a topic-only link or guessing the booklet', async () => {
  await loadAtlasModel('link-modules');
  const focus = askRecord('lcvp-2025-cl-a6i')!;
  const old = 'link-modules-common-2-local-voluntarycommunity-enterprises';
  const current = 'link-modules-common-2-enterprise-skills';
  expect(topicForVaultFocus('link-modules', old, focus)).toBe(current);
  expect(topicForVaultFocus('link-modules', current, focus)).toBe(current);
  // A different part of this question remains under the requested heading.
  expect(topicForVaultFocus('link-modules', current, askRecord('lcvp-2016-cl-c1c'))).toBe(current);
  expect(topicForVaultFocus('link-modules', old, null)).toBe(old);
  expect(topicForVaultFocus('link-modules', old, { ...focus, n: 'missing' })).toBe(old);
});
