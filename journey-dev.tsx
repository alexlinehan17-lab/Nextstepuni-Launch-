/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Dev-only harness for the Journey Points screens (4 Dec 2026), with sample data:
 * the streak row on Home, the Topic Atlas "I've done this one" button and sheet,
 * and "Where your points came from". `npx vite`, then /journey-dev.html.
 *   ?theme=dark      dark mode
 *   ?part=sheet      only the atlas sheet, open
 *   ?part=admin      the admin's Points to check page, on sample tallies
 * Never part of the production build (vite.config.ts lists its HTML inputs).
 */
import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import StreakRow from './components/journey/StreakRow';
import { AtlasDoneSheet } from './components/journey/AtlasDone';
import { PointsHistoryView, type LedgerEntry } from './components/journey/PointsHistory';
import { Button } from './components/ui/Button';
import AdminPointsCheck, { pointsCheck, type PointsCheckRecord } from './components/AdminPointsCheck';
import { irishDay, mondayOf } from './functions/src/journeyRules';
import type { StreakView } from './functions/src/journeyRules';
import type { GapKind } from './components/PaperTrail/attemptStore';
import './index.css';
import './components/ui/frame.css';
import './components/ui/parts.css';
import './components/home-next-step.css';
import './components/PaperTrail/atlas.css';
import './components/dashboard/progress/my-progress.css';
import './components/gc/gc-8a.css';
import './components/admin/admin-dashboard.css';

const params = new URLSearchParams(window.location.search);
if (params.get('theme') === 'dark') document.documentElement.classList.add('dark');
const part = params.get('part');
// Headless captures do not run the sheet's entry transition: show it where it lands.
if (params.get('still')) document.head.insertAdjacentHTML('beforeend', '<style>.ui-layer > .ui-sheet{transform:none!important;transition:none!important}.ui-layer{opacity:1!important}</style>');

const day = (offset: number) => new Date(Date.now() + offset * 86_400_000).toISOString().slice(0, 10);
const view = (overrides: Partial<StreakView>): StreakView => ({
  current: 12, longest: 21, shields: 1, recent: [{ day: day(0), status: 'open' }],
  today: { kept: false, studyMinutes: 14, cards: 0 }, yesterdayOpen: false, ...overrides,
});
const at = (offset: number, h: number, m: number) => { const d = new Date(Date.now() + offset * 86_400_000); d.setHours(h, m, 0, 0); return d.getTime(); };
const entries: LedgerEntry[] = [
  { id: 'a', day: day(0), at: at(0, 20, 6), lines: [{ label: 'Mark Bank card', jp: 0, reason: 'Answer shown before the think time (20 seconds).' }] },
  { id: 'b', day: day(0), at: at(0, 20, 5), lines: [{ label: 'Due cards cleared (9)', jp: 10 }] },
  { id: 'c', day: day(0), at: at(0, 19, 41), lines: [{ label: 'Study room: 50 min', jp: 50 }, { label: 'Finished as planned', jp: 20 }, { label: 'Quick debrief', jp: 10 }, { label: 'Streak day 13', jp: 10 }] },
  { id: 'd', day: day(-1), at: at(-1, 17, 15), lines: [{ label: 'Past paper sat and marked', jp: 80 }] },
];

function Harness() {
  const [got, setGot] = useState(41);
  const [gap, setGap] = useState<GapKind | null>('process');
  const [open, setOpen] = useState(part === 'sheet');
  return <main style={{ maxWidth: 760, margin: '0 auto', padding: '24px 16px 120px', display: 'flex', flexDirection: 'column', gap: 32, background: 'var(--surface-canvas)', color: 'var(--ink-primary)', minHeight: '100dvh' }}>
    <section className="home-next-step home-today" aria-label="Home streak">
      <h2 className="t-heading">Today’s plan</h2>
      <StreakRow view={view({})} />
      <StreakRow view={view({ current: 13, today: { kept: true, studyMinutes: 52, cards: 4 } })} />
      <StreakRow view={view({ current: 1, shields: 0, winBack: { was: 9, until: day(1) } })} />
    </section>
    <section className="ta-card" aria-label="Topic Atlas">
      <span className="t-meta">Higher · 2011 · Question 14, as printed</span>
      <Button className="ta-done" aria-disabled>I’ve done this one · opens in 2:14</Button>
      <Button className="ta-done" onClick={() => setOpen(true)}>I’ve done this one</Button>
      <p className="t-meta ta-done-line" role="status">Done · 41 / 60 · +10 JP · back for review in a few weeks</p>
      <AtlasDoneSheet open={open} total={60} got={got} gap={gap} onGot={setGot} onGap={setGap} onClose={() => setOpen(false)} onSave={() => setOpen(false)} />
    </section>
    <PointsHistoryView entries={entries} failed={false} today={day(0)} shields={1} balance={340} note="" onBuy={() => {}} onRetry={() => {}} />
  </main>;
}

/** Sample tallies: a class of ordinary weeks, one far above, one rushing (no real students). */
function AdminHarness() {
  const monday = mondayOf(irishDay(Date.now()));
  const names = ['Aoife', 'Cian', 'Saoirse', 'Darragh', 'Niamh', 'Oisín', 'Ciara', 'Fionn', 'Róisín', 'Tadhg', 'Éabha', 'Seán'];
  const records: PointsCheckRecord[] = names.map((name, i) => ({
    uid: `s${i}`, name: `${name} Sample`, school: 'marino',
    journey: { wk: { w: monday, jp: 90 + i * 15, rf: i === 3 ? 22 : 1 } },
  }));
  records.push({ uid: 'far', name: 'Méabh Sample', school: 'marino', journey: { wk: { w: monday, jp: 1240, rf: 2 } } });
  return <div className="gc8 adm"><aside className="gc8-side frame-page" aria-label="Admin dashboard" /><div className="gc8-col"><main className="gc8-main adm-main">
    <AdminPointsCheck weeks={pointsCheck(records, Date.now())} loading={false} unavailable={null} schoolLabel={() => 'Marino College'} />
  </main></div></div>;
}

createRoot(document.getElementById('root')!).render(part === 'admin' ? <AdminHarness /> : <Harness />);
