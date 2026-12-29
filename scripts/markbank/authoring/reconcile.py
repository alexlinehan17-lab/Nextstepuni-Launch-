#!/usr/bin/env python3
"""Mark Bank — the ledger that says whether a subject is finished.

    python3 scripts/markbank/authoring/reconcile.py maths
    python3 scripts/markbank/authoring/reconcile.py --all
    python3 scripts/markbank/authoring/reconcile.py biology --json out.json --open

The bar, in the owner's words: if a question is in an exam paper, it should be
in the mark bank somewhere when the subject is finished. This tool holds every
subject to that sentence. It takes the census (paper_census.py — every leaf
ask the papers print) on one side and the SHIPPED decks on the other, and
files every ask as exactly one of:

  covered    a shipped card cites it, either exactly or through the part the
             scheme priced it under (a card for Q2(b) covers Q2(b)(i)-(iii)
             when the scheme marks them on one scale — the ask is in the bank,
             inside that card);
  excluded   named in exclusions/<subject>.json with a reason AND the scheme
             evidence for that reason. Exclusions are rare on purpose: even
             drawing questions are cardable (split by what the scheme says),
             so an exclusion is a claim that the scheme prints nothing at all.
  OPEN       neither. The subject is not finished while this list is non-empty.

It also reads the other direction, because citations rot too:

  orphan     a card whose questionRef matches no ask in any paper on disk —
             either a mis-citation (19 were found this way once) or a card for
             a year whose paper was never fetched;
  unparsed   a questionRef the grammar cannot read at all.

Exit code is the number of problems (open + orphans + unparsed + stale
exclusions), so `reconcile.py <subject>` in a shell IS the done-check.
"""
import argparse
import glob
import collections
import json
import os
import re
import sys
import subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paper_census import SUBJECTS, JUNIOR_SUBJECTS, census_subject, irish_manifest_files, key_label, maths_booklet_label  # noqa: E402
from ja_review_refs import reviewed_japanese_refs, bind_japanese_ref  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))
DECKS = os.path.join(ROOT, 'components', 'MarkBank', 'cards')
EXCLUSIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exclusions')

HEAD = re.compile(
    # CL is the COMMON level: LCVP's Link Modules paper is sat at one level by
    # everyone and the SEC prints "Common Level" on its front cover.
    # FL is Foundation: Mathematics cites "2025 FL Q1(a)" (Irish keeps its own
    # manifest ledger and is not read through this grammar).
    r'^(?P<year>\d{4})\s+(?P<level>HL|OL|CL|FL)'
    r'(?:\s+Paper\s+(?P<paper>\d))?'
    # History is examined in two FIELDS OF STUDY, printed as separate papers a
    # candidate chooses between, and the citation names which — without it the
    # same address exists twice in one sitting.
    r'(?:\s+(?P<field>Later Modern|Early Modern))?'
    # The section token may carry a TOPIC and an Ordinary part with it, because
    # History's Sections 2 and 3 restart their numbering inside every topic:
    # "Section 2 Topic 1 A Q1" is Part A, question 1, of Ireland Topic 1, and
    # "Section 2 Topic 1 B" is the paragraph part, which numbers nothing under
    # it. "Section Extra A" is the unnumbered extra Part A of 2023-2025
    # Ordinary, which the scheme heads "Extra Section A questions".
    # Classical Studies' old paper has no section and no question number: it
    # prints TEN TOPICS, each setting questions "(i)" to "(iv)" with lettered
    # parts under them, and the topic-with-roman is the whole address —
    # "2021 HL Topic 1(i) Q(a)". It names its own unit, so it is cited without
    # a "Section" in front of it, exactly as key_label prints it.
    r'(?:\s+(?P<topic>Topic\s+\d{1,2}\((?:i{1,3}|iv|v)\)))?'
    r'(?:\s+Section\s+(?P<section>(?:Extra\s+)?[A-Za-z0-9]+'
    r'(?:\s+Topic\s+\d{1,2})?(?:\s+[A-C]\b)?))?'
    # Home Economics files Section C under an elective token ("Section C E1
    # Q1(a)(i)"); the elective is not an address the paper numbers by.
    r'(?:\s+E(?P<elective>\d))?'
    # The number is OPTIONAL, and so is the whole Q token. Religious
    # Education's Sections B-J print no question number at all — the section is
    # the address — so the card cites "Section E Q(b)(ii)" and the census keys
    # it with q=None. History goes one step further: a part priced whole, with
    # nothing numbered beneath it, is cited by its section alone.
    r'(?:\s+(?:Q(?P<q>\d{1,2}[A-Z]?)?(?P<alt>-alt)?|(?P<abq>ABQ)))?')
# What may follow the question number: part tokens, separated by commas,
# "and", or a range dash. "Q3(c)(i), (ii)" covers two romans; "Q6(a)–(e)"
# covers five letters; "Q9(vii)–(viii)" two romans with no letter above them.
# A sub-marker may be a DIGIT. The Baltic languages number the rows of a
# true/false table "1." to "5." where every science paper numbers them "(i)"
# to "(v)", and the paper wins over the scheme on the address — so
# "2026 OL Section A Q1(h)(2)" is a citation this grammar has to read. Before
# it did, the parser stopped at the digit and the card claimed its whole
# LETTER, which reported three printed asks covered by three cards that each
# said they held all three.
# A part marker may be CYRILLIC. The Bulgarian paper letters Question 1's
# five expressions "а) б) в) г) д)" — five Cyrillic letters that look like
# Latin ones and are not — and a Latin-only token class read none of them, so
# every Bulgarian citation naming a part failed to parse and its exclusions
# reported stale forever.
# A part letter is not always a LATIN letter either: Maltese letters the five
# expressions of every Question 1 "a) b) ċ) d) e)", in the Maltese alphabet,
# and a citation names the marker the candidate saw.
# ONE class holds all three alphabets. It was once written twice, the Maltese
# copy after the Cyrillic one, and the second silently replaced the first: the
# parser stopped at "(а)", read "Q1(а)" as the whole of Q1, and a Bulgarian
# card for one expression reported all five covered (2025: one card, five
# asks). The mirror of this class is TAIL in test/markBankCoverage.test.ts,
# which already held the union; the two have to agree.
PART_TOKEN = re.compile(
    r'\s*(?:\(\s*([A-Za-z\u010b\u010a\u0121\u0120\u0127\u0126\u017c\u017b'
    r'\u0430-\u044f\u0410-\u042f]{1,4}|\d{1,2})\s*\)'
    r'|([\u2013\u2014-])|(,|\band\b))')
ROMANS = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x',
          'xi', 'xii']
LETTERS = 'abcdefghijkl'
# The Cyrillic alphabet the Bulgarian paper letters its parts with, in its own
# printed order. Held beside LETTERS rather than folded into it, so a range
# citation ("(а)–(в)") expands over the alphabet it was printed in.
CYRILLIC_LETTERS = 'абвгдежзийклмн'



# French's deferred sittings' reviewed cards, one file per kind, read beside June's (fr_reading.py --deferred, ...).
FRENCH_DEFERRED_FILES = ('deferred-writing.json', 'deferred-reading.json', 'deferred-cloze.json', 'deferred-listening.json')

def shipped_cards(subject):
    """[(id, questionRef)] straight out of the deck files that actually ship.

    Split on the base spread every emitted card opens with. QA metadata and
    the exam-year curriculum spread may occur before `kind`; requiring those
    two properties to be adjacent silently discarded all reviewed additions.
    Read the FIRST id in each chunk, which the emitter always writes
    before the rows. Scanning for every id: also caught the ROW ids ("r-3",
    "g-parent1") and paired each with the next card's citation, which
    invented five hundred phantom orphans in Business alone.
    """
    if subject == 'accounting':
        cards = json.load(open(os.path.join(DECKS, subject, 'authored.json'), encoding='utf-8'))['cards']
        # As factory.ts writes it: a deferred sitting's task says so (" — Deferred sitting").
        return [(c['id'], f"{c['year']} {'HL' if c['level'] == 'higher' else 'OL'} Q{c['taskKey']}"
                 + (' — Deferred sitting' if c.get('sitting') == 'deferred' else '')) for c in cards]
    if subject == 'physical-education':
        # Same manifest as the runtime level modules; old identities are also
        # pinned independently by the generator and preservation regression.
        reviewed_path = os.path.join(DECKS, subject, 'reviewed.json')
        cards = json.load(open(reviewed_path, encoding='utf-8'))['cards']
        return [(card['id'], card['questionRef']) for card in cards]
    if subject in ('english', 'irish', 'art', 'geography', 'politics-and-society'):
        # Paper-specific facts live in a reviewed generated manifest and are
        # converted to runtime cards by factory.ts; the tiny level exports do
        # not contain literal card objects for the ledger to parse.
        path = os.path.join(DECKS, subject, 'authored.json')
        payload = json.load(open(path, encoding='utf-8'))
        cards = payload.get('cards', [])
        declared_count = payload.get('cardCount', payload.get('meta', {}).get('cardCount'))
        if declared_count != len(cards):
            raise AssertionError(f'{subject} authored manifest count is stale')
        shipped = [(card['id'], card['questionRef']) for card in cards]
        if subject == 'english':
            # Reviewed papers published paper by paper by english_publish.py.
            # A bridged legacy paper is served by its published cards only:
            # its legacy ids are kept by those cards or registered aliases.
            manifests = [json.load(open(os.path.join(DECKS, subject, f'published-{level}.json'),
                                        encoding='utf-8')) for level in ('higher', 'ordinary')]
            bridged = {cid for published in manifests for cid in published.get('bridgedLegacyIds', [])}
            shipped = [(cid, ref) for cid, ref in shipped if cid not in bridged]
            for published in manifests:
                if published['cardCount'] != len(published['cards']):
                    raise AssertionError(f"english published {published['level']} manifest count is stale")
                shipped += [(card['id'], card['questionRef']) for card in published['cards']]
        if subject == 'irish':
            # The reviewed paper components ship beside authored.json; the
            # deck is all of them, so the ledger reads all of them.
            for name in irish_manifest_files()[1:]:
                more = json.load(open(os.path.join(DECKS, subject, name), encoding='utf-8'))
                shipped += [(card['id'], card['questionRef']) for card in more['cards']]
        return shipped

    out = []
    # Mathematics ships a Foundation deck, and its ledger counts it.
    for level in ('higher', 'ordinary', 'common') + (('foundation',) if subject == 'maths' else ()):
        path = os.path.join(DECKS, subject, f'{level}.ts')
        if not os.path.exists(path):
            continue
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
        for chunk in re.split(r'^\s*\.\.\.base,', text, flags=re.M)[1:]:
            cid = re.search(r'\bid: "([^"]+)"', chunk)
            ref = re.search(r'questionRef: "([^"]+)"', chunk)
            if cid and ref:
                out.append((cid.group(1), ref.group(1)))
        if subject == 'french':
            # French retains its original literal cards and appends reviewed
            # task data. Count both, in the same order as the runtime deck.
            for name in ('writing.json', 'reading.json', 'cloze.json', 'listening.json'):
                data = json.load(open(os.path.join(DECKS, subject, name), encoding='utf-8'))
                out.extend((card['id'], card['questionRef']) for card in data if card['level'] == level)
            # The deferred sittings' reviewed cards, in their own files (fr_reading.py --deferred, ...).
            for name in FRENCH_DEFERRED_FILES:
                path = os.path.join(DECKS, subject, name)
                if os.path.exists(path):
                    data = json.load(open(path, encoding='utf-8'))
                    out.extend((card['id'], card['questionRef']) for card in data if card['level'] == level)
    if subject in ('applied-maths', 'russian', 'japanese'):
        # Mirror withReviewedCards: preserve literal identities, apply audited
        # corrections, then append newly reviewed tasks. CI imports the actual
        # runtime deck and pins these same identity/ref pairs.
        with open(os.path.join(DECKS, subject, 'reviewed.json'), encoding='utf-8') as fh:
            reviewed = json.load(fh)
        by_id = {card['id']: card for card in reviewed}
        assert len(by_id) == len(reviewed), f'Duplicate {subject} runtime identity'
        originals = {cid for cid, _ in out}
        for cid in originals & by_id.keys():
            assert 'reviewed-card-correction' in by_id[cid]['qa']['gates'], f'Unaudited correction: {cid}'
        if subject == 'japanese':
            aliases = json.load(open(os.path.join(DECKS, subject, 'aliases.json'), encoding='utf-8'))
            for old, target in aliases.items():
                assert old in originals and target in by_id and target not in aliases
                assert old.startswith(target + '-') and old != target, f'Invalid Japanese consolidation: {old}'
            out = [(cid, ref) for cid, ref in out if cid not in aliases]
        out = [(cid, by_id[cid]['questionRef'] if cid in by_id else ref) for cid, ref in out]
        out.extend((card['id'], card['questionRef']) for card in reviewed if card['id'] not in originals)
    if subject == 'religious-education':
        # The band-grid cards (re_lane.py) are data folded in by rubric.ts; a
        # sitting rebuilt into them has left the literal point cards.
        supplement = os.path.join(DECKS, subject, 'rubric-authored.json')
        if os.path.exists(supplement):
            out.extend((card['id'], card['questionRef'])
                       for card in json.load(open(supplement, encoding='utf-8'))['cards'])
    if subject == 'business':
        supplement = os.path.join(DECKS, 'business', 'rubric-authored.json')
        if os.path.exists(supplement):
            reviewed = json.load(open(supplement, encoding='utf-8'))['cards']
            by_id = dict(out)
            by_id.update((card['id'], card['questionRef']) for card in reviewed)
            route_path = os.path.join(DECKS, 'business', 'route-pools.json')
            if os.path.exists(route_path):
                routes = json.loads(subprocess.check_output(['node', os.path.join(
                    ROOT, 'scripts/markbank/authoring/business_routes.mjs')], text=True))
                by_id.update((card['id'], card['questionRef']) for card in routes)
            # The deferred sittings' cards (business/add-<year>-<level>-deferred.py), in their own file.
            deferred = os.path.join(DECKS, 'business', 'deferred-authored.json')
            if os.path.exists(deferred):
                data = json.load(open(deferred, encoding='utf-8'))
                assert not data['pools'], 'Business deferred route pools need expanding here'
                by_id.update((card['id'], card['questionRef']) for card in data['cards'])
            out = list(by_id.items())
    return out


def reconcile_applied(census):
    """Exact task identities: a parent citation must not hide a missing split."""
    expected = {leaf['key'][0]: leaf['label']
                for paper in census['papers'] for leaf in paper['leaves']}
    assert len(expected) == sum(len(p['leaves']) for p in census['papers']), 'Duplicate census identity'
    cards = shipped_cards('applied-maths')
    covered, seen = set(), set()
    orphans = []
    for cid, ref in cards:
        if cid in seen or expected.get(cid) != ref:
            orphans.append({'id': cid, 'ref': ref, 'why': 'duplicate identity or no exact reviewed task/address'})
        else:
            covered.add(cid)
        seen.add(cid)
    papers = []
    for p in census['papers']:
        open_refs = [leaf['label'] for leaf in p['leaves'] if leaf['key'][0] not in covered]
        papers.append({'year': p['year'], 'level': p['level'], 'paper': None,
                       'leaves': len(p['leaves']), 'covered': len(p['leaves']) - len(open_refs),
                       'excluded': 0, 'open': open_refs})
    total = len(expected)
    return {'subject': 'applied-maths', 'mode': census['mode'],
            'cards': len(cards), 'leaves': total, 'covered': len(covered),
            'excluded': 0, 'open': total - len(covered),
            'coveragePct': round(100 * len(covered) / total, 1) if total else 0.0,
            'orphans': orphans, 'unparsed': [], 'staleExclusions': load_exclusions('applied-maths'),
            'papers': papers, 'censusFlags': 0,
            'sourceEditions': len(census['sourceEditions']),
            'sourceTaskLinks': sum(p['tasks'] for p in census['sourceEditions']),
            'nativeSchemes': sum(p['lang'] == p['schemeLang'] for p in census['sourceEditions'])}


def reconcile_manifest(subject, census):
    """Reconcile a language corpus by stable census ids, not science grammar.

    Printed addresses restart under paper-specific texts, modes and choices.
    The bespoke census has already resolved them into one stable id per
    independently selectable response, so exact id + questionRef matching is
    stronger than forcing them through the science Q3(b)(ii) parser.
    """
    expected = {}
    paper_rows = []
    for paper in census['papers']:
        ids = []
        for leaf in paper['leaves']:
            cid = leaf['key'][0]
            expected[cid] = leaf['label']
            ids.append(cid)
        paper_rows.append((paper, ids))

    cards = shipped_cards(subject)
    manifest_path = os.path.join(DECKS, subject, 'authored.json')
    # Music's cards are built by build-deck into its level modules, so it has
    # no reviewed manifest and no withdrawn aliases.
    manifest = (json.load(open(manifest_path, encoding='utf-8'))
                if subject != 'music' else {})
    aliases = manifest.get('withdrawnAliases', manifest.get('aliases', {}))
    if subject == 'english':
        # The same task may be printed under several texts on one paper. Each
        # printed address counts, but only while its canonical card is live.
        path = os.path.join(ROOT, 'scripts', 'markbank', 'authored', 'english-printed-duplicates.json')
        duplicates = json.load(open(path, encoding='utf-8'))['duplicates']
        aliases = {**aliases, **{cid: entry['canonical'] for cid, entry in duplicates.items()}}
    shipped_ids = {cid for cid, _ in cards}
    covered = set()
    orphans = []
    # A deferred Irish card is the June shape (one card per listening extract, per whole reading question, per
    # literature option …), so it covers the printed asks its manifest lists (irish_deferred.py's `covers`), as a
    # June card covers its paper's asks; every ask it names must be one the deferred census reads.
    covers = {}
    if subject == 'irish':
        for name in irish_manifest_files():
            covers.update(json.load(open(os.path.join(DECKS, subject, name), encoding='utf-8')).get('covers', {}))
    if subject == 'music':
        # One card for asks the scheme marks together (the Listening elective's
        # Q2-Q4(b) share one band; Q1 carries no marks): the census says which.
        covers.update(json.load(open(os.path.join(ROOT, 'scripts', 'markbank', 'authored',
                                                  'music-census.json'), encoding='utf-8')).get('covers', {}))
    for cid, ref in cards:
        wanted = expected.get(cid)
        # A deferred Irish card says so twice, as Economics', Engineering's and History's do: its id
        # ("irish-2023-hl-deferred-…") and its citation ("… — Deferred sitting"). The two must agree.
        # English's deferred cards say so the same two ways ("english-2025-hl-deferred-p1-…"), and Art's
        # ("art-2022-hl-deferred-q1-task1").
        if subject in ('irish', 'english', 'art') and \
                bool(re.match(rf'^{subject}-\d{{4}}-(?:hl|ol)-deferred-', cid)) != (' — Deferred sitting' in ref):
            orphans.append({'id': cid, 'ref': ref, 'why': 'deferred id and "— Deferred sitting" citation disagree'})
            continue
        if cid in covers:
            unknown = [leaf for leaf in covers[cid] if leaf not in expected]
            if unknown or not covers[cid]:
                orphans.append({'id': cid, 'ref': ref, 'why': f'covers asks absent from the {subject} paper census: {unknown[:3]}'})
            else:
                covered.update(covers[cid])
            continue
        if wanted is None:
            orphans.append({'id': cid, 'ref': ref,
                            'why': f'card id is absent from the {subject} paper census'})
        elif ref != wanted:
            orphans.append({'id': cid, 'ref': ref,
                            'why': f'census address is "{wanted}"'})
        else:
            covered.add(cid)

    # A reviewed duplicate still represents a printed ask. The runtime keeps
    # one canonical practice identity so the student does not see the same task
    # two or three times, while the alias preserves progress and proves that the
    # other printed address was not silently lost from the paper census.
    for old_id, replacement_id in aliases.items():
        if old_id in expected and replacement_id in shipped_ids:
            covered.add(old_id)

    papers = []
    for paper, ids in paper_rows:
        open_ids = [cid for cid in ids if cid not in covered]
        papers.append({
            'year': paper['year'], 'level': paper['level'],
            'paper': paper['paper'], 'leaves': len(ids),
            'covered': len(ids) - len(open_ids), 'excluded': 0,
            'open': [expected[cid] for cid in open_ids],
        })
    leaves = len(expected)
    result = {
        'subject': subject, 'mode': census['mode'],
        'cards': len(cards), 'leaves': leaves,
        'covered': len(covered), 'excluded': 0,
        'open': leaves - len(covered),
        'coveragePct': round(100 * len(covered) / leaves, 1) if leaves else 0.0,
        'orphans': orphans, 'unparsed': [], 'staleExclusions': [],
        'papers': papers, 'censusFlags': 0,
    }
    if subject == 'english':
        result['unreadPapers'] = [paper for paper in census['papers'] if paper.get('error')]
    return result


def reconcile_geography(census):
    """Reconcile generated route cards to Geography's printed base tasks.

    A finite printed choice can deliberately create several cards, so the
    stable coverage unit is the questionRef before its route label, not the
    expanded card id.
    """
    expected = {}
    excluded = set()
    paper_rows = []
    for paper in census['papers']:
        refs = []
        for leaf in paper['leaves']:
            ref = leaf['label']
            expected[ref] = leaf['key'][0]
            refs.append(ref)
            if leaf.get('status') == 'excluded':
                excluded.add(ref)
        paper_rows.append((paper, refs))

    covered = set()
    orphans = []
    cards = shipped_cards('geography')
    deferred = ' — Deferred sitting'
    for cid, ref in cards:
        base_ref = ref.split(' · ', 1)[0]
        # A deferred route card's reference ends "· <route> — Deferred sitting";
        # its base task is the printed part's reference with that suffix.
        if ref.endswith(deferred) and not base_ref.endswith(deferred):
            base_ref += deferred
        if base_ref not in expected:
            orphans.append({
                'id': cid, 'ref': ref,
                'why': 'base task is absent from the Geography paper census',
            })
        else:
            covered.add(base_ref)

    papers = []
    for paper, refs in paper_rows:
        open_refs = [ref for ref in refs
                     if ref not in covered and ref not in excluded]
        covered_here = sum(ref in covered for ref in refs)
        excluded_here = sum(ref in excluded for ref in refs)
        papers.append({
            'year': paper['year'], 'level': paper['level'],
            'paper': paper['paper'], 'leaves': len(refs),
            'covered': covered_here, 'excluded': excluded_here,
            'open': open_refs,
        })
    leaves = len(expected)
    return {
        'subject': 'geography', 'mode': census['mode'],
        'cards': len(cards), 'leaves': leaves,
        'covered': len(covered), 'excluded': len(excluded),
        'open': leaves - len(covered) - len(excluded),
        'coveragePct': round(
            100 * (len(covered) + len(excluded)) / leaves, 1) if leaves else 0.0,
        'orphans': orphans, 'unparsed': [], 'staleExclusions': [],
        'papers': papers, 'censusFlags': 0,
    }


def _classify(tok):
    """letter or roman? A lone i/v/x is a roman FIRST; the census decides the
    rest at match time (Physics numbers parts (i)..(x) with no letters)."""
    t = tok.lower()
    if len(t) == 1 and t in CYRILLIC_LETTERS:
        return 'letter'
    if len(t) == 1 and t in LETTERS and t not in 'ivx':
        return 'letter'
    if all(c in 'ivx' for c in t):
        return 'roman'
    # A digit sits at the same level of the address as a roman — it is the
    # third token, under the letter — so it is classified there and matched
    # against the census key the paper's own numbering produced.
    if t.isdigit():
        return 'roman'
    return 'letter' if len(t) == 1 else None


def parse_ref(ref):
    """One questionRef -> head fields + every part path it names.

    The grammar tolerates every format the nine subjects print, including the
    Economics habit of suffixing a card's angle after an em dash
    ("Q11(b)(i) — advantage" is still Q11(b)(i)) and compound citations
    ("Q4(ii), (iii)"; "Q6(a)–(e)"), which cover every path they name.
    """
    # The annotation dash never precedes a part token: 'Q9(vii) – (viii)' is
    # a range, 'Q8(b) — coastal defences' an annotation.
    core = re.split(r'\s+[\u2014\u2013-]\s+(?!\()', ref)[0].strip()
    m = HEAD.match(core)
    if not m:
        return None
    d = m.groupdict()
    # Everything after the year and level is optional, so "2021 HL" alone
    # matches. A citation has to name SOMETHING beneath the sitting.
    if not d['q'] and not d['abq'] and not d['section'] and not d['paper'] \
            and not d.get('topic'):
        return None
    q = 'ABQ' if d['abq'] else ((int(d['q']) if d['q'].isdigit() else d['q']) if d['q'] else None)
    if d['alt'] and isinstance(q, int):
        q = -q
    paths, cur_letter, cur_roman, dash = [], None, None, False
    pos = m.end()
    after_separator = False
    while pos < len(core):
        # Some reviewed holistic tasks spell out the question number for
        # every part: Q10(b)(i),Q10(b)(ii),Q10(c)(i),Q10(c)(ii).
        # Reset the part context, but never silently fold a different
        # question (or an alternative route) into this question's coverage.
        repeated = re.match(r'\s*Q(\d{1,2}[A-Z]?)(-alt)?(?=\s*\()', core[pos:])
        if repeated:
            if not after_separator or repeated[1] != d['q'] or repeated[2] != d['alt']:
                return None
            pos += repeated.end()
            cur_letter, cur_roman, dash = None, None, False
            after_separator = False
            continue
        t = PART_TOKEN.match(core, pos)
        if not t:
            break
        pos = t.end()
        tok, is_dash, is_sep = t.group(1), t.group(2), t.group(3)
        if is_dash:
            dash = True
            continue
        if is_sep:
            after_separator = True
            continue
        after_separator = False
        cls = _classify(tok)
        tok = tok.lower()
        if cls == 'letter':
            alphabet = (CYRILLIC_LETTERS if tok in CYRILLIC_LETTERS
                        else LETTERS)
            if dash and cur_letter and cur_roman is None \
                    and cur_letter in alphabet and tok in alphabet:
                lo, hi = sorted((alphabet.index(cur_letter),
                                 alphabet.index(tok)))
                for x in alphabet[lo + 1:hi + 1]:
                    paths.append((x, None))
            else:
                paths.append((tok, None))
            cur_letter, cur_roman, dash = tok, None, False
        elif cls == 'roman':
            if dash and cur_roman in ROMANS and tok in ROMANS:
                # sorted: a descending citation still names both ends
                lo, hi = sorted((ROMANS.index(cur_roman), ROMANS.index(tok)))
                for x in ROMANS[lo + 1:hi + 1]:
                    paths.append((cur_letter, x))
            elif paths and paths[-1] == (cur_letter, None) and cur_letter:
                paths[-1] = (cur_letter, tok)
            else:
                paths.append((cur_letter, tok))
            cur_roman, dash = tok, False
        else:
            break
    if not paths:
        paths = [(None, None)]
    return {
        'year': int(d['year']), 'level': d['level'].lower(),
        'paper': (f"Paper {d['paper']}" if d['paper']
                  else d['field'] or None),
        'section': d['section'] or (re.sub(r'\s+', ' ', d['topic']).strip()
                                    if d.get('topic') else None),
        'q': q, 'paths': paths,
    }


CHOICE_REF = re.compile(r'Q\d+\s*\(([a-l])\)\s*(?:part\s+)?([AB])(?![A-Za-z])(.*)$')


def chemistry_choice(refstr, ref):
    """Chemistry cites an alternative part as "Q11(d)A(i)", "Q4(l) A" or
    "Q11(d) part B(i)-(iii)"; the census keys it under the letter plus the
    alternative, (11, 'dA', 'i'). The general grammar stops at the bare A, so
    the citation read as the whole of Q11(d) -- both alternatives. Re-read
    the paths after the letter with the alternative attached."""
    if not ref:
        return ref
    m = CHOICE_REF.search(re.split(r'\s+[\u2014\u2013-]\s+(?!\()', refstr)[0].strip())
    if not m:
        return ref
    letter = m.group(1) + m.group(2)
    paths, roman, dash, pos, rest = [], None, False, 0, m.group(3)
    while pos < len(rest):
        t = PART_TOKEN.match(rest, pos)
        if not t:
            break
        pos = t.end()
        tok, is_dash, is_sep = t.group(1), t.group(2), t.group(3)
        if is_dash:
            dash = True
            continue
        if is_sep or not tok:
            continue
        tok = tok.lower()
        if tok not in ROMANS:
            break
        if dash and roman in ROMANS:
            lo, hi = sorted((ROMANS.index(roman), ROMANS.index(tok)))
            paths += [(letter, x) for x in ROMANS[lo + 1:hi + 1]]
        else:
            paths.append((letter, tok))
        roman, dash = tok, False
    return dict(ref, paths=paths or [(letter, None)])


def leaf_index(census):
    """{(year, level, paper): [leaf keys]} plus section normalisation."""
    idx = {}
    for p in census['papers']:
        if 'error' in p:
            continue
        idx[(p['year'], p['level'], p.get('paper'))] = \
            [tuple(k) for k in (leaf['key'] for leaf in p['leaves'])]
    return idx


def _paths_with_fallback(ref):
    """Each cited path, plus the letter reading of an ambiguous lone roman.

    "(i)" parses as a roman first; if the census never printed that roman the
    token may be the ninth LETTER (Chemistry's Q4 runs (a)-(l)), so the letter
    reading is tried second — the census decides, not a per-subject table.
    """
    out = [ref['paths']]
    flipped = [( (r, None) if r and not l and len(r) == 1 else (l, r) )
               for l, r in ref['paths']]
    if flipped != ref['paths']:
        out.append(flipped)
    return out


def match_leaves(ref, leaves, sections_mode):
    """The leaf keys this card's citation covers.

    A ref deeper than the census (the card cites (b)(ii), the paper stops at
    (b)) matches its parent: the scheme priced the romans under one letter and
    the census kept the letter whole. A ref SHALLOWER than the census covers
    everything beneath it, because that is what the card holds.
    """
    q = ref['q']
    for paths in _paths_with_fallback(ref):
        covered = []
        for letter, roman in paths:
            for k in leaves:
                if sections_mode:
                    sec, kq, kl, kr = k
                    if ref['section'] and str(sec) != str(ref['section']):
                        continue
                elif len(k) == 4:
                    # A merged-mode paper keyed by section all the same: the
                    # old-syllabus Economics paper restarts Section B at
                    # Question 1 (econ_legacy_census.py), so "Q1" names two
                    # questions and only the section tells them apart. A
                    # citation that names no section matches neither.
                    sec, kq, kl, kr = k
                    if str(sec) != str(ref['section']):
                        continue
                else:
                    kq, kl, kr = k[-3], k[-2], k[-1]
                if kq != q:
                    continue
                if kl is None and kr is None:
                    # The census kept this question whole — a ref of ANY depth
                    # on it lands here: the ask is in the bank, inside the card.
                    covered.append(k)
                elif letter is None and roman is None:
                    covered.append(k)                   # whole-question card
                elif letter is not None and (kl == letter or (
                        # A citation of the whole letter -- "Q11(d)" -- holds
                        # both of Chemistry's alternatives, (d)A and (d)B.
                        roman is None and isinstance(kl, str) and len(kl) == 2
                        and kl[0] == letter and kl[1] in 'AB')):
                    if roman is None or kr == roman or kr is None:
                        covered.append(k)
                elif letter is None and roman is not None:
                    # A letterless roman matches ONLY a letterless key. Letting
                    # it reach (q, ANY letter, roman) fanned one card across
                    # every letter sharing that numeral — ten asks were counted
                    # covered by cards that provably do not contain them, and
                    # the mis-cited card underneath escaped the orphan report.
                    if (kl is None and kr == roman) \
                            or (kl == roman and kr is None):
                        covered.append(k)
        if covered:
            return covered
    # Roman-major questions (Physics) sometimes gain a letter in the CITATION
    # that the paper never prints as a key — the census demoted it as an
    # enumeration. When the question has no lettered keys at all, the roman
    # alone is the address.
    for letter, roman in ref['paths']:
        if letter and roman:
            covered = [k for k in leaves
                       if k[-3] == q and k[-2] is None and k[-1] == roman
                       and not any(o[-3] == q and o[-2] for o in leaves)]
            if covered:
                return covered
    return []


def load_exclusions(subject):
    path = os.path.join(EXCLUSIONS, f'{subject}.json')
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def reviewed_maths_paper_keys():
    """Resolve parallel editions by reviewed booklet identity, never the shared Q number."""
    result = {}
    for path in glob.glob(os.path.join(ROOT, 'scripts', 'markbank', 'mathematics', 'reviews', '*.json')):
        with open(path) as source:
            review = json.load(source)
        if not re.search(r'LP(\d{3})EV', review['paperFileid']):
            continue
        # One naming with the census: a deferred booklet is its own paper.
        label = maths_booklet_label(review)
        for task in review['cards']:
            result[task['id']] = label
    return result


def reconcile_subject(subject, census=None):
    census = census or census_subject(subject)
    if subject == 'accounting':
        import importlib.util
        spec = importlib.util.spec_from_file_location('accounting_coverage', os.path.join(ROOT, 'scripts', 'markbank', 'accounting', 'coverage.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.reconcile_accounting(census)
    if subject == 'applied-maths':
        return reconcile_applied(census)
    if subject == 'geography':
        return reconcile_geography(census)
    if subject in ('english', 'irish', 'art', 'politics-and-society', 'music'):
        return reconcile_manifest(subject, census)
    sections_mode = census['mode'] == 'sections'
    idx = leaf_index(census)
    covered = collections.defaultdict(set)      # paper key -> set(leaf)
    orphans, unparsed = [], []

    cards = shipped_cards(subject)
    # Russian alone has an audited shared summary allocation spanning four
    # original questions. Expand only exact coverage references, never the
    # runtime card count or the independent printed-task denominator.
    joint_refs = {}
    if subject == 'russian':
        from ru_joint_tasks import reviewed_joint_coverage
        joint_refs = reviewed_joint_coverage(cards, idx)
    coverage_refs = [(cid, ref) for cid, refstr in cards
                     for ref in joint_refs.get(cid, [refstr])]
    exact_papers = reviewed_maths_paper_keys() if subject == 'maths' else {}
    exact_japanese_refs = reviewed_japanese_refs() if subject == 'japanese' else {}
    for cid, refstr in coverage_refs:
        # A 2014 Foundation card cites "2014 FL Paper 1 (Project Maths) Q1(a)":
        # the booklet is already pinned by reviewed_maths_paper_keys, so read
        # the address after it whole. A deferred card cites the June form plus
        # " — Deferred sitting" (CARD-STANDARD.md section 4), and its booklet is
        # pinned the same way.
        ref = parse_ref(refstr.replace(' (Project Maths) Q', ' Q')
                        if subject == 'maths' else refstr)
        if subject == 'maths' and bool(re.match(r'^maths-\d{4}-(?:hl|ol|fl)-deferred-', cid)) != (' — Deferred sitting' in refstr):
            # The id and the citation must agree, as every other subject's do.
            unparsed.append({'id': cid, 'ref': refstr})
            continue
        if subject == 'japanese':
            ref = bind_japanese_ref(cid, refstr, ref, exact_japanese_refs)
        if subject == 'chemistry':
            ref = chemistry_choice(refstr, ref)
        if not ref:
            unparsed.append({'id': cid, 'ref': refstr})
            continue
        deferred = None
        if cid in exact_papers:
            ref['paper'] = exact_papers[cid]
        if subject == 'history':
            # A deferred sitting is its own census paper, 'Deferred', and its
            # card says so twice: the id ("hist-2023-hl-deferred-lm-...") and
            # the citation ("... — Deferred sitting"). The two must agree. The
            # same rule as Physics and Home Economics on codex/home-economics-
            # continuation-20261101.
            hist_deferred = bool(re.match(r'^hist-\d{4}-(?:hl|ol)-deferred-', cid))
            # History keeps its paper-name filter below (deferred stays None):
            if hist_deferred != (' — Deferred sitting' in refstr):
                unparsed.append({'id': cid, 'ref': refstr})
                continue
            if hist_deferred:
                ref['paper'] = 'Deferred'
        if subject in ('economics', 'engineering', 'dcg', 'spanish', 'german', 'biology', 'physics', 'home-economics',
                       'business', 'french', 'chemistry', 'agricultural-science', 'construction-studies',
                       'physical-education', 'lcvp'):
            # A deferred sitting is its own census paper, 'Deferred', and its
            # card says so twice: the id ("econ-2022-hl-deferred-...",
            # "eng-2022-hl-deferred-...", "dcg-2022-hl-deferred-...", "bio-2022-hl-deferred-...",
            # "chem-2022-hl-deferred-...", Link Modules' common-level
            # "lcvp-2023-cl-deferred-...") and the
            # citation ("... — Deferred sitting"). The two must agree. The
            # same rule as Physics and Home Economics on codex/home-economics-
            # continuation-20261101.
            deferred = bool(re.match({'economics': r'^econ-\d{4}-(?:hl|ol)-deferred-',
                                      'engineering': r'^eng-\d{4}-(?:hl|ol)-deferred-',
                                      'dcg': r'^dcg-\d{4}-(?:hl|ol)-deferred-',
                                      'spanish': r'^es-\d{4}-(?:hl|ol)-deferred-',
                                      'german': r'^de-\d{4}-(?:hl|ol)-deferred-',
                                      'biology': r'^bio-\d{4}-(?:hl|ol)-deferred-',
                                      'physics': r'^phys-\d{4}-(?:hl|ol)-deferred-',
                                      'home-economics': r'^he-\d{4}-(?:hl|ol)-deferred-',
                                      'business': r'^bus-\d{4}-(?:hl|ol)-deferred-',
                                      'french': r'^fr-\d{4}-(?:hl|ol)-deferred-',
                                      'chemistry': r'^chem-\d{4}-(?:hl|ol)-deferred-',
                                      'agricultural-science': r'^agsci-\d{4}-(?:hl|ol)-deferred-',
                                      'construction-studies': r'^cons-\d{4}-(?:hl|ol)-deferred-',
                                      'physical-education': r'^pe-\d{4}-(?:hl|ol)-deferred-',
                                      'lcvp': r'^lcvp-\d{4}-cl-deferred-'}[subject], cid))
            if deferred != (' — Deferred sitting' in refstr):
                unparsed.append({'id': cid, 'ref': refstr})
                continue
            ref['paper'] = 'Deferred' if deferred else None
        candidates = [k for k in idx
                      if k[0] == ref['year'] and k[1] == ref['level']
                      and ((k[2] == 'Deferred') == deferred if deferred is not None
                           else ref['paper'] is None or k[2] == ref['paper'])]
        hit = False
        for pk in candidates:
            got = match_leaves(ref, idx[pk], sections_mode)
            if got:
                covered[pk].update(got)
                hit = True
        if not hit:
            orphans.append({'id': cid, 'ref': refstr,
                            'why': 'no readable paper census for that year/level'
                            if not candidates else
                            'cites a part the paper does not print'})

    excluded = collections.defaultdict(set)
    stale = []
    for entry in load_exclusions(subject):
        ref = parse_ref(entry.get('ref', ''))
        if subject == 'chemistry':
            ref = chemistry_choice(entry.get('ref', ''), ref)
        landed = False
        if ref:
            for pk in idx:
                if pk[0] == ref['year'] and pk[1] == ref['level'] \
                        and (ref['paper'] is None or pk[2] == ref['paper']):
                    got = [k for k in match_leaves(ref, idx[pk], sections_mode)
                           if k not in covered[pk]]
                    if got:
                        excluded[pk].update(got)
                        landed = True
        if not landed:
            stale.append(entry)

    papers = []
    total = cov = exc = 0
    for pk in sorted(idx, key=lambda k: (k[0], k[1], str(k[2]))):
        leaves = idx[pk]
        open_ = [k for k in leaves
                 if k not in covered[pk] and k not in excluded[pk]]
        total += len(leaves)
        cov += len(leaves) - len(open_) - len(excluded[pk] & set(leaves))
        exc += len(excluded[pk] & set(leaves))
        papers.append({
            'year': pk[0], 'level': pk[1], 'paper': pk[2],
            'leaves': len(leaves),
            'covered': len(leaves) - len(open_) - len(excluded[pk] & set(leaves)),
            'excluded': len(excluded[pk] & set(leaves)),
            'open': [key_label(k) for k in open_],
        })
    return {
        'subject': subject, 'mode': census['mode'],
        'cards': len(cards), 'leaves': total, 'covered': cov,
        'excluded': exc, 'open': total - cov - exc,
        'coveragePct': round(100 * (cov + exc) / total, 1) if total else 0.0,
        'orphans': orphans, 'unparsed': unparsed, 'staleExclusions': stale,
        'papers': papers,
        'censusFlags': sum(len(p.get('flags', [])) for p in census['papers']),
        'unreadPapers': [p for p in census['papers'] if p.get('error')],
        # Sittings the SEC never published (paper_census.NOT_PUBLISHED), only
        # for the subjects that list any: not unread, nothing to card.
        **({'notPublished': census['notPublished']} if census.get('notPublished') else {}),
    }


def report(r, show_open=False):
    unread = r.get('unreadPapers', [])
    incomplete = f' | INCOMPLETE CENSUS: {len(unread)} unread paper(s)' if unread else ''
    print(f"{r['subject']}: {r['covered']}/{r['leaves']} paper asks covered "
          f"({r['coveragePct']}%), {r['excluded']} excluded, {r['open']} OPEN "
          f"| {r['cards']} cards, {len(r['orphans'])} orphan(s), "
          f"{len(r['unparsed'])} unparsed, {r['censusFlags']} census flag(s){incomplete}")
    for paper in unread[:3]:
        print(f"    UNREAD {paper['year']} {paper['level']}: {paper['error']}")
    for paper in r.get('notPublished', []):
        print(f"    NOT PUBLISHED {paper['year']} {paper['level'].upper()}: {paper['evidence']}")
    for o in r['orphans'][:8]:
        print(f"    ORPHAN {o['id']}: \"{o['ref']}\" — {o['why']}")
    for u in r['unparsed'][:4]:
        print(f"    UNPARSED {u['id']}: \"{u['ref']}\"")
    for e in r['staleExclusions'][:4]:
        print(f"    STALE EXCLUSION {e.get('ref')!r}")
    if show_open:
        for p in r['papers']:
            if p['open']:
                tag = f"{p['year']} {p['level'].upper()}" + \
                      (f" {p['paper']}" if p['paper'] else '')
                print(f"    {tag}: open {', '.join(p['open'])}")


BASELINE = os.path.join(ROOT, 'scripts', 'markbank', 'coverage-baseline.json')


def baseline_check(results):
    """Coverage is a ratchet: it may only move up, and only deliberately.

    The committed baseline records covered/leaves/cards per subject. A deck
    change that drops coverage — a card deleted, a citation broken, a build
    gate silently eating cards — fails here until someone regenerates the
    baseline WITH the drop in front of them. The paired test in
    test/markBankCoverage.test.ts pins deck card counts to this file, so the
    baseline cannot simply go stale: any deck change forces a regeneration,
    and regeneration runs this ledger.
    """
    if not os.path.exists(BASELINE):
        return [f'no baseline at {BASELINE} — run with --baseline write']
    base = json.load(open(BASELINE, encoding='utf-8'))
    problems = []
    for r in results:
        b = base.get(r['subject'])
        if not b:
            problems.append(f"{r['subject']}: not in baseline")
            continue
        if r['covered'] < b['covered']:
            problems.append(f"{r['subject']}: covered fell {b['covered']} -> "
                            f"{r['covered']} — a paper ask lost its card")
        if len(r['orphans']) > b['orphans']:
            problems.append(f"{r['subject']}: orphans grew {b['orphans']} -> "
                            f"{len(r['orphans'])} — a citation broke")
        if r['leaves'] < b['leaves'] - 2:
            problems.append(f"{r['subject']}: the DENOMINATOR shrank "
                            f"{b['leaves']} -> {r['leaves']} — a paper went "
                            f"missing or the reader lost content")
        if r['excluded'] > b.get('excluded', 0):
            problems.append(f"{r['subject']}: exclusions grew "
                            f"{b.get('excluded', 0)} -> {r['excluded']} — "
                            f"open asks may not be laundered; re-read the "
                            f"evidence before accepting")
    return problems


def content_hash(subject):
    """A digest of the deck FILES, whole. The refs hash pins addresses; this
    pins everything else — a card's questionText, rows, or figure binding
    gutted in place trips nothing address-shaped, and the review demonstrated
    exactly that edit passing every mechanism."""
    import hashlib
    h = hashlib.sha256()
    for level in ('higher', 'ordinary', 'common') + (('foundation',) if subject == 'maths' else ()):
        path = os.path.join(DECKS, subject, f'{level}.ts')
        if os.path.exists(path):
            h.update(open(path, 'rb').read())
    if subject in ('english', 'irish', 'art', 'geography', 'politics-and-society', 'accounting'):
        # These corpora are data-driven, so the manifest and factory can
        # materially change a runtime card even when the tiny exports do not.
        names = ['factory.ts', 'authored.json']
        if subject == 'english':
            names += ['published-higher.json', 'published-ordinary.json']
        if subject == 'geography':
            # The claimable rows a student sees are cut from the lines at load.
            names += ['allocation.ts']
        if subject in ('art', 'politics-and-society'):
            # The rows and parts a student places marks on are cut from the printed table at load.
            names += ['answers.ts']
        if subject == 'politics-and-society':
            # Scheme lines the lifted block lost are restored from the PDF at load.
            names += ['corrections.ts', 'corrections.json', 'ownQuestions.ts', 'ownQuestions.json']
        if subject == 'irish':
            # Every manifest factory.ts imports, so a card gutted inside a
            # reviewed component file trips the pin too; listening/reading
            # answers and literature tariffs are cut into rows at load.
            names += [*irish_manifest_files()[1:], 'answers.ts', 'tariffs.ts']
        if subject == 'accounting':
            # The priced lines a student claims are lifted from the scheme PDF (acc_rows.py).
            names += ['rows.json']
        for name in names:
            h.update(open(os.path.join(DECKS, subject, name), 'rb').read())
    if subject in ('physical-education', 'applied-maths', 'russian', 'japanese'):
        # PE's bands and rows are cut from the reviewed guidance at load (answers.ts).
        for name in (('factory.ts', 'reviewed.json', 'answers.ts') if subject == 'physical-education' else ('reviewed.ts', 'reviewed.json')):
            h.update(open(os.path.join(DECKS, subject, name), 'rb').read())
    if subject == 'religious-education' and os.path.exists(os.path.join(DECKS, subject, 'rubric-authored.json')):
        for name in ('rubric-authored.json', 'rubric.ts'):
            h.update(open(os.path.join(DECKS, subject, name), 'rb').read())
    if subject == 'japanese':
        h.update(open(os.path.join(DECKS, subject, 'aliases.json'), 'rb').read())
    if subject == 'business':
        # Reviewed rubric cards and printed routes are data, not literal cards.
        for name in ('rubric-authored.json', 'route-pools.json', 'routes.mjs', 'rubric.ts'):
            h.update(open(os.path.join(DECKS, subject, name), 'rb').read())
        if os.path.exists(os.path.join(DECKS, subject, 'deferred-authored.json')):
            h.update(open(os.path.join(DECKS, subject, 'deferred-authored.json'), 'rb').read())
        if os.path.exists(os.path.join(DECKS, subject, 'image-answers.json')):
            h.update(open(os.path.join(DECKS, subject, 'image-answers.json'), 'rb').read())
    if subject == 'french':
        # answers.ts cuts the lifted answer lines into rows at load.
        for name in ('writing.ts', 'writing.json', 'reading.ts', 'reading.json', 'cloze.ts', 'cloze.json', 'listening.ts', 'listening.json', 'answers.ts'):
            h.update(open(os.path.join(DECKS, subject, name), 'rb').read())
        for name in FRENCH_DEFERRED_FILES:
            if os.path.exists(os.path.join(DECKS, subject, name)):
                h.update(open(os.path.join(DECKS, subject, name), 'rb').read())
    return h.hexdigest()[:16]


def papers_inventory(subject):
    """What the denominator was measured against. The paper PDFs are local-
    only (gitignored), so a deleted or swapped paper would silently shrink
    the census — this pins their names and sizes."""
    import hashlib
    if subject in ('lca-hair-and-beauty', 'lca-childcare-community-care'):
        from lca_census import reviewed_sittings
        rows = [f"{p['year']}:{p['fileid']}:{p['paperSha256']}:{p['schemeSha256']}"
                for p in reviewed_sittings(subject)]
        return {'count': len(rows), 'hash': hashlib.sha256('\n'.join(rows).encode()).hexdigest()[:16]}
    if subject == 'english':
        path = os.path.join(ROOT, 'scripts', 'markbank', 'authored', 'english-paper-inventory.json')
        papers = json.load(open(path, encoding='utf-8'))['papers']
        rows = sorted(f"{paper['id']}:{paper['questionPaper']['sha256']}" for paper in papers)
        return {'count': len(rows), 'hash': hashlib.sha256('\n'.join(rows).encode()).hexdigest()[:16]}
    if subject == 'accounting':
        folder = os.path.join(ROOT, 'scripts', 'markbank', 'accounting')
        rows = []
        for kind in ('reviewed', 'correspondence'):
            for name in sorted(os.listdir(os.path.join(folder, kind))):
                if name.endswith('.json'):
                    r = json.load(open(os.path.join(folder, kind, name), encoding='utf-8'))
                    rows.append(f"{r['year']}:{r['fileid']}:{r['paperSha256']}:{r['schemeSha256']}")
        return {'count': len(rows), 'hash': hashlib.sha256('\n'.join(sorted(rows)).encode()).hexdigest()[:16]}
    if subject == 'applied-maths':
        from applied_census import census_applied_maths
        editions = census_applied_maths()['sourceEditions']
        rows = sorted(f"{p['year']}:{p['level']}:{p['lang']}:{p['paperSha256']}:{p['schemeSha256']}" for p in editions)
        return {'count': len(rows), 'hash': hashlib.sha256('\n'.join(rows).encode()).hexdigest()[:16]}
    root = os.path.join(ROOT, 'examiner-reports', 'politics-society' if subject == 'politics-and-society' else subject, 'papers')
    rows = sorted(f'{f}:{os.path.getsize(os.path.join(root, f))}'
                  for f in os.listdir(root) if f.endswith('.pdf'))
    return {'count': len(rows),
            'hash': hashlib.sha256('\n'.join(rows).encode()).hexdigest()[:16]}


def refs_hash(subject):
    """A digest of every citation in the shipped deck, in order.

    The card COUNT alone leaves a hole: re-citing a card — same deck size,
    different address — would change coverage without tripping the count pin,
    and nothing would force a re-measure. The hash moves when any citation
    does."""
    import hashlib
    cards = shipped_cards(subject)
    # Data-driven language decks may order their runtime cards independently
    # from the manifest. Coverage identity is the stable id/ref pair.
    if subject in ('english', 'irish', 'art', 'geography', 'politics-and-society', 'physical-education', 'applied-maths', 'accounting', 'business', 'religious-education', 'russian', 'japanese'):
        cards = sorted(cards)
    text = '\n'.join(f'{cid}\t{ref}' for cid, ref in cards)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def baseline_write(results):
    # A subject-only remeasurement must not erase every other subject's
    # ledger entry. Preserve the existing baseline and replace only targets.
    data = {}
    if os.path.exists(BASELINE):
        data = json.load(open(BASELINE, encoding='utf-8'))
    for r in results:
        data[r['subject']] = {
            'leaves': r['leaves'], 'covered': r['covered'], 'open': r['open'],
            'orphans': len(r['orphans']), 'cards': r['cards'],
            'coveragePct': r['coveragePct'], 'refsHash': refs_hash(r['subject']),
            'contentHash': content_hash(r['subject']),
            'excluded': r['excluded'], 'papers': papers_inventory(r['subject']),
        }
        if r['subject'] == 'applied-maths':
            data[r['subject']].update({k: r[k] for k in ('sourceEditions', 'sourceTaskLinks', 'nativeSchemes')})
    with open(BASELINE, 'w', encoding='utf-8') as fh:
        # Two spaces, which is how the committed baseline is formatted. At
        # indent=1 a one-subject re-measure rewrote all 272 lines of the
        # file and buried the entry that actually moved.
        # Two spaces, which is how the committed file is written: writing one
        # reformatted all 270 lines of it and buried the subject that had
        # actually been re-measured in a whole-file diff.
        json.dump(data, fh, indent=2, sort_keys=True)
        fh.write('\n')
    print(f'baseline written: {BASELINE}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('subject', nargs='?')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--json')
    ap.add_argument('--open', action='store_true',
                    help='list every open ask, paper by paper')
    ap.add_argument('--baseline', choices=['write', 'check'],
                    help='write or enforce the coverage ratchet')
    ap.add_argument('--accept-regression', action='store_true',
                    help='record a baseline even though coverage fell')
    args = ap.parse_args()
    # A Junior Cycle subject joins --all once it ships a deck, the point at
    # which the coverage ratchet (test/markBankCoverage.test.ts) requires its
    # baseline entry; until then --all reads only what it read before.
    targets = (sorted(SUBJECTS) + sorted(s for s in JUNIOR_SUBJECTS if os.path.isdir(os.path.join(DECKS, s)))
               if args.all else [args.subject])
    if not targets or targets == [None]:
        ap.error('name a subject or pass --all')
    results = []
    problems = 0
    for s in targets:
        r = reconcile_subject(s)
        report(r, show_open=args.open)
        results.append(r)
        problems += r['open'] + len(r['orphans']) + len(r['unparsed']) \
            + len(r['staleExclusions'])
        if r['subject'] == 'english':
            problems += len(r['unreadPapers'])
    if args.json:
        with open(args.json, 'w', encoding='utf-8') as fh:
            json.dump(results if args.all else results[0], fh,
                      ensure_ascii=False, indent=1)
        print(f'wrote {args.json}')
    if args.baseline == 'write':
        if any(r['subject'] == 'english' and r['unreadPapers'] for r in results):
            raise SystemExit('REFUSED: English baseline requires every inventoried paper to be read')
        if any(r['subject'] == 'applied-maths' for r in results) and any(
                r['subject'] == 'applied-maths' and (r['open'] or r['orphans'] or r['staleExclusions']) for r in results):
            raise SystemExit('REFUSED: Applied Mathematics baseline requires zero open tasks, orphans and exclusions')
        # Writing is not a bypass: a write that would record a regression
        # against the PREVIOUS baseline refuses, so the ratchet cannot be
        # reset by the same command that maintains it.
        prior = baseline_check(results)
        # A subject not yet IN the baseline is a first recording, not a
        # regression — same standing as a missing baseline file. Only drops
        # against a previously recorded entry may refuse the write.
        real = [b for b in prior
                if 'no baseline' not in b and 'not in baseline' not in b]
        if real and not args.accept_regression:
            for b in real:
                print(f'REFUSED: {b}')
            print('re-run with --accept-regression to record this anyway')
            sys.exit(2)
        baseline_write(results)
    elif args.baseline == 'check':
        bad = baseline_check(results)
        for b in bad:
            print(f'RATCHET: {b}')
        problems += len(bad)
    sys.exit(min(problems, 120))


if __name__ == '__main__':
    main()
