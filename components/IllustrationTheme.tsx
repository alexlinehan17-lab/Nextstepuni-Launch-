import React from 'react';

/** Display the original paper illustrations as white ink and orange in dark mode.
 * Remove the near-white matte without recolouring orange or touching source files.
 * Keep the filter in the document for Safari as well as Chromium.
 */
export default function IllustrationTheme() {
  return <svg aria-hidden="true" width="0" height="0" className="illustration-theme-defs">
    <defs>
      <filter id="nsu-paperless-illustration" colorInterpolationFilters="sRGB">
        <feColorMatrix in="SourceGraphic" type="matrix"
          values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  -4 -4 -4 0 10.8" result="withoutPaper" />
        <feComposite in="withoutPaper" in2="SourceGraphic" operator="in" />
      </filter>
      <filter id="nsu-dark-illustration" colorInterpolationFilters="sRGB">
        <feColorMatrix in="SourceGraphic" type="matrix"
          values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  -4 -4 -4 0 10.8" result="withoutPaper" />
        <feComposite in="withoutPaper" in2="SourceGraphic" operator="in" result="artwork" />
        <feColorMatrix in="SourceGraphic" type="matrix"
          values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  -4 0 0 0 1.5" result="whiteInk" />
        <feComposite in="whiteInk" in2="artwork" operator="in" result="ink" />
        <feMerge><feMergeNode in="artwork" /><feMergeNode in="ink" /></feMerge>
      </filter>
      <filter id="nsu-filled-illustration" x="-5%" y="-5%" width="110%" height="110%" primitiveUnits="objectBoundingBox" colorInterpolationFilters="sRGB">
        <feMorphology in="SourceAlpha" operator="dilate" radius="0.0065" result="silhouette" />
        <feFlood floodColor="#f7f6f2" result="edgeColour" />
        <feComposite in="edgeColour" in2="silhouette" operator="in" result="paleEdge" />
        <feMerge><feMergeNode in="paleEdge" /><feMergeNode in="SourceGraphic" /></feMerge>
      </filter>
      {/* A Launchpad tool drawing in dark mode: its black line turns white (0.9608 = 245 of 255, the dark
          --ink-primary) and its one orange shape keeps its own colour exactly (Alex, 7 Dec 2026). The drawings
          hold only black (red 11 to 21) and orange (red 212 to 216), so the red channel tells them apart: the
          orange pixels are kept as drawn, the black ones are replaced by white, each keeping its edge softness. */}
      <filter id="nsu-tool-line-art" colorInterpolationFilters="sRGB">
        <feColorMatrix in="SourceGraphic" type="matrix"
          values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  4 0 0 0 -1.5" result="orangeMask" />
        <feComposite in="SourceGraphic" in2="orangeMask" operator="in" result="orange" />
        <feColorMatrix in="SourceGraphic" type="matrix"
          values="0 0 0 0 0.9608  0 0 0 0 0.9608  0 0 0 0 0.9608  -4 0 0 0 2.5" result="whiteLine" />
        <feComposite in="whiteLine" in2="SourceAlpha" operator="in" result="line" />
        <feMerge><feMergeNode in="line" /><feMergeNode in="orange" /></feMerge>
      </filter>
    </defs>
  </svg>;
}
