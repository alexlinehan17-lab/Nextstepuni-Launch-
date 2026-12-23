# CONVENTIONS.md

How this codebase actually works, so a fresh session can build a feature **indistinguishable from existing work**.
This documents **reality** (verified against the code 2026-06-10), not aspiration. Where the code and `CLAUDE.md` /
memory disagree, both sides are named in **§9 Known inconsistencies** — no winner is picked there.

Stack: React 19 + TypeScript, Vite, Tailwind v3 (PostCSS build, **not** CDN), Framer Motion, Firebase (Auth + Firestore).

> **Maintenance rule:** if you learn a project convention or correction during a session, add it to this file in the
> same PR. This is the file that reaches a cloud session — keep it true.

---

## 1. Component architecture — how a feature is wired in

There are **three distinct kinds of thing** and they wire in differently. Know which you're building.

**A standalone VIEW** (a top-level screen). There is **no router library**. A "view" is the `ViewState` string union in
`contexts/NavigationContext.tsx`. Adding one means touching **five sites or it's unreachable**:
1. the `ViewState` union (`NavigationContext.tsx:12-16`)
2. the `VALID_VIEWS` Set (`:65-70`)
3. the `NavigationAction` union + a reducer `case` (`:107-145`)
4. a `navigateToX` `useCallback` on the context value (`:273-340`)
5. a render branch in `components/AppRouter.tsx` (`:297-644`)

Copy an existing case end-to-end (e.g. `NAVIGATE_TO_INSIGHTS`). Navigation is **`useReducer` + manual History API
sync**, not `useState`. Components never call `setViewState`; they call `const nav = useNavigation(); nav.navigateToX()`.
Each `navigateX` runs `window.scrollTo(0,0)` then dispatches; `goBack()` is `window.history.back()`. The URL is the
source of truth for deep-links (`?view=&cat=&mod=&tool=&from=journey`); state is the runtime truth. A
Firebase email-action guard (`isAuthActionRequest` in `utils/authActionLink.ts`: the `/reset-password` path, or a known `mode` + `oobCode`) skips URL-sync so the one-use `oobCode` survives.

**`AppRouter` is the single switch**, in strict precedence: Firebase email-action link (`AuthActionPage`, which dispatches on `mode`: reset password, confirm email, recover email) → `!userResolved` spinner → `!user`
LoginPage → `needsPasswordChange` → `isAdmin` AdminDashboard → `role==='gc'` GCDashboard → `needsOnboarding` Onboarding →
the per-`viewState` `if`-chain → `FallbackRedirect` to `tree`. Add new student views as another `if (viewState === 'x')`
before the fallback. Every non-eager view is `lazy(() => import('./X'))` wrapped in
`<Suspense fallback={<LoadingSpinner/>}>`; only `KnowledgeTree` + `Library` are static/eager. `AppRouter` does **zero**
data fetching — it reads contexts + a props bag and switches.

**`App.tsx` is a data-assembly shell** (not the auth/nav owner — see §9). It pulls from `useProgress()`, runs the gameplay
hooks (`useGamification`, `useStrategyMastery`, `useQuests`, `useRecommendation`…), defines every `handleX` handler,
bundles them into one `routerProps` object, and renders `<AppRouter {...routerProps}/>`. New cross-view data/handlers go
into `routerProps` (`App.tsx:603-621`) **and** the `AppRouterProps` interface (`AppRouter.tsx:109-184`).

**Provider nesting is load-bearing** (`index.tsx:47-64`): `ErrorBoundary > ToastProvider > AuthProvider >
ProgressProvider > NavigationProvider > MotionConfig > App`. `ProgressContext` and `NavigationContext`
both consume `AuthContext` — never reorder so a consumer sits above its provider.

**An educational MODULE** (~83 of them, registered in `moduleRegistry.ts`) is **not** a view. A module is reached via
`viewState='module'` + `currentModuleId`; `AppRouter` does a dictionary lookup `moduleComponents[currentModuleId]` and
renders it inside `<ModuleErrorBoundary>` + Suspense with **exactly three props** `{onBack, progress, onProgressUpdate}`.
Adding a module does **not** touch `ViewState`/`AppRouter`. Two steps:
1. `'<kebab-id>': lazy(() => import('./components/NewModule'))` in the `moduleComponents` map (default export only).
2. a metadata record in `courseData.ts` `COURSE_DEFINITIONS`. **The registry key === the courseData id.**

Per-subject modules reuse the shared `SubjectModule` via `createSubjectModule('<subjectKey>')` in `moduleRegistry.ts` —
do **not** hand-write a per-subject file.

**An Innovation-Zone TOOL** (CommandWordReflex, CatchUpLane, …) is neither a view nor a module. It's a standalone tool
body rendered inside `InnovationZone`, props `{ uid?: string; studentSubjects?: string[] }`, self-routing via local
state. See §4. Each tool entry in the `InnovationZone.tsx` tools array carries a **`curriculum` tag** — the gate hides any
tool not tagged `'both'`/`'junior'` from Junior Cycle students (`const tag = t.curriculum ?? 'senior'` — **an absent tag
defaults to `'senior'`, i.e. JC-invisible**). So a tool that surfaces `jc-` content MUST be tagged `'both'` (or `'junior'`),
or JC students can't see it. `test/jcToolVisibility.test.ts` enforces this. Subject-name matching across cycles strips the
trailing parenthetical (`baseName()` → `"Science"` matches `"Science (Junior Cycle)"`).

**Mobile nav** = `MobileBottomNav`, defined inline in `App.tsx:50-102`, 6 tabs, `createPortal`'d to `document.body`
(so a transformed ancestor can't re-anchor it), `md:hidden`, active when `tab.id===viewState`, hidden on
onboarding/module/admin/gc. Desktop nav is the Kobra sidebar, `components/navigation/NextStepUniSidebar.tsx` (grouped
items; a new destination gets an item there). The sidebar goes by WINDOW WIDTH on every device: `App.tsx` mounts it and
it hides only under `useIsMobile` (a width check), so it shows from 768 wide on an iPad too, which draws the **mobile app
design** (`useMobileAppDesign`: phones AND iPads, chosen by device, not width) in the column beside it (556pt upright,
916pt on its side). Under 768 (a phone, an iPad mini upright, an iPad in a narrow split window) there is no sidebar:
account, settings and secondary destinations live in `MobileProfileSheet` (`UserProfileMenu.tsx`), opened from Home's
avatar, so a new destination gets a row there as well as a sidebar item.
Because an iPad is 768 wide or more, a stylesheet's laptop layout in `@media (min-width: 768px)` (or wider) must
also require "not the mobile app design": `index.tsx` marks `<html>` with `app-phone-design` at boot from the same rule,
and each selector in such a block starts with `:where(:root:not(.app-phone-design))` (zero specificity). Guard:
`test/phoneDesignScope.guard.test.ts` (3 Dec 2026; the iPad simulator showed eight screens squeezed without it).
Narrower still, `useNativePhone` (`hooks/useNativePhone.ts`) is the iPhone app alone: native, not an iPad, at a
phone's width. A screen the phone app draws differently from BOTH the website and the iPad asks it. The first is
sign-in (Alex, 7 Dec 2026): on the phone `AccountCard` drops the card for the shared `TopBar` and `PinnedFooter`
(`components/auth-phone.css`, every rule under `.auth-live.auth-phone`), and `LoginPage` places each screen's one
main button in that footer, tied to its form by `form="auth-…-form"`, instead of beside Back. The words, checks and
handlers are the same on both; `test/signInPhone.test.tsx` holds the phone frame and that the iPad and web keep the card.

**`usePhone`** (the same file) is a phone in the app or in its browser: the phone design, less iPads and other tablets.
The Launchpad's list asks it (Alex, 15 Dec 2026, "B is the best"): `components/launchpad/PhoneLaunchpad.tsx` sorts the
tools under three headings (`PHONE_TOOL_SECTIONS`) with Mark Bank leading, and the search sits in the bar and opens full
screen. **A new tool needs** a heading and short words there, and its drawing's edges in `DRAWING_EDGES`
(`ToolMasthead.tsx`) so `ToolArtwork fit` sizes it like its neighbours. An iPad and a laptop keep `LaunchpadToolCard`.

---

## 2. The frame of a screen — bars, pages, tools, things that come up over

Since 26 November 2026 every screen is built inside one agreed frame (the design skill,
`~/.claude/skills/nextstepuni-design/`, `references/navigation.md`; the code in `components/ui/`):

- **A place** (Home, Progress, Study, Journey, Launch) has no leave control; the tab bar (phone) or the
  sidebar (laptop) is how you move. Its opening line is a large headline in the content.
- **A page** (tapped into: a tool's home, a subject, Settings) uses the shared bar, `PageHeader` or `TopBar`
  (`components/ui/Bars.tsx`): one Back at the top left, the small line over the name. **A Launchpad tool**
  uses the same bar (`tool`): its family over its name, its own drawing at the right end on a phone only.
- **Over-screens** (a viewer, a session, a practice run) use `OverScreen` with Close at the top left; things
  that come up over a phone screen are a `Sheet` (from the bottom); a destructive choice is the two-button
  `Confirm`; a passing note is a message (`showMessage`, one `MessageHost`), and a lasting one such as
  offline is `StandingMessage`.
- One leave control per screen, always at the top left. Never a top-right X, never a "Back to …" link in the
  content as well.

**Retired, do not copy:** `components/ToolHeader.tsx` (the cream tile header) and `components/SectionCard.tsx`
(the old dashboard tile) belong to the look before 24 November 2026, and so does the `cardShell` literal the
old Innovation-Zone tools shared (2px ink border, hard 4px offset shadow) and each tool's own identity hex
(cyan, indigo). A tool's identity now comes from its own drawing, headline, pictures and graphs, inside the
shared frame.

---

## 3. One look, and each screen's character

The three "aesthetic registers" this section used to name (Headspace saturated cards, Mercury stats cards,
Brilliant.org 2px ink cards) and the chunky neobrutalist tool look are retired: Alex chose one look for every
screen on 24 November 2026 ("the sign-in standard") and approved every screen in it by 26 November 2026. The
rule that replaced them: **the system is the frame and each screen keeps its character**
(`references/identity.md`, "The two halves"). Bars, the one leave control, margins, type, buttons, chosen
state, colours and safe areas are shared; a screen's own Star Crew character or drawing, headline, pictures
of real things and graphs stay. Never flatten a screen into plain rows to make it "consistent", and never
invent a new card, button, menu, pop-up or header: use or extend the shared part.

**Always import Motion from `components/Motion.tsx`** (`MotionDiv = motion.div as any`, the React-19/Framer
workaround), never from `'framer-motion'` directly. Motion values come from the `--t-*` and `--ease-*`
tokens (`references/motion.md`): short, no bounce, no looping decoration.

---

## 4. Question-display patterns — Command-Word Reflex + Catch-Up Lane

**Shared skeleton.** Both are `React.FC<{ uid?: string; studentSubjects?: string[] }>`, self-routing via local `useState`
state machines, returning early per state. Both share: `AnimatePresence mode='wait'` over a single `MotionDiv` keyed
per item+phase, the `fade` transition `{initial:{opacity:0,y:10}, animate:{opacity:1,y:0}, exit:{opacity:0,y:-8},
transition:{duration:0.22}}`, a Higher/Ordinary toggle, and a subject picker. Their look is the shared frame and
parts (§2, §5): Command-Word Reflex was rebuilt on them in November 2026; Catch-Up Lane has left the app (its code and
direct link stay) and still carries the retired `cardShell` and serif, which are not a pattern to copy.

**Command-Word Reflex** — state `view 'home'|'play'` + `phase 'spot'|'reveal'`. The cue-detection algorithm (verbatim,
`components/CommandWordReflex/index.tsx`): split the stem `q.stem.split(/(\s+)/)` (whitespace preserved);
`const norm = (s) => s.replace(/[^a-zA-Z]/g,'').toLowerCase();`; build a `Set<number>` of cue indices by sliding a window
of the command word's tokens over the non-whitespace token positions — this supports **multi-word cues** ("Account for",
"To what extent", "Tabhair fáth amháin"). The stem renders as inline tokens in one `<p>` (18px serif); word tokens are
`<button>`s, whitespace is plain `<span>`. Correct first tap → `solve(firstTry)` where `firstTry = wrong.size===0 &&
!usedReveal`; a wrong tap adds the index to a `wrong: Set<number>` (line-through `#b0a898`); "Reveal it" sets
`usedReveal` and solves false. Reveal phase highlights the matched cue (amber `HL_BG #FDE68A / #92400E`), then a
**demand** panel (indigo tint) + a **trap** panel (amber tint, footer `{q.source} · ~{q.marks} marks at stake`).

**Catch-Up Lane** — a 5-beat machine `gist→move→check→reveal→done` (but only 3 progress dots; `check`+`reveal` share
index 2). The self-check is **local-only, never persisted**: `check` shows `check.prompt`; `reveal` shows
`check.modelAnswer` + maps `check.needed[]` to tappable tick-rows. **No correctness gate** — a student can tick zero and
still mark the topic recovered.

**Figure + SEC attribution (both tools, copy verbatim).** When `figure` exists, render a `<figure>` **above** the stem:
`2px solid #1A1A1A` border, `rounded-xl`, `<img src alt loading="lazy">`, then a `<figcaption>` carrying `figure.source`
(the `© State Examinations Commission` attribution) on the tool's tint. Assets live under
`public/exam-figures/<subjectSlug>/`, cropped via `tools/extract_exam_figure.py`. Catch-Up also renders an optional
`passage` **verbatim** in a `whitespace-pre-line` serif panel.

**Level filter (identical).** A two-segment Higher/Ordinary pill toggle; predicate
`q.level==='common' || q.level===levelFilter` so `'common'` appears at **both** levels. **Cycle grouping (verbatim
shared rule):** `cycleForSubject(id)` returns `'junior-cycle'` for `jc-`-prefixed ids else `'leaving-cert'`; the picker
splits into labelled "Junior Cycle" / "Leaving Certificate" groups **only when both cycles have content**, else a flat
list (the "no lonely header" rule). Group headers: `text-[11px] font-bold uppercase tracking-[0.14em]`, `#9e9186`.

**Schemas to match (verbatim, `types/commandWord.ts` + `types/catchUpLane.ts`):**

```ts
export type CommandLevel = 'higher' | 'ordinary' | 'common';
export interface CommandWordQuestion {
  id; subjectId; subjectLabel; level: CommandLevel; questionRef;
  stem;          // must contain commandWord verbatim so it's tappable
  commandWord; demand; trap; source; marks: number;
  figure?: { src: string; alt: string; source: string };
}

export type RecoveryLevel = 'higher' | 'ordinary' | 'common';
export interface RecoveryCard {
  id; subjectId; topicId;            // topicId = a real curriculum.ts subtopic id
  subjectLabel; topicLabel; focus?;  // focus = row label when a subtopic has >1 card
  level: RecoveryLevel;
  gist;
  oneMove: { label: string; text: string };
  check: { prompt: string; modelAnswer: string; needed: string[] };
  source; marksWeight: number;
  figure?:  { src: string; alt: string; source: string };
  passage?: { text: string; source: string };   // prose comprehension, shown verbatim
}
```

Data is **one flat exported array per tool** (`commandWordData.ts` / `catchUpLaneData.ts`) with accessors at the file
tail. Content is **source-grounded** against real `curriculum.ts` subject/subtopic ids and authored, then adversarially
verified (see `docs/launchpad-loop/*.workflow.js`). **Level purity is a hard rule and a CI guard** (`test/levelPurity.test.ts`):
an HL question must never appear at OL or vice versa.

---

## 5. Design system — tokens, type, the shared parts, the Tailwind constraint

The specification is the design skill (`~/.claude/skills/nextstepuni-design/SKILL.md`, its "Never ship"
table, and `references/tokens.md` and `components.md`); Alex's rulings in `references/decisions.md` outrank
it and this file. Colour, space, radius and motion come from **one home**: the `:root` and `.dark` blocks at
the top of `index.css`, mirrored for TypeScript in `design/tokens.ts` and for Tailwind in
`tailwind.config.ts`. Never type a hex, rgb, size or duration where a token exists:
`test/colourLiterals.guard.test.ts` fails on a new literal.

**Colour.** The page is white (`--surface-canvas`; dark `#181818`), never grey or cream. Four surfaces:
canvas, `--surface-paper` (a box you press, the one raised sheet), `--surface-soft` (a track, a pressed
moment, a disabled button, the selection-bar tray; never the fill of a control), `--surface-raised` (menus,
sheets, messages). Under the pointer a row or control takes `--hover-tint` (a tint over what it sits on: `#f5f5f5`
on white, a little lighter in dark, never darker than the page; owner, 28 Nov 2026), not `--surface-soft`,
which is darker than the page in dark. Ink `--ink-primary` / `--ink-secondary` / `--ink-muted`; lines `--hairline`,
`--outline-soft` (a control's line), `--outline-strong` (the ink edge of what is chosen). The main button is
charcoal, `--action`. **Orange `--nsu-orange` (`#eb692a`) is for the artwork only** (the Star Crew, a tool's
drawing, the wordmark's full stop, one live word, the student's own value in a graph); onboarding's own
pages keep `#f26b1f`. **Green `--success-hex` marks done and correct** (a tick, a mark); feedback sentences
are ink. There is no orange button, fill, border, tint, chip or tab marker, and no coloured stripe down the
side of anything (callouts included).

**A tool's drawing in dark mode.** The Launchpad's thirteen line drawings (`LINE_DRAWINGS` in
`components/launchpad/ToolMasthead.tsx`: a black line and one orange shape, nothing else) show a white line in
dark mode with their orange exactly as drawn (Alex, 7 Dec 2026: "White line is the best"). `ToolArtwork` gives
them the `tool-line-art` class, and `index.css` points that class at the `nsu-tool-line-art` filter in
`IllustrationTheme.tsx`. A new tool drawing joins `LINE_DRAWINGS` only if it is drawn the same way (black and
the drawings' orange only, no white fill); any other picture keeps the fine pale edge (`nsu-filled-illustration`).
Light mode, and the explicitly light entry screens in dark mode, show every drawing as drawn.

**Type.** One typeface, ABC Diatype, sentence case, through the named styles in `index.css`: `t-title`,
`t-heading`, `t-row`, `t-body`, `t-sub`, `t-meta`, `t-label` (11px capitals, the only text that small), and
the mono `t-readout` / `ui-readout` (Departure Mono) for counters, dates and the small times under
the study Rule. The study clocks (the room's countdown, the small timer, set-up's "25:00") are `t-clock`, the
typeface's tabular figures with the colon in its own span (`ClockFigures`; Alex, 3 Dec 2026). A reference in a
module (`Cite`) is its number in the module's list, `t-cite` (12px, tabular, the second ink), raised half a line
after the claim; two together read "1,2" (Alex, 3 Dec 2026: "References – A"; its look is one block beside the
key term in `components/learning/module-reader.css`). Headlines are
regular weight (onboarding's bold capital titles and the island welcome's headline are the two exceptions
on record). No Source Serif, no DM Sans in new work, no italic for emphasis.

**Depth and boxes.** Four levels: on the page (read it: no box, held together by space and a hairline), a
box you press (1px `--outline-soft`, no shadow), the one raised sheet per screen (`--lift`), floating
(`--float`). No box round content that cannot be pressed, no box inside a box, no hard offset shadow. Chosen
is a 1px ink edge plus a 1px inset and a tick that draws (round for "pick one", rounded square for "pick
several").

**Shared parts** (`components/ui/`, styled in `parts.css`, framed by `frame.css` / `Frame.tsx`): Button
(main / second; three heights), TextButton, IconButton, Choice and CheckRow, the selection bar
(`HorizontalTabs`, two to four short words), Menu (a choice applies at once), Sheet and Confirm, OverScreen,
Message / StandingMessage, TopBar / TabBar / PinnedFooter, PageHeader, Row and List, Field and SearchField,
EmptyState / LoadingShape / ErrorState. A hand-made one in screen code is a defect
(`test/sharedParts.guard.test.ts`); positioning against the raw screen edge instead of the frame is caught
by `test/frameEdges.guard.test.ts`. Both baselines only go down (`*_UPDATE=1`). Targets are at least 44 x 44.

**Four things the shared parts do that a screen's own CSS must allow for** (found building the Key date calendar,
Dec 2026; measure in the browser before patching): the tick mark (`.ui-mark`) has `margin-left: auto`, so in a row
where the tick comes first set it to 0; `TextButton` wraps its children in one `<span>`, so lay out an icon beside the
words on that span, not on the button; a panel menu is 380px wide through `.ui-menu.ui-menu--panel`, so a screen's
own width needs that selector plus its own class; and `KobraScope` paints the page colour, which shows as a block on
a sheet in dark mode unless the scope is made transparent there.

**A long screen on a phone** (Your setup, My Direction, Topic Atlas, Planner, Milestones; Alex, 15 Dec 2026) is a short
page whose parts open on their own page or in a sheet. The screen keeps its data and its saving; when `usePhone()` is
true it returns a presentational `Phone*.tsx` with its own CSS, so an iPad and a laptop keep theirs untouched. Shared
pieces: `components/ui/PhonePage.tsx` (`PhonePage` with its own Back, `PhoneHead`, `PartBox` for a part that opens,
`RowWords`, `useInnerPage`) and `components/ui/Drawing.tsx` (`Drawing` and `SubjectDrawing`, sized by the ink itself
from `data/drawingEdges.ts`, so drawings line up whatever space their file has round them; `StepMarks`). A new drawing:
run `scripts/measure-drawing-edges.py`. Tests: `test/phoneScreens.test.tsx`. Names wrap; they are never cut short.

**Tailwind is a PostCSS build** (`postcss.config.js` + `tailwind.config.ts`; **no CDN** in `index.html`). JIT
class-literal constraint: never build `bg-${color}-500` in component code. `moduleThemes.ts` *can* construct theme class
strings dynamically **only** because `tailwind.config.ts` exhaustively **safelists** every shade it emits. For any value
not in the safelist, use inline `style={{}}` — that's why all dynamic hex/widths live in inline style.

**Still banned in module and tool surfaces:** saturated extra colours, purple or violet as an accent, red
except for a destructive action or a wrong answer, gradients, glows, emoji, sparkle or rocket icons, an icon
in a tinted tile. The **only** sanctioned off-token pair is the productive-vs-intrusive simulation pair
`#5B8FD4` / `#E85D75` (sims only). The study room's dark olive and Listening Studio's charcoal sitting ground
are the approved dark surfaces (§10a).

`ConceptCardGrid` (`components/ModuleShared.tsx`) replaces all inline numbered lists: 3+ named concepts with descriptions
→ `ConceptCardGrid`, never `1) Term, 2) Term` prose.

Its look comes from the system above; change it in `ModuleShared.tsx`, never per module.

## 6. Firestore patterns

Client initialised once in `firebase.ts`; `import { db } / { auth }` everywhere — never call `initializeApp`/
`getFirestore` yourself. `db` uses `persistentLocalCache` + `persistentMultipleTabManager` (offline-queued writes,
de-duped across tabs) — which is **why** fire-and-forget writes are safe and why `arrayUnion`/`increment` (server-resolved)
beat read-modify-write.

**One doc per user per concern, keyed by uid:** `users/{uid}` (identity: name, avatar, role, school, yearGroup,
curriculumLevel, needsPasswordChange), `progress/{uid}` (the big shared gamification doc — points, streak, achievements,
and per-tool namespaces), `responses/{uid}` (module free-text), `settings/{uid}` (UI prefs). Study sessions live in the
**subcollection** `progress/{uid}/sessions/{sessionId}`. A new gamified feature **owns one named field** on
`progress/{uid}` — do **not** add a new top-level collection.

**The admin's key date calendar is the one exception:** `adminCalendar/{itemId}`, one document per key date, read and
written by the admin alone (`isAdmin()` in `firestore.rules`; `test/rules/firebaseRules.test.ts`). Its items are
private plans: they are never in this repository or in the app's code. They are loaded from a file on the admin's
computer by `scripts/load-key-dates.mjs` (dry run unless `--apply`; it merges, so ticks and removals survive a
reload). The screen (`components/AdminKeyDateCalendar.tsx`) is lazy-loaded from `AdminDashboard`, with its sums in
`utils/keyDateCalendar.ts` and its storage in `utils/keyDateStore.ts`. Its tests and its dev page
(`key-dates-dev.html`, dev server only) use made-up items. Its month grid is the purchased Kobra calendar, compiled
on its own (`npm run build:kobra-calendar`) so only the admin downloads it. Two things the full test run taught
here: a store hands back its write and never awaits it (`saveInBackground`, `test/offlineWriteSafety.test.ts`), and
a new stylesheet may not add a width rule for a laptop layout (`test/phoneDesignScope.guard.test.ts`), so the
calendar's laptop styles hang on classes the screen sets from the dashboard's own `useWide()`. The loader's
decisions are one function with no database in it (`planLoad`, `test/loadKeyDates.test.ts`).
`test/keyDateCalendarAdminOnly.guard.test.ts` holds the screen behind the admin dashboard and out of the precache.

**ModuleProgress is stored flat** at the `progress/{uid}` root, keyed by moduleId (not under a `progress` field).
Discriminant: a field is a `ModuleProgress` iff `typeof val==='object' && 'unlockedSection' in val`. `ProgressContext`
uses exactly this to rebuild the map and skip namespaced fields.

**All writes** use `setDoc(ref, partial, { merge: true })` — never plain overwrite, never `updateDoc` unless you need an
atomic dot-path delta. Write only your own key: `setDoc(doc(db,'progress',uid), { catchUpLane: next }, { merge:true })`.
Writes are **optimistic + fire-and-forget**: update React state first, then unawaited `setDoc` with
`.catch(reportSaveError('hook.save', e))`. For counters/lists use server-side `increment()` / `arrayUnion()`, not
computed numbers. **New Journey Points awards go through the ledger (4 Dec 2026):** call the context's
`sendJourneyEvent(kind, ref, data)`; it writes `progress/{uid}/journeyEvents/{id}` saying what happened (never a
points figure), the `onJourneyEvent` function applies `functions/src/journeyRules.ts` (think times, pay-once, daily
ceilings, the one streak) and adds the points, and the same pure rules predict the outcome for the screen. A new
earning kind is a case in `applyJourneyEvent`, a name in the rules' kind list and in `firestore.rules`, and a test in
`test/journeyRules.test.ts`. The context re-renders for the points state only when what the screens show changes
(`journeyShownKey` in ProgressContext: the totals, today's counts, the streak view), so the server's echo of a
prediction costs nothing (build 18, 6 Dec 2026); a screen that starts reading another field of `journey` adds it
there. The provider's value is memoised; keep any new field in its dependency list. A refusal for rushing (an answer
shown before its think time, too many too quickly, a clock or recording cut short) is built with `rushed()`, not
`zero()`: it counts toward the week's `wk.rf`, which with `wk.jp` (and last week's `pw`) feeds the admin's "Points to
check" page (`components/AdminPointsCheck.tsx`, 6 Dec 2026). Older awards (modules, quests, weekly challenge, achievements) still use
`pointsData:{ totalEarned: increment(n) }`, spent via dot-path
`'pointsData.totalSpent': increment(price)`, claim-once via `runTransaction`; they move to the ledger when old app
builds have gone, and then the client loses the power to raise `totalEarned`. Points + streak are **derived read-only**
from `ProgressContext` (`usePoints`/`useStreak` are thin wrappers) — never store or recompute them in a feature.

**The staleness rule (a real bug class).** A tool hook that **reads-and-writes** its own field must read fresh per mount
via `useFreshProgress(uid)` (getDoc-on-mount), **not** `useProgress()` — the IZ remounts the active tool on every nav, so
seeding from the app-start snapshot makes this-session saves vanish. Seed pattern: a `seededRef` reset on uid-change,
gate on `progressLoaded && !seededRef.current`, then `setState(saved ? {...EMPTY, ...saved} : EMPTY)`. **Golden
template:** `hooks/useHowTheyDidIt.ts`; primitive: `hooks/useFreshProgress.ts`. Hook return shape: `{ state, isLoaded,
persist/<mutators>, reload? }`; every hook takes `uid?` first and no-ops the write when uid is falsy.

`localStorage` is for device-local UI prefs only (`nextstep-settings`, `nextstep-language`; Firestore wins on conflict).
Never persist points/streak/achievement/unlock state to localStorage.

**Security-rule gotchas (`firestore.rules`).** `request.resource.data` exists **only on writes** — referencing it in an
`allow read` silently denies all reads (split read/write rules). Guard missing map fields with `('field' in
resource.data)` or `.get(field,null)` before comparing (indexed access to a missing field throws in CEL). Each
subcollection must be declared explicitly, and added to the erasure and export in `functions/src/dataRights.ts`.
Server-enforced invariants a feature must respect: `pointsData.totalEarned`
only increases and by ≤ +500/write, `totalSpent` is monotone (no refunds), `unlockedAchievements` is append-only. Any
new validated field/collection needs matching rules.

---

### Adding island scenery

Decorative scenery uses the animals' existing `standsOn` mechanism in `functions/src/paperCatalogue.ts`:
save the plain `meadow` or `water` tile as `kind`, and the scenery id as `appearance`. `AnimalKind` /
`isAnimalKind` are legacy names for all of these appearances, not a check of the Animals shop category.
This lets an older installed app draw the plain tile when it does not know the new picture. Shop grouping
still follows `category`. Do not add a new saved tile kind for decorative scenery.

The reading statue is `statue`, in **Little places**, 120 JP, `standsOn: 'meadow'`. Alex chose only candidate
03 on 11 December 2026: "Statue 03 is the best. Just 03." There is no sunken statue. Its magenta source in
`public/journey-art/tiles/statue.webp` is a lossless conversion of the chosen PNG (original SHA-256
`9dc274d659b94bb94db73e44d49308618fedc30de04fd0e1f8cd57471503b2e9`), with identical pixels. Never redraw it.
Bake only the new source with `bake(source, target, 512)` from `scripts/bake-journey-art-alpha.py`, into
`public/journey-art/tiles-v2/`; do not rebake existing chosen pictures.

## 7. Verification

- **`npm run build`** (vite) must pass — the headline gate to run before claiming done.
- The **real type gate** is **`npm run typecheck`** (`tsc --noEmit`) — it is **clean (0 errors)**; `build` does not
  type-check. `npm test` (vitest, 40+ tests) must also pass. CI (`.github/workflows/ci.yml`) runs
  `lint:ci → typecheck → test → build` on push/PR to `main`.
- **Do not rely on `npm run lint`** (`--max-warnings 0`) — broken with ~45 legacy warnings. Use `npm run lint:ci` or
  targeted `eslint` on changed files only.
- **Deployment is manual:** `firebase deploy --only hosting --project nextstepuni-app`. Pushing to `main` only runs CI
  (no auto-deploy) — merging to `main` is safe.

---

## 8. Golden examples — task → the one file to copy

| Task | Copy this |
|---|---|
| Add a standalone student **view** | `contexts/NavigationContext.tsx` (the `NAVIGATE_TO_INSIGHTS` case across all 5 sites) + the render branch in `AppRouter.tsx:297-345` |
| Add a bespoke educational **module** | `components/BestPossibleSelfModule.tsx` (theme import + inline `SectionDefinition[]` + `ModuleLayout`), then register in `moduleRegistry.ts` + `courseData.ts` |
| Add a per-**subject** module | register `createSubjectModule('<subjectKey>')` in `moduleRegistry.ts`; shared component is `components/SubjectModule.tsx` — don't hand-write a file |
| Build an IZ **content tool** | `components/CatchUpLane/index.tsx` (full body); diff against `components/CommandWordReflex/index.tsx` for shared skeleton vs tool-specific loop |
| Write the persistence **hook** for an IZ tool | `hooks/useHowTheyDidIt.ts` (fresh-seed + `seededRef` gate + namespaced `setDoc{merge:true}`); primitive `hooks/useFreshProgress.ts` |
| Type a card-deck tool's **data + state** | `types/catchUpLane.ts` + the flat array + tail accessors in `catchUpLaneData.ts` |
| Add **points / achievement / quest** logic | `hooks/useGamification.ts` (+ `hooks/useQuests.ts` for claim-once); respect `firestore.rules` invariants |
| Reuse a module **UI primitive** | `components/ModuleShared.tsx` (`Highlight`, `ReadingSection`, `MicroCommitment`, `ConceptCardGrid`, `ActivityRing`) — never roll your own |
| Pick the right **header** | `components/ui/PageHeader.tsx` for a page, `TopBar` (`components/ui/Bars.tsx`, `tool`) for a Launchpad tool, `OverScreen` for a viewer or task. Never `ToolHeader` or `SectionCard` (retired, §2) |
| Build or restyle **any screen** | The design skill first (`~/.claude/skills/nextstepuni-design/SKILL.md`, its "Never ship" table); start from today's screen and keep its character; frame it with `components/ui/` and the `index.css` tokens (§3, §5) |
| Use the shared **button / Motion** primitives | `components/ui/Button.tsx` (`Button` kind main or second, `TextButton`, `IconButton`); import motion via `components/Motion.tsx`, never `'framer-motion'` |
| Add an **on-paper study tool** to the Paper Trail viewer | `components/PaperTrail/textOverlay.ts` (live pdf.js text-layer scan → fractional-position tokens) + the `Tools` popover + gated tool rows in `components/PaperTrail/Viewer.tsx`; subject→dataset mapping in `components/PaperTrail/subjectMeta.ts`. Overlays position by fraction of page W/H (same convention as the answer-map anchors) so they ride zoom + virtualisation. The one-shot scan is guarded by a **ref**, not `scanState` — putting the loading state in the effect deps self-cancels the in-flight scan. Escape unwinds the open panel/menu before closing the viewer. Tools needing booklet/Storage data ship **gated OFF** (e.g. `FORMULAE_BOOKLET_LIVE`) so no dead button reaches students |
| Add **per-question topic tags** (frequency chips / cross-year jump) | Runtime: `components/PaperTrail/topics.ts` (paperKey normalise, `frequencyFor`, `siblingsFor`) reading committed `data/paperTrail/topicTags.ts`; wired in `Viewer.tsx` (Topics tool → chip per anchor + cross-year sheet) and `index.tsx` (`topics` prop + `onCrossYear`). Tags join to the answer-map anchors by question `n`, so the tool only lights when a paper has BOTH an answer map and a tag record. Generate a wave with the verify-don't-guess pipeline in `scripts/paper-trail/topic-tags/` (extract stems → classifier agents → adversarial verifier agents → `tags/<subject>.json` → `build-tags.mjs`); see `TOPICS.md`. Frequency is always phrased "N of M **tagged** years" so partial coverage stays honest |
| Show a **question as a real paper crop** (Topic Vault feed) | Runtime: `components/PaperTrail/VaultQuestionCard.tsx` derives a paper-side region via `paperRegion.ts` (`paperRegionFor`) from a lazily-fetched answer-map sidecar (`vaultResolve.ts` orders Storage sidecar → hosted `public/paper-anchors/` fallback; `isAnswerMap` shape-guards the SPA-rewrite 200). **Honesty rule: never show a crop you can't stand over** — missing sidecar / non-monotonic anchors / >`MAX_PAGES` span → `paperRegionFor` returns null and the card degrades to "open in the full paper". Generate anchors credential-free with `scripts/paper-trail/paper_anchors.py` (paper-side only, `mode:'pagejump'`, `conf<0.6`, written to `public/paper-anchors/` and served by Hosting itself). **Section-restart papers** (numbering restarts per reading text / Part) use the `armed_sectioned` detector + a `SUBJECT_ARMED_PATTERNS` entry (arm on the question-block header, disarm/`open` on the next section header, **case-sensitive** so title-case contents entries don't fire) + per-question crop-**ends** (`endP`/`endY`) that clamp each island's last question at the next boundary. Shipped: german HL, irish P2, geography Part One. **Every new anchor file is render-QA'd** (view the actual crop) before shipping — a wrong crop shown to a student is the worst failure; a missing one is acceptable. Type-split subjects (irish, geography) stay unpinned/`question` and get their armed sidecars from a second explicit `--grammar armed_sectioned` pass writing disjoint fileids. `test/vaultAnchors.test.ts` sweeps every committed sidecar; `test/paperRegion.test.ts` pins the derivation. See `scripts/paper-trail/PAPER-ANCHORS.md` |
| Show an exam **figure or crop** in a Mark Bank card | `components/MarkBank/FigureZoom.tsx` inside the card's own `<figure>`: the crop stays as it was, a square ink "Enlarge" control sits beside its attribution, and the full-screen viewer zooms as a width (pinch, ctrl-scroll, − and +, keys + − 0, arrows) with Escape caught on the window in the capture phase so the session dialog never sees it. Never a bare `<img>`: a wide crop sets 7.5-10 px text on a 390 px phone |
| Add a **scheme-grounded marks breakdown** (Marking Lens) | `data/markingLens/{types,index,<subject>}.ts` + the "How the marks are given" panel in `components/PaperTrail/VaultQuestionCard.tsx`. Entries key to real tagged vault questions (`year\|level\|lang\|fileid\|n`); `notation` VERBATIM from the filed scheme in `/examiner-reports/`, `decoded` restates only the allocation, every entry cites its scheme, pitfalls only with a page-cited Chief Examiner behaviour. `test/markingLens.test.ts` machine-checks: no orphan keys, parts sum EXACTLY to totalMarks, everything cited, keys unique. Skip a question you can't source or sum — missing beats wrong. Golden file: `data/markingLens/business.ts`; dossier: `compliance/evidence/marking-lens.md` (update it in the same change as any authoring wave) |
| Open a **PDF with pdf.js** (Paper Trail viewer, Topic Atlas crops, covers) | `openPdfDocument(pdfjs, src)` from `components/PaperTrail/pdfjsLoader.ts` after `loadPdfjs()`, never `pdfjs.getDocument` directly. Every document shares one worker, and unless each document passes the resource URLs (`pdfjsResources.ts`, served by the `pdfjs-resources` plugin in `vite.config.ts`) pdf.js fetches its scan decoder through whichever document opened last, so closing that one blanks scanned crops in the others. `test/paperTrailPdfjsResources.test.tsx` fails on any direct `getDocument(` call |
| Add a **student-attempt tool** (triage / self-mark / weakness map) | Persist through `components/PaperTrail/attemptStore.ts` — localStorage keyed by `uid\|subjectId\|year\|level\|lang\|fileid` (`attemptNs`); triage ratings + self-marks live under one paper record. Triage + self-mark are tool panels in `Viewer.tsx` (self-mark control lives INSIDE the answer reveal); the cross-paper **weakness map** is `WeaknessMap.tsx` on the Paper Trail home, joining `allMarks(uid)` to topics via `topicsForPaper` and drilling with `onCrossYear`. On-palette RAG uses success/accent/**ink** (never amber/red). `Date.now()` is fine here (browser), unlike the workflow scripts |
| Surface a **citable examiner insight** | `data/paperTrail/examinerInsights.ts` — paraphrased "where marks are lost" + fix + source page, gated to subjects whose SEC Chief Examiner report is in `/examiner-reports/`. Keep verbatim quotes ≤15 words per the content rules; the card cites the page, the dossier holds the full source |
| Add a **home-level study-loop surface** (revise / review / mock / progress) | These live on the Paper Trail **home** as sibling `View` variants in `index.tsx` (`revise`, `review`, `mock`, `progress`), each a self-contained component reached by a home CTA and handing questions back through `openCrossYear` (the same cross-year jump the viewer uses). `ReviseByTopic.tsx` (browse tags by topic → drill), `ReviewSession.tsx` (SM-2 spaced recall over saved questions), `MockExamBuilder.tsx` (assemble + run a custom set), `ProgressDashboard.tsx` (one-screen aggregate). **Stores are all localStorage, per-uid, `now` injected** (never `Date.now()` inside the pure core): `reviewStore.ts` (deck + unit-tested `schedule` SM-2), `streakStore.ts` (day-log + pure `computeStreak`), `examDateStore.ts` (`daysUntil`), `mockSetStore.ts` (pure seeded `buildSet`), and the read-only aggregator `progressStats.ts` (`computeProgress`). Cross-surface derivations (weakest topic, gap breakdown) all flow from `allMarks(uid)` + `topicsForPaper`. Every pure store core carries a `test/*.test.ts`; the big views carry a `*.smoke.test.tsx`. **No fabricated content** — a "flashcard"/"mock question" is only ever a pointer to a real SEC question, its marking scheme the check. Only ever the token palette (accent/success/ink; never red/amber/blue-as-accent) |
| **Export** a printable pack (topic revision pack / mock set) | `components/PaperTrail/revisionPack.ts` — pure `buildPackHtml` (self-contained, inline-CSS, print-friendly, escapes untrusted labels) + `packFilename` slug + a thin `downloadPack` Blob wrapper. Lists **question references only** (year/level/paper/Q-number) with the SEC attribution footer — never answer text. Pass `dateIso` in; don't read the clock inside the builder |
| Add a **step after a study session** (the end-of-session quiz is the first) | Hook it in `components/study/StudySessionView.tsx` AND `StudySessionView.mobile.tsx` (near-identical copies) **after** `saveSession` + `resetSession`, gated on `savedSummary` — never before the save, which is the fragile unsaved `complete` phase behind the lost-study-time outbox. Capture what the step needs (e.g. `session.topicSelection`) in `rememberSaved`, because `resetSession` clears it. `lazy()` the step so the study room chunk stays lean. Preference = an optional `UserSettings` boolean (`studyQuiz`), read via `useSettingsContext()?.settings` (null in tests), toggled in `StudySessionSetup` and `YourSetupView`. Questions come from Mark Bank through `components/study/quiz/studyQuizPlan.ts` (`cardsForCurriculumNode` + `resolveSessionQueue`, dynamic `loadCards` only — the boot-precache guard fails the build on a static card import); its scoring is pinned to `SessionScreen`'s in `test/studyQuizPlan.test.ts`. A real session needs five minutes before it can save, so look at the page with `/study-quiz-dev.html?subject=…&level=…&theme=dark` |
| Count or list **study sessions** (a total, a quest, a challenge, a badge) | A session can be **logged afterwards** (`source: 'logged'`, from `components/study/LogSessionSheet.tsx`; Alex, 4 Dec 2026): it counts in every total (time, sessions, active days) but **not** towards quests or weekly challenges — filter with `isLoggedSession` from `utils/loggedSession.ts`. Its points (5 JP per 10 min, first 60 min, ≤60 JP a day) are `LOGGED_SESSION` in `studySessionData.ts`, given only through `services/awardLoggedSession.ts`; `firestore.rules` (`validLoggedSession`) refuses one outside the limits. A session with no `source` is timed. |
| Add a **local notification** (study timer is the first) | `services/notifications.ts`: add an id to `NOTICE_IDS` and a key to `NotificationPreferences` (`types.ts`, saved in `settings/{uid}`); keep the when-to-schedule rules pure and tested like `services/studyTimerAlerts.ts`; run them from a hook like `hooks/useStudyTimerAlerts.ts`. Never prompt on launch: `scheduleLocalNotice` never asks, the student's tap does (`hooks/useStudyNotifications.ts`). See §11 |
| Get a **colour / type / space** token | the `:root` and `.dark` blocks at the top of `index.css` (mirrored in `design/tokens.ts` and `tailwind.config.ts`); the named type styles `t-*` in `index.css` |
| Add/change a **security rule** | `firestore.rules` |
| Let **classmates see** part of a student's data (year islands) | Never open a peer read on `users`/`progress`. Copy an allowlisted subset into its own server-written collection: pure planner `functions/src/islandProjection.ts` (`planYearIsland`: field allowlist, caps, exclusions, owner opt-out) + `islandProjectionSync.ts` (fresh transactional, field-masked read of both sources, so an opt-out can never be overtaken by an older trigger) called from the `onProgressWritten`/`onUserWritten` triggers, which first skip writes that cannot change the projection. The rule compares the projection's OWN `school` + `yearGroup` with the requester's `users` doc, so the client query (`hooks/useYearIslands.ts`) must filter on both; add the collection to the erasure cascade and the export. Backfill with a script that runs the compiled sync (`scripts/backfill-year-islands.mjs`), never a second copy of the rules. Dev harness: `/year-islands-dev.html` (sample classmates; `?theme=dark`, `?classmates=none\|slow\|error`) |

---

## 9. Known inconsistencies

Code vs `CLAUDE.md` / memory contradictions found during the 2026-06-10 audit. Both sides named; **no winner picked** —
resolve deliberately, don't assume.

1. **Command Word Decoder location.** `CLAUDE.md` (§ Necessary Knowledge, ~lines 422-571) documents `CommandWordDecoder.tsx`
   inside the Exam Strategiser. That tree is **deleted**; the live tool is `components/CommandWordReflex/index.tsx`, a
   standalone IZ tool with its own indigo identity.
2. **Deleted exemplars.** `CLAUDE.md`'s Stage-2/3 primitives + named exemplars (`SrpIdentifier`, `SanityCheckTrainer`,
   `SpotTheTrap`, `WorkingShownAllocator`, `SubTaskCeilingVisualiser`, `ComparativeTextsLinker`) describe the deleted
   `components/ExamStrategiser/` tree. Live stand-ins: `ExamCrisisManagementModule.tsx`, `CAOPointsSimulator.tsx`,
   `PeerIslandsList.tsx`. *(These long sections are being removed from `CLAUDE.md` in this same change.)*
3. **Category count.** `CLAUDE.md` and `MEMORY.md` say **7 categories** (incl. `the-shield`, `the-launchpad`), but
   `CategoryType`, `categoryColorMap` (`courseData.ts:9-40`) and `categoryTitles` enumerate exactly **5**. `the-shield` /
   `the-launchpad` exist only as comment text and would not typecheck as a course category.
4. **Tailwind / GenAI.** `CLAUDE.md`'s old "Tailwind CDN" / "Gemini API integrated" claims are stale — the repo uses a
   PostCSS build (no CDN in `index.html`), and `firebase.ts`'s apiKey is the public Firebase web config, not a GenAI key.
   Memory is correct here; `CLAUDE.md` is not.
5. **No-coloured-left-borders.** *Resolved 27 Nov 2026 by the design system:* no coloured stripe down the side of
   anything, callouts included (the old Callout spec in `CLAUDE.md` is gone). Remaining `border-l` stripes are leftovers
   to remove when their screen is touched.
6. **Warm cream.** *Resolved by the design system:* the page is white and there is no cream surface; the `cream`
   token and `#FDF8F0` / `#FAFBF6` literals are leftovers to remove when their screen is touched.
7. **Mercury "lavender".** *Obsolete:* the Mercury register is retired (§3); there is no lavender and no purple.
8. **Auth/nav/progress location.** `CLAUDE.md` says App.tsx manages auth (`onAuthStateChanged`) and navigation via local
   state. **Reality:** all three are in `contexts/AuthContext.tsx`, `NavigationContext.tsx`, `ProgressContext.tsx`;
   App.tsx is a data-assembly shell.
9. **Per-module themes vs banned palette.** `moduleThemes.ts` `THEME_COLORS` defines amber/emerald/purple/lime/violet/red
   themes (safelisted in `tailwind.config.ts`), but the banned list forbids those as primary UI. They're pre-pivot legacy
   (only ~3 modules migrated to `accentTheme`); the ~75-file "green migration debt" (off-token emerald/green instead of
   `success #3A8D5F`) is the visible symptom.
10. **`moduleThemes.ts:40` comment** ("Now that Tailwind runs at build time, we can construct class strings dynamically")
    reads as if the JIT-literal constraint is lifted — it only works because the config safelists every emitted shade.
    The comment and the literal-class rule contradict on their face.
11. **Duplicate type defs.** `PointsData`/`StreakData` are declared differently in `hooks/usePoints.ts` + `hooks/useStreak.ts`
    (with `isLoaded`) vs `contexts/ProgressContext.tsx` (with `reload`), and `PointsData` a third time inlined in
    `AppRouter.tsx:115`. Two/three sources of truth for one concept.
12. **Phantom `ModuleProps`.** `CLAUDE.md` presents `interface ModuleProps {...}` as a real exported type. **None exists** —
    the 3-field signature `{onBack, progress, onProgressUpdate}` is inlined everywhere. Do **not** add a `ModuleProps`
    import.
13. **ToolHeader usage.** ToolHeader's docblock says it's "every Innovation Zone tool entry point", but the live content
    tools render no ToolHeader band at all (§2). The comment means the InnovationZone tile list, not the tool bodies.

## 10. Adding a Mark Bank subject — the deliberate-registration list

Shipping a new subject deck (done for Computer Science + Engineering, PR #56) touches every one of these,
and the test net fails loudly on the ones you forget:

1. `scripts/markbank/build-deck.mjs` — a `SUBJECTS` row (title, specVersion, specNote, figureDir).
2. `examiner-reports/<subject>/schemes/<year>-<hl|ol>.md` — the provenance gate reads these; a card whose
   marking points aren't found in its own scheme is dropped at build.
3. `components/MarkBank/figures.json` — every `figureKey` needs a manifest entry (bind-figures.mjs), and
   the build md5-checks each file on disk against it.
4. `components/MarkBank/deck.ts` — strands + `SUBJECTS` entry + `DECKS` dynamic-import pair. A subject in
   `sizes.json` but not `DECKS` shows as ready and opens empty (the Construction Studies failure).
5. `test/markBankDeck.test.ts` — deck imports into `SAMPLE_CARDS` + the topic-id `PREFIX` map (both are
   deliberate-registration guards; AgSci once shipped 733 cards outside the net).
6. `scripts/markbank/authoring/reconcile.py <subject> --baseline write` — the coverage ratchet; the paired
   test pins deck counts + content hashes to `scripts/markbank/coverage-baseline.json`.
7. Where the deck id is not the archive's subject id (`home-economics` is filed as `home-economics-s-and-s`,
   `lcvp` as `link-modules`), the archive id goes in `atlasIds` in `data/atlasModel/headings.json` and in
   `CORPUS_KEY` in `scripts/markbank/paperIndex.mjs`. The page reader and "Open original paper" read it
   through `archiveSubjectId` (`components/PaperTrail/atlasModel.ts`). A path built from the deck id loads
   nothing: 1,541 Home Economics cards said "That page did not load" until #441.

Tariff modelling rules learned the hard way: mark values come from the scheme's printed notation, never
arithmetic ("Any three of the above or similar 2 marks each" is an `anyN` group, not six invented 1-mark
rows); a banded whole-answer tariff ("Fully correct 6 / Almost correct 4") is `questionTotal` with
`marks: null` rows; `orderedSplit`/`questionTotal` rows are menu-class (the scheme's printed candidates,
capped at `MAX_LONG_OPTION_ROWS`), while the five-row cap is for required-recall `fixed` cards only.

## 10a. Listening Studio — where every card with a recording is sat

Listening Studio (`components/ListeningStudio/`, tool id `listening-studio`) is Mark Bank on its listening front page:
InnovationZone mounts `<MarkBank studio />`, so the deck, the student's memory of each card and the recorder
(`handleGrade`) are the ones a review uses. Nothing is authored for it.

- **What goes there.** Every card with `audioMaterial`. Mark Bank's board, counts and review queues take
  `reviewCards` (the cards without a recording) and its board links to the Studio. Do not put a listening card back
  into a review queue; do not give the Studio cards of its own.
- **Grouping** is read off fields a card already has (`model.ts`): sitting (year, level, June or deferred), section
  (what the paper numbers: Question 5, Section B, Cuid A), extract (what is heard as one piece). Parts are put in
  printed order from `questionRef`, never deck order. Keep writing `questionRef`, `audioMaterial.label`, `section` and
  `stem` as the existing cards of that subject do, or the Studio will file the card oddly.
- **A new subject with recordings** must be added to `LISTENING_SUBJECT_IDS` and to `SEC_SUBJECT_CODES` (the SEC's
  subject code in its recordings' file ids, e.g. Music is `067`), with its own rule in `place()` if the general one
  (the card's `section`, one extract a section) does not suit its paper. `test/listeningStudioModel.test.ts` fails
  until it is listed, fails on a wrong code, and fails if any recording card is left unplaced.
- **Front page: the Year wall** (approved by Alex, 20 Nov 2026). The Studio fills the screen from the moment it opens.
  The sheet holds the student's listening subjects as tabs, the level, and one tile for each paper showing how much of
  it has been sat; "All subjects" turns the sheet into the subject screen. The ground holds the chosen paper and its
  sections. The last section opened is kept per student on the device (`ls:left-off:<uid>`) and offered as "Where
  you left off". The subject screen counts hosted recordings from `hostedAudio.json` by subject code, so it needs no
  deck; totals per subject are deliberately not shown there, because they would need every deck loaded.
- **Marking is never re-implemented.** Each part mounts the reviewer in place: `<SessionScreen embedded={{ ... }}>`
  draws only that card's scheme, with the same controls and arithmetic, and reports the result a commit would
  record. A new card kind or scheme treatment therefore needs no Studio work. The host saves one result per part and
  leaves a part the student never reached unrecorded.
- **Recordings.** The player resolves the address as Mark Bank does (`audioStorage.ts`). A recording still at the
  SEC's own address cannot play in the app, so the Studio offers the SEC's page and draws no player. No card has a
  start time yet: the recording runs through the whole test with a seek bar, and its position is kept for the visit.
- **Look (approved by Alex, 20 Nov 2026).** A charcoal ground with the recording on it, the questions on a rounded
  sheet, DM Sans throughout, answers on a line, orange only where the recording has reached. This is a deliberate,
  approved exception to "no dark backgrounds in tool surfaces" (§5) for this one full-screen sitting. The sheet takes
  Mark Bank's `--mb-*` tokens, so it follows light and dark and an embedded scheme sits on it without a seam.
- **Dev harness:** `/listening-studio-dev.html` (`?subject=French&level=higher&theme=dark`).

## 10b. Topic Atlas — an older or duplicate row is a question alias

Some Atlas papers list a printed question twice: an older whole-question or section row beside the part rows the
cards are filed on (Russian 2010-2018), or part rows inside a whole-section card (Japanese `also`). Never credit such
a row in the check alone and never file a card twice: name it as a question alias of the card, in the card's address
(`aliases` in `scripts/atlas-model/cardAtlasAddress.ts`; Russian's reviewed list is
`scripts/atlas-model/question-aliases/russian.json`), and rebuild the subject's record
(`node scripts/atlas-model/build-ask-topics.mjs <subject>`). The record lists the row with card ids only; the Atlas
then shows those cards and their headings on it (`atlasModel.asksForQuestion`, `isQuestionAlias`), each card keeps its
one Atlas question and link, and the check counts the row only because the app shows a card there. An alias must be a
row of the card's own booklet with no card of its own. The older `extraCredit` (Irish, Maths, Accounting, Agricultural
Science, French) counts a row the app shows nothing on; `runAtlasModelChecks().creditOnly` lists those rows until they
move.

---

## 10c. Mark Bank pictures — what a question points at is on the card

Alex, 4 December 2026: "what a question needs in order to be answered is visible on the card, with the question,
before the student answers." A card whose words send the student to a printed picture, map, graph, diagram or table
("the photographs above", "Examine the table", "Figure 3") shows that part of the SEC paper under its own words. It
is never behind a button, never redrawn or retyped, and never includes a neighbouring question.

- **How it gets there.** Authored cards are not edited. `scripts/markbank/pictures/build.py` reads each card's
  attached printed page, measures the card's own question on it and writes one generated file per subject,
  `components/MarkBank/cards/pictures/<subject>.json` (registered in `cards/pictures/index.ts`). `loadCards`
  (`deck.ts`) lays the cuts over the authored cards with `withPictureCuts` (`pictureCuts.ts`); a cut source carries
  `displayInline` and `onCardCut` and the session screen draws it under the question's words. Never edit a cut file by
  hand; a marking-scheme source is never cut.
- **After authoring or changing a card that points at something printed** (or changing a card's `questionRef`, paper
  or attached pages), run, where the paper corpus is:
  `python3 scripts/markbank/pictures/build.py --subject <subject>` then `python3 scripts/markbank/pictures/verify.py`,
  and commit what they write. `test/markBankPicturesOnCard.test.ts` fails until you do: it names the card, or says
  the subject's cuts were measured from cards that have since changed.
- **The two checks.** The test reads the decks the app loads (`pointsAt.mjs` is the wording check). `verify.py` reads
  the printed pages: every attached page is in the paper store, every cut is on a page that exists, no cut holds
  the opening line of a question or part that is not the card's own, no cut draws "This question continues on the
  next page.", and no unlabelled lead-in sits on the wrong card. Its result is pinned by a receipt
  (`verify-receipt.json`) that names the cut files it read.
- **An unlabelled lead-in goes with the part it opens** (5 December 2026). "Another student carried out this
  experiment…" printed between part (v) and part (vi) has no label, so read by the labels alone it is the tail of
  part (v). `question_blocks.lead_in_above` finds such a paragraph (with the figure under it, and through a table
  printed between two of its paragraphs): it starts the cut of the part it opens, and ends the part before. A later
  part at the same level gets it too when the card's own words carry it. A paragraph ending in "?" is a question,
  not a lead-in. "This question continues on the next page." is page furniture (`blocks.is_footer`), and a band
  holding nothing but a marks total ("75 marks", `blocks.MARKS_TOTAL`) is not drawn on its own.
- **A cut read off the paper by hand may leave a small part of its box blank** (`page-choices.json`: a sixth item,
  `[[x0, y0, x1, y1], …]`). Use it only where print that belongs to another part sits inside the box of a picture the
  card needs ("3?", the end of part (a)'s line, under a diagram's Price label). The card draws blank paper there
  (`PreviewCuts` and `CropView`); nothing is redrawn. The build uses the same for a turn-over line it cannot end a
  cut above (a whole-page cut whose page has a frame drawn round it).
- **When the rules cannot reach a card's picture**, read it off the paper and say so in
  `scripts/markbank/pictures/page-choices.json` (page, regions, why). A card that reads as pointing at a picture but
  is owed none goes in `residue.json` with its reason; a cut the paper check flags that is right as it is goes in
  `verify-reviewed.json` with its reason. Both lists fail the test when an entry goes stale.
- **Every printed page on a card is drawn from a light picture of that page** (WebP, 1300 px wide, about 60 KB)
  under `public/exam-figures/markbank-sheets/`, written by the same build. A card never downloads the whole paper
  (median 2 MB, up to 15 MB) to show its picture: on a slow connection that took 18 s for the starting Geography card
  and 50 s for a 10 MB paper. The paper itself opens only from Enlarge printed pages (Alex, 4 December 2026, "All
  pages"). Like the rest of `exam-figures` these are served from hosting, pruned from the native apps
  (`scripts/prune-native-assets.mjs`) and not precached. In a sparse worktree that leaves `public/exam-figures` out,
  write the existing light pictures back first (`git show HEAD:<path> > <path>`) so the build reuses them, and stage
  new ones with `git add --sparse`.
- **Look at the cuts; the checks are not enough.** On 4 December 2026, 55 cuts that passed both checks were wrong: a
  neighbour's heading or first line printed straight under a figure, the next section's heading ("B (30 marks)"), an
  unnumbered lead-in at the top of a page that belongs to the parts after it, a figure printed beside the opening
  lines and sliced by a full-width cut. After a rebuild, draw a sample with `scripts/markbank/pictures/render.py` and
  look at it.
- **Where the printed extract holds the card's words, it stands in place of them** (Alex, 4 December 2026, evening:
  "There is no need to show the text AND the Pic - just the pic is perfect"). The build checks word by word
  (`build.py` `printed_words`: every word of four letters or more in the lead-in and question printed inside the cut,
  bar retelling words) and lists those cards in the file's `printedWords`; the loader marks their cut sources
  `printedWords`; the session screen leaves the typed words out (they stay for a screen reader). A card whose words
  carry more than the cut prints, a listening card and a multiple-choice card keep their words. The receipt holds
  these cards' words, so editing them fails the test until the subject is rebuilt.
- **A test that compares a deck's cards with its authored list** loads them with `loadAuthoredCards`; `loadCards` is
  what the student sees, pictures included.

## 11. Device alerts — notifications and the iOS Live Activity

- **Local plugins must be registered by hand.** Capacitor 8 only auto-registers the plugins `cap sync` lists from
  `node_modules` (`packageClassList`). A plugin that lives in the app target (`StudyLiveActivityPlugin`,
  `SignInWithApplePlugin`) is registered in `ios/App/App/NextStepBridgeViewController.swift`
  (`capacitorDidLoad` → `bridge?.registerPluginInstance(...)`); `Main.storyboard` points at that class.
- **`@capacitor/local-notifications` 8.3+ prompts from `schedule()`** and, on Android 12+, opens the Alarms settings
  screen for exact alarms. `services/notifications.ts` checks permission first and only asks for exact alarms the
  student already granted; keep it that way.
- **The session engine owns device alerts.** `hooks/useStudyTimerAlerts.ts` runs inside the uid-keyed
  `StudySessionEngine`, so sign-out and a different student signing in cancel the notification and end the Live
  Activity; `nextstepuni:session-cleared` (fired by `clearLocalSessionData`) does the same without React.
- **The Live Activity** is the `StudyTimerWidget` extension (`com.nextstepuni.app.StudyTimer`) plus
  `ios/App/Shared/StudyTimerAttributes.swift`, compiled into both targets. Project changes go through
  `scripts/ios/add-study-timer-widget.rb` (xcodeproj gem), not hand edits. Its colours are fixed per colour scheme
  inside the view: asset-catalog colours were resolved in two appearances on the iOS 26 Lock Screen.
- **One timer limit across app and native UI.** `StudyActivityState.totalSeconds` includes the open-ended
  session's four-hour cap. Swift's `timerEndsAt` supplies both the system clock range and the ActivityKit
  stale deadline, including when JavaScript is suspended. A stale stopwatch says "Ready to log".
- **Accept one extension per completion.** `useStudySession` claims an extension synchronously before
  React renders again. Repeated requests must not inflate saved minutes or disagree with the deadline;
  the guard resets when the extended countdown completes. Keep interruption/relaunch regressions in
  `test/studyTimerInterruption.test.tsx` alongside extension and notification coverage.
- **Release bumps:** the extension carries its own `MARKETING_VERSION` / `CURRENT_PROJECT_VERSION` (Debug and
  Release). Bump all four with the app's or App Store Connect flags the mismatch.
- **Simulator check without an account** (Debug builds only): `xcrun simctl launch booted com.nextstepuni.app
  -NSUStudyTimerDemo '{"notifyIn":45,"remaining":1110,"mode":"running"}'` (`mode`: running, paused, countup, done;
  `roomOpen: true` suppresses the in-app banner). See `services/studyTimerDemo.ts`.

### Optional study app blocking — iPhone/iPad

- Alex approved iPhone/iPad first on 10 November. Keep the existing Study Room
  design. `StudyFocusChoice` uses its existing option row, switch and button;
  unsupported devices render nothing. No CSS, artwork or planner changes.
- `useStudyFocusSession` runs in the account-scoped session engine. Wait for
  `identityReady` before reconciling a native launch, so initial auth restoration
  does not erase saved choices. Pause, completion, discard and sign-out release
  the shield; resume/extension reschedules it. Never put this lifecycle in a view.
- `StudyFocusPlugin` uses individual Screen Time authorization on iOS 16+,
  requested only by a tap. The system picker returns opaque tokens stored in
  `group.com.nextstepuni.app.studyfocus`. Only counts/status cross the bridge;
  never upload tokens, application names or usage. The state file is excluded
  from device backups. Switching accounts or signing
  out clears choices. Revoking authorization invalidates tokens and clears them.
- `StudyFocusMonitor` is a DeviceActivity extension sharing `StudyFocusStore` and
  its file lock with the app. Register monitoring and persist the generation and
  deadline BEFORE shielding. Old callbacks cannot clear a newer generation.
  Errors release this named store only; never clear another feature's settings.
- DeviceActivity requires intervals of at least 15 minutes. For shorter sessions
  use an already-ongoing 16-minute monitoring window ending at the actual timer
  deadline. No usage events are requested. This preserves 5/10-minute sessions
  and short extensions. Validate this path on signed physical devices before
  release. Apple delivers interval callbacks when the device is in use; do not
  promise exact-second cleanup while the device is asleep.
- Run `ruby scripts/ios/add-study-focus.rb` for project updates. It provisions
  nothing and is idempotent. The app and monitor need the Family Controls
  capability and shared App Group; distribution needs Apple's approval for BOTH
  bundle IDs. Keep the monitor version/build aligned with the app. The existing
  Live Activity widget does not use Screen Time and needs no new entitlement.
- Before release: verify real picker/permission handling, blocking selected apps
  while notes remain available, 5/10/25-minute deadlines, stopwatch cap, pause,
  resume, extension, force quit, lock/unlock, denied/revoked permission, relaunch
  and account changes. Unit checks and simulator compilation are not evidence of
  Screen Time enforcement. See `test/studyFocus*.test.tsx` and the Foundation-only
  policy checks in `scripts/ios/test-study-focus.swift`.


## Dated study plan — feedback implementation, November 2026

- `useDatedStudyPlan` supplies one account-scoped dated plan to Home, Planner,
  Progress, War Room and both Study Room variants. Use `getBlockId`; never make
  `block-${index}` identities or recompute a separate timetable in an enabled consumer.
- Alex explicitly rejected the redesigned planner on 10 November. This is an
  algorithm-only change. Preserve the existing Study Room, PlannerWorkbench,
  settings, cards, typography, artwork, colours and layout. No new planner UI
  or availability questionnaire. Check all affected surfaces, not only Study Room JSX.
- Existing profile rest days and block duration feed `profilePlanSettings`. The
  former planner's lowest ceiling (360 minutes/week, at most 90/day) is retained
  as a product limit, never claimed as measured availability or a scientific dose.
  Nearer exams and longer blocks do not raise it; all seven rest days are valid.
  Previously configured explicit budgets remain bounded. The engine can deduct
  assigned work, breaks and buffer if supplied, but does not invent these inputs.
  Completed/manual tasks and their occurrence IDs survive replanning/week rollover.
- Routine opportunities stay within their own week and prefer less-loaded days;
  actual due reviews retain their dates. Keep every task's declared duration:
  leftover minutes must not silently shorten the student's chosen practice block.
  Resolve prerequisites before follow-ups. When there is room for two whole
  practice blocks, favour an early first contact and a separate later date.
  These spacing and placement rules are product policy, not an optimal-dose claim.
- Confidence, completion and independent recall are distinct signals. Canonical
  topic evidence uses the curriculum registry; Junior Cycle/LCA use subject coverage
  without borrowing senior topics. Mark Bank retains ownership of card review dates.
- `StudySessionQuiz` passes actual marked questions to `studyQuizEvidence` as each
  answer is committed, so closing partway through retains completed results.
  Aggregate once per canonical topic and quiz session; skips have no result.
  Self-assessed full marks schedule a short follow-up without increasing independent
  retrieval successes. Zero/partial marks bring practice forward. Store source and
  aggregate marks, never answer text. Ambiguous multi-topic marks remain card-only;
  do not assign a whole-question score to every topic selected for the session.
  Existing topic confidence must not erase observed quiz evidence during sync.
- `progress/{uid}/studyPlans/current` stores the bounded working plan (28 days of
  past tasks plus the current fortnight), settings and retrieval evidence. Actual
  study history stays in existing sessions/completions. Include this subcollection
  in owner rules, account erasure and exports. No points or streaks live here.
- Sync hydrates before uploading defaults. Use `mergeFields` at individual task and
  topic map entries, and at complete settings/deadline/requirement fields: ordinary
  recursive merge cannot remove a deleted date exception. Never write empty task
  maps. An account-scoped local outbox retains failed changes for retry. Separate
  tasks merge independently; concurrent edits of the same task use last server write.
- `data/studyEvidence.ts` pairs student guidance with primary studies and their
  limits. Hours, duration, priority weights and exact intervals are product policy,
  not research-proven optimal doses. Rotating school subjects is coverage, not the
  same intervention as interleaving mathematical problem types.
- Review using the existing localhost demo route in the real app. The rejected
  standalone dated-planner component and its stylesheet have been deleted.
  `study-planner-local.html` now only embeds the real app with its existing localhost
  demo mechanism. Use `?screen=planner` to inspect the original PlannerWorkbench.
- Research references: Roediger & Karpicke (2006), retrieval practice; Cepeda et al.
  (2008), spacing; Butler, Karpicke & Roediger (2008), corrective feedback; Rohrer,
  Dedrick & Stershic (2015), interleaved mathematical problems. Primary-source URLs
  and limits are preserved in `data/studyEvidence.ts`. No new panels are required.
