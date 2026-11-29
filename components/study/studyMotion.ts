/**
 * One screen of the study room replacing another (Pause, Back to study, the breathing guide opening and
 * closing, the finish arriving). The owner, 28 Nov 2026: "you can see the previous screen pop up in the
 * background", "a bit after the button is clicked also". The rule since: the old screen is never seen
 * again once the new one has appeared; one short fade at most; with reduced motion, a cut.
 * - The new page fades in over the old one in ENTER ms (or the guide fades off the break in LEAVE ms).
 *   The 850 ms circle bloom left the old page painted around the circle for most of a second.
 * - The animations are cancelled by the caller's effect cleanup, which runs in the same commit that
 *   hides or removes the old page. Cancelling them here first put the old page back at full opacity for
 *   a frame before React hid it: the guide flashed back after "Back to your break".
 */
export const STUDY_CHANGE_ENTER_MS = 240;
export const STUDY_CHANGE_LEAVE_MS = 200;
export function animateStudyChange({ from, to, reduced, returning = false, fadeOut = false, mascot, onFinish }: {
  from: HTMLElement;
  to: HTMLElement;
  /** Where the change was pressed. Kept for the callers; the fade does not grow from it. */
  origin?: { x: number; y: number };
  reduced: boolean;
  returning?: boolean;
  fadeOut?: boolean;
  mascot?: { from: SVGSVGElement; to: SVGSVGElement };
  onFinish: () => void;
}) {
  const animations: Animation[] = [];
  const pending: Promise<unknown>[] = [];
  let cancelled = false;
  let longest = 0;
  let restoreMascot = () => {};
  const mascotBounds = mascot ? { from: mascot.from.getBoundingClientRect(), to: mascot.to.getBoundingClientRect() } : undefined;
  const animate = (element: Element, frames: Keyframe[], duration: number, delay = 0) => {
    if (!element.animate) return;
    const animation = element.animate(frames, { duration, delay, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'both' });
    animations.push(animation);
    pending.push(animation.finished.catch(() => {}));
    longest = Math.max(longest, duration + delay);
  };

  if (!reduced) {
    const duration = returning ? STUDY_CHANGE_LEAVE_MS : STUDY_CHANGE_ENTER_MS;
    if (returning) animate(from, [{ opacity: 1 }, { opacity: 0 }], duration);
    else {
      animate(to, [{ opacity: 0 }, { opacity: 1 }], duration);
      if (fadeOut) animate(from, [{ opacity: 1 }, { opacity: 0 }], duration);
    }
    if (mascot && mascotBounds && mascot.from.animate) {
      const a = mascotBounds.from, b = mascotBounds.to;
      if (a.width && b.width) {
        const sprite = mascot.from.cloneNode(true) as SVGSVGElement;
        sprite.setAttribute('aria-hidden', 'true');
        sprite.dataset.studyMascotSprite = '';
        sprite.style.cssText = `position:fixed;left:0;top:0;width:${a.width}px;height:${a.height}px;transform-origin:0 0;z-index:120;pointer-events:none;background:transparent;`;
        document.body.appendChild(sprite);
        const visibility = [mascot.from.style.visibility, mascot.to.style.visibility];
        mascot.from.style.visibility = mascot.to.style.visibility = 'hidden';
        restoreMascot = () => {
          sprite.remove();
          mascot.from.style.visibility = visibility[0];
          mascot.to.style.visibility = visibility[1];
        };
        animate(sprite, [{ transform: `translate(${a.left}px,${a.top}px) scale(1)` }, { transform: `translate(${b.left}px,${b.top}px) scale(${b.width / a.width})` }], duration);
      }
    }
  }
  let lateClean = 0;
  const clean = () => { window.clearTimeout(settleTimer); window.clearTimeout(lateClean); animations.forEach(animation => animation.cancel()); restoreMascot(); };
  if (!pending.length) { onFinish(); return () => {}; }
  const finish = () => {
    if (cancelled) return;
    cancelled = true;
    window.clearTimeout(settleTimer);
    onFinish();
    // The caller's cleanup cancels the held frames as the old page goes; this only catches a caller
    // that never re-renders, and never while the old page is still shown (that would be the flash).
    lateClean = window.setTimeout(() => { if (!from.isConnected || from.closest('[hidden]')) clean(); }, 500);
  };
  // Some background browser windows suspend animation timelines. The real
  // clock and the next screen must not remain blocked waiting for a repaint.
  const settleTimer = window.setTimeout(finish, longest + 200);
  void Promise.all(pending).then(finish);
  return () => { cancelled = true; clean(); };
}

export function studyControlOrigin(element: HTMLElement) {
  const bounds = element.getBoundingClientRect();
  return { x: bounds.left + bounds.width / 2, y: bounds.top + bounds.height / 2 };
}
