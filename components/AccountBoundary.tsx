/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Builds everything inside it afresh when an account leaves: signed out, or replaced by another. The app's screen stays
 * mounted from one student to the next on a shared computer, so whatever it holds in memory (a planned study block,
 * a result, an open sheet) would otherwise still be there for the next one. Signing in does not rebuild it, so
 * registration carries on into setting up without a break.
 */
import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';

export const AccountBoundary: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const uid = useAuth().user?.uid ?? null;
  const [seen, setSeen] = useState({ uid, left: 0 });
  // Set while rendering, so nothing inside is ever drawn for the new account with the old one's state.
  const now = seen.uid === uid ? seen : { uid, left: seen.uid ? seen.left + 1 : seen.left };
  if (now !== seen) setSeen(now);
  return <React.Fragment key={now.left}>{children}</React.Fragment>;
};
