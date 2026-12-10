/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { act, renderHook } from '@testing-library/react';
import { beforeEach, describe, expect, test, vi } from 'vitest';
import { DEMO_STUDENT_UID } from '@/data/devStudent';
import { studyTopicSelection } from '@/services/studyTopicHistory';
import { resolveCurriculumSpecification } from '@/curriculumRegistry';
import { MIN_RECORDABLE_SESSION_SECONDS, useStudySession } from '@/hooks/useStudySession';

const mocks = vi.hoisted(() => ({
  studySessions: [],
  updateDemoProgress: vi.fn(),
}));

vi.mock('@/contexts/ProgressContext', () => ({ useOptionalProgress: () => null,
  useProgress: () => ({
    studySessions: mocks.studySessions,
    progressLoaded: true,
    updateDemoProgress: mocks.updateDemoProgress,
  }),
}));

describe('useStudySession', () => {
  beforeEach(() => {
    vi.useRealTimers();
    mocks.updateDemoProgress.mockReset();
    // A running session is kept in this tab's storage across reloads; start
    // every test from a clean tab.
    window.sessionStorage.clear();
  });

  test('cancels an unfinished session without recording it or awarding points', () => {
    const { result } = renderHook(() => useStudySession(DEMO_STUDENT_UID, {}, []));

    act(() => {
      result.current.startSession('Mathematics', 'revision', 25);
    });
    expect(result.current.phase).toBe('active');

    act(() => {
      result.current.cancelSession();
    });

    expect(result.current.phase).toBe('idle');
    expect(result.current.elapsedSeconds).toBe(0);
    expect(result.current.todaySessions).toEqual([]);
    expect(mocks.updateDemoProgress).not.toHaveBeenCalled();
  });

  test('cannot end or save an accidental session before five real minutes', async () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useStudySession(DEMO_STUDENT_UID, {}, []));

    act(() => {
      result.current.startSession('Mathematics', 'revision', 25);
      vi.advanceTimersByTime((MIN_RECORDABLE_SESSION_SECONDS - 1) * 1000);
    });

    expect(result.current.canRecordSession).toBe(false);
    act(() => {
      expect(result.current.endSession()).toBe(false);
    });
    expect(result.current.phase).toBe('active');

    let saved = true;
    await act(async () => {
      saved = await result.current.saveSession(10);
    });
    expect(saved).toBe(false);
    expect(result.current.todaySessions).toEqual([]);
    expect(mocks.updateDemoProgress).not.toHaveBeenCalled();
  });

  test('allows an early end once five real minutes have elapsed', () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useStudySession(DEMO_STUDENT_UID, {}, []));

    act(() => {
      result.current.startSession('Mathematics', 'revision', 25);
      vi.advanceTimersByTime(MIN_RECORDABLE_SESSION_SECONDS * 1000);
    });

    expect(result.current.canRecordSession).toBe(true);
    act(() => {
      expect(result.current.endSession()).toBe(true);
    });
    expect(result.current.phase).toBe('complete');
  });

  test('break time never counts as study and resuming retains the same session', () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useStudySession(DEMO_STUDENT_UID, {}, []));
    act(() => { result.current.startSession('Irish', 'revision', 25); });
    act(() => { vi.advanceTimersByTime(120_000); });
    act(() => { result.current.pauseSession(); });
    expect(result.current.elapsedSeconds).toBe(120);
    act(() => { vi.advanceTimersByTime(600_000); });
    expect(result.current.phase).toBe('paused');
    expect(result.current.elapsedSeconds).toBe(120);
    expect(result.current.canRecordSession).toBe(false);
    expect(mocks.updateDemoProgress).not.toHaveBeenCalled();
    act(() => { result.current.resumeSession(); });
    act(() => { vi.advanceTimersByTime(180_000); });
    expect(result.current.subject).toBe('Irish');
    expect(result.current.elapsedSeconds).toBe(300);
    expect(result.current.canRecordSession).toBe(true);
  });
  test('persists stable topic IDs and an exact editable split, rejecting invalid writes', async () => {
    vi.useFakeTimers();
    const spec = resolveCurriculumSpecification('Mathematics', 2027)!;
    const ids = spec.groups.slice(0, 3).map(group => group.id);
    const selection = studyTopicSelection('Mathematics', ids, '2027-06-02', 'Higher')!;
    const { result } = renderHook(() => useStudySession(DEMO_STUDENT_UID, {}, []));
    act(() => { result.current.startSession('Mathematics', 'revision', 30, selection); });
    act(() => { vi.advanceTimersByTime(1_800_000); });
    await act(async () => {
      await expect(result.current.saveSession(0, undefined, undefined, ids.map(topicId => ({ topicId, seconds: 1800 })))).rejects.toThrow('Topic time');
    });
    expect(mocks.updateDemoProgress).not.toHaveBeenCalled();
    const allocation = ids.map((topicId, index) => ({ topicId, seconds: [300, 600, 900][index] }));
    await act(async () => { await result.current.saveSession(0, undefined, undefined, allocation); });
    expect(result.current.todaySessions[0]).toMatchObject({ actualSeconds: 1800, subjectId: spec.subjectId, specificationId: spec.id, topicAllocations: allocation });
    const persisted = mocks.updateDemoProgress.mock.calls[0][0]({ studySessions: [], pointsData: {} });
    expect(persisted.studySessions[0].topicAllocations).toEqual(allocation);
  });

});
