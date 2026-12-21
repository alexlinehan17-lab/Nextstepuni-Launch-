import React, { useEffect, useRef, useState } from 'react';

import { markAppPhoneDesign } from '../../../hooks/useMobileAppDesign';
import { COPY, type PlaygroundTabId } from '../copy';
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
import PublicHeader, { icons, slugs } from './PublicHeader';
import { usePublicTheme } from '../usePublicTheme';
import { ToolExample } from './LandingSections';
import StarJumpFooter from './StarJumpFooter';
import OurStory from './OurStory';
import StudentDemo from './StudentDemo';
import { demoTool } from './demoCatalogue';
import { SchoolGuide } from './SchoolPreview';
import FrequentlyAskedQuestions from './FrequentlyAskedQuestions';
import Waitlist, { betaMonth } from '../Waitlist';
import {
  ArrowUpRight,
  ArrowLeft,
  CalendarDays,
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
const tabs = COPY.playground.tabs;
const guides = [
  'A mark tells you how you did. The scheme shows you what to work on. Answer a question from memory, check each marking point and choose what you’d like to practise again.',
  'See how long a paper is and where the marks go before you sit it. Choose Biology or Maths, then open a year to read the questions and the marking scheme side by side.',
  'When one topic keeps catching you out, practise it across several years. Pick a Biology or Maths topic, compare how the questions change and open a marking scheme to check your answer.',
  'Turn a list of subjects into a week you can follow. Try moving between the week and day views, then open a study block to start a session.',
  'You can know the topic and still miss the point of the question. Pick out the command word, then check what kind of answer the examiner is looking for.',
  'See which subjects make a difference to your total. Try changing a grade, then compare the results before deciding where to put your study time.',
  'Start with what you enjoy doing. Future Finder uses your interests and values to suggest options, then lets you check course requirements and compare your favourites.',
];
const schools = /^\/tools\/school-dashboards\/?$/.test(location.pathname);
const page = slugs.findIndex(slug => slug === location.pathname.split('/')[2]);
const detail = page !== -1;
const faq = /^\/faq\/?$/.test(location.pathname);
const app = location.pathname.startsWith('/landing') && new URLSearchParams(location.search).has('app');
if (app) markAppPhoneDesign();
const demoRoute = () => location.hash.slice(1) || 'home';
document.title = (app ? 'Student demo' : faq ? 'Frequently asked questions' : schools ? 'School dashboards' : detail ? tabs[page].label : 'Study and guidance grounded in research') + ' | Nextstepuni';

function Introduction({ waitlist, suffix }: { suffix: string; waitlist: React.Ref<HTMLButtonElement> }) {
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
          <a className="exploreTools" href={'/research' + suffix}>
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
    [dark, theme] = usePublicTheme(),
    [full, expand] = useState(false);
  const suffix = dark ? '' : '?light';
  const toolUrl = (i: number) => '/tools/' + slugs[i] + suffix;
  const home = '/landing' + suffix;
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
    if (scroll)
      requestAnimationFrame(() => {
        const stage = document.getElementById('try');
        stage?.focus({ preventScroll: true });
        stage?.scrollIntoView({ block: 'start' });
      });
  }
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
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') expand(false); };
    window.addEventListener(DEMO_EVENT, demo);
    window.addEventListener('keydown', esc);
    return () => {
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
    <>
    <div className={'concept ' + (detail ? 'guide' : 'home') + (full ? ' expanded' : '')}>
      <IllustrationTheme />
      <PublicHeader dark={dark} onTheme={() => theme(!dark)} page={page} full={full} />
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
            <Introduction waitlist={waitlist} suffix={suffix} />
          )}
        </div>
        <section id="try" className={full ? 'frame-takeover' : undefined} aria-label={detail ? tabs[page].label : 'Try the tools'} tabIndex={-1}>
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
            <OurStory />
          </div>
        )}
      </main>
      )}
      {(faq || schools || detail) && <footer className="end" inert={full}>
        <a href="/privacy.html">Privacy</a>
        <a href="/terms.html">Terms</a>
      </footer>}
    </div>
    {!faq && !schools && !detail && !full && <StarJumpFooter dark={dark} onJoin={()=>waitlist.current?.click()} />}
    </>
  );
}
