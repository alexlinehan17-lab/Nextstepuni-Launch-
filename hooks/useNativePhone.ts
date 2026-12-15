/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import { useSyncExternalStore } from 'react';
import { Capacitor } from '@capacitor/core';
import { useMobileAppDesign } from './useMobileAppDesign';

/** The phone's width: below the 768px where the side menu and every laptop layout begin. */
const PHONE_MAX_WIDTH = 767;

/** An iPad (it reports itself as a Mac with a touch screen inside the app) or an Android tablet. */
function isTabletDevice(): boolean {
  const agent = navigator.userAgent;
  if (/iPad/i.test(agent)) return true;
  if (/Mac/i.test(navigator.platform) && navigator.maxTouchPoints > 1) return true;
  return /Android/i.test(agent) && !/Mobile/i.test(agent);
}

/**
 * The phone app: the native app (not a browser), on a phone (not an iPad), at a phone's width.
 *
 * Narrower than useMobileAppDesign, which also gives an iPad and a phone's web browser the phone design. A screen
 * that the phone app draws differently from the website and the iPad asks this (Alex, 7 Dec 2026: the sign-in
 * "looks like the web screen just pasted into a phone interface"; it stays as it is on the website and the iPad).
 */
export function isNativePhone(): boolean {
  if (typeof window === 'undefined' || typeof navigator === 'undefined') return false;
  if (!Capacitor.isNativePlatform()) return false;
  if (isTabletDevice()) return false;
  return window.innerWidth <= PHONE_MAX_WIDTH;
}

const subscribe = (update: () => void) => {
  window.addEventListener('resize', update);
  return () => window.removeEventListener('resize', update);
};

export function useNativePhone(): boolean {
  return useSyncExternalStore(subscribe, isNativePhone, () => false);
}

const isPhoneSized = () => !isTabletDevice() && window.innerWidth <= PHONE_MAX_WIDTH;

/**
 * A phone, in the app or in its web browser: the phone design (useMobileAppDesign), but not an iPad or another
 * tablet, which has the same design at a size where a phone's layout stretches. The Launchpad's list of tools asks
 * this (Alex, 15 Dec 2026).
 */
export function usePhone(): boolean {
  const phoneDesign = useMobileAppDesign();
  const phoneSized = useSyncExternalStore(subscribe, isPhoneSized, () => false);
  return phoneDesign && phoneSized;
}
