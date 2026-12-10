/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — learning milestones (feature E5). Daily practice stays quiet;
 * this reserves a real, animated, shareable celebration for the moments that
 * actually matter — a streak tier reached, or a count of topics genuinely taken
 * to mastery. Each milestone fires once: acknowledged ids are remembered per uid
 * so a moment never repeats.
 */

import { getStreak } from './streakStore';
import { masteredCount } from './topicMastery';
import { prettyDate } from './receipt';
import { COLORS } from '../../design/tokens';
import { DARK_ARTWORK } from '../../data/darkArtwork';
import type { StarCrewArtwork } from '../../data/starCrewTypes';

export interface Milestone {
  id: string;
  kind: 'streak' | 'mastery';
  value: number;
  title: string;
  blurb: string;
}

const STREAK_TIERS = [7, 14, 30, 50, 100];
const MASTERY_TIERS = [1, 5, 10, 25];

const streakMilestone = (t: number): Milestone => ({
  id: `streak-${t}`,
  kind: 'streak',
  value: t,
  title: `${t}-day streak`,
  blurb: t >= 30 ? 'That is real, durable habit — the thing that moves grades.' : 'Consistency compounds. Keep the run going.',
});
const masteryMilestone = (t: number): Milestone => ({
  id: `mastery-${t}`,
  kind: 'mastery',
  value: t,
  title: t === 1 ? 'First topic mastered' : `${t} topics mastered`,
  blurb: 'Proven by accuracy and retention — not just seen, but owned.',
});

/** Pure: which milestones are newly reached given the current stats and the set
 *  of already-acknowledged ids. Biggest first. */
export function newMilestones(streakLongest: number, mastered: number, seen: Set<string>): Milestone[] {
  const out: Milestone[] = [];
  for (const t of STREAK_TIERS) if (streakLongest >= t && !seen.has(`streak-${t}`)) out.push(streakMilestone(t));
  for (const t of MASTERY_TIERS) if (mastered >= t && !seen.has(`mastery-${t}`)) out.push(masteryMilestone(t));
  return out.sort((a, b) => b.value - a.value);
}

// ─── acknowledgement store ──────────────────────────────────

const PREFIX = 'pt:milestones:';
const readSeen = (uid?: string): Set<string> => {
  try {
    const raw = localStorage.getItem(PREFIX + (uid || 'anon'));
    return new Set(raw ? (JSON.parse(raw) as string[]) : []);
  } catch {
    return new Set();
  }
};
const writeSeen = (uid: string | undefined, seen: Set<string>) => {
  try {
    localStorage.setItem(PREFIX + (uid || 'anon'), JSON.stringify([...seen]));
  } catch {
    /* private mode — degrade silently */
  }
};

/** Milestones reached but not yet celebrated (live stats vs acknowledged ids). */
export function pendingMilestones(uid: string | undefined, now: number): Milestone[] {
  return newMilestones(getStreak(uid, now).longest, masteredCount(uid), readSeen(uid));
}

export function acknowledgeMilestone(uid: string | undefined, id: string): void {
  const seen = readSeen(uid);
  seen.add(id);
  writeSeen(uid, seen);
}

// ─── shareable card ─────────────────────────────────────────

const esc = (s: string) =>
  s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]!));

/** What a downloaded card carries inside itself, so it shows as drawn with no connection: the two faces as
 *  data: URLs and the student's Star Crew character as a data: PNG with a clear background. */
export interface MilestoneCardAssets {
  sans?: string;
  sansBold?: string;
  mono?: string;
  crew?: string;
}

/** The shareable card, in the system's look (before-building 2, the share card): white, the student's
 *  character, the label, the title and its line in ABC Diatype, a hairline, then the wordmark with its
 *  orange full stop · Paper Trail · the date in the mono, written "5 July 2026". */
export function buildMilestoneCardHtml(m: Milestone, dateIso: string, assets: MilestoneCardAssets = {}): string {
  const face = (name: string, url: string | undefined, weight: number) =>
    url ? `@font-face { font-family:"${name}"; src:url(${url}) format("woff2"); font-weight:${weight}; font-display:block; }` : '';
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(m.title)} — Nextstepuni</title>
<style>
  ${face('ABC Diatype', assets.sans, 400)}
  ${face('ABC Diatype', assets.sansBold, 700)}
  ${face('Departure Mono', assets.mono, 400)}
  :root { --page:#fff; --ink:#171717; --ink-2:#575757; --ink-3:#6b6b6b; --line:#d6d6d6; --hairline:#e5e5e5; --orange:${COLORS.accent}; }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { min-height:100vh; display:grid; place-items:center; background:var(--page); color:var(--ink); font-family:"ABC Diatype",system-ui,-apple-system,sans-serif; -webkit-font-smoothing:antialiased; }
  .wrap { position:relative; isolation:isolate; }
  .card { position:relative; width:min(92vw,420px); padding:28px 30px 22px; border:1px solid var(--line); border-radius:20px; background:var(--page); text-align:center;
    box-shadow:0 2px 3px #00000008, 0 13px 25px -9px #00000024; }
  .card::before, .card::after { content:""; position:absolute; inset:0; z-index:-1; border:1px solid var(--line); border-radius:20px; background:var(--page); transform:rotate(-1.3deg); }
  .card::after { transform:rotate(1.3deg); }
  .crew { display:block; width:120px; height:120px; margin:0 auto 14px; }
  .label { font-size:11px; line-height:14px; letter-spacing:.1em; text-transform:uppercase; color:var(--ink-3); }
  h1 { margin-top:8px; font-size:29px; line-height:33px; font-weight:400; letter-spacing:-.04em; }
  p.line { margin:10px auto 0; max-width:330px; font-size:15px; line-height:21px; color:var(--ink-2); text-wrap:balance; }
  .foot { display:flex; justify-content:center; align-items:baseline; gap:6px; margin-top:20px; padding-top:14px; border-top:1px solid var(--hairline); font-size:13px; line-height:16px; color:var(--ink-3); }
  .wordmark { font-size:16px; font-weight:700; letter-spacing:-.043em; color:var(--ink); white-space:nowrap; }
  .wordmark i { font-style:normal; color:var(--orange); }
  .mono { font-family:"Departure Mono",ui-monospace,monospace; font-variant-numeric:tabular-nums; letter-spacing:.02em; }
</style></head>
<body><div class="wrap"><div class="card">
  ${assets.crew ? `<img class="crew" src="${assets.crew}" alt="">` : ''}
  <p class="label">Milestone reached</p>
  <h1>${esc(m.title)}</h1>
  <p class="line">${esc(m.blurb)}</p>
  <p class="foot"><span class="wordmark">nextstepuni<i>.</i></span><span>·</span><span>Paper Trail</span><span>·</span><span class="mono">${esc(prettyDate(dateIso))}</span></p>
</div></div></body></html>`;
}

/** A same-origin file as a data: URL (the faces), or undefined when it cannot be read. */
async function asDataUrl(url: string): Promise<string | undefined> {
  try {
    const response = await fetch(url);
    if (!response.ok) return undefined;
    const blob = await response.blob();
    return await new Promise<string | undefined>(done => {
      const reader = new FileReader();
      reader.onload = () => done(typeof reader.result === 'string' ? reader.result : undefined);
      reader.onerror = () => done(undefined);
      reader.readAsDataURL(blob);
    });
  } catch {
    return undefined;
  }
}

/** The student's character as a small PNG with a clear background, framed as the app frames it
 *  (StarCrewArtwork: its frame's size and offsets, its quarter of a shared sheet). */
async function crewPng(crew: StarCrewArtwork, size = 360): Promise<string | undefined> {
  try {
    const image = new Image();
    image.src = DARK_ARTWORK[crew.src] ?? crew.src;
    await image.decode();
    const canvas = document.createElement('canvas');
    canvas.width = size;
    canvas.height = size;
    const ctx = canvas.getContext('2d');
    if (!ctx) return undefined;
    const { frame } = crew;
    const box = (size * frame.width) / 100;
    const tiled = frame.tile !== undefined;
    const sw = tiled ? image.naturalWidth / 2 : image.naturalWidth;
    const sh = tiled ? image.naturalHeight / 2 : image.naturalHeight;
    const sx = tiled && frame.tile! % 2 ? sw : 0;
    const sy = tiled && frame.tile! > 1 ? sh : 0;
    ctx.drawImage(image, sx, sy, sw, sh, (size * frame.left) / 100, (size * frame.top) / 100, box, box);
    return canvas.toDataURL('image/png');
  } catch {
    return undefined;
  }
}

export async function downloadMilestoneCard(m: Milestone, dateIso: string, crew?: StarCrewArtwork): Promise<void> {
  const [sans, sansBold, mono, crewUrl] = await Promise.all([
    asDataUrl('/fonts/abc-diatype-regular.woff2'),
    asDataUrl('/fonts/abc-diatype-bold.woff2'),
    asDataUrl('/fonts/departure-mono.woff2'),
    crew ? crewPng(crew) : Promise.resolve(undefined),
  ]);
  const blob = new Blob([buildMilestoneCardHtml(m, dateIso, { sans, sansBold, mono, crew: crewUrl })], { type: 'text/html' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `nextstepuni-${m.id}.html`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
