/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The colour behind the web page in the iPhone and iPad app. The native layers
 * behind the web view show wherever the page does not paint: in dark mode the
 * keyboard's two rounded bottom corners showed them white (owner, 7 Dec 2026:
 * "fix that white corner problem"). They take the page's colour, sent to the
 * app's own plugin (NativeBackgroundPlugin in
 * ios/App/App/NextStepBridgeViewController.swift) whenever it changes:
 *
 * - the theme's page, --surface-canvas on <html> (white, or #181818 with the
 *   `dark` class: the student's Light or Dark setting). index.tsx calls
 *   syncNativeBackground() whenever <html>'s class changes;
 * - while a full-screen layer paints a page of its own, that layer's
 *   background (onboarding follows the phone's dark setting and has orange
 *   pages): hooks/useNativeBackgroundLayer.ts.
 *
 * Before the first call the native side shows the launch screen's colour,
 * which follows the phone's dark setting. On the web and Android, and in an
 * older app without the plugin, every call is a no-op.
 */

import { Capacitor, registerPlugin } from '@capacitor/core';

interface NativeBackgroundPlugin {
  setColor(options: { color: string }): Promise<void>;
}

const NativeBackground = registerPlugin<NativeBackgroundPlugin>('NativeBackground');

/** The full-screen layer painting its own page, if one is showing. */
let layer: HTMLElement | null = null;
/** The last colour the native side took, so an unchanged page sends nothing. */
let sent: string | null = null;

/**
 * '#rrggbb' from a colour as the browser computes it ('#181818', '#fff',
 * 'rgb(24, 24, 24)'); null for anything else, a see-through colour included.
 */
export function hexColour(value: string): string | null {
  const text = value.trim().toLowerCase();
  const hex = /^#([0-9a-f]{3}|[0-9a-f]{6})$/.exec(text);
  if (hex) return hex[1].length === 3 ? `#${[...hex[1]].map(c => c + c).join('')}` : text;
  const channels = /^rgba?\((\d{1,3})[,\s]+(\d{1,3})[,\s]+(\d{1,3})(?:\s*[,/]\s*([\d.]+%?))?\)$/.exec(text);
  if (!channels) return null;
  const alpha = channels[4];
  if (alpha !== undefined && (alpha.endsWith('%') ? parseFloat(alpha) < 100 : parseFloat(alpha) < 1)) return null;
  return `#${channels.slice(1, 4).map(n => Math.min(255, Number(n)).toString(16).padStart(2, '0')).join('')}`;
}

/** The colour the page paints now: the showing layer's background, or the theme's page. */
export function pageColour(): string | null {
  if (layer?.isConnected) return hexColour(getComputedStyle(layer).backgroundColor);
  return hexColour(getComputedStyle(document.documentElement).getPropertyValue('--surface-canvas'));
}

/** Give the native layers behind the page the page's colour, if it changed. */
export function syncNativeBackground(): void {
  if (Capacitor.getPlatform() !== 'ios' || !Capacitor.isPluginAvailable('NativeBackground')) return;
  const color = pageColour();
  if (!color || color === sent) return;
  sent = color;
  NativeBackground.setColor({ color }).catch(() => { sent = null; });
}

/** A full-screen layer starts (an element) or stops (null) painting the page. */
export function setNativeBackgroundLayer(element: HTMLElement | null): void {
  layer = element;
}
