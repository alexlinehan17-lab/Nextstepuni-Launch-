import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import {
  ArrowRight,
  ArrowUpRight,
  Check,
  GraduationCap,
  Plus,
  Volume2,
  VolumeX,
  X,
} from 'lucide-react';
import Avatar from './Avatar';
import { motion, useReducedMotion } from 'framer-motion';
import { WelcomeCharacter } from './WelcomeCharacter';
import AccountCrewPicker from './AccountCrewPicker';
import { DEFAULT_PERSONAL_STAR_CREW_ID, getPersonalStarCrew } from '../data/personalStarCrew';
import { useModal } from '../hooks/useModal';
import { useDeckSound } from './immersiveDeck/useDeckSound';
import { PinnedFooter, TopBar, useTouchKeyboardOpen } from './ui/Bars';
import { IconButton } from './ui/Button';
import './account-live.css';
import './auth-phone.css';

export const AuthWordmark = () => (
  <span className="auth-live-wordmark">
    nextstepuni<span>.</span>
  </span>
);
interface AccountCardProps {
  children: React.ReactNode;
  devButton?: React.ReactNode;
  view: string;
  registerStep: number;
  avatar: string;
  name: string;
  school: string;
  busy: boolean;
  onAvatarChange: (avatar: string) => void;
  onWelcome: () => void;
  onSchoolAccess: () => void;
  /** The iPhone app (hooks/useNativePhone.ts): the page is the paper, with the shared bar and pinned footer. */
  phone?: boolean;
  /** Phone: the one back arrow, top left. Left out on Log in, which has the wordmark there instead. */
  onBack?: () => void;
  /** Phone: the pinned footer, under the thumb (the main button first). */
  footer?: React.ReactNode;
}

/** Less than this off the view's height is a toolbar coming and going, not a keyboard. */
const KEYBOARD_MIN_HEIGHT = 120;

/** The sign-in's sounds: the switch the student can turn off, and a cue on every press. */
function useAccountSound() {
  const [soundEnabled, setSoundEnabled] = useState(() => {
    try {
      return localStorage.getItem('nextstepuni:account-sound') !== 'off';
    } catch {
      return true;
    }
  });
  const { play, setEnabled } = useDeckSound();
  useEffect(() => {
    setEnabled(soundEnabled);
  }, [soundEnabled, setEnabled]);
  const toggleSound = () => {
    const enabled = !soundEnabled;
    setEnabled(enabled);
    setSoundEnabled(enabled);
    try {
      localStorage.setItem('nextstepuni:account-sound', enabled ? 'on' : 'off');
    } catch {
      /* Storage can be unavailable in private webviews. */
    }
    if (enabled) play('tap');
  };
  const playControlSound = (event: React.MouseEvent<HTMLElement>) => {
    // Base UI forwards label clicks to its hidden native form input.
    // The visible control has already played its cue.
    if (event.target instanceof HTMLInputElement && event.target.getAttribute('aria-hidden') === 'true') return;
    const button =
      event.target instanceof Element ? event.target.closest<HTMLElement>('button, [data-account-sound]') : null;
    if (
      !button ||
      !event.currentTarget.contains(button) ||
      button.matches(':disabled, [aria-disabled="true"], :has([data-disabled])')
    )
      return;
    // The phone's back arrow is the shared bar's, which takes no cue of its own: it sounds as Back always has.
    const cue = button.dataset.accountSound ?? (button.closest('.auth-phone-bar .ui-bar-slot:first-child') ? 'skip' : undefined);
    if (cue === 'off') return;
    play(cue === 'save' || cue === 'swipe' || cue === 'skip' ? cue : 'tap');
  };
  return { soundEnabled, toggleSound, playControlSound };
}

/**
 * The sign-in on the iPhone app (Alex, 7 Dec 2026: A's layout, "I love A", with D1's type). No card and no tilted
 * sheets: the shared top bar (the wordmark and the sound switch on Log in, the one back arrow everywhere else), the
 * screen's own words on the white page, and the pinned footer with the main button under the thumb. While the
 * keyboard is up the page takes only the height still showing, so the footer sits on the keyboard, and the
 * headline tightens (auth-phone.css, [data-typing]).
 */
function PhoneAccountFrame({ children, view, registerStep, onBack, footer }: {
  children: React.ReactNode;
  view: string;
  registerStep: number;
  onBack?: () => void;
  footer?: React.ReactNode;
}) {
  const { soundEnabled, toggleSound, playControlSound } = useAccountSound();
  const typing = useTouchKeyboardOpen();
  const page = useRef<HTMLElement>(null);
  const body = useRef<HTMLDivElement>(null);
  // iOS keeps the page its full height behind the keyboard. Take the height that is still showing instead, so
  // the pinned footer rides up with the keyboard (and back down with it). iOS also scrolls the whole document
  // when the keyboard rises (101pt on an iPhone 17 Pro, measured in the simulator on 7 Dec 2026), which would
  // carry the bar under the clock: the page follows what is showing, by a relative offset that moves nothing
  // else. While a keyboard really is up (the view is well short of its full height) the footer no longer keeps
  // room for the home bar, so the button sits on the keyboard.
  useEffect(() => {
    const viewport = window.visualViewport;
    const node = page.current;
    if (!viewport || !node) return undefined;
    let tallest = viewport.height;
    const update = () => {
      // A pinch zoom is the student's: leave the page alone while it lasts.
      if (viewport.scale !== 1) return;
      tallest = Math.max(tallest, viewport.height);
      node.style.setProperty('--auth-viewport', `${viewport.height}px`);
      node.style.setProperty('--auth-viewport-top', `${Math.max(0, viewport.pageTop)}px`);
      node.toggleAttribute('data-keyboard', tallest - viewport.height > KEYBOARD_MIN_HEIGHT);
    };
    update();
    viewport.addEventListener('resize', update);
    viewport.addEventListener('scroll', update);
    return () => {
      viewport.removeEventListener('resize', update);
      viewport.removeEventListener('scroll', update);
    };
  }, []);
  // Each screen starts at its top, not where the one before was scrolled to.
  useEffect(() => {
    if (body.current) body.current.scrollTop = 0;
  }, [view, registerStep]);
  const registering = view === 'register';
  const SoundGlyph = soundEnabled ? Volume2 : VolumeX;
  return (
    <main
      ref={page}
      className="auth-live auth-phone theme-compat frame-page-cover"
      data-view={view}
      data-typing={typing ? '' : undefined}
      onClickCapture={playControlSound}
    >
      <TopBar
        className="auth-phone-bar"
        leave={onBack ? { kind: 'back', onPress: onBack } : undefined}
        lead={onBack ? undefined : <span className="auth-phone-wordmark"><AuthWordmark /></span>}
        action={onBack ? (registering ? <span className="ui-readout auth-phone-count" aria-hidden="true">{registerStep} / 4</span> : undefined) : (
          <IconButton
            label={soundEnabled ? 'Mute sounds' : 'Turn sounds on'}
            aria-pressed={soundEnabled}
            data-account-sound="off"
            onClick={toggleSound}
            icon={<SoundGlyph className="ui-icon" width={20} height={20} strokeWidth={1.75} aria-hidden="true" focusable="false" />}
          />
        )}
        below={registering ? (
          <div className="auth-phone-steps" aria-hidden="true">
            {[1, 2, 3, 4].map(step => <i key={step} data-done={step <= registerStep ? '' : undefined} />)}
          </div>
        ) : undefined}
      />
      <div ref={body} className="auth-phone-body">
        {registering && (
          <span className="auth-live-sr" role="status" aria-label={`Account creation, step ${registerStep} of 4`}>
            Step {registerStep} of 4
          </span>
        )}
        {children}
      </div>
      {footer ? <PinnedFooter className="auth-phone-foot">{footer}</PinnedFooter> : null}
    </main>
  );
}

export default function AccountCard({
  children,
  devButton,
  view,
  registerStep,
  avatar,
  name,
  school,
  busy,
  onAvatarChange,
  onWelcome,
  onSchoolAccess,
  phone = false,
  onBack,
  footer,
}: AccountCardProps) {
  if (phone) {
    return <PhoneAccountFrame view={view} registerStep={registerStep} onBack={onBack} footer={footer}>{children}</PhoneAccountFrame>;
  }
  return (
    <CardAccountFrame devButton={devButton} view={view} registerStep={registerStep} avatar={avatar} name={name} school={school}
      busy={busy} onAvatarChange={onAvatarChange} onWelcome={onWelcome} onSchoolAccess={onSchoolAccess}>
      {children}
    </CardAccountFrame>
  );
}

/** The website and the iPad: the card on the page with its two tilted sheets, as it has been. */
function CardAccountFrame({
  children,
  devButton,
  view,
  registerStep,
  avatar,
  name,
  school,
  busy,
  onAvatarChange,
  onWelcome,
  onSchoolAccess,
}: Omit<AccountCardProps, 'phone' | 'onBack' | 'footer'>) {
  const [pickerOpen, setPickerOpen] = useState(false);
  const [draftAvatar, setDraftAvatar] = useState(avatar || DEFAULT_PERSONAL_STAR_CREW_ID);
  const draftCharacter = getPersonalStarCrew(draftAvatar);
  const reducedMotion = useReducedMotion();
  const measure = useRef<HTMLDivElement>(null);
  const [contentHeight, setContentHeight] = useState<number>();
  useLayoutEffect(() => {
    const node = measure.current;
    if (!node || typeof ResizeObserver === 'undefined') return;
    const update = () => {
      const height = Math.ceil(node.getBoundingClientRect().height);
      if (height > 60) setContentHeight(height);
    };
    update();
    const observer = new ResizeObserver(update);
    observer.observe(node);
    return () => observer.disconnect();
  }, []);
  const { soundEnabled, toggleSound, playControlSound } = useAccountSound();
  const picker = useRef<HTMLDivElement>(null);
  useModal(pickerOpen, () => setPickerOpen(false), picker);
  return (
    <main
      className="auth-live theme-compat frame-page-cover"
      data-view={view}
      onClickCapture={playControlSound}
    >
      <section className="auth-live-shell" aria-label="NextStepUni account">
        <header className="auth-live-brandbar">
          <button
            type="button"
            onClick={onWelcome}
            disabled={busy}
            aria-label="NextStepUni welcome"
          >
            <AuthWordmark />
          </button>
          <div className="auth-live-header-actions">
            <button
              type="button"
              className="auth-live-quiet auth-live-sound"
              data-account-sound="off"
              aria-label={soundEnabled ? 'Mute sounds' : 'Turn sounds on'}
              aria-pressed={soundEnabled}
              onClick={toggleSound}
            >
              {soundEnabled ? (
                <Volume2 size={17} aria-hidden="true" />
              ) : (
                <VolumeX size={17} aria-hidden="true" />
              )}
              <span>Sound {soundEnabled ? 'on' : 'off'}</span>
            </button>
            {/* For schools has one way back, beside Sign in, so no "Student sign-in" here (r5-sign-in). */}
            {view !== 'gc' && <button
              type="button"
              className="auth-live-quiet auth-live-school-access"
              disabled={busy}
              onClick={onSchoolAccess}
            >
              <GraduationCap size={17} aria-hidden="true" />
              For schools
              <ArrowUpRight size={15} aria-hidden="true" />
            </button>}
          </div>
        </header>
        <div className="auth-live-layout">
          <aside className="auth-live-identity">
            <h2>
              Built around
              <br />
              how you learn<span>.</span>
            </h2>
            <WelcomeCharacter showCue />
            {view !== 'gc' && <div className="auth-live-pass">
              <div className="auth-live-pass-top">
                <span>YOUR SPACE</span>
                <span>
                  {avatar ? (
                    <>
                      <Check size={12} aria-hidden="true" />
                      Your crew, chosen
                    </>
                  ) : name.trim() ? (
                    'Taking shape'
                  ) : (
                    'Made for you'
                  )}
                </span>
              </div>
              <div className="auth-live-pass-person">
                <button
                  type="button"
                  className="auth-live-avatar"
                  data-character-chosen={Boolean(avatar)}
                  disabled={busy}
                  aria-label={
                    avatar
                      ? 'Change your Star Crew character'
                      : 'Choose your Star Crew character'
                  }
                  onClick={() => { setDraftAvatar(avatar || DEFAULT_PERSONAL_STAR_CREW_ID); setPickerOpen(true); }}
                >
                  {avatar ? (
                    <Avatar
                      seed={avatar}
                      alt=""
                      className="auth-live-avatar-art"
                    />
                  ) : (
                    <span className="auth-live-crew-waiting" aria-hidden="true">
                      <i />
                      <i />
                      <span>
                        <Plus size={19} />
                      </span>
                    </span>
                  )}
                </button>
                <div>
                  <strong>{name.trim() || 'Your name here'}</strong>
                  <span>
                    <GraduationCap size={14} aria-hidden="true" />
                    {school || 'Your school. Your next step.'}
                  </span>
                </div>
                <ArrowUpRight size={17} aria-hidden="true" />
              </div>
              <div className="auth-live-pass-bottom">
                <span>Personalised study</span>
                <span>Examiner-grounded</span>
              </div>
            </div>}
          </aside>
          <div className="auth-live-deck">
            <div className="auth-live-sheet" aria-hidden="true" />
            <div
              className="auth-live-sheet auth-live-sheet-two"
              aria-hidden="true"
            />
            <div className="auth-live-card frame-scroll-stop">
              {view === 'register' && (
                <span
                  className="auth-live-sr"
                  role="status"
                  aria-label={`Account creation, step ${registerStep} of 4`}
                >
                  Step {registerStep} of 4
                </span>
              )}
              <motion.div className="auth-live-card-pane" animate={{ height: contentHeight ?? 'auto' }} transition={{ duration: reducedMotion ? 0 : .4, ease: [.22, 1, .36, 1] }}>
                <div ref={measure} className="auth-live-card-measure">{children}</div>
              </motion.div>
            </div>
          </div>
        </div>
      </section>
      {devButton && <div className="auth-live-footer">{devButton}</div>}
      {pickerOpen && (
        <div className="auth-live-overlay frame-dialog" onClick={event => { if (event.target === event.currentTarget) setPickerOpen(false); }}>
          <div
            ref={picker}
            role="dialog"
            aria-modal="true"
            aria-labelledby="auth-crew-title"
            className="auth-live-dialog frame-dialog-card"
          >
            <button
              type="button"
              className="auth-live-dialog-close"
              aria-label="Close character picker"
              onClick={() => setPickerOpen(false)}
            >
              <X size={19} />
            </button>
            <h2 id="auth-crew-title">Meet your Star Crew.</h2>
            <p>Choose a character to make this space yours.</p>
            <AccountCrewPicker value={draftAvatar} onChange={setDraftAvatar} disabled={busy} />
            <div className="auth-live-picker-actions">
              <button type="button" className="auth-live-quiet" onClick={() => setPickerOpen(false)}>
                Back to your account
              </button>
              <button type="button" className="auth-live-primary" data-account-sound="save" disabled={!draftCharacter || busy}
                onClick={() => { onAvatarChange(draftAvatar); setPickerOpen(false); }}>
                {draftCharacter ? `Choose ${draftCharacter.name.replace(/^The /, '')}` : 'Choose your character'}
                <ArrowRight size={17} aria-hidden="true" />
              </button>
            </div>
          </div>
        </div>
      )}
    </main>
  );
}
