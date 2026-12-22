import React, { useEffect, useRef, useState } from 'react';
import { publicHref } from '../publicRoutes';
import { COPY } from '../copy';
import { APP_URL } from '../theme';
import { demoTool } from './demoCatalogue';
import {
  ArrowUpRight,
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
} from 'lucide-react';
import {
  NavigationMenu as Nav,
  NavigationMenuList as List,
  NavigationMenuContent as Panel,
  NavigationMenuItem as Item,
  NavigationMenuLink as Link,
  NavigationMenuTrigger as Trigger,
} from '../NavigationMenu';
export const slugs = [
  'mark-bank',
  'paper-trail',
  'topic-atlas',
  'planner',
  'command-word-reflex',
  'points-passport',
  'future-finder',
] as const;
export const icons = [Layers, Files, Map, CalendarDays, ScanText, Calculator, Compass];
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
const menuOrder = [0, 1, 2, 4, 3, 5, 6];
function OpenApp({ href }: { href: string }) {
  return (
    <a className="openApp" href={href}>
      Open the app <ArrowUpRight size={17} aria-hidden="true" />
    </a>
  );
}

type HeaderProps = {
  dark: boolean;
  onTheme: () => void;
  full?: boolean;
  page?: number;
};

export default function PublicHeader({ dark, onTheme, full = false, page = -1 }: HeaderProps) {
  const [menu, toggle] = useState(false);
  const menuButton = useRef<HTMLButtonElement>(null);
  const suffix = dark ? '' : '?light';
  const home = '/landing' + suffix;
  const appUrl = '/landing?app' + (dark ? '' : '&light');
  const toolUrl = (i: number) => publicHref('/tools/' + slugs[i], dark);
  const detail = page !== -1;
  const current = (path: string): 'page' | undefined => (location.pathname.split('/')[1] === path ? 'page' : undefined);
  useEffect(() => {
    if (!menu) return;
    const dismiss = (e: PointerEvent) => {
      if (!(e.target as Element).closest('.mast')) toggle(false);
    };
    const close = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        menuButton.current?.focus();
        toggle(false);
      }
    };
    document.addEventListener('pointerdown', dismiss);
    window.addEventListener('keydown', close);
    return () => {
      document.removeEventListener('pointerdown', dismiss);
      window.removeEventListener('keydown', close);
    };
  }, [menu]);
  function links(Entry: 'a' | typeof Link = Link) {
    return (
      <>
        {menuOrder.map((i) => {
          const Icon = icons[i];
          return (
            <Entry className="choice" key={i} href={toolUrl(i)} aria-current={page === i ? 'page' : undefined}>
              <strong>
                <Icon size={17} aria-hidden="true" />
                {tabs[i].label}
              </strong>
              <span>{descriptions[i]}</span>
            </Entry>
          );
        })}
        <Entry
          className="choice"
          href={publicHref('/tools/school-dashboards', dark)}
          aria-current={location.pathname.startsWith('/tools/school-dashboards') ? 'page' : undefined}
        >
          <strong>
            <School size={17} aria-hidden="true" />
            School dashboards
          </strong>
          <span>See how teachers and guidance counsellors can support students.</span>
        </Entry>
      </>
    );
  }
  return (
    <header className="mast" inert={full}>
      <a href={home} className="brand">
        nextstepuni
      </a>
      <div className="desktopNav">
        <Nav aria-label="Primary" align="center">
          <List>
            <Item>
              <Trigger>Tools</Trigger>
              <Panel>
                <div className="choices">{links()}</div>
              </Panel>
            </Item>
            <Item>
              <Link className="direct" href={appUrl}>
                Explore App
              </Link>
            </Item>
            <Item>
              <Link className="direct" href={publicHref('/research', dark)} aria-current={current('research')}>
                Research
              </Link>
            </Item>
            <Item>
              <Link className="direct" href={publicHref('/certle', dark)} aria-current={current('certle')}>
                Certle
              </Link>
            </Item>
            <Item>
              <Link className="direct" href={publicHref('/faq', dark)} aria-current={current('faq')}>
                FAQ
              </Link>
            </Item>
          </List>
        </Nav>
      </div>
      <div className="actions">
        <button aria-label={dark ? 'Light mode' : 'Dark mode'} onClick={onTheme}>
          {dark ? <Sun /> : <Moon />}
        </button>
        {detail ? (
          <OpenApp href={appUrl + '#' + (demoTool(slugs[page]) ? slugs[page] : 'launchpad')} />
        ) : (
          <a className="loginLink" href={APP_URL}>
            Sign in
          </a>
        )}
        <button
          ref={menuButton}
          className="burger"
          aria-expanded={menu}
          aria-label="Menu"
          onClick={() => toggle(!menu)}
        >
          {menu ? <X /> : <Menu />}
        </button>
      </div>
      {menu && (
        <nav className="mobileNav" aria-label="Mobile">
          <details>
            <summary>Tools</summary>
            {links('a')}
          </details>
          <a href={appUrl}>Explore App</a>
          <a href={publicHref('/research', dark)} aria-current={current('research')}>
            Research
          </a>
          <a href={publicHref('/certle', dark)} aria-current={current('certle')}>
            Certle
          </a>
          <a href={publicHref('/faq', dark)} aria-current={current('faq')}>
            FAQ
          </a>
        </nav>
      )}
    </header>
  );
}
