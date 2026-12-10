/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Topic Atlas, "I've done this one" (Journey Points, Alex, 4 Dec 2026). A past
 * question done on paper and marked from the scheme: the button opens after the
 * question's think time (3 seconds a mark, 1 to 10 minutes) and says when, never a
 * silent grey; pressing it asks for the marks and where the rest went. The marks
 * go to the student's self-marks (the weakness map reads them), and the server
 * pays by the size of the question, once, then again after 30 days.
 */
import React, { useEffect, useMemo, useState } from 'react';
import { Minus, Plus } from 'lucide-react';
import { Button, IconButton } from '../ui/Button';
import { ChoiceTile } from '../ui/Choice';
import { Sheet } from '../ui/Sheet';
import { useOptionalProgress } from '../../contexts/ProgressContext';
import { JOURNEY_RATES, thinkSeconds } from '../../functions/src/journeyRules';
import { setMark, loadAttempt, type GapKind } from '../PaperTrail/attemptStore';

const GAPS: { k: GapKind; label: string }[] = [
  { k: 'content', label: 'Didn’t know it' },
  { k: 'process', label: 'Wrong method' },
  { k: 'careless', label: 'Careless slip' },
  { k: 'timing', label: 'Ran out of time' },
];

function clock(seconds: number): string {
  const s = Math.max(0, Math.ceil(seconds));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

export interface AtlasDoneProps {
  /** The question on this topic, as the ledger knows it. */
  questionKey: string;
  topicId: string;
  /** How many questions the topic holds: every one done pays once more. */
  topicCount: number;
  /** Marks for this question on this topic; null while counting, 0 when unknown. */
  marks: number | null;
  /** When the student could first see the question (ms). */
  shownAt: number;
  /** Where the self-mark is kept (attemptStore namespace and question number). */
  attemptNs: string;
  n: string;
}

export default function AtlasDone({ questionKey, topicId, topicCount, marks, shownAt, attemptNs, n }: AtlasDoneProps) {
  const progress = useOptionalProgress();
  const send = progress?.sendJourneyEvent;
  const [now, setNow] = useState(() => Date.now());
  const [open, setOpen] = useState(false);
  const existing = useMemo(() => loadAttempt(attemptNs).marks?.[n], [attemptNs, n]);
  const [saved, setSaved] = useState<{ got: number; total: number; line: string } | null>(null);
  const [got, setGot] = useState(0);
  const [gap, setGap] = useState<GapKind | null>(null);
  const think = marks ? thinkSeconds(marks, JOURNEY_RATES.atlas.thinkPerMark, JOURNEY_RATES.atlas.thinkMin, JOURNEY_RATES.atlas.thinkMax) : 0;
  const remaining = shownAt + think * 1000 - now;
  useEffect(() => {
    if (!marks || remaining <= 0) return;
    const id = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(id);
  }, [marks, remaining]);
  if (!send || !marks) return null;

  const total = marks;
  const lost = Math.max(0, total - got);
  const ready = remaining <= 0;
  const save = () => {
    setMark(attemptNs, n, { score: Math.round((got / total) * 100), max: 100, ...(gap && lost > 0 ? { gap } : {}), ts: Date.now() });
    const outcome = send('atlas', questionKey, { marks: total, got, openedAt: shownAt, doneAt: Date.now(), topic: topicId });
    if (topicCount >= JOURNEY_RATES.atlas.topicMin) send('atlas-topic', topicId, { count: topicCount });
    const line = outcome?.lines[0];
    setSaved({
      got,
      total,
      line: line && line.jp > 0 ? `+${line.jp} JP · back for review in a few weeks` : line?.reason ?? 'Saved to your marks.',
    });
    setOpen(false);
  };

  if (saved) {
    return <p className="t-meta ta-done-line" role="status">Done · {saved.got} / {saved.total} · {saved.line}</p>;
  }
  return <>
    <Button className="ta-done" aria-disabled={!ready || undefined}
      onClick={() => { if (ready) { setGot(existing ? Math.round((existing.score / existing.max) * total) : 0); setOpen(true); } }}>
      {ready ? (existing ? 'I’ve done this one again' : 'I’ve done this one') : `I’ve done this one · opens in ${clock(remaining / 1000)}`}
    </Button>
    <AtlasDoneSheet open={open} total={total} got={got} gap={gap} onGot={setGot} onGap={setGap}
      onClose={() => setOpen(false)} onSave={save} />
  </>;
}

/** The sheet itself: the marks from the scheme, where the rest went, and Save. */
export function AtlasDoneSheet({ open, total, got, gap, onGot, onGap, onClose, onSave }: {
  open: boolean; total: number; got: number; gap: GapKind | null;
  onGot: (value: number) => void; onGap: (value: GapKind | null) => void; onClose: () => void; onSave: () => void;
}) {
  const lost = Math.max(0, total - got);
  return <Sheet open={open} onClose={onClose} title="How did it go?"
    footer={<Button kind="main" block arrow="forward" onClick={onSave}>Save my marks</Button>}>
    <p className="t-row">Your marks, from the marking scheme</p>
    <div className="ta-done-stepper" role="group" aria-label="Your marks">
      <IconButton label="One mark fewer" icon={<Minus className="ui-icon" width={20} height={20} strokeWidth={1.75} aria-hidden="true" />}
        aria-disabled={got <= 0 || undefined} onClick={() => onGot(Math.max(0, got - 1))} />
      {/* Tabular figures widen this typeface's spaces: only the numbers take them (a normal " / "). */}
      <span className="ta-done-figure" aria-live="polite"><span className="t-clock">{got}</span> / <span className="t-clock">{total}</span></span>
      <IconButton label="One mark more" icon={<Plus className="ui-icon" width={20} height={20} strokeWidth={1.75} aria-hidden="true" />}
        aria-disabled={got >= total || undefined} onClick={() => onGot(Math.min(total, got + 1))} />
    </div>
    {lost > 0 && <>
      <p className="t-row">Where did the other {lost} go? Pick one.</p>
      <div className="ta-done-gaps" role="group" aria-label="Where the marks went">
        {GAPS.map(item => <ChoiceTile key={item.k} compact kind="toggle" chosen={gap === item.k} label={item.label}
          onClick={() => onGap(gap === item.k ? null : item.k)} />)}
      </div>
    </>}
    <p className="t-meta">The same points whatever you score: they are for doing it.</p>
  </Sheet>;
}
