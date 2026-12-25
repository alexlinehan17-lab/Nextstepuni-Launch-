import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { type SessionScreenProps } from '../components/MarkBank/SessionScreen';
import StudioSitting from '../components/ListeningStudio/StudioSitting';
import { listeningSittings } from '../components/ListeningStudio/model';
import { CARDS as MUSIC } from '../components/MarkBank/cards/music/higher';
import type { SecQuestionCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
beforeEach(() => {
  vi.spyOn(HTMLMediaElement.prototype, 'load').mockImplementation(() => {});
  vi.spyOn(HTMLMediaElement.prototype, 'pause').mockImplementation(() => {});
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

// Synthetic runtime fixture; no examination wording or award is asserted.
const plain: SecQuestionCard = {
  id: 'media-fixture', source: 'sec', kind: 'question', subjectId: 'japanese', year: 2026,
  level: 'higher', section: 'A', paperFileid: null, topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture',
  questionRef: 'Synthetic task', questionText: 'Synthetic recording-dependent prompt.', schemeCitation: 'Test fixture',
  totalMarks: 2, tariffModel: { kind: 'fixed' }, rows: [{ id: 'answer', kind: 'point', verbatim: 'Synthetic answer', marks: 2 }],
  qa: { gates: [], humanReviewedBy: 'fixture', humanReviewedAt: '2026-12-01' },
};
const audio = { kind: 'source-audio' as const, label: 'Recording', title: 'Test recording',
  playbackUrl: 'https://example.test/first.mp3', canonicalUrl: 'https://example.test/first.mp3',
  secFileid: 'first.mp3', attribution: 'Test fixture', presentationNote: 'Test fixture' };
const video = { ...audio, kind: 'source-video' as const, playbackUrl: 'https://example.test/first.mp4',
  canonicalUrl: 'https://example.test/first.mp4', secFileid: 'first.mp4' };
const mount = (cards: SecQuestionCard[], extra: Partial<SessionScreenProps> = {}) => {
  const onGrade = vi.fn(), onFinish = vi.fn();
  render(<SessionScreen cards={cards} subjectLabel="Fixture" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()} {...extra} />);
  return { onGrade, onFinish };
};
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));

describe('required recording availability', () => {
  it.each(['audio', 'video'] as const)('never saves or requeues a pending or failed %s task', kind => {
    const card = { ...plain, ...(kind === 'audio' ? { audioMaterial: audio } : { videoMaterial: video }) };
    const { onGrade, onFinish } = mount([card]);
    reveal();
    fireEvent.click(screen.getByRole('button', { name: /Synthetic answer/ }));
    expect(screen.queryByRole('button', { name: 'Got it' })).not.toBeInTheDocument();
    fireEvent.error(document.querySelector(kind)!);
    expect(screen.getByText(/required recording is unavailable/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Missed it' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Skip question' }));
    expect(onGrade).not.toHaveBeenCalled();
    expect(onFinish).toHaveBeenCalledExactlyOnceWith([]);
  });

  it.each(['audio', 'video'] as const)('says from the start that an SEC %s with no copy in the app is unavailable', kind => {
    const sec = `https://www.examinations.ie/archive/exampapers/2099/LC067ZLP999EV.${kind === 'audio' ? 'mp3' : 'mp4'}`;
    const source = { playbackUrl: sec, canonicalUrl: sec };
    const { onGrade } = mount([{ ...plain, ...(kind === 'audio' ? { audioMaterial: { ...audio, ...source } } : { videoMaterial: { ...video, ...source } }) }]);
    expect(document.querySelector(kind)).toBeNull();
    expect(screen.getByText(/required recording is unavailable/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Retry/ })).not.toBeInTheDocument();
    reveal();
    expect(screen.queryByRole('button', { name: 'Got it' })).not.toBeInTheDocument();
    expect(onGrade).not.toHaveBeenCalled();
  });

  it.each(['audio', 'video'] as const)('allows a recovered %s source to be assessed and blocks a later failure', kind => {
    const { onGrade } = mount([{ ...plain, ...(kind === 'audio' ? { audioMaterial: audio } : { videoMaterial: video }) }]);
    const media = document.querySelector(kind)!;
    fireEvent.canPlay(media);
    reveal();
    expect(screen.getByRole('button', { name: 'Missed it' })).toBeEnabled();
    fireEvent.error(media);
    expect(screen.queryByRole('button', { name: 'Missed it' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: kind === 'audio' ? 'Retry recording' : 'Retry video' }));
    expect(HTMLMediaElement.prototype.load).toHaveBeenCalledOnce();
    fireEvent.loadStart(media);
    expect(screen.queryByRole('button', { name: 'Missed it' })).not.toBeInTheDocument();
    fireEvent.canPlay(media);
    fireEvent.click(screen.getByRole('button', { name: /Synthetic answer/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: plain.id, grade: 'got', marksClaimed: 2, marksAvailable: 2 });
  });

  it('does not carry readiness to another recording or a failed source to a printed task', () => {
    const second = { ...plain, id: 'second', audioMaterial: { ...audio,
      playbackUrl: 'https://example.test/second.mp3', canonicalUrl: 'https://example.test/second.mp3' } };
    const { onGrade } = mount([{ ...plain, audioMaterial: audio }, second, { ...plain, id: 'printed' }]);
    fireEvent.canPlay(document.querySelector('audio')!);
    reveal();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    reveal();
    expect(screen.queryByRole('button', { name: 'Got it' })).not.toBeInTheDocument();
    fireEvent.error(document.querySelector('audio')!);
    fireEvent.click(screen.getByRole('button', { name: 'Skip question' }));
    reveal();
    expect(screen.getByRole('button', { name: 'Got it' })).toBeEnabled();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade.mock.calls.map(([result]) => result.cardId)).toEqual([plain.id, 'printed']);
  });

  it.each(['primary', 'additional'])('lets an unpublished-recording %s source read guidance and skip without saving a response', location => {
    const onResponse = vi.fn();
    const source = { kind: 'source-question' as const, label: 'Recording', title: 'Test',
      pages: [1], recordingUnpublished: true, attribution: 'Test fixture', presentationNote: 'Test fixture' };
    const card = { ...plain, ...(location === 'primary' ? { sourceMaterial: source } : { additionalSourceMaterials: [source] }) };
    const { onGrade, onFinish } = mount([card], { studyReview: {
      banner: null, topicTitle: () => 'Fixture', requireAttempt: true, onResponse, onCue: vi.fn(),
    } });
    reveal();
    expect(screen.queryByRole('button', { name: 'See review summary' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Skip question' }));
    expect(onResponse).not.toHaveBeenCalled();
    expect(onGrade).not.toHaveBeenCalled();
    expect(onFinish).toHaveBeenCalledExactlyOnceWith([]);
  });

  it('protects Listening Studio save even after a student has written and marked an answer', () => {
    const paper = listeningSittings(MUSIC).find(sitting => sitting.year === 2025 && !sitting.deferred)!;
    const section = paper.sections[4];
    const onGrade = vi.fn();
    render(<StudioSitting subjectLabel="Music" sittingLabel={paper.title} section={section} onGrade={onGrade} onClose={vi.fn()} />);
    const media = document.querySelector('audio')!;
    fireEvent.canPlay(media);
    fireEvent.change(screen.getByRole('textbox', { name: 'Your answer to part (a)' }), { target: { value: 'Fixture response' } });
    fireEvent.click(screen.getByRole('button', { name: 'Next: Excerpt 2' }));
    fireEvent.click(screen.getByRole('button', { name: 'Next: Excerpt 3' }));
    fireEvent.click(screen.getByRole('button', { name: 'Mark my answers' }));
    fireEvent.click(screen.getByText('Sean-nós'));
    fireEvent.error(document.querySelector('audio')!);
    const blocked = screen.getByRole('button', { name: 'Recording needed before saving' });
    // The design system's button is never silently dead: it is marked unavailable and pressing it saves nothing.
    expect(blocked).toHaveAttribute('aria-disabled', 'true');
    fireEvent.click(blocked);
    expect(onGrade).not.toHaveBeenCalled();
    fireEvent.canPlay(document.querySelector('audio')!);
    fireEvent.click(screen.getByRole('button', { name: 'Save 1 of 15 to Mark Bank' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: 'mus-2025-hl-l-q5-a-a', grade: 'got', marksClaimed: 1, marksAvailable: 1 });
    expect(within(screen.getByRole('status')).getByText(/Saved to Mark Bank: 1 part/)).toBeInTheDocument();
  });
});
