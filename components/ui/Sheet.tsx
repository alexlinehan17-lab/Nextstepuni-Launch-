/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Things that come up over the screen (components.md, "Sheets, dialogs,
 * toasts"; the kit's .sheet and the confirm): one Sheet and one Confirm.
 *
 *   <Sheet open={open} onClose={close} title="What are you studying?"
 *     footer={<Button kind="main" size="lg" block arrow="forward">Choose Mathematics</Button>}>
 *     ...choice tiles...
 *   </Sheet>
 *   <Sheet open title="This week's goal" titleSize="small" onClose={discard} save={{ label: 'Save', onPress: keep }}>   Cancel left, Save right
 *   <Confirm open sentence="Delete your account?" detail="Everything ... cannot be brought back."
 *     keepLabel="Keep my account" dangerLabel="Delete account" onKeep={close} onDanger={erase} />
 *   <Sheet open title="Study profile" titleSize="small" onClose={close} flow={{ step, total: 6 }}
 *     footer={<><Button kind="main" size="lg" block arrow="forward" onClick={next}>Continue</Button>
 *       <TextButton tone="quiet" onClick={back}>Back</TextButton></>}>
 *     ...this step's question and its controls...
 *   </Sheet>
 *
 * The Sheet rises from the bottom on a phone and is a centred dialog from
 * 640px, on the frame's frame-sheet-backdrop / frame-sheet primitives, so it
 * can never reach the island or the home indicator. One way out at its top
 * left: Close (an X), or Cancel when there are unsaved changes (with Save or
 * Done at the right). It also closes by Escape, a tap on the dimmed page, or
 * a swipe down on its handle. Behaviour is the house contract, useModal: the
 * page behind is locked, focus moves in and stays in, and returns to what
 * opened it.
 *
 * The Confirm is the only centred pop-up on a phone: one sentence saying what
 * happens, the safe choice as the main button (it takes focus), the
 * destructive one as red text. Escape and the dimmed page choose the safe one.
 *
 * A flow of steps (`flow`, Study profile): the count at the right of the head
 * ("4 of 6"), the segmented progress under it, and the step's body slides when
 * the step changes (motion.md, "Pushed page"): forward, the new step comes in
 * from the right while the old one moves left a third as far and fades; Back,
 * the reverse; on a laptop the box glides to the new step's height. The head,
 * the progress and the foot stay still. On a phone a flow is a full-screen task
 * (components.md, "Full-screen task"): no handle, no swipe, the tab bar steps
 * aside. With reduced motion the steps simply change.
 *
 * Migration: SignatureCard moved onto the Sheet in area 12 (29 Nov 2026) and
 * is gone. ModalFrame, CelebrationFrame, the Kobra Dialog and the hand-built
 * dialogs keep today's look until their own pass. The Kobra Dialog is not
 * reused here: it is always centred and its compiled parts do not expose a
 * bottom-sheet form.
 */
import { useEffect, useId, useLayoutEffect, useRef, useState, type CSSProperties, type PointerEvent as ReactPointerEvent, type ReactNode } from 'react';
import { X } from 'lucide-react';
import { useModal } from '../../hooks/useModal';
import { useReducedMotion } from '../Motion';
import { MOTION } from '../../design/tokens';
import { FramePortal, useFrameTask } from './Frame';
import { Button, TextButton } from './Button';
import './parts.css';

type Phase = 'closed' | 'entering' | 'open' | 'leaving';

/** Mount, then open on the next frame so the rise is drawn; on close, leave,
 *  then unmount. Reduced motion: the CSS fades in place instead. */
function usePresence(open: boolean, leaveMs: number): Phase {
  const [phase, setPhase] = useState<Phase>(open ? 'entering' : 'closed');
  useEffect(() => {
    if (open) {
      setPhase(current => (current === 'open' ? current : 'entering'));
      let second = 0;
      const first = requestAnimationFrame(() => { second = requestAnimationFrame(() => setPhase('open')); });
      return () => { cancelAnimationFrame(first); cancelAnimationFrame(second); };
    }
    setPhase(current => (current === 'closed' ? current : 'leaving'));
    const timer = window.setTimeout(() => setPhase('closed'), leaveMs);
    return () => window.clearTimeout(timer);
  }, [open, leaveMs]);
  return phase;
}

/** A sheet leaves in 320ms (motion.md); a confirm in about 80% of its 260ms. */
const SHEET_LEAVE_MS = 320;
const CONFIRM_LEAVE_MS = 210;
/** Past this share of its height, or faster than this (px per ms), a drag closes the sheet. */
const DRAG_CLOSE_SHARE = 0.4;
const FLICK_SPEED = 0.5;

export interface SheetAction { label: string; onPress: () => void }

export interface SheetProps {
  open: boolean;
  /** Close, Cancel, Escape, the dimmed page and a swipe down all call this. */
  onClose: () => void;
  title: ReactNode;
  /** small (17px) for a sheet whose body opens with its own headline. */
  titleSize?: 'heading' | 'small';
  /** The body opens with its own headline (a tile's card): the head shows only Close, and the
   *  title stays the sheet's accessible name. */
  hideTitle?: boolean;
  /** Unsaved changes: Cancel (left) throws them away, this (right) keeps them. Close is not shown. */
  save?: SheetAction;
  /** The main action, pinned at the bottom above the home indicator. */
  footer?: ReactNode;
  children?: ReactNode;
  /** Name for Close (default "Close"). */
  closeLabel?: string;
  /** A sheet about someone (the account sheet): their character, bare, after
   *  Close, and the title at the left with this small line under it. */
  art?: ReactNode;
  meta?: ReactNode;
  /** A sheet that carries its own words and its own way out (the first-visit
   *  quick tour: Skip and Next): no handle, no header, no swipe. `title` is
   *  then its accessible name only. Escape still calls onClose. */
  bare?: boolean;
  /** With `bare`: the sheet keeps its handle, and a swipe down closes it, but still has no header
   *  (the milestone celebration: its words and its own buttons under the handle). Default false. */
  grab?: boolean;
  /** false: the caller dims the page itself (the quick tour leaves a hole
   *  round what it points at), so the sheet paints no scrim of its own. */
  dim?: boolean;
  /** A sheet whose own choices are its way out (Finish for now: End and keep,
   *  Keep studying, Discard): the handle and the title at the left, no Close.
   *  Escape, the dimmed page and a swipe down still call onClose. */
  plain?: boolean;
  /** A quiet word at the right of the head that says how things stand ("Saved" on a module's
   *  Notes, which save as you type). Not a button; ignored when there is a `save`. */
  status?: ReactNode;
  /** Controls at the right of the head that move through what the sheet shows (the marking
   *  scheme's previous and next question): IconButtons, each 44 x 44. Close stays at the top
   *  left. Ignored when there is a `save`; takes the place of `status`. */
  actions?: ReactNode;
  /** start: the title sits at the left beside Close (a module's Contents and Notes). */
  titleAlign?: 'center' | 'start';
  /** A flow of steps: `step` of `total` (see above). The children are the current step's body. */
  flow?: { step: number; total: number };
  className?: string;
}

export function Sheet({ open, onClose, title, titleSize = 'heading', hideTitle = false, save, footer, children, closeLabel = 'Close', art, meta, bare = false, grab = false, dim = true, plain = false, status, actions, titleAlign = 'center', flow, className = '' }: SheetProps) {
  const lead = art !== undefined || meta !== undefined;
  const phase = usePresence(open, SHEET_LEAVE_MS);
  const panel = useRef<HTMLDivElement>(null);
  const titleId = useId();
  // A bare sheet starts with its words, not its first button (the tour's Skip).
  // A flow starts on the dialog, as the step pop-up it replaces did, so its first step is read out.
  useModal(open && phase !== 'closed', onClose, panel, { initialFocus: bare || flow ? 'dialog' : 'first' });
  const [drag, setDrag] = useState<{ y0: number; t0: number; dy: number } | null>(null);
  // A flow is a task: on a phone the tab bar steps aside while it is up.
  useFrameTask(Boolean(flow) && phase !== 'closed');
  // While a step slides, the foot takes no presses: a double press or a held key cannot skip a step.
  const [moving, setMoving] = useState(false);
  if (phase === 'closed') return null;

  const onDragStart = (event: ReactPointerEvent<HTMLDivElement>) => {
    if ((event.target as HTMLElement).closest('button')) return;
    event.currentTarget.setPointerCapture?.(event.pointerId);
    setDrag({ y0: event.clientY, t0: event.timeStamp, dy: 0 });
  };
  const onDragMove = (event: ReactPointerEvent<HTMLDivElement>) => {
    if (drag) setDrag({ ...drag, dy: Math.max(0, event.clientY - drag.y0) });
  };
  const onDragEnd = (event: ReactPointerEvent<HTMLDivElement>) => {
    if (!drag) return;
    const height = panel.current?.offsetHeight ?? 1;
    const speed = drag.dy / Math.max(1, event.timeStamp - drag.t0);
    setDrag(null);
    if (drag.dy > height * DRAG_CLOSE_SHARE || (drag.dy > 24 && speed > FLICK_SPEED)) onClose();
  };
  // A flow fills a phone as a task: it does not swipe away.
  const dragHandlers = flow ? {} : { onPointerDown: onDragStart, onPointerMove: onDragMove, onPointerUp: onDragEnd, onPointerCancel: onDragEnd };

  return (
    <FramePortal>
      <div
        className="ui-part ui-layer frame-sheet-backdrop"
        data-state={phase === 'leaving' ? 'leaving' : phase === 'open' ? 'open' : 'entering'}
        data-dragging={drag ? '' : undefined}
        style={drag ? ({ '--sheet-drag': `${drag.dy}px` } as CSSProperties) : undefined}
      >
        {dim ? <div className="ui-scrim" aria-hidden="true" onClick={onClose} /> : null}
        <div ref={panel} role="dialog" aria-modal="true" aria-labelledby={bare ? undefined : titleId} aria-label={bare && typeof title === 'string' ? title : undefined}
          tabIndex={-1} className={`ui-sheet frame-sheet${bare ? ' ui-sheet--bare' : ''}${bare && grab ? ' ui-sheet--grab' : ''}${flow ? ' ui-sheet--flow' : ''} ${className}`.trim()}>
          {bare && grab ? <div className="ui-sheet-drag" {...dragHandlers}><span className="ui-sheet-grab" aria-hidden="true" /></div> : null}
          {bare ? null : <div className="ui-sheet-drag" {...dragHandlers}>
            <span className="ui-sheet-grab" aria-hidden="true" />
            {plain ? (
              <div className="ui-sheet-head ui-sheet-head--plain">
                <h2 id={titleId} className={`ui-sheet-title${titleSize === 'small' ? ' ui-sheet-title--small' : ''}`}>{title}</h2>
              </div>
            ) : lead ? (
              <div className="ui-sheet-head ui-sheet-head--lead frame-dialog-head">
                <button type="button" className="ui-icon-btn" aria-label={closeLabel} onClick={onClose}>
                  <X className="ui-icon" width={24} height={24} strokeWidth={1.75} aria-hidden="true" focusable="false" />
                </button>
                {art ? <span className="ui-sheet-art" aria-hidden="true">{art}</span> : null}
                <span className="ui-sheet-who">
                  <h2 id={titleId} className="ui-sheet-title ui-sheet-title--small">{title}</h2>
                  {meta ? <span className="ui-sheet-meta">{meta}</span> : null}
                </span>
              </div>
            ) : (
            <div className={`ui-sheet-head frame-dialog-head${titleAlign === 'start' ? ' ui-sheet-head--start' : ''}`}>
              {save
                ? <button type="button" className="ui-sheet-text" onClick={onClose}>Cancel</button>
                : <button type="button" className="ui-icon-btn" aria-label={closeLabel} onClick={onClose}>
                    <X className="ui-icon" width={24} height={24} strokeWidth={1.75} aria-hidden="true" focusable="false" />
                  </button>}
              <h2 id={titleId} className={`ui-sheet-title${titleSize === 'small' ? ' ui-sheet-title--small' : ''}${hideTitle ? ' sr-only' : ''}`}>{title}</h2>
              {save
                ? <button type="button" className="ui-sheet-text ui-sheet-text--strong" onClick={save.onPress}>{save.label}</button>
                : flow ? <span className="ui-sheet-count t-readout">{flow.step} of {flow.total}</span>
                : actions ? <span className="ui-sheet-actions">{actions}</span>
                : status ? <span className="ui-sheet-status">{status}</span> : <span aria-hidden="true" />}
            </div>
            )}
            {flow ? <div className="ui-sheet-progress" role="progressbar" aria-label="Setup progress"
              aria-valuemin={1} aria-valuemax={flow.total} aria-valuenow={flow.step} aria-valuetext={`Step ${flow.step} of ${flow.total}`}>
              {Array.from({ length: flow.total }, (_, index) => <span key={index} data-done={index < flow.step}><i /></span>)}
            </div> : null}
          </div>}
          <div className="ui-sheet-body">{flow ? <FlowSteps step={flow.step} onMoving={setMoving}>{children}</FlowSteps> : children}</div>
          {footer ? <div className="ui-sheet-foot" inert={moving || undefined}
            onClickCapture={moving ? event => { event.preventDefault(); event.stopPropagation(); } : undefined}>{footer}</div> : null}
        </div>
      </div>
    </FramePortal>
  );
}

type Leaving = { step: number; node: ReactNode; dir: 1 | -1 };

/** A flow's body: the step on show, and while a step changes the one leaving (inert, out of the
 *  accessibility tree) sliding away beside it. The leaving step is the same React element it was a
 *  moment ago, under the same key, so nothing in it remounts while it slides. */
function FlowSteps({ step, onMoving, children }: { step: number; onMoving: (moving: boolean) => void; children: ReactNode }) {
  const reduced = useReducedMotion();
  const [panes, setPanes] = useState<{ step: number; leaving: Leaving | null }>({ step, leaving: null });
  const last = useRef<ReactNode>(children);
  const view = useRef<HTMLDivElement>(null);
  const current = useRef<HTMLDivElement>(null);
  // The step changed: what was on show starts to leave (React re-renders at once with this).
  if (panes.step !== step) {
    setPanes({ step, leaving: reduced ? null : { step: panes.step, node: last.current, dir: step > panes.step ? 1 : -1 } });
  }
  useLayoutEffect(() => { last.current = children; });

  // Each new step starts at its top, and focus goes to its question, so it is announced.
  const shown = useRef(step);
  useLayoutEffect(() => {
    if (shown.current === panes.step) return;
    shown.current = panes.step;
    const pane = current.current;
    if (!pane) return;
    const scroller = pane.closest<HTMLElement>('.ui-sheet-body');
    if (scroller) scroller.scrollTop = 0;
    const target = pane.querySelector<HTMLElement>('h1, h2, h3') ?? pane;
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
    target.focus({ preventScroll: true });
  }, [panes.step]);

  useLayoutEffect(() => {
    const leaving = panes.leaving;
    if (!leaving) return undefined;
    const box = view.current, to = current.current;
    const from = box ? Array.from(box.children).find((child): child is HTMLElement => child instanceof HTMLElement && child.hasAttribute('data-leaving')) : undefined;
    if (!box || !to || !from || typeof to.animate !== 'function') {
      setPanes(value => (value.leaving === leaving ? { ...value, leaving: null } : value));
      return undefined;
    }
    onMoving(true);
    const css = getComputedStyle(box);
    const easeSheet = css.getPropertyValue('--ease-sheet').trim() || 'cubic-bezier(0.32, 0.72, 0, 1)';
    const easeMove = css.getPropertyValue('--ease-move').trim() || 'cubic-bezier(0.77, 0, 0.175, 1)';
    const animations: Animation[] = [];
    const h0 = from.offsetHeight, h1 = to.offsetHeight;
    // On a laptop the box glides to the new step's height; on a phone the task fills the screen.
    if (window.matchMedia?.('(min-width: 640px)').matches && Math.abs(h0 - h1) > 1) {
      animations.push(box.animate([{ height: `${h0}px` }, { height: `${h1}px` }], { duration: MOTION.moveMs, easing: easeMove }));
    }
    animations.push(from.animate([{ transform: 'translateX(0)', opacity: 1 }, { transform: `translateX(${-leaving.dir * 33}%)`, opacity: 0 }], { duration: MOTION.stepMs, easing: easeSheet, fill: 'forwards' }));
    animations.push(to.animate([{ transform: `translateX(${leaving.dir * 100}%)` }, { transform: 'translateX(0)' }], { duration: MOTION.stepMs, easing: easeSheet, fill: 'backwards' }));
    let done = false;
    // The leaving step goes in the same commit that cancels its frames, so it is never painted again.
    const finish = () => { if (!done) { done = true; setPanes(value => (value.leaving === leaving ? { ...value, leaving: null } : value)); } };
    void Promise.all(animations.map(animation => animation.finished)).then(finish, finish);
    const timer = window.setTimeout(finish, MOTION.stepMs + 200);
    return () => { window.clearTimeout(timer); animations.forEach(animation => animation.cancel()); onMoving(false); };
  }, [panes.leaving, onMoving]);

  return (
    <div ref={view} className="ui-flow-view" data-moving={panes.leaving ? '' : undefined}>
      {panes.leaving ? <div key={`step-${panes.leaving.step}`} className="ui-flow-step" data-leaving="" inert aria-hidden="true">{panes.leaving.node}</div> : null}
      <div key={`step-${panes.step}`} ref={current} className="ui-flow-step">{children}</div>
    </div>
  );
}

export interface ConfirmProps {
  open: boolean;
  /** One sentence saying what happens ("Delete your account?"). */
  sentence: ReactNode;
  /** What it means, if the sentence needs it. */
  detail?: ReactNode;
  /** The safe choice: the main button, focused first. */
  keepLabel: string;
  onKeep: () => void;
  /** The destructive choice, in red text. */
  dangerLabel: string;
  onDanger: () => void;
  /** A typed check under the words (the Admin dashboard's "Re-enter your password", area 8b): a Field. */
  children?: ReactNode;
  /** The destructive choice cannot go ahead yet (the typed check is empty, or it is already
   *  running): it says so to assistive tech (aria-disabled) and stays pressable, so onDanger
   *  can take the person to what is missing. */
  dangerBlocked?: boolean;
}

export function Confirm({ open, sentence, detail, keepLabel, onKeep, dangerLabel, onDanger, children, dangerBlocked = false }: ConfirmProps) {
  const phase = usePresence(open, CONFIRM_LEAVE_MS);
  const card = useRef<HTMLDivElement>(null);
  const titleId = useId();
  const detailId = useId();
  useModal(open && phase !== 'closed', onKeep, card);
  if (phase === 'closed') return null;
  return (
    <FramePortal>
      <div className="ui-part ui-confirm-layer frame-dialog" data-state={phase === 'leaving' ? 'leaving' : phase === 'open' ? 'open' : 'entering'}>
        <div className="ui-scrim" aria-hidden="true" onClick={onKeep} />
        <div ref={card} role="alertdialog" aria-modal="true" aria-labelledby={titleId} aria-describedby={detail ? detailId : undefined}
          tabIndex={-1} className="ui-confirm frame-dialog-card">
          <h2 id={titleId} className="ui-confirm-title">{sentence}</h2>
          {detail ? <p id={detailId} className="ui-confirm-text">{detail}</p> : null}
          {children ? <div className="ui-confirm-check">{children}</div> : null}
          <Button kind="main" block onClick={onKeep}>{keepLabel}</Button>
          <TextButton tone="danger" aria-disabled={dangerBlocked || undefined} onClick={onDanger}>{dangerLabel}</TextButton>
        </div>
      </div>
    </FramePortal>
  );
}
