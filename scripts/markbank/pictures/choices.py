"""Page choices: the few cards whose own picture the rules cannot reach, each read off the paper.

page-choices.json maps a card id to
  {"pages": [..]}                     read these PDF pages in place of the attached ones (the picture is on another
                                      page, or the attached pages hold other parts' pictures as well);
  {"pages": [..], "whole": true}      those pages are this card's question and nothing else: show them whole;
  {"regions": [[page, x0, y0, x1, y1]]}   the cut itself, as fractions of the page, measured with layout.py;
      a region may end with a list of holes, [page, x0, y0, x1, y1, [[x0, y0, x1, y1], ...]]: small parts of its box
      left blank because the print there belongs to another part (a line's last characters printed under a
      diagram's label). A hole is blank paper on the card; nothing is drawn in its place;
  {"add": [[page, x0, y0, x1, y1]]}       a picture on another page, shown with the cut the rules make;
"fallbackFor": "source-table" applies the cut only to an uncut table on the question paper. If a
source author supplies regions later, the author's own figures and printed words take precedence.
"contextOnly": true keeps the typed question when a region holds its stimulus alone, even if the same
words occur there. For hand-measured regions showing the complete printed question, "retellings" may
list the exact sorted words absent from the PDF text layer after checking them against the paper. These
can be typed descriptions of illustrations, or words the PDF encodes incorrectly. The exception applies
only to that one card and only to that difference. Give the reason in "why".
Supply each choice with "why", and "source" when it is not the card's first source. This file is written
by hand from the paper. The cut files are still generated from it by build.py.
"""
import json, os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page-choices.json')) as _f:
    PAGE_CHOICES = {k: v for k, v in json.load(_f).items() if not k.startswith('_')}


def choice_for(card):
    """Apply a fallback only while the matching source on this paper still needs a cut."""
    choice = PAGE_CHOICES.get(card.get('id'))
    if choice and choice.get('fallbackFor'):
        sources = [card.get('sourceMaterial')] + list(card.get('additionalSourceMaterials') or [])
        index = choice.get('source', 0)
        source = sources[index] if 0 <= index < len(sources) else None
        if (not source or source.get('kind') != choice['fallbackFor'] or not source.get('pages')
                or source.get('regions') or source.get('sourceFileid')):
            return None
    return choice
