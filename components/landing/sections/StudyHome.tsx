import React, { useEffect, useRef, useState } from 'react';

import { COPY, type PlaygroundTabId } from '../copy';
import { APP_URL } from '../theme';
import type { GlassProps } from '../glass/GlassStage';
import MarkBankGlass, { MARKBANK_SUBJECTS_LIVE } from '../glass/MarkBankGlass';
import PaperTrailGlass, { PAPERTRAIL_MODES_LIVE } from '../glass/PaperTrailGlass';
import AtlasGlass, { ATLAS_TOPICS_LIVE } from '../glass/AtlasGlass';
import PlannerGlass, { PLANNER_MODES_LIVE } from '../glass/PlannerGlass';
import ReflexGlass, { REFLEX_SUBJECTS_LIVE } from '../glass/ReflexGlass';
import PassportGlass, { PASSPORT_MODES_LIVE } from '../glass/PassportGlass';
import FutureFinderGlass, { FUTUREFINDER_MODES_LIVE } from '../glass/FutureFinderGlass';
import { DEMO_EVENT, type DemoEventDetail } from '../glass/demoEvent';
import { STACK_PAPERS } from '../fx-c/papers';

const SUBTABS: Record<PlaygroundTabId, { id: string; label: string }[]> = {
  markbank: MARKBANK_SUBJECTS_LIVE,
  papertrail: PAPERTRAIL_MODES_LIVE,
  atlas: ATLAS_TOPICS_LIVE,
  planner: PLANNER_MODES_LIVE,
  reflex: REFLEX_SUBJECTS_LIVE,
  passport: PASSPORT_MODES_LIVE,
  futurefinder: FUTUREFINDER_MODES_LIVE,
};

const GLASS: Record<PlaygroundTabId, React.FC<GlassProps>> = {
  markbank: MarkBankGlass,
  papertrail: PaperTrailGlass,
  atlas: AtlasGlass,
  planner: PlannerGlass,
  reflex: ReflexGlass,
  passport: PassportGlass,
  futurefinder: FutureFinderGlass,
};
import {
  NavigationMenu as Nav,
  NavigationMenuList as List,
  NavigationMenuContent as Panel,
  NavigationMenuItem as Item,
  NavigationMenuLink as Link,
  NavigationMenuTrigger as Trigger,
} from '../NavigationMenu';
import LandingSections from './LandingSections';
import FrequentlyAskedQuestions from './FrequentlyAskedQuestions';
import Waitlist, { betaMonth } from '../Waitlist';
import {
  ArrowUpRight,
  ArrowLeft,
  Sun,
  Moon,
  Menu,
  X,
  Layers,
  Files,
  Map,
  CalendarDays,
  ScanText,
  Calculator,
  Compass,
  Maximize2,
  Minimize2,
} from 'lucide-react';
import IllustrationTheme from '../../IllustrationTheme';

const names = [
  'Mark Bank',
  'Paper Trail',
  'Topic Atlas',
  'Planner',
  'Command words',
  'Points Passport',
  'Future Finder',
];
const slugs = [
  'mark-bank',
  'paper-trail',
  'topic-atlas',
  'planner',
  'command-word-reflex',
  'points-passport',
  'future-finder',
];
const icons = [Layers, Files, Map, CalendarDays, ScanText, Calculator, Compass];
const descriptions = [
  'Practise questions and check the marking scheme.',
  'Browse papers and marking schemes by year.',
  'Find past questions on a single topic.',
  'Plan a week around your subjects.',
  'Find out what “explain” and “outline” mean in an exam.',
  'See how different grades change your points.',
  'Compare courses that fit your interests.',
];
const groups = [
  ['Exam practice', [0, 1, 2, 4]],
  ['Study & courses', [3, 5, 6]],
] as const;
const tabs = COPY.playground.tabs;
const guides = [
  'Choose Biology or Maths. Try a mixed set of questions or open one topic for more practice. You can check the marking scheme after you answer.',
  'Choose Biology or Maths, then pick a year. Open the paper beside the marking scheme to see how the marks are divided up.',
  'Start with Ecology or choose another Biology topic. Open the questions from different years to compare the wording and the marking schemes.',
  'Try a week planned around seven subjects. Pick a study block to start a session, or switch to Day to look at one day in detail.',
  'Read the question and pick out the command word. Check what the examiner is asking you to do before you write an answer.',
  'Change a grade in the sample results. Watch what happens to the best six subjects and the total CAO points.',
  'See how a sample student’s interests and target grades affect their course matches. Open a course or compare three side by side.',
];
const page = slugs.indexOf(location.pathname.split('/')[2]);
const detail = page !== -1;
const faq = /^\/faq\/?$/.test(location.pathname);
document.title = (faq ? 'Frequently asked questions' : detail ? tabs[page].label : 'Study and guidance grounded in research') + ' | Nextstepuni';

function OpenApp() {
  return (
    <a className="openApp" href={APP_URL}>
      Open the app <ArrowUpRight size={17} aria-hidden="true" />
    </a>
  );
}

function Introduction() {
  return (
    <section className="intro papersIntro">
      <div className="introCopy">
        <h1>Study and guidance grounded in research</h1>
        <p>
          Our tools help second-level students in Ireland build confidence, improve their results and explore
          their options after school.
        </p>
        <div className="introActions">
          <Waitlist />
          <a className="exploreTools" href="/research">
            Research <ArrowUpRight size={17} aria-hidden="true" />
          </a>
        </div>
        <p className="betaDate">Public beta opens in {betaMonth}.</p>
      </div>
      <div className="papers" aria-hidden="true">
        {['english', 'physics', 'maths'].map((key) => {
          const paper = STACK_PAPERS.find((p) => p.id === key)!;
          return <img key={key} alt="" width="800" height="1132" src={paper.src} />;
        })}
      </div>
    </section>
  );
}

export default function StudyHome() {
  const [n, setTool] = useState(() => {
      const demo = new URLSearchParams(location.search).get('demo');
      const selected = tabs.findIndex((tab) => tab.id === demo);
      return detail ? page : selected >= 0 ? selected : 1;
    }),
    [menu, toggle] = useState(false),
    [dark, theme] = useState(!new URLSearchParams(location.search).has('light')),
    [full, expand] = useState(false);
  const suffix = dark ? '' : '?light';
  const toolUrl = (i: number) => '/tools/' + slugs[i] + suffix;
  const home = '/landing' + suffix;
  const [[width, height], resize] = useState([innerWidth, innerHeight]);
  useEffect(() => {
    function size() {
      resize([innerWidth, innerHeight]);
    }
    window.addEventListener('resize', size);
    return () => window.removeEventListener('resize', size);
  }, []);
  const [modes, change] = useState<Record<string, string>>(() => {
    const mode = new URLSearchParams(location.search).get('mode');
    const tool = tabs[n].id as PlaygroundTabId;
    return mode && SUBTABS[tool].some((item) => item.id === mode) ? { [tool]: mode } : {};
  });
  const id = tabs[n].id as PlaygroundTabId,
    Tool = GLASS[id],
    modesHere = SUBTABS[id],
    sub = modes[id] || modesHere[0]?.id || '';
  const tray = useRef<HTMLDivElement>(null);
  function pick(i: number, scroll = false) {
    if (detail && i !== page) {
      location.assign(toolUrl(i));
      return;
    }
    setTool(i);
    toggle(false);
    if (scroll)
      requestAnimationFrame(() => {
        const stage = document.getElementById('try');
        stage?.focus({ preventScroll: true });
        stage?.scrollIntoView({ block: 'start' });
      });
  }
  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark);
    const url = new URL(location.href);
    if (dark) url.searchParams.delete('light');
    else url.searchParams.set('light', '');
    if (url.href !== location.href) history.replaceState(null, '', url);
  }, [dark]);
  useEffect(() => {
    const demo = (event: Event) => {
      const e = event as CustomEvent<DemoEventDetail>;
      const i = tabs.findIndex((t) => t.id === e.detail.demo);
      if (i >= 0) {
        pick(i, true);
        const mode = e.detail.mode;
        if (mode) change((m) => ({ ...m, [e.detail.demo]: mode }));
      }
    };
    const dismiss = (e: PointerEvent) => {
      if (!(e.target as Element).closest('.mast')) toggle(false);
    };
    document.addEventListener('pointerdown', dismiss);
    const esc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        toggle(false);
        expand(false);
      }
    };
    window.addEventListener(DEMO_EVENT, demo);
    window.addEventListener('keydown', esc);
    return () => {
      document.removeEventListener('pointerdown', dismiss);
      window.removeEventListener(DEMO_EVENT, demo);
      window.removeEventListener('keydown', esc);
    };
  }, [dark]);
  useEffect(() => {
    const t = tray.current,
      b = t?.children[n] as HTMLElement;
    if (t && b && t.scrollWidth > t.clientWidth)
      t.scrollLeft +=
        b.getBoundingClientRect().left - t.getBoundingClientRect().left - (t.clientWidth - b.offsetWidth) / 2;
  }, [n, full]);
  function links(ids: readonly number[], Mobile: 'a' | typeof Link = Link) {
    return ids.map((i) => {
      const Icon = icons[i];
      return (
        <Mobile className="choice" key={i} href={toolUrl(i)} aria-current={page === i ? 'page' : undefined}>
          {i === 3 && (
            <img
              className="menuDrawing tool-line-art theme-filled-art"
              src="/assets/tools/planner.png"
              alt=""
            />
          )}
          <strong>
            <Icon size={17} />
            {tabs[i].label}
          </strong>
          <span>{descriptions[i]}</span>
        </Mobile>
      );
    });
  }
  return (
    <div className={'concept ' + (detail ? 'guide' : 'home') + (full ? ' expanded' : '')}>
      <IllustrationTheme />
      <header className="mast" inert={full}>
        <a href={home} className="brand">
          nextstepuni
        </a>
        <div className="desktopNav">
          <Nav align="center">
            <List>
              {groups.map(([label, ids]) => (
                <Item key={label}>
                  <Trigger>{label}</Trigger>
                  <Panel>
                    <div className={ids.length === 3 ? 'choices featured' : 'choices'}>{links(ids)}</div>
                  </Panel>
                </Item>
              ))}
              <Item>
                <Link className="direct" href="/research">
                  Research
                </Link>
              </Item>
              <Item>
                <Link className="direct" href="/certle">
                  Daily question
                </Link>
              </Item>
              <Item>
                <Link className="direct" href={'/faq' + suffix} aria-current={faq ? 'page' : undefined}>
                  FAQ
                </Link>
              </Item>
            </List>
          </Nav>
        </div>
        <div className="actions">
          <button aria-label={dark ? 'Light mode' : 'Dark mode'} onClick={() => theme(!dark)}>
            {dark ? <Sun /> : <Moon />}
          </button>
          {detail ? (
            <OpenApp />
          ) : (
            <a className="loginLink" href={APP_URL}>
              Sign in
            </a>
          )}
          <button className="burger" aria-expanded={menu} aria-label="Menu" onClick={() => toggle(!menu)}>
            {menu ? <X /> : <Menu />}
          </button>
        </div>
        {menu && (
          <nav className="mobileNav">
            {groups.map(([label, ids]) => (
              <details key={label}>
                <summary>{label}</summary>
                {links(ids, 'a')}
              </details>
            ))}
            <a href="/research">Research</a>
            <a href="/certle">Daily question</a>
            <a href={'/faq' + suffix} aria-current={faq ? 'page' : undefined}>FAQ</a>
          </nav>
        )}
      </header>
      {faq ? <FrequentlyAskedQuestions home={home} /> : (
      <main className="layout">
        <div inert={full} className="opening">
          {detail ? (
            <section className="guideIntro">
              <a href={home}>
                <ArrowLeft size={16} />
                All study tools
              </a>
              <div>
                <h1>{tabs[page].label}</h1>
                <p>{guides[page]}</p>
              </div>
            </section>
          ) : (
            <Introduction />
          )}
        </div>
        <section id="try" aria-label={detail ? tabs[page].label : 'Try the tools'} tabIndex={-1}>
          {!detail && (
            <div className="tools" ref={tray} role="group" aria-label="Choose a tool">
              {names.map((name, i) => {
                const Icon = icons[i];
                return (
                  <button key={i} aria-pressed={i === n} onClick={() => pick(i)}>
                    <Icon />
                    {name}
                  </button>
                );
              })}
            </div>
          )}
          <div className="window">
            <div className="toolbar">
              <div className="live">
                <span>
                  {n === 3 || n === 5 || n === 6 ? (
                    <>
                      {n === 3 ? 'Sample timetable' : n === 5 ? 'Sample grades' : 'Sample student'}
                      <span className="statusLead"> · No account needed</span>
                    </>
                  ) : (
                    <>
                      <span className="statusLead">Try it here · </span>No account needed
                    </>
                  )}
                </span>
              </div>
              {modesHere.length > 0 && (
                <select
                  aria-label="Choose a subject or topic"
                  value={sub}
                  onChange={(e) => change({ ...modes, [id]: e.target.value })}
                >
                  {modesHere.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.label}
                    </option>
                  ))}
                </select>
              )}
              <button aria-label={full ? 'Exit full screen' : 'Full screen'} onClick={() => expand(!full)}>
                {full ? <Minimize2 /> : <Maximize2 />}
              </button>
            </div>
            <div className="surface theme-compat" data-tool={slugs[n]}>
              <Tool
                key={id + sub}
                sub={sub}
                active
                height={
                  full
                    ? Math.max(height - (detail ? 73 : 123), 230)
                    : width < 700
                      ? 610
                      : n === 0
                        ? 505
                        : n === 1
                          ? 676
                          : n === 3
                            ? 760
                            : 680
                }
              />
            </div>
          </div>
        </section>
        {!detail && <LandingSections full={full} />}
      </main>
      )}
      <footer className="end" inert={full}>
        <a href="/privacy.html">Privacy</a>
        <a href="/terms.html">Terms</a>
      </footer>
    </div>
  );
}
