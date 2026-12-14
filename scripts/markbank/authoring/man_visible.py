#!/usr/bin/env python3
"""Recover the visible Chinese hidden by ActualText in the 2023 Higher scheme.

Run after append-scheme-tables.py mandarin-chinese 2023 hl --ruled.
Only this independently reviewed PDF needs the flag. Keep the existing source
text and append its recovered printed rows and cells as provenance evidence.
"""
import pathlib
from man_more import Docs

START = '<!-- markbank:mandarin-visible-2023-hl -->'
END = '<!-- /markbank:mandarin-visible-2023-hl -->'


def main():
    D = Docs(2023, 'hl')
    path = pathlib.Path(D.paths['scheme']).with_suffix('.md')
    lines = []
    for page in [5, 6, 14, 15, 16]:
        lines.append(f'<!-- Printed scheme page {page}; TEXT_IGNORE_ACTUALTEXT -->')
        lines.append(D.text('scheme', page))
        for table in D.tables('scheme', page):
            lines.extend(cell for row in table for cell in row if cell)
    original = path.read_text()
    if START in original:
        start = original.index(START)
        end = original.index(END, start) + len(END)
        original = original[:start] + original[end:]
    path.write_text(original.rstrip() + '\n\n' + START + '\n' + '\n'.join(lines) + '\n' + END + '\n')
    print('Recovered visible 2023 Higher scheme rows and ruled cells on pages 5, 6, 14–16.')


if __name__ == '__main__':
    main()
