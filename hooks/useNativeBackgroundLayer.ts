/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import { useLayoutEffect, type RefObject } from 'react';
import { setNativeBackgroundLayer, syncNativeBackground } from '../services/nativeBackground';

/**
 * A full-screen layer that paints a page of its own, unlike the theme's (onboarding: the phone's dark
 * setting, the orange pages), gives the app's native background its colour while it shows
 * (services/nativeBackground.ts). `look` is whatever changes that colour (the surface, dark or not).
 */
export function useNativeBackgroundLayer(ref: RefObject<HTMLElement | null>, look: string): void {
  useLayoutEffect(() => {
    const element = ref.current;
    if (!element) return undefined;
    setNativeBackgroundLayer(element);
    return () => {
      setNativeBackgroundLayer(null);
      syncNativeBackground();
    };
  }, [ref]);
  useLayoutEffect(() => {
    syncNativeBackground();
  }, [look]);
}
