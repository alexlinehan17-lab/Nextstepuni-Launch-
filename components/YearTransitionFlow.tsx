/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState } from 'react';
import { Sheet } from './ui/Sheet';
import { Button, TextButton } from './ui/Button';
import { ChoiceTile } from './ui/Choice';
import './year-transition.css';
import { type YearGroup } from './subjectData';
import { nextYearAction, yearGroupLabel } from '../utils/authUtils';

// ─── Year transition flow (Phase 8) ─────────────────────────────────────────
//
// Modal-based forward-progression UI. Three flavours:
//
//   1. Quiet bump (1st→2nd, 2nd→3rd, TY→5th, 5th→6th)
//      — single confirm modal, then `onConfirmBump(nextYearGroup)` fires
//        a Firestore write + brief "Welcome to X Year" toast (handled in
//        the parent). Curriculum stays the same.
//
//   2. JC→senior crossover (3rd → TY or 5th)
//      — picker modal with two chunky cards (TY vs 5th). Confirming either
//        fires `onConfirmJCtoSenior(targetYear)` which the parent uses to
//        archive JC data and open the re-onboarding flow (Subjects →
//        Grades → North Star).
//
//   3. Graduation (6th → graduated)
//      — confirm modal with tightened copy ("Have you ACTUALLY sat your
//        LC exams? Tap this only after the exams are completely
//        finished.") and the cancel button styled as the primary action
//        to bias away from accidental clicks.
//
// Confirmation flow is the only safety net — there's no undo. The
// pastJCData archive on the user doc is the manual rollback path for
// genuine mistakes (out of scope here).

interface YearTransitionFlowProps {
  isOpen: boolean;
  onClose: () => void;
  currentYearGroup: YearGroup | undefined;
  /** Quiet bump within a curriculum — parent writes the new yearGroup
   *  and shows a brief celebratory toast. */
  onConfirmBump: (next: YearGroup) => Promise<void>;
  /** JC → senior crossover — parent archives JC data + opens the
   *  TransitionToSenior re-onboarding flow. */
  onConfirmJCtoSenior: (target: 'TY' | '5th') => Promise<void>;
  /** 6th-year → graduated — parent writes yearGroup='graduated' and the
   *  Settings UI flips to the soft post-LC label on next render. No
   *  sign-out, no special screen. */
  onConfirmGraduate: () => Promise<void>;
}

type Phase = 'confirm-bump' | 'pick-senior' | 'confirm-graduate' | 'submitting';

export const YearTransitionFlow: React.FC<YearTransitionFlowProps> = ({
  isOpen, onClose, currentYearGroup, onConfirmBump, onConfirmJCtoSenior, onConfirmGraduate,
}) => {
  const action = currentYearGroup ? nextYearAction(currentYearGroup) : null;
  // Derive phase from `action` every render. Previously this was a
  // useState lazy initializer that locked phase at first mount — when
  // action was still null (currentYearGroup populated late) — leaving
  // the modal empty for 3rd-year users whose real phase was 'pick-senior'.
  const phase: Phase = !action
    ? 'confirm-bump'
    : action.kind === 'pick-senior'
      ? 'pick-senior'
      : action.kind === 'graduate'
        ? 'confirm-graduate'
        : 'confirm-bump';
  const [isSubmitting, setIsSubmitting] = useState(false);

  const close = () => { if (!isSubmitting) onClose(); };

  const handleBumpConfirm = async () => {
    if (!action || action.kind !== 'bump' || isSubmitting) return;
    setIsSubmitting(true);
    try {
      await onConfirmBump(action.next);
      onClose();
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleSeniorPick = async (target: 'TY' | '5th') => {
    if (isSubmitting) return;
    setIsSubmitting(true);
    try {
      await onConfirmJCtoSenior(target);
      onClose();
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleGraduate = async () => {
    if (isSubmitting) return;
    setIsSubmitting(true);
    try {
      await onConfirmGraduate();
      onClose();
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!action || action.kind === 'terminal') return null;

  // The shared Sheet (area 15, 2 Dec 2026), as the Study Room's "Finish for now": its own choices are its way out
  // ("Not yet" in every step), so it has no X as well: one way out, never two. Escape, the dimmed page and a swipe
  // down still close it (not while saving). The one typeface, the charcoal main button, no hard shadow, no icon tile.
  // What each choice writes is unchanged (the parent's onConfirm… handlers).
  const title = phase === 'confirm-bump' && action.kind === 'bump'
    ? `Moving up to ${yearGroupLabel(action.next)}?`
    : phase === 'pick-senior' ? 'Starting Senior Cycle' : 'Mark as graduated?';
  const footer = phase === 'confirm-bump' && action.kind === 'bump' ? (
    <>
      <Button kind="main" size="lg" block arrow={isSubmitting ? undefined : 'forward'} onClick={handleBumpConfirm}>
        {isSubmitting ? 'Saving…' : `Yes, I'm in ${yearGroupLabel(action.next)}`}
      </Button>
      <TextButton tone="quiet" onClick={close}>Not yet</TextButton>
    </>
  ) : phase === 'pick-senior' ? (
    <TextButton tone="quiet" onClick={close}>Not yet</TextButton>
  ) : (
    // Not yet is the main button, to bias away from an accidental graduation; confirming is the quiet text.
    <>
      <Button kind="main" size="lg" block onClick={close}>Not yet</Button>
      <TextButton tone="quiet" onClick={handleGraduate}>{isSubmitting ? 'Saving…' : 'Yes, exams are done'}</TextButton>
    </>
  );

  return (
    <Sheet open={isOpen} onClose={close} plain title={title} className="ytf-sheet" footer={footer}>
      {phase === 'confirm-bump' && action.kind === 'bump' && (
        <p className="t-sub">
          You'll start seeing content tuned to {yearGroupLabel(action.next)}.
          This is a one-way step — your data stays put, you just shift forward.
        </p>
      )}

      {phase === 'pick-senior' && (
        <>
          <p className="t-sub">
            Pick what's next. You'll then set up your senior subjects,
            grades, and a fresh North Star — your JC profile gets quietly
            archived (you can pick it up again later if needed).
          </p>
          <div className="ui-choices">
            <ChoiceTile kind="toggle" chosen={false} label="Transition Year (4th)"
              meta="A year for exploration, work experience, and trying new subjects."
              onClick={() => { void handleSeniorPick('TY'); }} />
            <ChoiceTile kind="toggle" chosen={false} label="Straight to 5th Year"
              meta="Skip TY and start Leaving Cert prep right away."
              onClick={() => { void handleSeniorPick('5th'); }} />
          </div>
        </>
      )}

      {phase === 'confirm-graduate' && (
        <>
          <p className="t-row ytf-ask">Have you actually sat your Leaving Cert exams?</p>
          <p className="t-sub">
            Tap this only after the exams are completely finished — not before.
            You'll still have full access to everything in the app.
          </p>
        </>
      )}
    </Sheet>
  );
};

export default YearTransitionFlow;
