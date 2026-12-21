import React from 'react';
import { ArrowLeft, ChartNoAxesColumn, Compass, House, LockKeyhole, Map, Moon, Sun, Timer } from 'lucide-react';
import { useMobileAppDesign } from '../../../hooks/useMobileAppDesign';
import { SoundEffects } from '../../kobra-navigation-runtime';
import DemoAccountMenu from './DemoAccountMenu';
import IllustrationTheme from '../../IllustrationTheme';
import ThemeArtwork from '../../ThemeArtwork';
import type { ToolIconKey } from '../../ToolIconBlob';
import { ALL_COURSES, categoryTitles } from '../../../courseData';
import StudentHomeContent from '../../StudentHomeContent';
import { TabBar } from '../../ui/Bars';
import { Menu } from '../../ui/Menu';
import { SearchField } from '../../ui/Field';
import { matchesToolSearch } from '../../launchpadSearch';
import { catalogue } from './demoCatalogue';
import '../../navigation/sidebar.css';
import { NavigationIcon, type NavigationIconName } from '../../navigation/NavigationIcon';
import { ToolArtwork } from '../../launchpad/ToolMasthead';
import LaunchpadToolCard from '../../launchpad/LaunchpadToolCard';
import PhoneLaunchpad from '../../launchpad/PhoneLaunchpad';
import { Sheet } from '../../ui/Sheet';
import { shakeLockedControl } from '../../ui/LockedButton';
import { betaMonth } from '../Waitlist';
import '../student-demo.css';

interface StudentDemoProps {
  route: string;
  current?: typeof catalogue[number];
  home: string;
  phone: boolean;
  dark: boolean;
  onTheme: () => void;
  children: React.ReactNode;
}

const dealer = '/assets/star-crew/companions/card-dealer.png';
type Feature = { title: string; description: string; art?: string; tool?: ToolIconKey };
const features = {
  modules: {
    title: 'Modules', art: 'thinker',
    description: 'Work through short lessons on how to study, from remembering what you read to preparing for an exam. Pick up where you left off and see the research behind each lesson.',
  },
  progress: {
    title: 'My Progress', art: 'wayfinder',
    description: 'See how often you’ve practised each subject and how your confidence has changed. Compare weeks or months to decide what to work on next.',
  },
  island: {
    title: 'My Island', art: 'islander',
    description: 'Earn Journey Points when you study or finish a lesson. Spend them on tiles to build your own island and uncover stories and stickers for your Fieldbook.',
  },
  paths: {
    title: 'Learning Paths', art: 'wayfinder',
    description: 'Follow a sequence of short modules to build a skill, such as planning your revision or preparing for an exam.',
  },
} as const;

const phoneTabs = [
  { id: 'home', label: 'Home', icon: House },
  { id: 'progress', label: 'Progress', icon: ChartNoAxesColumn, locked: true },
  { id: 'study-session', label: 'Study', icon: Timer },
  { id: 'island', label: 'Journey', icon: Map, locked: true },
  { id: 'launchpad', label: 'Launch', icon: Compass },
];

const categories = [
  { value: 'all', label: 'All tools' },
  { value: 'understand', label: 'Understand' },
  { value: 'practice', label: 'Practice' },
  { value: 'plan', label: 'Plan' },
  { value: 'track', label: 'Track' },
];

function DemoLaunchpad({ phone, explain }: { phone: boolean; explain: (item: Feature) => void }) {
  const [query, setQuery] = React.useState('');
  const [category, setCategory] = React.useState('all');
  const results = catalogue.filter(t => (category === 'all' || t.tag === category) && matchesToolSearch(t, query));
  function open(id: string) {
    const tool = catalogue.find(t => t.id === id);
    if (!tool) return;
    if (tool.locked) explain({ title: tool.title, description: tool.description, tool: tool.id });
    else location.hash = tool.slug;
  }
  const note = <p className="demoSubjects">Try six tools with Biology and Maths as your subjects.</p>;
  return (
    <section className="demoLaunchpad" aria-label="Launchpad">
      {phone ? <PhoneLaunchpad tools={catalogue} dealer={dealer} guide={note} onOpen={open} /> : (
        <div className="lp7-catalogue">
          <div className="lp7-intro">
            <div className="lp7-intro-copy">
              <h2>Your Launchpad</h2>
              {note}
            </div>
            <ThemeArtwork className="lp7-dealer" src={dealer} transparentBackground alt="" />
          </div>
          <div className="lp7-find">
            <SearchField label="Find a tool or task" placeholder="Find a tool or task" value={query} onChange={event => setQuery(event.target.value)} />
            <Menu label="Launchpad categories" className="lp7-cat" value={category} options={categories} onChange={setCategory} />
          </div>
          {!results.length && <p role="status" className="t-sub">No tools found. Try another search or category.</p>}
          <ul className="lp7-tools" aria-label="Tools">
            {results.map(tool => (
              <li key={tool.id}>
                <LaunchpadToolCard tool={tool.id} title={tool.title} description={tool.description}
                  locked={tool.locked} lockedReason={tool.lockedReason} pending={false} onClick={() => open(tool.id)} />
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}

// Signed-out navigation uses the student's frame and icons without the
// account provider, saved sidebar preferences or live notification feed.
export default function StudentDemo({ route, current, home, phone, dark, onTheme, children }: StudentDemoProps) {
  const [feature, setFeature] = React.useState<Feature>(features.modules);
  const [showFeature, setShowFeature] = React.useState(false);
  const [collapsed, setCollapsed] = React.useState(false);
  const [updates, setUpdates] = React.useState(false);
  const compact = useMobileAppDesign() || phone;
  const SoundScope = typeof globalThis.AudioContext === 'function' ? SoundEffects : React.Fragment;
  const account = <DemoAccountMenu phone={phone} home={home} dark={dark} onTheme={onTheme} />;
  const studying = route === 'study-session';
  const launch = route === 'launchpad' || (!current && catalogue.some(t => t.slug === route));
  const welcome = !launch && !studying && !current;
  const place = welcome ? 'home' : studying ? 'study-session' : 'launchpad';
  const active = current && ['planner', 'mark-bank', 'topic-atlas', 'paper-trail'].includes(current.slug) ? current.slug : place;
  function explain(item: Feature) {
    setFeature(item);
    setShowFeature(true);
  }
  function go(id: string) {
    if (id === 'progress' || id === 'island' || id === 'modules' || id === 'paths') explain(features[id]);
    else location.hash = id;
  }
  function row(id: string, title: string, icon: NavigationIconName, locked = false) {
    return (
      <button type="button" className="nsu-nav-button nsu-nav-item" data-sound={locked ? 'blocked' : 'select'} aria-label={title} title={collapsed ? title : undefined}
        data-active={active === id || undefined} aria-current={active === id ? 'page' : undefined}
        aria-haspopup={locked ? 'dialog' : undefined} onClick={() => go(id)}>
        <span className="nsu-nav-symbol"><NavigationIcon name={icon} active={active === id} /></span>
        <span className="nsu-nav-label">{title}</span>
        {locked && <span className="demoLock" aria-hidden="true"><LockKeyhole size={15} /></span>}
      </button>
    );
  }
  return (
    <SoundScope><div className="concept studentDemo" data-folded={collapsed || undefined} onClickCapture={event => {
      const target = event.target as Element;
      // Hashes navigate the demo. Keep jumps within a tool inside its own scroll pane.
      if (target.closest('a[href="#workload"]')) {
        event.preventDefault();
        document.getElementById('workload')?.scrollIntoView({ block: 'nearest' });
      }
      const button = target.closest('button');
      const lock = button?.querySelector('.demoLock, .ui-tab-lock, .demoLaunchpad .lp7-tool-meta svg, .demoLaunchpad .lpp-lock');
      if (lock) shakeLockedControl(lock);
    }}>
      <IllustrationTheme />
      {!phone && <aside className="demoSidebar nsu-kobra-nav" data-slot="sidebar" data-state={collapsed ? 'collapsed' : 'expanded'}>
        <div className="nsu-nav-header">
          <div className="nsu-nav-brand-row">
            <a className="nsu-nav-wordmark" data-sound="select" href="#home" aria-label="Nextstepuni home" hidden={collapsed}>nextstepuni<span className="nsu-nav-wordmark-stop">.</span></a>
            <button type="button" className="nsu-nav-collapse" data-sound={collapsed ? 'open' : 'close'} onClick={() => setCollapsed(!collapsed)}
              aria-expanded={!collapsed} aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}><NavigationIcon name="panel" /></button>
          </div>
        </div>
        <nav className="nsu-nav-content" aria-label="Main navigation">
          {row('home', 'Home', 'home')}
          {row('modules', 'Modules', 'modules', true)}
          {row('study-session', 'Study session', 'timer')}
          {row('progress', 'My Progress', 'progress', true)}
          {row('island', 'My Island', 'island', true)}
          <h2 className="nsu-nav-group-label">Workspace</h2>
          {row('launchpad', 'Launchpad', 'compass')}
          {row('mark-bank', 'Mark Bank', 'marks')}
          {row('planner', 'Planner', 'planner')}
          {row('topic-atlas', 'Topic Atlas', 'atlas')}
          {row('paper-trail', 'Paper Trail', 'papers')}
        </nav>
        <div className="nsu-nav-footer">
          <button type="button" className="nsu-nav-updates" aria-label="Updates" onClick={() => setUpdates(true)}>
            <NavigationIcon name="bell" /><span className="nsu-nav-updates-label">Updates</span>
          </button>
          {account}
        </div>
      </aside>}
      <div id="student-demo" tabIndex={-1} className={welcome ? 'demoHome' : undefined}>
        <header className="demoTop">
          <a href={current ? '#launchpad' : welcome ? home : '#home'}>
            <ArrowLeft size={18} aria-hidden="true" />{current ? 'Launchpad' : welcome ? 'Exit demo' : 'Home'}
          </a>
          {!welcome && <h1>{current?.title ?? (studying ? 'Study session' : 'Launchpad')}</h1>}
          <button type="button" className="demoTheme" data-sound={dark ? 'toggleOff' : 'toggleOn'} aria-label={dark ? 'Light mode' : 'Dark mode'} onClick={onTheme}>
            {dark ? <Sun size={18} /> : <Moon size={18} />}
          </button>
          <button className="demoSubscribe" type="button" disabled title="Subscriptions coming soon" aria-label="Subscribe (coming soon)">
            <LockKeyhole size={15} aria-hidden="true" />Subscribe
          </button>
        </header>
        {welcome ? (
          <StudentHomeContent layout={compact ? 'phone' : 'desk'} userName="Alex" allCourses={ALL_COURSES}
            categoryTitles={categoryTitles} userProgress={{}}
            mobileAccountAction={phone ? account : undefined}
            onGoToStudy={() => go('study-session')} onGoToDashboard={() => go('progress')}
            onSelectModule={() => go('modules')} onGoToModules={() => go('modules')}
            onGoToLearningPaths={() => go('paths')} onGoToJourney={() => go('island')}
            onGoToInnovationZone={() => go('launchpad')} />
        ) : launch ? (
          <DemoLaunchpad phone={compact} explain={explain} />
        ) : (
          <section id="try" aria-label={current?.title ?? 'Study session'}>{children}</section>
        )}
        {phone && (welcome || launch) && <div className="demoTabs frame-float"><TabBar label="Main navigation" items={phoneTabs} current={place} onSelect={go} /></div>}
      </div>
      <Sheet open={showFeature} onClose={() => setShowFeature(false)} title={feature.title}
        className="demoFeatureCard">
        {feature.tool ? <ToolArtwork tool={feature.tool} /> :
          <ThemeArtwork src={`/assets/star-crew/companions/${feature.art}.png`} transparentBackground alt="" />}
        <p className="t-body">{feature.description}</p>
        <p className="t-sub"><LockKeyhole size={16} aria-hidden="true" />Available in the full app from {betaMonth}.</p>
      </Sheet>
      <Sheet open={updates} onClose={() => setUpdates(false)} title="Updates">
        <p className="t-body">The public beta opens in {betaMonth}. All subjects will be available then.</p>
        <a className="t-row" href={home}>Exit demo</a>
      </Sheet>
    </div></SoundScope>
  );
}
