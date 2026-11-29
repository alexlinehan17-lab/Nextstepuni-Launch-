# Four 2021 B1 question-layout checks

All four phone/desktop and light/dark scenarios passed through heavy.sh. All four screenshots were inspected: the printed instruction and i, ii, iii, iv terms are readable in order, with no missing or private-use glyphs, horizontal overflow or page errors. Reveal opens.

The fixture starts with the actual generated local live card and overlays questionText only. Its unchanged identity, marks and every other field are checked before rendering. The real unchanged local SessionScreen and CSS are used. Temporary fixture files and the Vite process are removed on exit. Source/media downloads are blocked. This checks the corrected prompt, not scoring, final Atlas links, recordings or deployment.
