import React from 'react';
import { ArrowLeft, LockKeyhole, Moon, Sun } from 'lucide-react';
import IllustrationTheme from '../../IllustrationTheme';
import ThemeArtwork from '../../ThemeArtwork';
import type { ToolIconKey } from '../../ToolIconBlob';
import { NavigationIcon } from '../../navigation/NavigationIcon';
import LaunchpadToolCard from '../../launchpad/LaunchpadToolCard';
import PhoneLaunchpad, { type PhoneLaunchpadTool } from '../../launchpad/PhoneLaunchpad';
import '../student-demo.css';

type DemoTool = PhoneLaunchpadTool & { id: ToolIconKey; slug: string };
interface StudentDemoProps {
  tools: DemoTool[];
  current?: DemoTool;
  home: string;
  phone: boolean;
  dark: boolean;
  onTheme: () => void;
  children: React.ReactNode;
}

const dealer = '/assets/star-crew/companions/card-dealer.png';
const shortcuts = [
  ['mark-bank', 'marks'],
  ['planner', 'planner'],
  ['topic-atlas', 'atlas'],
  ['paper-trail', 'papers'],
  ['command-word-reflex', 'target'],
  ['points-passport', 'passport'],
  ['future-finder', 'directions'],
] as const;
const members = [['Modules', 'modules'], ['My Progress', 'progress'], ['My Island', 'island']] as const;

/** The real student Launchpad and tools, without mounting an authenticated app or requesting a profile. */
export default function StudentDemo({ tools, current, home, phone, dark, onTheme, children }: StudentDemoProps) {
  function open(id: string) {
    const tool = tools.find(t => t.id === id);
    if (tool) location.hash = tool.slug;
  }
  const note = <p className="demoSubjects">Try Biology and Maths as a sixth-year student. No account needed.</p>;
  return (
    <div className="concept studentDemo">
      <IllustrationTheme />
      <aside className="demoSidebar">
        <a className="brand" href={home}>nextstepuni</a>
        <nav aria-label="Student workspace">
          <a href="#launchpad" aria-current={!current ? 'page' : undefined}>
            <NavigationIcon name="compass" />Launchpad
          </a>
          {shortcuts.map(([slug, icon]) => (
            <a key={slug} href={'#' + slug} aria-current={current?.slug === slug ? 'page' : undefined}>
              <NavigationIcon name={icon} />{slug === 'command-word-reflex' ? 'Command words' : tools.find(t => t.slug === slug)?.title}
            </a>
          ))}
        </nav>
        <section aria-label="Locked in the demo">
          <h2>Full app</h2>
          {members.map(([name, icon]) => (
            <div key={name}><NavigationIcon name={icon} />{name}<LockKeyhole size={15} aria-hidden="true" /></div>
          ))}
        </section>
        <div className="demoProfile">
          <ThemeArtwork src="/assets/star-crew/companions/wayfinder.png" transparentBackground alt="" />
          <div>Sample student<small>Sixth year</small></div>
        </div>
      </aside>
      <main id="student-demo" tabIndex={-1}>
        <header className="demoTop">
          <a href={current ? '#launchpad' : home}>
            <ArrowLeft size={18} aria-hidden="true" />{current ? 'Launchpad' : 'Exit demo'}
          </a>
          <h1>{current?.title ?? 'Student demo'}</h1>
          <button type="button" className="demoTheme" aria-label={dark ? 'Light mode' : 'Dark mode'} onClick={onTheme}>
            {dark ? <Sun size={18} /> : <Moon size={18} />}
          </button>
          <button className="demoSubscribe" type="button" disabled title="Subscriptions coming soon" aria-label="Subscribe (coming soon)">
            <LockKeyhole size={15} aria-hidden="true" />Subscribe
          </button>
        </header>
        {current ? (
          <section id="try" aria-label={current.title}>{children}</section>
        ) : (
          <section className="demoLaunchpad" aria-label="Launchpad">
            {phone ? <PhoneLaunchpad tools={tools} dealer={dealer} guide={note} onOpen={open} /> : (
              <div className="lp7-catalogue">
                <div className="lp7-intro">
                  <div className="lp7-intro-copy">
                    <h2>Your Launchpad</h2>
                    {note}
                  </div>
                  <ThemeArtwork className="lp7-dealer" src={dealer} transparentBackground alt="" />
                </div>
                <ul className="lp7-tools" aria-label="Tools">
                  {tools.map(tool => (
                    <li key={tool.id}>
                      <LaunchpadToolCard tool={tool.id} title={tool.title} description={tool.description}
                        locked={false} pending={false} onClick={() => open(tool.id)} />
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </section>
        )}
      </main>
    </div>
  );
}
