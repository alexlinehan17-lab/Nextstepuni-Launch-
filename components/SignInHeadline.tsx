/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A sign-in headline on the iPhone app (Alex, 7 Dec 2026, round 3: "Direction D1 is the best"): set large on two
 * lines across the top, each word arriving after the one before when the screen opens, ending in the wordmark's
 * orange full stop. The words stay one sentence for a screen reader ("Good to see you."). The look and the arrival
 * are in auth-phone.css; while the keyboard is up the lines run together at the usual headline size.
 */
import React from 'react';

/** Words on the first line, where the boards broke them ("Good to / see you."). Any other headline breaks in the
 *  middle. */
const FIRST_LINE_WORDS: Record<string, number> = {
  'Good to see you.': 2,
  'Let’s start with you.': 2,
  'Find your people.': 2,
  'Keep it yours.': 2,
  'Meet your study self.': 2,
  'Let’s get you back in.': 2,
  'Check your inbox.': 2,
  'Hello, school team.': 1,
  'Your next step.': 2,
};

type Lines = string[][];

export function headlineLines(text: string): { lines: Lines; stop: boolean } {
  const stop = text.endsWith('.');
  const words = (stop ? text.slice(0, -1) : text).split(' ').filter(Boolean);
  const first = Math.min(words.length, FIRST_LINE_WORDS[text] ?? Math.ceil(words.length / 2));
  const lines = [words.slice(0, first), words.slice(first)].filter(line => line.length > 0);
  return { lines, stop };
}

const order = (n: number) => ({ '--auth-word': n }) as React.CSSProperties;

export default function SignInHeadline({ text }: { text: string }) {
  const { lines, stop } = headlineLines(text);
  let n = 0;
  return (
    <>
      {lines.map((line, lineIndex) => (
        <React.Fragment key={lineIndex}>
          {lineIndex > 0 ? ' ' : null}
          <span className="auth-phone-headline-line">
            {line.map((word, wordIndex) => {
              const at = n;
              n += 1;
              const last = lineIndex === lines.length - 1 && wordIndex === line.length - 1;
              const shown = <span className="auth-phone-word" style={order(at)}>{word}</span>;
              return (
                <React.Fragment key={wordIndex}>
                  {wordIndex > 0 ? ' ' : null}
                  {last && stop ? (
                    <span className="auth-phone-word-end">{shown}<span className="auth-phone-stop" style={order(at)}>.</span></span>
                  ) : shown}
                </React.Fragment>
              );
            })}
          </span>
        </React.Fragment>
      ))}
    </>
  );
}
