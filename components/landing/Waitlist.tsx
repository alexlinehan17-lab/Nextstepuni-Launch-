import React, { useEffect, useRef, useState } from 'react';
import { ArrowRight, X } from 'lucide-react';

export const betaMonth = 'September 2027';

export default function Waitlist({ triggerRef }: { triggerRef?: React.Ref<HTMLButtonElement> }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const done = useRef<HTMLButtonElement>(null);
  const [status, setStatus] = useState<'idle' | 'saving' | 'joined'>('idle');
  const [error, setError] = useState('');

  useEffect(() => {
    if (status === 'joined') done.current?.focus();
    if (error) input.current?.focus();
  }, [status, error]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (status !== 'idle' || !input.current) return;
    const email = input.current.value;
    setError('');
    setStatus('saving');
    try {
      const { joinWaitlist } = await import('../../services/waitlist');
      await joinWaitlist(email);
      setStatus('joined');
    } catch (reason) {
      const code = (reason as { code?: string })?.code;
      setError(
        code === 'functions/invalid-argument'
          ? 'Check your email address and try again.'
          : code === 'functions/resource-exhausted'
            ? 'Please wait a few minutes and try again.'
            : 'We couldn’t confirm your place. Check your connection and try again.',
      );
      setStatus('idle');
    }
  }

  return (
    <>
      <button
        type="button"
        ref={triggerRef}
        className="openApp"
        aria-haspopup="dialog"
        onClick={() => {
          dialog.current?.showModal();
          input.current?.focus();
        }}
      >
        Join waitlist <ArrowRight size={17} aria-hidden="true" />
      </button>
      <dialog
        className="betaDialog"
        ref={dialog}
        aria-labelledby="beta-title"
        aria-describedby="beta-description"
        onClick={(event) => {
          if (event.target === event.currentTarget) dialog.current?.close();
        }}
        onClose={() => {
          if (status === 'joined') setStatus('idle');
          setError('');
        }}
      >
        <div className="betaBody">
          <button
            type="button"
            aria-label="Close"
            className="betaClose"
            onClick={() => dialog.current?.close()}
          >
            <X size={20} aria-hidden="true" />
          </button>
          {status === 'joined' ? (
            <>
              <h2 id="beta-title" role="status">
                You’re on the waitlist
              </h2>
              <p id="beta-description">
                We’ll email you when Nextstepuni opens for public beta in {betaMonth}.
              </p>
              <button ref={done} type="button" className="openApp" onClick={() => dialog.current?.close()}>
                Done
              </button>
            </>
          ) : (
            <form onSubmit={submit}>
              <h2 id="beta-title">Join the waitlist</h2>
              <p id="beta-description">
                We’ll use your email address to let you know when the public beta opens in {betaMonth}.
              </p>
              <label htmlFor="beta-email">Email address</label>
              <input
                ref={input}
                id="beta-email"
                type="email"
                autoComplete="email"
                autoCapitalize="none"
                spellCheck={false}
                required
                maxLength={254}
                placeholder="you@example.com"
                readOnly={status === 'saving'}
                aria-describedby={error ? 'beta-error' : undefined}
                onChange={() => setError('')}
              />
              {error && (
                <p role="alert" id="beta-error">
                  {error}
                </p>
              )}
              <button className="openApp" type="submit" disabled={status === 'saving'}>
                {status === 'saving' ? 'Joining…' : 'Join waitlist'}
              </button>
              <a className="betaPrivacy" href="/privacy" target="_blank" rel="noopener">
                Privacy notice
              </a>
            </form>
          )}
        </div>
      </dialog>
    </>
  );
}
