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
"contextOnly": true keeps the typed question when a region holds its stimulus alone, even if the same
words occur there. Supply each with "why", and "source" when it is not the card's first source. This file is written by hand from the paper;
the cut files are still generated from it by build.py.
"""
import json, os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page-choices.json')) as _f:
    PAGE_CHOICES = {k: v for k, v in json.load(_f).items() if not k.startswith('_')}
