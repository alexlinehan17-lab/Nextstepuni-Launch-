/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Logging out with coursework on this device. Coursework Studio's work is kept in this browser and nowhere else, so
 * the student says what happens to it: "Keep it on this device" or "Download a copy and remove it" (Alex, 25 Dec 2026).
 *
 * The browser never says whether a download arrived, and this may be the only copy, so nothing is removed until the
 * student says they have the file. In the iPhone and iPad app a download does nothing, so the copy goes through the
 * phone's own save sheet; where there is none, the work stays and the question is not asked.
 * If the work cannot be read, logging out goes ahead and the work stays: nobody is ever held signed in.
 */
import React, { useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { Capacitor } from '@capacitor/core';
import AuthContext from '../../contexts/AuthContext';
import { auth } from '../../firebase';
import { logError } from '../../utils/logError';
import { Button } from '../ui/Button';
import { List, Row } from '../ui/List';
import { Sheet } from '../ui/Sheet';
import type { CourseworkWorkspace } from './model';

const FILE = 'nextstepuni-coursework-backup.json';
/** The longest logging out waits to find out whether there is any coursework here. */
export const COURSEWORK_LOOK_WAIT_MS = 2000;

/** The student's coursework on this device, or null: none, not readable, or no answer in time. */
async function courseworkHere(uid: string): Promise<CourseworkWorkspace | null> {
  let timer = 0;
  try {
    return await Promise.race([
      import('./store').then(({ courseworkStore }) => courseworkStore.load(uid)).then(found => (found.projects.length ? found : null)),
      new Promise<null>(resolve => { timer = window.setTimeout(() => resolve(null), COURSEWORK_LOOK_WAIT_MS); }),
    ]);
  } catch (error) {
    logError('CourseworkLogout.look', error);
    return null;
  } finally {
    window.clearTimeout(timer);
  }
}

const copyOf = (work: CourseworkWorkspace) => new File([JSON.stringify(work, null, 2)], FILE, { type: 'application/json' });
const canGiveCopy = (work: CourseworkWorkspace) => {
  if (!Capacitor.isNativePlatform()) return true;
  try { return Boolean(navigator.canShare?.({ files: [copyOf(work)] })); } catch { return false; }
};

interface Asking { uid: string; work: CourseworkWorkspace; done: () => void }

export const CourseworkLogout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const value = useContext(AuthContext);
  const { user, handleLogout: logOut } = value;
  const uid = user?.uid;
  const [asking, setAsking] = useState<Asking | null>(null);
  const [step, setStep] = useState<'choose' | 'check'>('choose');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const looking = useRef(false);

  const handleLogout = useCallback<typeof logOut>(async options => {
    // The demo, a deleted account, and screens that cannot show the question go straight out.
    if (!uid || options?.ask === false || auth.currentUser?.uid !== uid) return logOut();
    if (looking.current) return;
    looking.current = true;
    const work = await courseworkHere(uid);
    looking.current = false;
    if (auth.currentUser?.uid !== uid) return;
    if (!work || !canGiveCopy(work)) return logOut();
    setStep('choose'); setError(''); setBusy(false);
    return new Promise<void>(done => setAsking({ uid, work, done }));
  }, [uid, logOut]);

  // Whoever the question was for has gone (signed out in another tab): it goes with them.
  const mine = asking && asking.uid === uid ? asking : null;
  useEffect(() => { if (asking && asking.uid !== uid) { asking.done(); setAsking(null); } }, [asking, uid]);

  const close = () => { if (busy || !mine) return; mine.done(); setAsking(null); };
  const leave = async () => {
    if (!mine) return;
    setBusy(true);
    try { await logOut(); } catch (reason) { logError('CourseworkLogout.leave', reason); }
    mine.done(); setAsking(null); setBusy(false);
  };
  const giveCopy = async () => {
    if (!mine) return;
    setError('');
    try {
      if (Capacitor.isNativePlatform()) await navigator.share({ files: [copyOf(mine.work)] });
      else (await import('./model')).download(JSON.stringify(mine.work, null, 2), 'application/json', FILE);
      setStep('check');
    } catch (reason) {
      if ((reason as Error)?.name !== 'AbortError') setError('Your copy could not be made. Nothing has been removed.');
    }
  };
  const removeAndLeave = async () => {
    if (!mine) return;
    setBusy(true); setError('');
    try {
      await (await import('./store')).removeCoursework(mine.uid, mine.work.revision);
    } catch (reason) {
      setError((reason as Error).message); setBusy(false);
      return;
    }
    await leave();
  };

  const provided = useMemo(() => ({ ...value, handleLogout }), [value, handleLogout]);
  const native = Capacitor.isNativePlatform();
  const count = mine?.work.projects.length ?? 0;

  return (
    <AuthContext.Provider value={provided}>
      {children}
      <Sheet open={Boolean(mine)} onClose={close} closeLabel="Close and stay logged in"
        title={step === 'choose' ? 'Your coursework' : 'Have you got your copy?'}
        footer={step === 'check' ? (
          <div className="ui-pair">
            <Button size="lg" onClick={() => { if (!busy) void giveCopy(); }}>{native ? 'Save again' : 'Download again'}</Button>
            <Button kind="main" size="lg" onClick={() => { if (!busy) void removeAndLeave(); }}>{busy ? 'Logging out…' : 'Remove and log out'}</Button>
          </div>
        ) : undefined}>
        {step === 'choose' ? <>
          <p className="t-body">Your Coursework Studio work ({count === 1 ? '1 project' : `${count} projects`}) is saved on this device and nowhere else. What should happen to it when you log out?</p>
          <List label="Your coursework when you log out">
            <Row title="Keep it on this device" meta="Best on your own device. It will be here when you log in again." onPress={() => { if (!busy) void leave(); }} />
            <Row title="Download a copy and remove it" meta="Best on a shared device, like a school computer." onPress={() => { if (!busy) void giveCopy(); }} />
          </List>
        </> : <>
          <p className="t-body">Find {FILE} {native ? 'where you saved it' : 'in your downloads'} before you remove your work from here. It is the only copy you will have.</p>
          <p className="t-body">On a shared device, move the file somewhere only you can open, then delete {native ? 'the copy on this device' : 'it from the downloads'}. To use it again, choose Import in Coursework Studio.</p>
        </>}
        {error ? <p role="alert" className="t-body">{error}</p> : null}
      </Sheet>
    </AuthContext.Provider>
  );
};
