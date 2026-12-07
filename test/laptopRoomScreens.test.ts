/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Every other laptop screen uses the room (area 12d, piece 5). Alex, 29 Nov 2026, shown every student laptop
 * screen today and spread out: "I think wow, amazing they all look better in the Spread out view, so implement
 * that". The rule: the room beside the sidebar less 48px at each side, up to 1280px (index.css --page-w); the
 * extra room goes to more cards to a row, a character or cover at a real size, or two halves centred on each
 * other; no card or control grows; a bar spans the same width as its page. Phones and iPads do not change, so
 * each rule here is scoped to the laptop.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, test } from 'vitest';

const read = (path: string) => readFileSync(join(process.cwd(), path), 'utf8').replace(/\/\*[\s\S]*?\*\//g, ' ');
const ruleIn = (css: string, selector: string) => {
  const at = css.indexOf(`${selector} {`);
  expect(at, `${selector} has a rule`).toBeGreaterThanOrEqual(0);
  return css.slice(at, css.indexOf('}', at));
};

describe('the frame owns the laptop page', () => {
  const frame = read('components/ui/frame.css');

  test('.frame-laptop-page is the room less --page-m at each side, up to the cap, centred', () => {
    const rule = ruleIn(frame, '.frame-laptop-page');
    expect(rule).toMatch(/max-width:\s*var\(--page-max\)/);
    expect(rule).toMatch(/padding-inline:\s*var\(--page-m\)/);
    expect(rule).toMatch(/margin-inline:\s*auto/);
  });

  test('a tool\'s own column rules stand aside for it (today\'s columns stay for tools not yet on it, and iPads)', () => {
    expect(ruleIn(read('components/launchpad/launchpad.css'), '.launchpad-approved:not(.frame-laptop-page)')).toMatch(/max-width:\s*1140px/);
    expect(read('components/launchpad/catalogue.css')).toMatch(/\.lp7-host > main\.launchpad-approved:not\(\.frame-laptop-page\) \{ max-width: 952px !important; \}/);
  });
});

describe('the Launchpad (the survey\'s section 6)', () => {
  const css = read('components/launchpad/catalogue.css');

  test('four of today\'s boxes to a row once the page has the room, the card dealer a little larger', () => {
    expect(ruleIn(css, '.frame-laptop-page .lp7-catalogue')).toMatch(/container:\s*lp7-catalogue \/ inline-size/);
    expect(css).toMatch(/@container lp7-catalogue \(min-width: \d+px\) \{\s*\.frame-laptop-page \.lp7-tools \{ grid-template-columns: repeat\(4, minmax\(0, 1fr\)\); \}/);
    expect(ruleIn(css, '.frame-laptop-page .lp7-dealer')).toMatch(/width:\s*148px;\s*height:\s*148px/);
  });
});

describe('Paper Trail (the survey\'s sections 1 and 2)', () => {
  const css = read('components/PaperTrail/paper-kobra.css');
  const desk = '.paper-trail-host:not(.mobile-editorial)';

  test('on a laptop the archive uses the page: two halves, 5 to 6, 96px apart', () => {
    expect(ruleIn(css, `${desk} .pt-archive:is(.pt-home, .pt-selection)`)).toMatch(/max-width:\s*none/);
    expect(ruleIn(css, `${desk} .pt-cols`)).toMatch(/grid-template-columns:\s*minmax\(0, 5fr\) minmax\(0, 6fr\);\s*column-gap:\s*96px/);
  });

  test('the two halves are centred on each other: each is the screen under the bar, its content in the middle', () => {
    expect(ruleIn(css, '.pt-lead')).toMatch(/min-height:\s*calc\(100dvh - var\(--pt-shell-top, 73px\)\);[^}]*justify-content:\s*center/);
    expect(ruleIn(css, `${desk} .pt-side`)).toMatch(/min-height:\s*calc\(100dvh - var\(--pt-shell-top, 73px\)\);[^}]*justify-content:\s*center/);
  });

  test('the character and the two covers take a real size; an iPad keeps today\'s bar column', () => {
    expect(ruleIn(css, `${desk} .pt-lead .pt-top-art`)).toMatch(/width:\s*208px;\s*height:\s*208px/);
    expect(ruleIn(css, `${desk} .pt-side .pt-pair`)).toMatch(/repeat\(2, minmax\(0, 1fr\)\)/);
    expect(ruleIn(css, '.paper-trail-host.mobile-editorial .lp-navigation-column')).toMatch(/868px/);
  });
});

describe('My Progress (the survey\'s sections 3 and 4)', () => {
  test('on a laptop the column is the laptop page', () => {
    expect(ruleIn(read('components/dashboard/progress/my-progress.css'), '.mp-page--desk .mp-col')).toMatch(/width:\s*var\(--page-w\)/);
  });
});

describe('a module world (the survey\'s section 5)', () => {
  const css = read('components/module-cards.css');

  test('on a laptop a world\'s page is the laptop page; the library keeps its own column', () => {
    expect(ruleIn(css, '.mw-page--desk .mw-col')).toMatch(/width:\s*var\(--page-w\)/);
    expect(ruleIn(css, '.modules-shell.mw-page--desk .mw-col')).toMatch(/width:\s*min\(1200px, 100% - 2 \* var\(--space-12\)\)/);
  });

  test('the drawing and words get a little more width, the modules beside them', () => {
    expect(ruleIn(css, '.mw-world--desk .mw-wcols')).toMatch(/grid-template-columns:\s*clamp\(300px, 33\.3%, 360px\) minmax\(0, 1fr\);\s*column-gap:\s*clamp\(56px, 9%, 96px\)/);
    expect(ruleIn(css, '.mw-world--desk .mw-wlead .mw-wlead-art')).toMatch(/margin-left:\s*0/);
  });
});

describe('Mark Bank (the survey\'s sections 7 and 8)', () => {
  const css = read('components/MarkBank/mark-bank-library.css');

  test('the library uses the laptop page; no button grows: the practice half 528px, the topic panel 320px', () => {
    expect(ruleIn(css, '.frame-laptop-page .mb-library')).toMatch(/max-width:\s*none/);
    expect(ruleIn(css, '.frame-laptop-page .mb-page.mb-cols')).toMatch(/grid-template-columns:\s*minmax\(0, 1fr\) 320px;\s*gap:\s*96px/);
    expect(ruleIn(css, '.frame-laptop-page .mb-page.mb-cols:has(.mb-now)')).toMatch(/grid-template-columns:\s*528px minmax\(320px, 1fr\);\s*gap:\s*clamp\(56px, 100% - 528px - 320px, 96px\)/);
  });

  test('an iPad keeps today\'s 904px column and bar; the practice run keeps its own column', () => {
    expect(ruleIn(css, '.mark-bank-host.mobile-editorial .lp-navigation-column')).toMatch(/904px/);
    expect(ruleIn(read('components/MarkBank/practice-card.css'), '.mb-practice')).toMatch(/--mb-col:\s*904px/);
  });
});

describe('Planner (the survey\'s sections 9 and 10)', () => {
  test('the six days three to a row once the week\'s column has the room, two on a narrower page as today', () => {
    const css = read('components/launchpad/planner.css');
    expect(ruleIn(css, '.frame-laptop-page .pl7-week-col')).toMatch(/container:\s*pl7-week \/ inline-size/);
    expect(css).toMatch(/@container pl7-week \(min-width: 700px\) \{\s*\.frame-laptop-page \.pl7-days \{ grid-template-columns: repeat\(3, minmax\(0, 1fr\)\); \}/);
  });
});

describe('Topic Atlas (the survey\'s sections 11 and 12; piece 4: its bar did not line up with its page)', () => {
  test('Paper Trail\'s own atlas view does not add its 24px inside the laptop page', () => {
    expect(ruleIn(read('components/PaperTrail/paper-kobra.css'), '.paper-trail-host:not(.mobile-editorial) .pt-study-surface')).toMatch(/padding-inline:\s*0/);
  });
});

describe('Points Passport (the survey\'s sections 13 and 14)', () => {
  test('the table and the note share the page; the points card\'s bar takes the wider half', () => {
    const css = read('components/points-passport-7.css');
    expect(ruleIn(css, '.frame-laptop-page .pp7-split')).toMatch(/grid-template-columns:\s*minmax\(0, 1fr\) clamp\(270px, 31\.5%, 340px\);\s*gap:\s*clamp\(56px, 9%, 96px\)/);
    expect(ruleIn(css, '.frame-laptop-page .pp7-hero .ui-paper-face')).toMatch(/grid-template-columns:\s*minmax\(0, 1fr\) minmax\(400px, 1\.3fr\);\s*gap:\s*64px/);
  });
});

describe('Future Finder (the survey\'s sections 15 and 16)', () => {
  test('two halves centred on each other; the route choices and the question\'s card keep today\'s size', () => {
    const css = read('components/future-finder-7.css');
    expect(ruleIn(css, '.frame-laptop-page .ff7-intro')).toMatch(/align-items:\s*center/);
    expect(ruleIn(css, '.frame-laptop-page .ff7-discovery')).toMatch(/grid-template-columns:\s*minmax\(220px, 1fr\) 628px;[^}]*align-items:\s*center/);
    expect(css).toMatch(/\.ff7-intro \{ display: grid; grid-template-columns: minmax\(0, 1fr\) 400px;/);
  });
});

describe('Coursework Studio (the survey\'s section 19)', () => {
  test('the list of projects keeps its width; the page beside it uses the room with a readable line', () => {
    const css = read('components/CourseworkStudio/coursework-7.css');
    expect(css).toMatch(/\.cw7-layout \{ display: grid; grid-template-columns: 220px minmax\(0, 1fr\);/);
    expect(ruleIn(css, '.frame-laptop-page .cw7-main')).toMatch(/padding-left:\s*64px/);
    expect(ruleIn(css, '.frame-laptop-page .cw7-main .cw7-lead')).toMatch(/max-width:\s*64ch/);
  });
});

describe('Command-Word Reflex (the survey\'s sections 21 and 22)', () => {
  test('the opening\'s halves centred on each other; a question spans the page, its line the survey\'s 920px', () => {
    const css = read('components/CommandWordReflex/command-word-7.css');
    expect(ruleIn(css, '.frame-laptop-page .cr7-home')).toMatch(/align-items:\s*center/);
    expect(css).toMatch(/\.cr7-home \{ display: grid; grid-template-columns: minmax\(0, 1fr\) 380px;/);
    expect(ruleIn(css, '.frame-laptop-page .cr7-play')).toMatch(/max-width:\s*none/);
    // The approved survey's measure (cwr-2): 920px at the question's 24px, about 85 characters. 80ch measured about
    // 105 here. It is written in the question's own type size, so the two numbers must stay a pair.
    expect(ruleIn(css, '.frame-laptop-page .cr7-play .cr7-stem')).toMatch(/max-width:\s*calc\(920em \/ 24\)/);
    expect(ruleIn(css, '.cr7-stem')).toMatch(/font-size:\s*24px/);
  });
});

describe('Comeback Engine (the survey\'s sections 23 and 24)', () => {
  test('a question step: two halves once the page has the room, the choices at today\'s 572px', () => {
    const css = read('components/comeback/comeback-7.css');
    expect(ruleIn(css, '.frame-laptop-page .cb7')).toMatch(/container:\s*cb7 \/ inline-size/);
    expect(css).toMatch(/@container cb7 \(min-width: 1000px\) \{\s*\.frame-laptop-page \.cb7-step:has\(\.cb7-choices\) \{ display: grid; grid-template-columns: minmax\(0, 1fr\) 572px;/);
    expect(ruleIn(css, '.frame-laptop-page .cb7-step:has(.cb7-choices) > .cb7-main')).toMatch(/display:\s*contents/);
  });
});

describe('How They Did It (the survey\'s sections 25 and 26)', () => {
  test('the story sheet up to 640px, "Another way in" the rest; a story spans the page, its words today\'s line', () => {
    const css = read('components/HowTheyDidIt/how-they-did-it-7.css');
    expect(ruleIn(css, '.frame-laptop-page .hw7-layout')).toMatch(/grid-template-columns:\s*minmax\(0, 640px\) minmax\(300px, 1fr\);\s*gap:\s*64px/);
    expect(ruleIn(css, '.frame-laptop-page .hw7-read')).toMatch(/max-width:\s*none/);
    expect(ruleIn(css, '.frame-laptop-page .hw7-read p')).toMatch(/max-width:\s*680px/);
  });
});

describe('Listening Studio (the survey\'s section 20)', () => {
  test('today\'s layout with the sidebar open; with it closed, up to the cap', () => {
    expect(ruleIn(read('components/ListeningStudio/listening-studio.css'), '.ls7-host:not(.mobile-editorial) > main.launchpad-approved'))
      .toMatch(/max-width:\s*max\(min\(1140px, 100%\), min\(100% - 36px, var\(--page-cap\) \+ 42px\)\) !important/);
  });

  test('side by side in light: the panel on the white page, the sheet of years charcoal; dark as before', () => {
    // Alex, 7 Dec 2026: "the listening studio should blend into the colour of the sidebar ... the listening mode
    // card on the right should be charcoal ... In dark mode it can stay the same".
    const css = read('components/ListeningStudio/listening-studio.css');
    const charcoal = ruleIn(css, '.ls7-sit:not([data-beside]) .ls7-sit-top, .dark .ls7-sit-top, .ls7:not([data-beside]) :is(.ls7-sleeve, .ls7-whole), .dark .ls7[data-beside] .ls7-paper, :root:not(.dark) .ls7[data-beside] .ls7-sheet');
    expect(charcoal).toMatch(/background:\s*var\(--ls7-bg\)/);
    expect(charcoal).toMatch(/--ink-primary:\s*var\(--ls7-ink\)/);
    expect(css).toMatch(/\.ls7 \{ display: grid;[^}]*background: var\(--surface-canvas\); \}/);
    expect(css).not.toMatch(/launchpad-shell::before/);
    expect(read('components/ListeningStudio/index.tsx')).toMatch(/className="ls7"[^>]*data-beside=\{beside \? '' : undefined\}/);
  });

  test('sitting a section side by side in light: the player on the white page, the answer sheet charcoal', () => {
    // Alex, 7 Dec 2026, asked whether the sitting should match the new front page: "I think it should match the
    // new front page yep".
    const css = read('components/ListeningStudio/listening-studio.css');
    expect(ruleIn(css, ':root:not(.dark) .ls7-sit[data-beside]')).toMatch(/background:\s*var\(--surface-canvas\)/);
    const player = ruleIn(css, ':root:not(.dark) .ls7-sit[data-beside] .ls7-sit-top');
    expect(player).toMatch(/--ls7-bg:\s*var\(--surface-canvas\)/);
    expect(player).toMatch(/--ls7-ink:\s*var\(--ink-primary\)/);
    expect(ruleIn(css, ':root:not(.dark) .ls7-sit[data-beside] .ls7-sheetside')).toMatch(/--surface-paper:\s*var\(--ls7-bg\)/);
    const sitting = read('components/ListeningStudio/StudioSitting.tsx');
    expect(sitting).toMatch(/className="ls7-sit"\s*data-beside=\{beside \? '' : undefined\}/);
    expect(sitting).toMatch(/<div className=\{beside \? 'ls7-sheetside dark' : 'ls7-sheetside'\}>\s*<section className="ls-sheet ls7-qsheet mark-bank-theme"/);
    // The status bar follows the theme side by side (the top is the page), light text over the charcoal top when stacked.
    expect(sitting).toMatch(/useNativeStatusBarAppearance\(beside \? null : 'dark'\)/);
    expect(read('components/ListeningStudio/index.tsx')).toMatch(/useNativeStatusBarAppearance\(beside \? null : 'dark'\)/);
  });
});

describe('Settings (the survey\'s sections 27 and 35)', () => {
  const css = read('components/settings-modal.css');

  test('with the room for two columns, the laptop page: the eight characters in one row, the rest in two columns', () => {
    expect(css).toMatch(/\.nsu-settings-page--desk \{ container: st-room \/ inline-size; \}/);
    expect(css).toMatch(/@container st-room \(min-width: 976px\) \{\s*\.nsu-settings \{ max-width: var\(--page-w\); \}\s*\.nsu-settings \.st-body \{ column-count: 2; column-gap: 96px; \}/);
    expect(css).toMatch(/column-span: all;[^}]*\}\s*\.nsu-settings \.st-crew \{ grid-template-columns: repeat\(8, minmax\(0, 1fr\)\); \}/);
  });

  test('only a laptop takes it: phones and iPads keep the one 640px column', () => {
    expect(read('components/SettingsModal.tsx')).toMatch(/const desk = !useMobileAppDesign\(\);[\s\S]*nsu-settings-page\$\{desk \? ' nsu-settings-page--desk' : ''\}/);
    expect(css).toMatch(/\.nsu-settings \{ max-width: 640px; margin: 0 auto;/);
  });
});

describe('Your setup (the survey\'s section 28)', () => {
  test('on a laptop the bar and the page are one laptop page; phones and iPads keep the 1040px column', () => {
    const css = read('components/setup/your-setup.css');
    expect(ruleIn(css, '.nsu-your-setup.ys--desk .ys-topbar')).toMatch(/padding-inline:\s*0/);
    expect(ruleIn(css, '.nsu-your-setup.ys--desk .ys-width')).toMatch(/max-width:\s*var\(--page-max\);\s*padding-inline:\s*var\(--page-m\)/);
    expect(read('components/setup/YourSetupView.tsx')).toMatch(/nsu-your-setup\$\{mobileAppDesign \? '' : ' ys--desk'\}/);
  });
});

describe('My Direction (the survey\'s section 29)', () => {
  test('on a laptop the bar and the page are one laptop page; phones and iPads keep the 1040px column', () => {
    const css = read('components/my-direction.css');
    expect(ruleIn(css, '.md-page--desk .md-bar')).toMatch(/padding-inline:\s*0/);
    expect(ruleIn(css, '.md-page--desk .md-width')).toMatch(/max-width:\s*var\(--page-max\);\s*padding-inline:\s*var\(--page-m\)/);
    expect(read('components/MyDirection.tsx')).toMatch(/const desk = !useMobileAppDesign\(\);[\s\S]*md-page\$\{desk \? ' md-page--desk' : ''\}/);
  });
});

describe('Year Plans and Learning paths (the survey\'s sections 30 and 31)', () => {
  const css = read('components/plans-paths.css');

  test('on a laptop the bar and the page are one laptop page; the years three to a row once the page has the room', () => {
    expect(ruleIn(css, '.pp-page--desk .pp-bar')).toMatch(/padding-inline:\s*0/);
    expect(ruleIn(css, '.pp-page--desk .pp-width')).toMatch(/max-width:\s*var\(--page-max\);\s*padding-inline:\s*var\(--page-m\)/);
    expect(ruleIn(css, '.pp-page--desk .pp-body')).toMatch(/container:\s*pp-body \/ inline-size/);
    expect(css).toMatch(/@container pp-body \(min-width: 1000px\) \{\s*\.pp-page--desk \.pp-grid:not\(\.pp-grid--paths\) \{ grid-template-columns: repeat\(3, minmax\(0, 1fr\)\); \}/);
    expect(read('components/YearPlansView.tsx')).toMatch(/const desk = !useMobileAppDesign\(\);[\s\S]*pp-page\$\{desk \? ' pp-page--desk' : ''\}/);
  });

  test('Learning paths takes the same laptop page and keeps two paths to a row', () => {
    expect(read('components/LearningPathsView.tsx')).toMatch(/const desk = !useMobileAppDesign\(\);[\s\S]*pp-page\$\{desk \? ' pp-page--desk' : ''\}/);
    expect(read('components/LearningPathsView.tsx')).toMatch(/className="pp-grid pp-grid--paths"/);
  });
});
