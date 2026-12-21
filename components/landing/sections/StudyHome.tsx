import React, { useEffect, useRef, useState } from 'react';

import { markAppPhoneDesign } from '../../../hooks/useMobileAppDesign';
import { COPY, type PlaygroundTabId } from '../copy';
import { APP_URL } from '../theme';
import { DemoStudentContext, useDemoStudent } from '../glass/demoProfile';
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
import { ToolExample } from './LandingSections';
import { ResearchExample } from './ResearchExample';
import StudentDemo from './StudentDemo';
import { demoTool } from './demoCatalogue';
import { SchoolGuide } from './SchoolPreview';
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
  School,
  ArrowRight,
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
] as const;
const icons = [Layers, Files, Map, CalendarDays, ScanText, Calculator, Compass];
const tabs = COPY.playground.tabs;
const descriptions = [
  'Check your answer against the marking scheme to see where you lost marks.',
  'Open a paper beside its marking scheme and see how marks are split.',
  'Find questions on one topic across different exam years.',
  'Fit revision around your week and start a session from your timetable.',
  'Know what to write when a question asks you to explain or outline.',
  'Change a grade to see which six results count towards your CAO points.',
  'Compare courses by your interests, values and target grades.',
];
const guides = [
  'A mark tells you how you did. The scheme shows you what to work on. Answer a question from memory, check each marking point and choose what you’d like to practise again.',
  'See how long a paper is and where the marks go before you sit it. Choose Biology or Maths, then open a year to read the questions and the marking scheme side by side.',
  'When one topic keeps catching you out, practise it across several years. Pick a Biology or Maths topic, compare how the questions change and open a marking scheme to check your answer.',
  'Turn a list of subjects into a week you can follow. Try moving between the week and day views, then open a study block to start a session.',
  'You can know the topic and still miss the point of the question. Pick out the command word, then check what kind of answer the examiner is looking for.',
  'See which subjects make a difference to your total. Try changing a grade, then compare the results before deciding where to put your study time.',
  'Start with what you enjoy doing. Future Finder uses your interests and values to suggest options, then lets you check course requirements and compare your favourites.',
];
const menuOrder = [0, 1, 2, 4, 3, 5, 6];
const schools = /^\/tools\/school-dashboards\/?$/.test(location.pathname);
const page = slugs.findIndex(slug => slug === location.pathname.split('/')[2]);
const detail = page !== -1;
const faq = /^\/faq\/?$/.test(location.pathname);
const app = location.pathname.startsWith('/landing') && new URLSearchParams(location.search).has('app');
if (app) markAppPhoneDesign();
const demoRoute = () => location.hash.slice(1) || 'home';
document.title = (app ? 'Student demo' : faq ? 'Frequently asked questions' : schools ? 'School dashboards' : detail ? tabs[page].label : 'Study and guidance grounded in research') + ' | Nextstepuni';

function OpenApp({ href }: { href: string }) {
  return (
    <a className="openApp" href={href}>
      Open the app <ArrowUpRight size={17} aria-hidden="true" />
    </a>
  );
}

function Introduction({ waitlist }: { waitlist: React.Ref<HTMLButtonElement> }) {
  return (
    <section className="intro papersIntro">
      <div className="introCopy">
        <h1>Study and guidance grounded in research</h1>
        <p>
          Practise exam questions, plan your revision and explore courses across Ireland.
          At schools using Nextstepuni, your teachers can see where you’re stuck and your guidance counsellor can see your shortlist.
        </p>
        <div className="introActions">
          <Waitlist triggerRef={waitlist} />
          <a className="exploreTools" href="/research">
            Research <ArrowUpRight size={17} aria-hidden="true" />
          </a>
        </div>
        <p className="betaDate">
          <CalendarDays size={18} aria-hidden="true" />
          <span>Public beta opens in <strong>{betaMonth}</strong>.</span>
        </p>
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
  const student = useDemoStudent();
  const waitlist = useRef<HTMLButtonElement>(null);
  const [route, setRoute] = useState(demoRoute);
  const current = app ? demoTool(route) : undefined;
  const [preview, setTool] = useState(() => {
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
  const appUrl = '/landing?app' + (dark ? '' : '&light');
  const n = current ? slugs.findIndex(slug => current.slug === slug) : preview;
  useEffect(() => {
    if (!app) return;
    function navigate() {
      setRoute(demoRoute());
      window.scrollTo(0, 0);
      document.getElementById('student-demo')?.focus({ preventScroll: true });
    }
    window.addEventListener('hashchange', navigate);
    return () => window.removeEventListener('hashchange', navigate);
  }, []);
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
    sub = modes[id] || '';
  const menuButton = useRef<HTMLButtonElement>(null);
  const tray = useRef<HTMLDivElement>(null);
  function pick(i: number, scroll = false) {
    if (detail && i !== page) {
      location.assign(toolUrl(i));
      return;
    }
    if (app) {
      location.hash = slugs[i];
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
        if (menuButton.current?.getAttribute('aria-expanded') === 'true') menuButton.current.focus();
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
  function links(Entry: 'a' | typeof Link = Link) {
    return (
      <>
        {menuOrder.map(i => {
          const Icon = icons[i];
          return (
            <Entry className="choice" key={i} href={toolUrl(i)} aria-current={page === i ? 'page' : undefined}>
              <strong><Icon size={17} aria-hidden="true" />{tabs[i].label}</strong>
              <span>{descriptions[i]}</span>
            </Entry>
          );
        })}
        <Entry className="choice" href={'/tools/school-dashboards' + suffix} aria-current={schools ? 'page' : undefined}>
          <strong><School size={17} aria-hidden="true" />School dashboards</strong>
          <span>See how teachers and guidance counsellors can support students.</span>
        </Entry>
      </>
    );
  }
  const subjectNotice = slugs[n] === 'mark-bank' || slugs[n] === 'topic-atlas' ? (
    <span className="demoNotice">
      This demo includes <strong>Biology and Maths</strong> only. All subjects will be available from {betaMonth}.
    </span>
  ) : null;
  // Both entry points mount the same signed-out tool, with its own subject picker.
  const surface = (
    <div className="surface theme-compat" data-tool={slugs[n]}>
      {app && subjectNotice}
      <DemoStudentContext.Provider value={student}>
        <Tool
          key={id + sub}
          sub={sub}
          active
          height={app
            ? Math.max(height - 69, 230)
            : full
              ? Math.max(height - (detail ? 73 : 123), 230)
              : width < 700 ? 610 : n === 0 ? 505 : n === 1 ? 676 : n === 3 ? 760 : 680}
        />
      </DemoStudentContext.Provider>
    </div>
  );
  if (app) return (
    <StudentDemo route={route} current={current} home={home}
      phone={width < 768} dark={dark} onTheme={() => theme(!dark)}>
      {route === 'study-session' ? (
        <div className="surface theme-compat" data-tool="study-session">
          <DemoStudentContext.Provider value={student}>
            <PlannerGlass active sub="" height={Math.max(height - 69, 230)} onLeaveStudy={() => { location.hash = 'home'; }} />
          </DemoStudentContext.Provider>
        </div>
      ) : current ? surface : null}
    </StudentDemo>
  );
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
              <Item>
                <Trigger>Tools</Trigger>
                <Panel><div className="choices">{links()}</div></Panel>
              </Item>
              <Item><Link className="direct" href={appUrl}>Explore App</Link></Item>
              <Item>
                <Link className="direct" href="/research">
                  Research
                </Link>
              </Item>
              <Item>
                <Link className="direct" href="/certle">
                  Certle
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
            <OpenApp href={appUrl + '#' + (demoTool(slugs[page]) ? slugs[page] : 'launchpad')} />
          ) : (
            <a className="loginLink" href={APP_URL}>
              Sign in
            </a>
          )}
          <button ref={menuButton} className="burger" aria-expanded={menu} aria-label="Menu" onClick={() => toggle(!menu)}>
            {menu ? <X /> : <Menu />}
          </button>
        </div>
        {menu && (
          <nav className="mobileNav">
            <details>
              <summary>Tools</summary>
              {links('a')}
            </details>
            <a href={appUrl}>Explore App</a>
            <a href="/research">Research</a>
            <a href="/certle">Certle</a>
            <a href={'/faq' + suffix} aria-current={faq ? 'page' : undefined}>FAQ</a>
          </nav>
        )}
      </header>
      {faq ? <FrequentlyAskedQuestions home={home} /> : schools ? <SchoolGuide home={home} suffix={suffix} /> : (
      <main className="layout">
        <div inert={full} className="opening">
          {detail ? (
            <section className="guideIntro">
              <a href={home}>
                <ArrowLeft size={16} />
                Back to Nextstepuni
              </a>
              <div>
                <h1>{tabs[page].label}</h1>
                <p>{guides[page]}</p>
              </div>
            </section>
          ) : (
            <Introduction waitlist={waitlist} />
          )}
        </div>
        <section id="try" aria-label={detail ? tabs[page].label : 'Try the tools'} tabIndex={-1}>
          {!detail && (
            <label className="mobileToolPicker">
              Choose a tool
              <select value={n} onChange={(event) => pick(Number(event.target.value))}>
                {names.map((name, i) => <option key={name} value={i}>{name}</option>)}
              </select>
            </label>
          )}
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
                  {subjectNotice ?? (n === 3 || n === 5 || n === 6 ? (
                    <>
                      {n === 3 ? 'Sample timetable' : n === 5 ? 'Sample grades' : 'Sample student'}
                      <span className="statusLead"> · No account needed</span>
                    </>
                  ) : (
                    <>
                      <span className="statusLead">Biology and Maths · </span>No account needed
                    </>
                  ))}
                </span>
              </div>
              <button aria-label={full ? 'Exit full screen' : 'Full screen'} onClick={() => expand(!full)}>
                {full ? <Minimize2 /> : <Maximize2 />}
              </button>
            </div>
            {surface}
          </div>
        </section>
        {detail ? <ToolExample id={id} full={full} /> : (
          <div className="productEvidence" inert={full}>
            <ResearchExample />
            <div className="productJoin">
              <h2>Public beta opens in {betaMonth}.</h2>
              <button type="button" className="openApp" aria-haspopup="dialog" onClick={() => waitlist.current?.click()}>
                Join waitlist <ArrowRight size={17} aria-hidden="true" />
              </button>
            </div>
          </div>
        )}
      </main>
      )}
      <footer className="end" inert={full}>
        <a href="/privacy.html">Privacy</a>
        <a href="/terms.html">Terms</a>
      </footer>
    </div>
  );
}
