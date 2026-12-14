/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * "Already studied? Log it": the way in under Study's opening words. It lives apart from the sheet
 * (LogSessionSheet.tsx) so the Study set-up can draw the link at once and load the sheet only when
 * the student first taps it. It brings the sheet's stylesheet with it, which holds the link's rule.
 */
import React from 'react';
import { TextButton } from '../ui/Button';
import './log-session.css';

/** "Already studied? Log it": the way in under Study's opening words. */
export function LogSessionLink({ onPress, className = '' }: { onPress: () => void; className?: string }) {
  return <TextButton arrow="forward" className={`lsn-link ${className}`.trim()} onClick={onPress}>Already studied? Log it</TextButton>;
}
