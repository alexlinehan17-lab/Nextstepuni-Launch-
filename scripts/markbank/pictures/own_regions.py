"""A source of figures and tables that its author cut to the question's own regions: what build.py draws on the card
as it stands (rule 4 in build.py), and what verify.py takes as its author cut it.

An Accounting question works from figures printed above its part: a trial balance, the final accounts, a list of
adjustments, the year's ratios. A card for part (b) whose words ask for advice ("Use relevant ratios ... to support
your answer") never says "the table", so the wording check (pointsAt.mjs) does not flag it, yet the card cannot be
answered without them. When the card's source already holds its own reviewed regions (the figures and the part's own
words, with the other parts left out), those regions are the card's own question as printed, and they go on the card.

Nothing here reads a PDF, so the automatic checks run it without the paper corpus (test/markBankPicturesOnCard.test.ts).
"""
import re

# The kinds of source that hold what a question works from. 'source-table' is the figures, tables and instructions
# of an Accounting question (components/MarkBank/cards/accounting/factory.ts). A reading passage, a whole paper, a
# printed question or a picture sheet is not one of them: those stay as their own rules leave them.
FIGURE_KINDS = ('source-table',)


def is_scheme(source):
    """As layout.is_scheme: a source from the marking scheme is the answer, never drawn before the reveal."""
    return bool(source) and (source.get('documentKind') == 'scheme' or source.get('kind') in ('marking-scheme', 'source-scheme'))


def own_figure_cuts(card, source, shown=()):
    """The regions the source's author gave it, as cuts [(page, [x0, y0, x1, y1] (+ [holes]))], or None.

    None when the source is not figures and tables, is from the marking scheme, is a separate document (an image
    file, a booklet beside the paper), is already drawn on the card, or has no regions of its own; when a region is
    turned (a cut cannot turn a piece); and when the card already shows a picture of its own (`shown`, measure.mjs),
    so nothing is drawn twice.
    """
    if not source or source.get('kind') not in FIGURE_KINDS or is_scheme(source) or source.get('displayInline'):
        return None
    if source.get('sourceFileid') or card.get('id') in shown:
        return None
    pages, out = source.get('pages') or [], []
    for i, region in enumerate(source.get('regions') or []):
        if isinstance(region, dict):
            if region.get('rotate'):
                return None
            page, box, holes = region.get('p'), list(region.get('r') or []), list(region.get('h') or [])
        else:
            page, box, holes = (pages[i] if i < len(pages) else None), list(region), []
        if not isinstance(page, int) or page < 1 or len(box) != 4:
            return None
        out.append((page, box + ([holes] if holes else [])))
    return out or None


def same_cuts(cuts, own, tolerance=1e-4):
    """The cuts written for a card ([[page, x0, y0, x1, y1, holes?], ...]) are the author's own regions, piece for
    piece (the build rounds a cut to four places)."""
    if own is None or len(cuts) != len(own):
        return False
    for cut, (page, r) in zip(cuts, own):
        if cut[0] != page or any(abs(a - b) > tolerance for a, b in zip(cut[1:5], r[:4])):
            return False
        mine, theirs = (cut[5] if len(cut) > 5 else []), (r[4] if len(r) > 4 else [])
        if len(mine) != len(theirs) or any(abs(a - b) > tolerance for h, g in zip(mine, theirs) for a, b in zip(h, g)):
            return False
    return True


# A sentence inside a stem ("Notes to the published accounts. Prepare all four required notes ..."): the stem says
# what the card asks for, beyond its title.
SENTENCE = re.compile(r'[.?!]\s+\S')
TITLE_WORDS = 8


def typed_for_print(card):
    """The typed words the printed extract must hold before it stands in place of them (build.printed_words).

    The question always. The stem too, unless it is only the card's title: a few words and no sentence, written for
    the list ("Advice on Sully's expansion loan"), which the paper never prints. A stem that says more, such as
    which part of the printed task the card asks for ("Prepare all four required notes ..."), must be printed too,
    or the typed words stay on the card above the extract.
    """
    stem = ' '.join(str(card.get('stem') or '').split())
    title = bool(stem) and not SENTENCE.search(stem) and len(stem.split()) <= TITLE_WORDS
    return ('questionText',) if title else ('questionText', 'stem')
