import { BrandedSupport,FocusCompanion } from './learning/WideFeatures';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { motion } from 'framer-motion';
import { ArrowRight,Quote } from 'lucide-react';
import { PressBox } from './ui/List';
import React,{ useContext,useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigation } from '../contexts/NavigationContext';
import { isLeavingTool } from './launchpad/leavingTools';
import { toolClosedForCycle } from './MarkBank/juniorRelease';
import { type ModuleTheme } from '../types';
import { MotionDiv } from './Motion';
import { BrandBook } from './learning/BrandBook';
import { Popover,PopoverContent,PopoverTrigger } from './learning/DefinitionPopover';
import { Artwork,Eyebrow } from './learning/shared';
import { ReaderStepContext } from './learning/readerContext';
import './learning/exercise.css';

/* ═══════════════════════════════════════════════════════
   Highlight — inline discovery tooltip
   ═══════════════════════════════════════════════════════ */

interface HighlightProps {
  children?: React.ReactNode;
  description: string;
  theme: ModuleTheme;
}

export const Highlight = ({ children, description }: HighlightProps) => (
  <Popover><PopoverTrigger className="mr-term">{children}</PopoverTrigger><PopoverContent className="mr-definition"><p>{description}</p></PopoverContent></Popover>
);

/* ═══════════════════════════════════════════════════════
   ReadingSection — approved learning notebook
   ═══════════════════════════════════════════════════════ */

interface ReadingSectionProps {
  title: string;
  eyebrow: string;
  icon: any;
  children?: React.ReactNode;
  theme: ModuleTheme;
}

export const ReadingSection = ({ title, eyebrow, children }: ReadingSectionProps) => {
  // In the reader the label says where the step sits ("Step 4 of 5 · Retraining", the step's own
  // name after its number); the Thinker stands bare, with no tile behind him (area 5).
  const step = useContext(ReaderStepContext);
  const own = eyebrow?.includes(' // ') ? eyebrow.split(' // ').slice(1).join(' // ') : /^step\s*\d+$/i.test(eyebrow?.trim() ?? '') ? '' : eyebrow;
  const name = step?.name || own;
  const label = step ? <>Step <span className="rd-live">{step.index + 1} of {step.total}</span>{name ? ` · ${name}` : null}</> : eyebrow;
  return (
  <section className="mr-lesson">
    <header className="mr-lesson-heading"><div><Eyebrow>{label}</Eyebrow><h1 tabIndex={-1}>{title}</h1></div><Artwork src="/assets/star-crew/companions/thinker.png" size={124} transparentBackground /></header>
    <div className="mr-prose" style={{ fontSize: 'calc(17px * var(--reading-scale, 1))', lineHeight: 'var(--reading-lh, 1.85)' }}>{children}</div>
  </section>
  );
};

/* ═══════════════════════════════════════════════════════
   MicroCommitment — a small beginning in the learning notebook
   ═══════════════════════════════════════════════════════ */

interface MicroCommitmentProps {
  children?: React.ReactNode;
  theme: ModuleTheme;
  northStarNudge?: string;
  artwork?: "thinker";
}

export const MicroCommitment = ({ children, northStarNudge, artwork }: MicroCommitmentProps) => (
  <section className="mr-small-beginning"><header>{artwork === "thinker" ? <FocusCompanion size={38}/> : <BrandBook size={30}/>}<h3>A small beginning.</h3></header><div>{children}</div>{northStarNudge && <p className="mr-note-status">Remember: {northStarNudge}</p>}</section>
);

/* ═══════════════════════════════════════════════════════
   ToolJumpCard — link from a module to the relevant tool
   ═══════════════════════════════════════════════════════ */

interface ToolJumpCardProps {
  /** Tool ID — must match an Innovation Zone tool key
   *  ('planner', 'war-room', 'cao-simulator', 'future-finder',
   *   'war-room', 'comeback', 'journey', 'points-passport'). */
  toolId: string;
  /** Headline shown to the student, e.g. "Try this in the Spaced Repetition Timetable" */
  title: string;
  /** Short supporting line under the title. */
  description: string;
  /** Optional CTA label. Defaults to "Open tool". */
  ctaLabel?: string;
}

export const ToolJumpCard: React.FC<ToolJumpCardProps> = ({ toolId, title, description, ctaLabel }) => {
  const nav = useNavigation();
  const { user } = useAuth();
  // A tool that has left the app for now shows no card: its door goes, the module's words
  // stay in the code (whether they are cut is the owner's call, through the cut-content record).
  if (isLeavingTool(toolId)) return null;
  // Nor does a tool that is shut to this student's cycle (a Leaving Cert tool, for a junior student).
  if (toolClosedForCycle(toolId, user?.curriculumLevel)) return null;
  // A box you press (area 5b): a line, no shadow, no orange disc; its label in small capitals, the arrow in ink.
  return (
    <MotionDiv
      initial={{ opacity: 0, y: 12 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: '-40px' }}
      transition={{ duration: 0.5, ease: [0.25, 1, 0.5, 1] }}
      className="ms-tool"
    >
      <PressBox onPress={() => nav.navigateToInnovationZone(toolId)} className="module-tool-jump ms-tool-box">
        <span className="ms-tool-row">
          <span className="ms-tool-copy">
            <span className="ex-label ms-tool-label">
              Apply this · Tool
            </span>
            <span className="ms-tool-title">
              {title}
            </span>
            <span className="ms-tool-text">
              {description}
            </span>
          </span>
          <ArrowRight size={20} strokeWidth={1.75} className="ms-tool-arrow" aria-hidden="true" />
        </span>
        {ctaLabel && (
          <span className="ms-tool-cta">
            {ctaLabel}
            <ArrowRight size={16} strokeWidth={2} aria-hidden="true" />
          </span>
        )}
      </PressBox>
    </MotionDiv>
  );
};

/* ═══════════════════════════════════════════════════════
   PersonalStory — intimate, warm founder quote
   ═══════════════════════════════════════════════════════ */

interface PersonalStoryProps {
  children: React.ReactNode;
  name: string;
  role?: string;
  /** Junior Cycle variant. When the reader is a JC student (1st–3rd year) and
   *  this is supplied, it replaces name/role/children so 12–15 year-olds aren't
   *  shown senior-only framing (mocks, CAO points, 5th/6th year, college).
   *  Content complexity audit 2026-07 — see compliance/JC_READABILITY_AUDIT.md. */
  junior?: { name?: string; role?: string; children: React.ReactNode };
}

export const PersonalStory = ({ children, name, role, junior }: PersonalStoryProps) => {
  const { user } = useAuth();
  const useJunior = user?.curriculumLevel === 'junior' && !!junior;
  const shownName = useJunior ? (junior!.name ?? name) : name;
  const shownRole = useJunior ? junior!.role : role;
  const shownChildren = useJunior ? junior!.children : children;
  const isFounderStory = /founder/i.test(shownRole ?? '');
  return (
  <MotionDiv
    initial={{ opacity: 0, y: 8 }}
    whileInView={{ opacity: 1, y: 0 }}
    viewport={{ once: true, margin: '-40px' }}
    transition={{ duration: 0.5, ease: [0.25, 1, 0.5, 1] }}
    className="ms-story"
  >
    <div aria-hidden="true" className="ms-story-mark">
      &rdquo;
    </div>
    <div className="ms-story-head">
      <Quote size={16} strokeWidth={2} className="ms-story-icon" aria-hidden="true" />
      <p className="ms-story-who">
        <span className="ms-story-name">{shownName}</span>
        {shownRole && (
          <span className="ms-story-role">{shownRole}</span>
        )}
      </p>
      {/* Honesty label: student voices are illustrative composites drawn from
          common student experiences, not quotes from identifiable named
          students. Rendered app-wide so no PersonalStory implies a real,
          traceable individual. See docs/module-content-audit-2026-07-21.md. */}
      <span
        className="ms-story-label"
        title={isFounderStory ? 'A first-person note from the NextStepUni founder.' : 'An illustrative example based on common student experiences — not a quote from a specific named student.'}
      >
        {isFounderStory ? 'Founder’s note' : 'Illustrative'}
      </span>
    </div>
    <div className="ms-story-text">
      {shownChildren}
    </div>
  </MotionDiv>
  );
};

/* ═══════════════════════════════════════════════════════
   SupportSignpost — wellbeing safety net
   Rendered in modules that touch exam stress, anxiety or crisis
   (Catastrophic Thinking, Exam Crisis Management, Emotional
   Intelligence…). These modules coach students through distressing
   feelings, so they must always point to real human support for
   anything bigger than exam nerves. Shown in BOTH essentials and
   full render paths. See docs/module-content-audit-2026-07-21.md.
   ═══════════════════════════════════════════════════════ */

export const SupportSignpost = BrandedSupport;

/* ═══════════════════════════════════════════════════════
   DualChartComparison
   ═══════════════════════════════════════════════════════ */

interface ChartSeriesData { data: number[]; color: string; legendLabel: string; }
interface ChartPhase { label: string; x1: number; x2: number; color: string; }
interface ChartPanelConfig { label: string; primary: ChartSeriesData; secondary: ChartSeriesData; phases?: ChartPhase[]; areaSource?: 'primary' | 'secondary'; borderColor: 'rose' | 'emerald'; }
interface DualChartComparisonProps { heading: string; subheading: string; xLabels: string[]; leftPanel: ChartPanelConfig; rightPanel: ChartPanelConfig; revealButtonText: string; revealButtonColor: string; revealButtonHover: string; teaserText: string; leftDescription: React.ReactNode; rightDescription: React.ReactNode; idPrefix: string; }

const BORDER_COLORS = { rose: { border: "border-[var(--module-line)] dark:border-[var(--module-line)]", bg: "bg-[var(--module-danger-soft)] dark:bg-[var(--module-danger-soft)]", descBorder: "border-[var(--module-line)] dark:border-[var(--module-line)]", descBg: "bg-[var(--module-danger-soft)] dark:bg-[var(--module-danger-soft)]" }, emerald: { border: "border-[var(--module-line)] dark:border-[var(--module-line)]", bg: "bg-[var(--module-success-soft)] dark:bg-[var(--module-success-soft)]", descBorder: "border-[var(--module-line)] dark:border-[var(--module-line)]", descBg: "bg-[var(--module-success-soft)] dark:bg-[var(--module-success-soft)]" } } as const;

const SVG_W = 440, SVG_H = 260, PAD_L = 8, PAD_R = 8, PAD_T = 28, PAD_B = 44;
const CHART_W = SVG_W - PAD_L - PAD_R, CHART_H = SVG_H - PAD_T - PAD_B;
const chartToX = (f: number) => PAD_L + f * CHART_W;
const chartToY = (f: number) => PAD_T + (1 - f) * CHART_H;

function chartBuildArea(data: number[]): string { const pts = data.map((v, i) => ({ x: chartToX(i / (data.length - 1)), y: chartToY(v) })); let d = `M ${pts[0].x} ${chartToY(0)} L ${pts[0].x} ${pts[0].y}`; for (let i = 1; i < pts.length; i++) { const cx1 = pts[i-1].x + (pts[i].x - pts[i-1].x) * 0.4; const cx2 = pts[i-1].x + (pts[i].x - pts[i-1].x) * 0.6; d += ` C ${cx1} ${pts[i-1].y}, ${cx2} ${pts[i].y}, ${pts[i].x} ${pts[i].y}`; } d += ` L ${pts[pts.length-1].x} ${chartToY(0)} Z`; return d; }
function chartBuildLine(data: number[]): string { const pts = data.map((v, i) => ({ x: chartToX(i / (data.length - 1)), y: chartToY(v) })); let d = `M ${pts[0].x} ${pts[0].y}`; for (let i = 1; i < pts.length; i++) { const cx1 = pts[i-1].x + (pts[i].x - pts[i-1].x) * 0.4; const cx2 = pts[i-1].x + (pts[i].x - pts[i-1].x) * 0.6; d += ` C ${cx1} ${pts[i-1].y}, ${cx2} ${pts[i].y}, ${pts[i].x} ${pts[i].y}`; } return d; }

const DualChartSvg = ({ panel, xLabels, gradientId }: { panel: ChartPanelConfig; xLabels: string[]; gradientId: string }) => { const areaData = panel.areaSource === 'secondary' ? panel.secondary.data : panel.primary.data; const areaColor = panel.primary.color; const pLW = panel.primary.legendLabel.length * 5 + 20; const sLW = panel.secondary.legendLabel.length * 5 + 20; const legendStartX = SVG_W - PAD_R - pLW - sLW - 8; return (<svg viewBox={`0 0 ${SVG_W} ${SVG_H}`} className="w-full"><defs><linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={areaColor} stopOpacity="0.5" /><stop offset="100%" stopColor={areaColor} stopOpacity="0.05" /></linearGradient></defs>{[0.25,0.5,0.75,1.0].map(v => <line key={v} x1={PAD_L} x2={SVG_W-PAD_R} y1={chartToY(v)} y2={chartToY(v)} stroke="var(--module-muted)" strokeOpacity="0.15" strokeDasharray="3 3" />)}<line x1={PAD_L} x2={SVG_W-PAD_R} y1={chartToY(0)} y2={chartToY(0)} stroke="var(--module-muted)" strokeOpacity="0.3" /><motion.path d={chartBuildArea(areaData)} fill={`url(#${gradientId})`} initial={{opacity:0}} animate={{opacity:1}} transition={{duration:0.8}} /><motion.path d={chartBuildLine(panel.primary.data)} fill="none" stroke={areaColor} strokeWidth="2.5" strokeLinecap="round" initial={{pathLength:0}} animate={{pathLength:1}} transition={{duration:1.2,ease:'easeOut'}} /><motion.path d={chartBuildLine(panel.secondary.data)} fill="none" stroke={panel.secondary.color} strokeWidth="1.5" strokeDasharray="5 3" strokeLinecap="round" initial={{pathLength:0}} animate={{pathLength:1}} transition={{duration:1.2,ease:'easeOut',delay:0.3}} />{panel.primary.data.map((v,i) => <motion.circle key={i} cx={chartToX(i/(panel.primary.data.length-1))} cy={chartToY(v)} r="3.5" fill={areaColor} initial={{scale:0}} animate={{scale:1}} transition={{delay:0.2*i+0.3}} />)}<text x={PAD_L+2} y={chartToY(1.0)-4} fontSize="9" fill="var(--module-surface)" fontWeight="600">High</text><text x={PAD_L+2} y={chartToY(0)-4} fontSize="9" fill="var(--module-surface)" fontWeight="600">Low</text>{xLabels.map((m,i) => <text key={m} x={chartToX(i/(xLabels.length-1))} y={chartToY(0)+14} fontSize="9" fill="var(--module-surface)" textAnchor="middle" fontWeight="600">{m}</text>)}{panel.phases?.map((p,i) => <text key={i} x={chartToX((p.x1+p.x2)/2)} y={chartToY(0)+28} fontSize="8" fill={p.color} textAnchor="middle" fontWeight="700">{p.label}</text>)}<text x={SVG_W/2} y={14} fontSize="11" fill="var(--ink-muted)" textAnchor="middle" fontWeight="700">{panel.label}</text><line x1={legendStartX} x2={legendStartX+16} y1={14} y2={14} stroke={areaColor} strokeWidth="2" /><text x={legendStartX+20} y={17} fontSize="8" fill="var(--module-surface)">{panel.primary.legendLabel}</text><line x1={legendStartX+pLW+4} x2={legendStartX+pLW+20} y1={14} y2={14} stroke={panel.secondary.color} strokeWidth="1.5" strokeDasharray="4 2" /><text x={legendStartX+pLW+24} y={17} fontSize="8" fill="var(--module-surface)">{panel.secondary.legendLabel}</text></svg>); };

export const DualChartComparison = ({ heading, subheading, xLabels, leftPanel, rightPanel, revealButtonText, revealButtonColor, revealButtonHover, teaserText, leftDescription, rightDescription, idPrefix }: DualChartComparisonProps) => { const [revealed, setRevealed] = useState(false); const lc = BORDER_COLORS[leftPanel.borderColor]; const rc = BORDER_COLORS[rightPanel.borderColor]; return (<div className="my-14 p-6 md:p-10 bg-[var(--module-surface)] dark:bg-[var(--module-surface)] rounded-2xl border border-[var(--module-line)] dark:border-[var(--module-line)]" style={{boxShadow:'none'}}><h4 className="font-serif text-2xl font-semibold text-[var(--module-ink)] dark:text-[var(--module-ink)] text-center">{heading}</h4><p className="text-center text-sm text-[var(--module-muted)] dark:text-[var(--module-muted)] mb-6">{subheading}</p>{!revealed ? (<div className="text-center"><p className="text-sm text-[var(--module-muted)] dark:text-[var(--module-muted)] mb-4">{teaserText}</p><button onClick={() => setRevealed(true)} className={`px-5 py-2.5 text-sm font-bold rounded-xl ${revealButtonColor} text-white ${revealButtonHover} transition-colors`} data-wide-button="true">{revealButtonText}</button></div>) : (<MotionDiv initial={{opacity:0,y:12}} animate={{opacity:1,y:0}} transition={{duration:0.4}}><div className="grid md:grid-cols-2 gap-4 mb-5"><div className={`rounded-xl border ${lc.border} ${lc.bg} p-3`}><DualChartSvg panel={leftPanel} xLabels={xLabels} gradientId={`${idPrefix}-left-grad`} /></div><div className={`rounded-xl border ${rc.border} ${rc.bg} p-3`}><DualChartSvg panel={rightPanel} xLabels={xLabels} gradientId={`${idPrefix}-right-grad`} /></div></div><div className="grid md:grid-cols-2 gap-4 text-sm"><div className={`flex items-start gap-2.5 p-3 rounded-xl ${lc.descBg} border ${lc.descBorder}`}>{leftDescription}</div><div className={`flex items-start gap-2.5 p-3 rounded-xl ${rc.descBg} border ${rc.descBorder}`}>{rightDescription}</div></div></MotionDiv>)}</div>); };

/* ═══════════════════════════════════════════════════════
   ActivityRing
   ═══════════════════════════════════════════════════════ */

interface ActivityRingProps { progress: number; color?: string; size?: number; strokeWidth?: number; }

export const ActivityRing = ({ progress, size, strokeWidth }: ActivityRingProps) => { const sw = strokeWidth ?? 10; const r = size ? (size/2)-(sw/2) : 35; const vb = size ?? 96; const cx = vb/2; const circumference = 2*Math.PI*r; const offset = circumference-(progress/100)*circumference; const px = size ? `${size}px` : '96px'; return (<div className={`relative flex items-center justify-center ${size ? '' : 'w-24 h-24'} mx-auto mb-4`} style={size ? {width:px,height:px} : undefined}><svg className="w-full h-full -rotate-90 overflow-visible" viewBox={`0 0 ${vb} ${vb}`}><circle cx={cx} cy={cx} r={r} stroke="var(--module-orange)" strokeWidth={sw} fill="transparent" className="opacity-10" /><motion.circle cx={cx} cy={cx} r={r} stroke="var(--module-orange)" strokeWidth={sw} fill="transparent" strokeDasharray={circumference} initial={{strokeDashoffset:circumference}} animate={{strokeDashoffset:offset}} transition={{duration:1.5,ease:"easeOut"}} strokeLinecap="round" style={{filter:'none'}} /></svg></div>); };

/* ═══════════════════════════════════════════════════════
   ConceptCardGrid — named concepts as visual cards
   ═══════════════════════════════════════════════════════ */

interface ConceptCard {
  number: number;
  term: string;
  description: string;
  highlight?: boolean;
}

interface ConceptCardGridProps {
  cards: ConceptCard[];
  columns?: 2 | 4;
  accentNote?: string;
}

export const ConceptCardGrid = ({ cards, columns = 2, accentNote }: ConceptCardGridProps) => (
  // Named ideas as numbered lines on the page (area 5b; board c-read-flow): no box round words you read, an ink
  // numeral, no orange disc; "Key Lever" a small capitals label; the note plain words under a hairline.
  <div className="my-8 not-prose ms-concepts" data-columns={columns}>
    <ol className="ex-nums">
      {cards.map((card) => (
        <li key={card.number} className={card.highlight ? 'ms-concept ms-concept--key' : 'ms-concept'}>
          {card.highlight && (
            <span className="ex-label ms-concept-key">
              Key Lever
            </span>
          )}
          <span className="ex-num">{card.number}</span>
          <div className="ex-num-copy">
            <p className="ex-num-title">{card.term}</p>
            <p className="ex-num-sub">{card.description}</p>
          </div>
        </li>
      ))}
    </ol>
    {accentNote && (
      <p className="ms-concepts-note">{accentNote}</p>
    )}
  </div>
);

/* ═══════════════════════════════════════════════════════
   GlossaryGrid — quoted term definitions
   ═══════════════════════════════════════════════════════ */

interface GlossaryItem {
  term: string;
  definition: string;
  explanation: string;
  highlight?: boolean;
}

interface GlossaryGridProps {
  items: GlossaryItem[];
}

export const GlossaryGrid: React.FC<GlossaryGridProps> = ({ items }) => (
  // Terms and what they mean, ruled like rows on the page (area 5b): no boxes, no orange pill, one typeface.
  <div className="my-8 not-prose">
    <div className="ex-list ms-glossary">
      {items.map((item, i) => (
        <div key={i} className="ms-glossary-row">
          <div className="ms-glossary-term">
            &ldquo;{item.term}&rdquo;
          </div>
          <div className="ms-glossary-copy">
            <div className="ms-glossary-def">
              = {item.definition}
            </div>
            <div className="ms-glossary-text">
              {item.explanation}
            </div>
          </div>
        </div>
      ))}
    </div>
  </div>
);
