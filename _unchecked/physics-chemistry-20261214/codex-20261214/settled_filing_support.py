"""Bounded subject-reader extension; does not itself write a release file."""
import ast

ANCHOR = '\ndef write_filing():\n'
CHECK = """    settled = FILING_SETTLED
    card_ids = {c['id'] for c in cards}
    for cid, (headings, how, reason) in settled.items():
        if cid not in card_ids or cid not in shipped:
            raise ValueError(f'Independent filing has no shipped card: {cid}')
        if (how not in ('r2', 'r3') or not 1 <= len(headings) <= 2
                or len(set(headings)) != len(headings)
                or any(H + heading not in topics for heading in headings)
                or not isinstance(reason, str) or not 1 <= len(reason.split()) <= 12):
            raise ValueError(f'Invalid independent filing: {cid}')
"""
OVERRIDE = """        if c['id'] in settled:
            headings, how, _reason = settled[c['id']]
            asks[c['id']] = [[H + heading for heading in headings], how]
            continue
"""


def extend_reader(source, decisions):
    """Retain prior independent decisions; add only validated delivered choices."""
    tree = ast.parse(source)
    assignment = next((node for node in tree.body if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'FILING_SETTLED' for t in node.targets)), None)
    existing = ast.literal_eval(assignment.value) if assignment else {}
    for cid, value in decisions.items():
        row = (tuple(value['headings']), value['how'], value['reason'])
        if cid in existing:
            assert existing[cid] == row, (cid, 'Previously settled choice changed')
        existing[cid] = row
    block = ('# Independently settled own-ask readings under CARD-STANDARD section 9.\n'
             '# r2: matching independent readings; r3: an eligible third reader settled a difference.\n'
             'FILING_SETTLED = {\n' + ''.join('    ' + repr(cid) + ': ' + repr(existing[cid]) + ',\n'
                                             for cid in sorted(existing)) + '}\n')
    if assignment:
        lines = source.splitlines(keepends=True)
        # Preserve the explanatory comments already above the assignment.
        declaration = block[block.index('FILING_SETTLED = '):]
        source = ''.join(lines[:assignment.lineno - 1]) + declaration + ''.join(lines[assignment.end_lineno:])
    else:
        assert source.count(ANCHOR) == 1
        source = source.replace(ANCHOR, '\n' + block + '\n' + ANCHOR)
        anchor = "    asks = {}\n    for c in sorted((c for c in cards if c['id'] in shipped), key=lambda c: c['id']):\n"
        assert source.count(anchor) == 1
        source = source.replace(anchor, CHECK + anchor)
        anchor = "        node = c['topicId']\n        if c['id'] in FILING_READ:\n"
        assert source.count(anchor) == 1
        source = source.replace(anchor, "        node = c['topicId']\n" + OVERRIDE + "        if c['id'] in FILING_READ:\n")
        source = source.replace('from the shipped deck: one heading per ask.',
                                'from the shipped deck: headings for each own ask.')
    assert CHECK in source and OVERRIDE in source
    compile(source, 'pc_all.py', 'exec')
    return source
