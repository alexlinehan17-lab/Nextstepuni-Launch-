/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * "Dive in" — the page after a guest finishes onboarding without an account.
 *
 * A placeholder, deliberately. It says plainly that accounts and payment open
 * at launch (September 2027) and offers the two things a visitor can actually
 * do today: go and create an account on the existing sign-up path, or go back
 * to the landing page. No payment UI, no prices: none of that exists yet and
 * a mock of it would be a promise the product has not made.
 *
 * DECISION PENDING (do not resolve here): whether the account is created
 * BEFORE payment (sign up free, pay to unlock) or AFTER it (pay, then the
 * account is provisioned) is undecided. "Create your account" below is the
 * existing sign-up path either way; when the order is decided, this page is
 * the one that changes — the guest draft it leaves behind is order-agnostic.
 */

import React from 'react';
import { ArrowLeft, ArrowRight } from 'lucide-react';
import { MotionDiv } from './Motion';
import { CREATE_ACCOUNT_URL, LANDING_PAGE_URL } from './onboarding/guest';

export const LAUNCH_WINDOW = 'September 2027';

interface DiveInProps {
  /** Fired before the browser follows the sign-up link; end the guest phase, keep the draft. */
  onCreateAccount?: () => void;
  /** Fired before the browser goes back to the landing page. */
  onBackToLanding?: () => void;
}

const DiveIn: React.FC<DiveInProps> = ({ onCreateAccount, onBackToLanding }) => (
  <div className="theme-compat fixed inset-0 z-[60] overflow-y-auto bg-white dark:bg-surface-canvas">
    <main className="mx-auto flex min-h-full w-full max-w-xl flex-col justify-center px-7 py-12 sm:px-6">
      <MotionDiv
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45, ease: [0.16, 1, 0.3, 1] }}
      >
        {/* The sign-in standard (area 15, 2 Dec 2026): the one typeface at regular weight, ink, the charcoal main
            action, an ink link; it was a bold serif headline and an orange button with a hard shadow. */}
        <p className="t-label text-ink-muted">
          Setup finished · Nextstepuni
        </p>
        <h1 className="t-display mt-4 text-ink-primary">
          You&rsquo;re set up.<br />The doors open at launch.
        </h1>
        <div className="mt-8 border-t border-hairline pt-6">
          <p className="t-body text-ink-primary">
            Accounts and payment open at launch, in <strong className="font-semibold">{LAUNCH_WINDOW}</strong>.
            Nothing you answered has been sent anywhere: your setup is kept in this browser tab only, and nothing was saved to a server.
          </p>
          <p className="t-sub mt-4">
            Until then, there is nothing to pay and no card to add. If you would rather have an account ready, you can create one now.
          </p>
        </div>

        <div className="mt-10 flex flex-col items-start gap-5">
          <a
            href={CREATE_ACCOUNT_URL}
            onClick={onCreateAccount}
            className="ui-part ui-btn ui-btn--main ui-btn--lg divein-go"
          >
            Create your account
            <ArrowRight size={16} aria-hidden="true" />
          </a>
          <a
            href={LANDING_PAGE_URL}
            onClick={onBackToLanding}
            className="ui-part ui-link inline-flex min-h-11 items-center gap-1.5 text-ink-primary underline underline-offset-4"
          >
            <ArrowLeft size={15} aria-hidden="true" />
            Back to the landing page
          </a>
        </div>
      </MotionDiv>
    </main>
  </div>
);

export default DiveIn;
