import { createContext, useContext, useSyncExternalStore } from 'react';
import { Capacitor } from '@capacitor/core';

/** This rollout is device-scoped, not a desktop redesign at a smaller width.
 * iPads using desktop-class Safari still identify through Mac + multi-touch.
 * Only the local development review iframe can explicitly preview a device.
 */
export function isMobileAppDesign(): boolean {
  if (typeof window === 'undefined') return false;
  if ((import.meta as ImportMeta & { env?: { DEV?: boolean } }).env?.DEV) {
    try {
      const preview = window.frameElement?.getAttribute('data-app-preview');
      if (preview === 'desktop') return false;
      if (preview === 'mobile') return true;
    } catch { /* Cross-origin frames cannot opt in. */ }
  }
  if (Capacitor.isNativePlatform()) return true;
  if (/Android|iPhone|iPad|iPod/i.test(navigator.userAgent)) return true;
  return /Mac/i.test(navigator.platform) && navigator.maxTouchPoints > 1;
}

/** The mark on <html> while the rule above says "phone design" (index.tsx sets it once at boot). The side menu
 *  and a stylesheet's `@media (min-width: 768px)` go by window width, so on an iPad held upright (the phone
 *  design in the 556pt column beside the side menu) a laptop layout switched on by width alone squeezed itself
 *  into that column (3 Dec 2026). Every style rule in a block from 768px up therefore also requires this mark
 *  to be absent, with a zero-specificity scope so the cascade does not change:
 *    @media (min-width: 768px) { :where(:root:not(.app-phone-design)) .x { ... } }
 *  test/phoneDesignScope.guard.test.ts holds the rule. Components ask useMobileAppDesign(), not the class. */
export const APP_PHONE_DESIGN_CLASS = 'app-phone-design';

/** At boot, before the first render: mark <html> from the device rule (see APP_PHONE_DESIGN_CLASS). */
export function markAppPhoneDesign(root: HTMLElement = document.documentElement): void {
  root.classList.toggle(APP_PHONE_DESIGN_CLASS, isMobileAppDesign());
}

const subscribe = (update: () => void) => {
  window.addEventListener('resize', update);
  return () => window.removeEventListener('resize', update);
};

/** A study room embedded in a narrow demo pane needs the phone layout even on a laptop. */
export const CompactPreview = createContext(false);

export function useMobileAppDesign() {
  const compact = useContext(CompactPreview);
  const mobile = useSyncExternalStore(subscribe, isMobileAppDesign, () => false);
  return compact || mobile;
}
