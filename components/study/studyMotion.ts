/**
 * One screen of the study room replacing another: Pause, Back to study, the breathing guide opening and
 * closing, the finish arriving when the clock runs out. The owner, 29 Nov 2026: "I miss the animation and
 * woosh sound effect from before that happens when we switch between these screens." So the change is
 * main's again: the new page grows in a circle from the pressed button over 850 ms while the old one dims,
 * its pieces ([data-study-arrive]) rise in one after another, and the character travels between its two
 * places (850 ms there, 620 ms back); with reduced motion, a 120 ms fade and no travel.
 * What he asked to be rid of on 28 Nov ("you can see the previous screen pop up in the background", "a bit
 * after the button is clicked also") stays fixed: the animations are cancelled by the caller's effect
 * cleanup, in the same commit that hides or removes the old page, never before it (that put the old page
 * back at full strength for a frame); each page is its own stacking context (study-motion.css); focus
 * returns without the keyboard ring after a press (useModal's placeFocus, in the callers).
 */
export function animateStudyChange({ from, to, origin, reduced, returning = false, fadeOut = false, mascot, onFinish }: {
  from: HTMLElement;
  to: HTMLElement;
  /** Where the change was pressed: the circle grows from here. */
  origin: { x: number; y: number };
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

  if (reduced) {
    animate(returning ? from : to, [{ opacity: returning ? 1 : 0 }, { opacity: returning ? 0 : 1 }], 120);
    if (fadeOut) animate(from, [{ opacity: 1 }, { opacity: 0 }], 120);
  } else {
    if (returning) animate(from, [{ opacity: 1 }, { opacity: 0 }], 620);
    else {
      const bounds = to.getBoundingClientRect();
      const x = origin.x - bounds.left, y = origin.y - bounds.top;
      const radius = Math.ceil(Math.hypot(Math.max(x, bounds.width - x), Math.max(y, bounds.height - y))) + 2;
      animate(to, [{ clipPath: `circle(0px at ${x}px ${y}px)` }, { clipPath: `circle(${radius}px at ${x}px ${y}px)` }], 850);
      animate(from, [{ opacity: 1 }, { opacity: fadeOut ? 0 : .65 }], fadeOut ? 850 : 650);
      to.querySelectorAll<HTMLElement>('[data-study-arrive]').forEach((element, index) => {
        // Artwork stays sharp throughout: only position and opacity animate.
        animate(element, [{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'translateY(0)' }], 500, 265 + index * 35);
      });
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
        animate(sprite, [{ transform: `translate(${a.left}px,${a.top}px) scale(1)` }, { transform: `translate(${b.left}px,${b.top}px) scale(${b.width / a.width})` }], returning ? 620 : 850);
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
