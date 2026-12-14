/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A link between two Launchpad tools opened in place (a Mark Bank card's "Open original paper" or
 * "In the Topic Atlas", a Topic Atlas question's "Practise these parts in the Mark Bank"), instead of in
 * a new browser tab, which in the iPhone app can take a student out of the app. The link's own URL
 * parameters are held here, in memory only, and the tool it opens reads them exactly as it reads a link the
 * app was opened with (utils/bootParams): one reader, `getLinkParam`, for both. Each link held starts a new
 * generation, so a reader that takes a link once per page load (markBankDeepLink, vaultDeepLink, Paper
 * Trail's paper link) takes each new link once too.
 */
import { getBootParam } from './bootParams';

let held: ReadonlyMap<string, string> | null = null;
let generation = 0;

/** Hold an in-app link (`/?view=innovation-zone&tool=…&…`) for the tool it names; returns that tool's id,
 *  or null when the link does not open a Launchpad tool (nothing is held then). */
export function holdLinkInPlace(href: string): string | null {
  let params: URLSearchParams;
  try { params = new URL(href, 'https://app.invalid').searchParams; } catch { return null; }
  const tool = params.get('tool');
  if (params.get('view') !== 'innovation-zone' || !tool) return null;
  const map = new Map<string, string>();
  params.forEach((value, key) => map.set(key, value));
  held = map;
  generation += 1;
  return tool;
}

/** A link parameter: the held in-app link's once one has been opened, else the one the app was opened with. */
export const getLinkParam = (name: string): string | null => (held ? held.get(name) ?? null : getBootParam(name));

/** 0 for the link the app was opened with; one more for each link opened in place since. */
export const linkGeneration = (): number => generation;

/** True once a link has been opened in place (so the screen it opened returns to where it was pressed). */
export const linkOpenedInPlace = (): boolean => generation > 0;

/** Forget the held link: test-only. */
export function __resetInPlaceLinkForTest(): void { held = null; generation = 0; }
