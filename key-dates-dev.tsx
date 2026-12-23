/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Dev-only harness for the admin's key date calendar (AdminKeyDateCalendar), drawn inside the admin
 * dashboard's own frame (the staff sidebar on a laptop, the page's own bar on a phone). Every date here
 * is made up and kept in memory: no sign-in, and nothing is read from or written to the database.
 * `npx vite`, then open /key-dates-dev.html. Query options:
 *   ?theme=dark        dark mode
 *   ?today=2027-03-03  the day the screen believes it is (default: Wednesday 3 March 2027)
 *   ?state=empty       no dates loaded      ?state=fail  the dates cannot be read
 * Never part of the production build (vite.config.ts lists its HTML inputs explicitly).
 */
import React from 'react';
import { createRoot } from 'react-dom/client';
import { Calendar, ChartNoAxesColumn, House, Inbox, Landmark, Lock, Users } from 'lucide-react';
import AdminKeyDateCalendar from './components/AdminKeyDateCalendar';
import { useWide } from './components/gc/gcView';
import { MessageHost } from './components/ui/Message';
import { type KeyDateItem } from './utils/keyDateCalendar';
import { memoryKeyDateStore, type KeyDateStore } from './utils/keyDateStore';
import './index.css';
import './components/admin/admin-dashboard.css';

const params = new URLSearchParams(window.location.search);
if (params.get('theme') === 'dark') document.documentElement.classList.add('dark');

const [y, m, d] = (params.get('today') ?? '2027-03-03').split('-').map(Number);
const TODAY = new Date(y, m - 1, d);

const make = (id: number, month: string, title: string, category: string, extra: Partial<KeyDateItem> = {}): KeyDateItem =>
  ({ id: `kd-${String(id).padStart(3, '0')}`, month, title, category, source: `p${(id % 9) + 3}`, ...extra });

const ITEMS: KeyDateItem[] = [
  make(1, '2027-01', 'Write to ten sample schools', 'Schools'),
  make(2, '2027-01', 'Agree the spring price list', 'Pricing', { done: true }),
  make(3, '2027-02', 'Book a stand at a sample careers fair', 'Events'),
  make(4, '2027-02', 'Draft the parents’ evening talk', 'Parents', { done: true }),
  make(5, '2027-03', 'Send the March note to schools', 'Schools', { day: 1, done: true }),
  make(6, '2027-03', 'Sample careers fair, day one and two', 'Events', { day: 5, endDay: 6, source: 'Events list' }),
  make(7, '2027-03', 'Call the three schools that asked for a demonstration and agree a day with each of them', 'Schools'),
  make(8, '2027-03', 'Publish the Easter revision plan', 'Product', { day: 18 }),
  make(9, '2027-03', 'Parents’ evening at a sample school', 'Parents', { day: 24 }),
  make(10, '2027-03', 'Review the month’s sign-ups', 'Product', { done: true }),
  make(11, '2027-03', 'Weekly check of the feedback inbox', 'Product', { endMonth: '2027-06' }),
  make(12, '2027-03', 'Old idea no longer wanted', 'Press', { hidden: true }),
  make(13, '2027-04', 'Start the summer pilot list', 'Schools'),
  make(14, '2027-04', 'Sample teachers’ conference', 'Events', { day: 22, source: 'Events list' }),
  make(15, '2027-06', 'Exam season messages', 'Product', { day: 2, endDay: 25 }),
  make(16, '2027-09', 'Sample open days', 'Events', { day: 29, endDay: 1, endMonth: '2027-10', source: 'Events list' }),
  make(17, '2028-06', 'End of year round-up', 'Product'),
  make(18, '2028-09', 'Plan the next school year', 'Schools'),
];

const state = params.get('state');
const store: KeyDateStore = state === 'fail'
  ? { load: () => Promise.reject(new Error('made-up failure')), change: () => Promise.resolve(), add: () => Promise.resolve() }
  : memoryKeyDateStore(state === 'empty' ? [] : ITEMS);

const SIDEBAR = [
  { label: 'Overview', icon: House }, { label: 'Programme', icon: ChartNoAxesColumn }, { label: 'Students', icon: Users },
  { label: 'Schools', icon: Landmark }, { label: 'Feedback', icon: Inbox }, { label: 'School access', icon: Lock },
  { label: 'Key date calendar', icon: Calendar },
];

function Harness() {
  const wide = useWide();
  return (
    <div className="gc8 adm">
      {wide && (
        <aside className="gc8-side frame-page frame-foot" aria-label="Admin dashboard">
          <div className="gc8-brand"><p className="gc8-wordmark">nextstepuni<i aria-hidden="true">.</i></p></div>
          <nav className="gc8-nav" aria-label="Admin dashboard">
            {SIDEBAR.map(entry => (
              <span key={entry.label} className="gc8-nav-item" aria-current={entry.label === 'Key date calendar' ? 'page' : undefined}>
                <entry.icon className="ui-icon" width={20} height={20} strokeWidth={1.75} aria-hidden="true" />{entry.label}
              </span>
            ))}
          </nav>
        </aside>
      )}
      <div className="gc8-col">
        {wide && <div className="gc8-dbar"><p className="gc8-label">The programme desk</p></div>}
        {wide ? (
          <main className="gc8-main adm-main"><AdminKeyDateCalendar store={store} today={TODAY} /></main>
        ) : (
          <AdminKeyDateCalendar store={store} today={TODAY} onBack={() => undefined} />
        )}
      </div>
      <MessageHost />
    </div>
  );
}

createRoot(document.getElementById('root')!).render(<Harness />);
