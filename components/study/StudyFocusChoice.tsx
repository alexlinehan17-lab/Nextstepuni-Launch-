import React, { memo, useId } from 'react';
import { Button, TextButton } from '../ui/Button';
import { Switch } from '../ui/Choice';
import { useStudyFocus } from '../../hooks/useStudyFocus';
import { configureStudyFocus, setStudyFocusEnabled } from '../../services/studyFocus';

/** App blocking while you study. Only the iPhone and iPad app can offer it (Apple's Screen Time, iOS 16 and
 *  later), so the website never draws it and no browser picture of the design showed it.
 *
 *  It is the setup screen's own switch row (.sset-switch, the row "Offer me questions when I finish" uses),
 *  inside the session box under that row:
 *  the name, a line of help, the shared Switch, and one lined button under the words that opens Apple's
 *  picker. While Screen Time is opening, the button says so and a second press does nothing; neither control
 *  is greyed out, by the design system's rule that an unavailable control says why (3 Dec 2026). */
export default function StudyFocusChoice() {
  const focus = useStudyFocus();
  const id = useId();
  if (!focus.available) return null;
  const busy = focus.busy || undefined;
  return <div className="sset-switch sset-focus">
    <div>
      <label htmlFor={id} className="t-row">Block distracting apps</label>
      <p id={`${id}-help`} className="t-meta">Choose apps and websites to block while studying. Pausing or finishing releases them. Keep your notes available.</p>
      {focus.selectionCount > 0 && <p className="t-meta">{focus.selectionCount} selection{focus.selectionCount === 1 ? '' : 's'} · saved only on this device</p>}
      <Button size="sm" className="sset-focus-pick" aria-busy={busy} onClick={() => { if (!focus.busy) void configureStudyFocus(); }}>
        {focus.busy ? 'Opening Screen Time…' : focus.selectionCount ? 'Change apps' : 'Choose apps'}
      </Button>
      {focus.error && <p role="alert" className="t-meta sset-focus-error">{focus.error}</p>}
    </div>
    <Switch id={id} checked={focus.enabled} aria-busy={busy} aria-label="Block distracting apps" aria-describedby={`${id}-help`}
      onChange={value => { if (!focus.busy) void setStudyFocusEnabled(value); }} />
  </div>;
}

/** In the running room: the same notice the room uses for "tell me when time is up" (.ss-notify), with the
 *  room's quiet text button to release the apps. */
export const StudyFocusStatus = memo(function StudyFocusStatus() {
  const focus = useStudyFocus();
  if (!focus.available || (!focus.enabled && !focus.error)) return null;
  return <div className="ss-notify" role="status">
    <p>{focus.error ?? (focus.active ? 'Your selected apps are blocked while you study.' : 'Your selected apps are currently unblocked.')}</p>
    {focus.enabled && <div className="ss-notify-actions">
      <TextButton tone="quiet" className="ss-notify-no" aria-busy={focus.busy || undefined}
        onClick={() => { if (!focus.busy) void setStudyFocusEnabled(false); }}>Turn off app blocking</TextButton>
    </div>}
  </div>;
});
