/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Dev-only harness for the counsellor's student panel (GCStudentDetail), opened the way the GC dashboard
 * opens it: the shared OverScreen with the dimmed page behind, the floating card at the right on an iPad or a
 * laptop, a page of its own on a phone. A made-up student (no sign-in, nothing is read or written until an
 * action is pressed): `npx vite`, then open /gc-tray-dev.html. Query options:
 *   ?theme=dark      dark mode
 *   ?closed          start with the panel shut (press "Open the student" to open it, as a counsellor would)
 *   ?scrolled=400    open it scrolled down that far
 * Never part of the production build (vite.config.ts lists its HTML inputs explicitly).
 */
import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { GCStudentDetail } from './components/gc/GCStudentDetail';
import { type GCStudentFullData } from './components/gc/gcTypes';
import { useWide } from './components/gc/gcView';
import { OverScreen } from './components/ui/OverScreen';
import { FramePortal } from './components/ui/Frame';
import { Button } from './components/ui/Button';
import { ALL_COURSES } from './courseData';
import './index.css';

const params = new URLSearchParams(window.location.search);
if (params.get('theme') === 'dark') document.documentElement.classList.add('dark');

const now = new Date().toISOString();
const STUDENT = {
  user: { uid: 'dev-gc-tray-student', name: 'Sample Student', avatar: '', role: 'student', yearGroup: '5th', curriculumLevel: 'senior', createdAt: '2026-09-01T09:00:00.000Z' },
  progress: {},
  subjectProfile: { subjects: [{ subjectName: 'English', level: 'higher', currentGrade: 'H1', targetGrade: 'H1' }], examStartDate: '2027-06-02', restDays: [], yearGroup: '5th', createdAt: now, updatedAt: now },
  northStar: { category: 'college-learning', statement: 'Get into college, PLC, or apprenticeship', visionBoard: ['campus'], createdAt: now, updatedAt: now },
  journeyResult: null, streak: null, points: null, timetableCompletions: null, futureFinder: null, mockResults: null,
  recentDebriefs: null, collegeCompass: null, yearGroup: '5th', curriculumLevel: 'senior',
} as unknown as GCStudentFullData;

function Behind({ onOpen }: { onOpen: () => void }) {
  return (
    <main style={{ padding: 32, fontFamily: 'var(--font-ui)', color: 'var(--ink-primary)', background: 'var(--surface-canvas)', minHeight: '100dvh' }}>
      <p className="t-label">Your students</p>
      <h1 className="t-title" style={{ margin: '4px 0 24px' }}>5th Year</h1>
      <Button kind="second" onClick={onOpen}>Open the student</Button>
      {Array.from({ length: 16 }, (_, i) => (
        <div key={i} style={{ display: 'flex', justifyContent: 'space-between', height: 48, alignItems: 'center', borderBottom: '1px solid var(--hairline)' }}>
          <span>Student {i + 1}</span><span className="t-readout">{(i * 37) % 600}</span>
        </div>
      ))}
    </main>
  );
}

function Harness() {
  const wide = useWide();
  const [open, setOpen] = useState(!params.has('closed'));
  useEffect(() => {
    const by = Number(params.get('scrolled'));
    if (!open || !by) return undefined;
    const id = window.setTimeout(() => document.querySelector('.gc8-over')?.scrollTo({ top: by }), 300);
    return () => window.clearTimeout(id);
  }, [open]);
  return (
    <>
      <Behind onOpen={() => setOpen(true)} />
      {open && (
        <>
          {wide && <FramePortal><div className="frame-takeover gc8-scrim" aria-hidden="true" onClick={() => setOpen(false)} /></FramePortal>}
          <OverScreen label="Student profile: Sample Student" onEscape={() => setOpen(false)} className={wide ? 'gc8-over gc8-tray' : 'gc8-over'}>
            <GCStudentDetail student={STUDENT} allCourses={ALL_COURSES} onBack={() => setOpen(false)} isTrayMode wide={wide}
              onResetPassword={() => undefined} onDeleteStudent={() => undefined} />
          </OverScreen>
        </>
      )}
    </>
  );
}

createRoot(document.getElementById('root')!).render(<Harness />);
