/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The colour behind the web page in the iPhone app follows the page (services/nativeBackground.ts): the
 * keyboard's rounded corners showed the native layers white in dark mode (owner, 7 Dec 2026).
 */
import React, { useRef } from 'react';
import { cleanup, render } from '@testing-library/react';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';
import type * as NativeBackgroundService from '../services/nativeBackground';
import type * as LayerHook from '../hooks/useNativeBackgroundLayer';

const mock = vi.hoisted(() => ({ platform: 'ios', available: true, setColor: vi.fn() }));
vi.mock('@capacitor/core', () => ({
  Capacitor: { getPlatform: () => mock.platform, isPluginAvailable: () => mock.available },
  registerPlugin: () => mock,
}));

let service: typeof NativeBackgroundService;
let hook: typeof LayerHook;
let sheet: HTMLStyleElement;
const root = document.documentElement;
const sentColours = () => mock.setColor.mock.calls.map(([options]) => options.color);

beforeEach(async () => {
  vi.resetModules();
  mock.platform = 'ios'; mock.available = true;
  mock.setColor.mockReset().mockResolvedValue(undefined);
  // The page's colour as index.css sets it: white, and #181818 under the `dark` class.
  sheet = document.createElement('style');
  sheet.textContent = ':root { --surface-canvas: #ffffff; } .dark { --surface-canvas: #181818; }';
  document.head.appendChild(sheet);
  root.classList.remove('dark');
  service = await import('../services/nativeBackground');
  hook = await import('../hooks/useNativeBackgroundLayer');
});
afterEach(() => {
  cleanup();
  sheet.remove();
  root.classList.remove('dark');
});

test('the native background takes the theme\'s page colour, and is sent only when it changes', () => {
  service.syncNativeBackground();
  service.syncNativeBackground();
  root.classList.add('dark');
  service.syncNativeBackground();
  root.classList.remove('dark');
  service.syncNativeBackground();
  expect(sentColours()).toEqual(['#ffffff', '#181818', '#ffffff']);
});

test.each(['web', 'android'])('%s never calls the plugin', platform => {
  mock.platform = platform;
  service.syncNativeBackground();
  expect(mock.setColor).not.toHaveBeenCalled();
});

test('an older app without the plugin is left alone', () => {
  mock.available = false;
  service.syncNativeBackground();
  expect(mock.setColor).not.toHaveBeenCalled();
});

test('a failed call is sent again on the next sync', async () => {
  mock.setColor.mockRejectedValueOnce(new Error('not ready'));
  service.syncNativeBackground();
  await Promise.resolve(); await Promise.resolve();
  service.syncNativeBackground();
  expect(sentColours()).toEqual(['#ffffff', '#ffffff']);
});

test('colours as the browser computes them become #rrggbb; see-through ones are ignored', () => {
  expect(service.hexColour(' #181818')).toBe('#181818');
  expect(service.hexColour('#FFF')).toBe('#ffffff');
  expect(service.hexColour('rgb(242, 107, 31)')).toBe('#f26b1f');
  expect(service.hexColour('rgb(24 24 24)')).toBe('#181818');
  expect(service.hexColour('rgba(24, 24, 24, 1)')).toBe('#181818');
  expect(service.hexColour('rgba(0, 0, 0, 0)')).toBeNull();
  expect(service.hexColour('transparent')).toBeNull();
  expect(service.hexColour('')).toBeNull();
});

function Layer({ colour }: { colour: string }) {
  const ref = useRef<HTMLDivElement>(null);
  hook.useNativeBackgroundLayer(ref, colour);
  return <div ref={ref} style={{ backgroundColor: colour }} />;
}

test('a full-screen layer with its own page (onboarding) gives its colour while it shows', () => {
  const { rerender, unmount } = render(<Layer colour="rgb(24, 24, 24)" />);
  expect(sentColours()).toEqual(['#181818']);
  // The theme changing underneath does not take over from the layer.
  service.syncNativeBackground();
  rerender(<Layer colour="rgb(242, 107, 31)" />);
  expect(sentColours()).toEqual(['#181818', '#f26b1f']);
  unmount();
  expect(sentColours()).toEqual(['#181818', '#f26b1f', '#ffffff']);
});
