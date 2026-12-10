/**
 * Global navigation and gamification chrome should step aside while a student
 * is onboarding or reading a module so the primary task has the full viewport.
 */
export const shouldShowStudentChrome = (viewState: string): boolean => (
  viewState !== 'onboarding' && viewState !== 'module'
);

/**
 * Sidebar B stays beside a module on a laptop (area 5 of the design build, board c-read-desk: "Sidebar B;
 * then, as one group centred in the space beside it, the steps ... and the step"). It mounts only from
 * 768px, so a phone's reader keeps the whole screen; the rest of the chrome still steps aside.
 */
export const shouldShowStudentSidebar = (viewState: string): boolean => (
  shouldShowStudentChrome(viewState) || viewState === 'module'
);

/**
 * The student's own chrome (the tab bar, the sidebar, the guide, the command palette, the sheets and the
 * celebrations) mounts only once their data is ready, and never while they must set a new password after
 * a counsellor reset it: that step is the whole screen and ends by logging out (area 9).
 */
export const canMountStudentChrome = (
  user: { needsPasswordChange?: boolean } | null | undefined,
  ready: boolean,
): boolean => Boolean(user && ready && !user.needsPasswordChange);
