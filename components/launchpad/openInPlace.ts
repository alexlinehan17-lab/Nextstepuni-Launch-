/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Links between Launchpad tools open in place (Alex, 29 Nov 2026: "links on a Mark Bank card open in
 * place"), not in a new browser tab: a Mark Bank card's "Open original paper" and "In the Topic Atlas", and a
 * Topic Atlas question's "Practise these parts in the Mark Bank". The Launchpad provides the opener; Back
 * (or the viewer's Close) returns to where the link was pressed, a Mark Bank practice run as it was.
 *
 *   <a className="…" {...inPlaceLinkProps(href, useOpenInPlace())}>Open original paper<Arrow meaning="forward" /></a>
 *
 * Outside the Launchpad (a test, a page of its own) there is no opener and the link keeps its new tab.
 * A press with a modifier key (a new tab or window asked for) is left to the browser.
 */
import { createContext, useContext, type MouseEvent } from 'react';

export const OpenInPlaceContext = createContext<((href: string) => void) | null>(null);

/** The Launchpad's opener for an in-app link, or null where there is none. */
export function useOpenInPlace(): ((href: string) => void) | null {
  return useContext(OpenInPlaceContext);
}

/** An in-app link's props: in place when there is an opener, today's new tab when there is not. */
export function inPlaceLinkProps(href: string, open: ((href: string) => void) | null) {
  if (!open) return { href, target: '_blank', rel: 'noopener noreferrer' } as const;
  return {
    href,
    onClick: (event: MouseEvent<HTMLAnchorElement>) => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      open(href);
    },
  };
}
