/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The one message system: the toast (components.md, "Sheets, dialogs,
 * toasts"; the kit's .toast). Something finished in the background, or a
 * chance to undo. One line, charcoal, above the tab bar, gone after four
 * seconds, one at a time (a new one replaces the one showing).
 *
 *   <MessageHost />                                    once, near the root
 *   showMessage('Saved to your plan', { action: { label: 'Undo', onPress: undo } });
 *
 * It is placed by the frame (frame-float frame-float-bottom), so it sits above
 * the tab bar while the bar is mounted and above the home indicator always,
 * never under the island. A polite live region reads each one out.
 *
 * The app's ToastProvider (`useToast().showToast(message, type)`) draws through
 * this host since area 15 (2 Dec 2026). More than one host may be mounted (the
 * root's, a staff dashboard's own): only the first still mounted draws, so a
 * message never shows twice. The Kobra `toast()` (lessons, the paper viewer)
 * keeps its look until its own pass.
 */
import { useEffect, useState, useSyncExternalStore } from 'react';
import { FramePortal } from './Frame';
import { TextButton } from './Button';
import './parts.css';

export interface MessageOptions {
  /** One action, such as Undo. */
  action?: { label: string; onPress: () => void };
  /** How long it shows, in ms (default 4000). */
  duration?: number;
  /** Something the student must hear at once (a failed save): read out as an alert, not politely. Optional. */
  urgent?: boolean;
}

interface Message extends MessageOptions { id: number; text: string }

/** Four seconds (components.md); it leaves by fading (--t-draw). */
const DEFAULT_MS = 4000;
const LEAVE_MS = 160;

let current: Message | null = null;
let nextId = 1;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach(listener => listener());

/** Show a message. It replaces the one showing, if any. Returns its id. */
export function showMessage(text: string, options: MessageOptions = {}): number {
  current = { id: nextId++, text, ...options };
  emit();
  return current.id;
}

/** Take a message away (the one showing, or only the one with this id). */
export function dismissMessage(id?: number) {
  if (!current || (id !== undefined && current.id !== id)) return;
  current = null;
  emit();
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

/** True while a message with these words is showing (a caller that should not show the same words twice). */
export function isMessageShowing(text: string): boolean {
  return current?.text === text;
}

/** The hosts mounted now, oldest first: only the first draws. When it goes, the next takes over. */
const hosts: object[] = [];
const hostListeners = new Set<() => void>();
function useFirstHost(): boolean {
  const [me] = useState(() => ({}));
  const [first, setFirst] = useState(false);
  useEffect(() => {
    hosts.push(me);
    const update = () => setFirst(hosts[0] === me);
    hostListeners.add(update);
    hostListeners.forEach(listener => listener());
    return () => {
      hosts.splice(hosts.indexOf(me), 1);
      hostListeners.delete(update);
      hostListeners.forEach(listener => listener());
    };
  }, [me]);
  return first;
}

/** A message sits 8px above a pinned foot's first control (a sheet's foot with its button, or a screen's
 *  pinned footer), never on it, and in a sheet the foot grows to hold it so it never lies over the
 *  sheet's options; with no foot, the frame places it (area 9). Measured while the message shows. */
function useFootClearance(active: boolean): number | undefined {
  const [bottom, setBottom] = useState<number | undefined>(undefined);
  useEffect(() => {
    const root = document.documentElement;
    const release = () => { root.removeAttribute('data-message-room'); root.style.removeProperty('--message-room'); };
    if (!active || typeof window === 'undefined') { setBottom(undefined); release(); return undefined; }
    let frame = 0;
    const measure = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        // A foot pinned low on the screen (a sheet pads under its foot for the home indicator).
        const feet = Array.from(document.querySelectorAll<HTMLElement>('.ui-sheet-foot, .ui-foot')).filter(el => {
          const r = el.getBoundingClientRect();
          return r.height > 0 && r.top > window.innerHeight / 2 && r.bottom >= window.innerHeight - 120;
        });
        if (!feet.length) { setBottom(undefined); release(); return; }
        // 8px above the foot's first control (its "still needed" line or its button), never on it.
        const tops = feet.map(el => (el.querySelector<HTMLElement>('button, a[href], [role="button"]') ?? el).getBoundingClientRect().top);
        const next = Math.round(window.innerHeight - Math.min(...tops) + 8);
        setBottom(previous => (previous === next ? previous : next));
        // In a sheet the foot makes room for the message, so it never lies over the sheet's options.
        const message = document.querySelector<HTMLElement>('.ui-toast');
        if (feet.some(el => el.classList.contains('ui-sheet-foot')) && message) {
          root.style.setProperty('--message-room', `${Math.round(message.getBoundingClientRect().height) + 8}px`);
          root.setAttribute('data-message-room', '');
        } else release();
      });
    };
    measure();
    const observer = new MutationObserver(measure);
    observer.observe(document.body, { childList: true, subtree: true });
    window.addEventListener('resize', measure);
    return () => { cancelAnimationFrame(frame); observer.disconnect(); window.removeEventListener('resize', measure); release(); };
  }, [active]);
  return bottom;
}

/** A message that stays while something is true (the app is offline): the same charcoal line in the
 *  same place, placed by the frame at the bottom, so it never covers a bar or the sidebar. It is not
 *  one of the passing messages: one that comes while it shows appears over it. `text` null hides it. */
export function StandingMessage({ text }: { text: string | null }) {
  const [shown, setShown] = useState<string | null>(text);
  const [state, setState] = useState<'entering' | 'open' | 'leaving'>('entering');

  useEffect(() => {
    if (text) {
      setShown(text);
      setState('entering');
      const frame = requestAnimationFrame(() => setState('open'));
      return () => cancelAnimationFrame(frame);
    }
    setState('leaving');
    const timer = window.setTimeout(() => setShown(null), LEAVE_MS);
    return () => window.clearTimeout(timer);
  }, [text]);

  const clear = useFootClearance(Boolean(shown));
  return (
    <FramePortal>
      <div className="sr-only" role="status" aria-live="polite">{text ?? ''}</div>
      {shown ? (
        <div className="ui-part ui-toast ui-toast--standing frame-float frame-float-bottom" data-state={state} style={clear === undefined ? undefined : { bottom: clear }}>
          <span className="ui-toast-text">{shown}</span>
        </div>
      ) : null}
    </FramePortal>
  );
}

/** Renders the message, if there is one. Mount once. */
export function MessageHost() {
  const first = useFirstHost();
  const message = useSyncExternalStore(subscribe, () => current, () => null);
  const [shown, setShown] = useState<Message | null>(message);
  const [state, setState] = useState<'entering' | 'open' | 'leaving'>('entering');

  useEffect(() => {
    if (message) {
      setShown(message);
      setState('entering');
      const frame = requestAnimationFrame(() => setState('open'));
      const timer = window.setTimeout(() => dismissMessage(message.id), message.duration ?? DEFAULT_MS);
      return () => { cancelAnimationFrame(frame); window.clearTimeout(timer); };
    }
    setState('leaving');
    const timer = window.setTimeout(() => setShown(null), LEAVE_MS);
    return () => window.clearTimeout(timer);
  }, [message]);

  const clear = useFootClearance(Boolean(shown) && first);
  if (!first) return null;
  return (
    <FramePortal>
      {/* Always present, so a screen reader hears each new message: an urgent one at once. */}
      <div className="sr-only" role="status" aria-live="polite">{message && !message.urgent ? message.text : ''}</div>
      <div className="sr-only" role="alert">{message?.urgent ? message.text : ''}</div>
      {shown ? (
        <div className="ui-part ui-toast frame-float frame-float-bottom" data-state={state} key={shown.id} style={clear === undefined ? undefined : { bottom: clear }}>
          <span className="ui-toast-text">{shown.text}</span>
          {shown.action
            ? <TextButton onClick={() => { shown.action?.onPress(); dismissMessage(shown.id); }}>{shown.action.label}</TextButton>
            : null}
        </div>
      ) : null}
    </FramePortal>
  );
}
