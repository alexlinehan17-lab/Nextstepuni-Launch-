"""Record the personal deferred-card filing review; write proposals in OUT only."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent
SOURCE = HERE / 'review-cards-current.json'
cards = json.loads(SOURCE.read_text())
prefix = 'pc-2022-hl-deferred-'
by_id = {c['id']: c for c in cards}
groups = {
    'p-speed-displacement-velocity': 'q1-a',
    'p-gravitation': 'q1-b',
    'p-work-energy-power': 'q1-c q2-ii q2-vi',
    'p-heat': 'q1-d q1-e q4-a q4-a-2 q4-a-3 q4-b q4-c q4-c-2 q4-c-3 q4-d',
    'p-reflection-and-mirrors': 'q1-f q1-g',
    'p-light-waves-and-particles': 'q1-h q1-i q1-j q1-k q1-p q6-a-i q6-a-ii q6-a-iii q6-a',
    'p-conductors-insulators-and-electric-fields': 'q1-l q6-b-3',
    'p-current-electricity': 'q1-m q5-a q5-a-2 q5-a-3 q5-b q5-b-2 q5-b-3 q5-b-4 q5-c',
    'p-electromagnetic-induction-ac-dc-transformers': 'q1-n q1-o',
    'p-radioactivity': 'q1-q q1-r q6-d q6-d-i q6-d-ii q6-d-iii q6-d-2 q6-d-3',
    'p-force-mass-momentum': 'q2-i q2 q2-2 q2-3 q2-iii q6-c q6-c-2 q6-c-i q6-c-ii q6-c-3',
    'p-acceleration': 'q2-iv q2-v',
    'p-refraction-and-lenses': 'q3-i q3-ii q3-iii q3-iv q3-v q3-vi q3-vii',
    'p-capacitor-and-capacitance': 'q6-b q6-b-2 q6-b-4',
    'c-atomic-theory': 'q7-a q7-b q7-c q7-d q8-a-i q8-a-ii q8-a-iii q8-a-iv q8-a q8-a-2 q8-a-3 q8-b q8-b-i q8-b-ii q8-b-iii',
    'c-the-elements': 'q7-e q9-a-2',
    'c-bonding-and-molecular-theory': 'q7-f q7-g q12-a q12-a-2 q12-a-3 q12-a-4 q12-b',
    'c-chemical-equations': 'q7-h q7-i q7-m q7-n q12-c-i q12-c-ii q12-c-iii q12-c-iv',
    'c-acids-and-bases': 'q7-j q7-k q7-l q10-a q10-a-2 q10-a-3 q10-b q10-b-i q10-b-ii q10-c-i q10-c-ii q10-c-iii q10-c-iv',
    'c-thermochemistry': 'q7-o q12-d q12-d-2 q12-d-3',
    'c-organic-chemistry': 'q7-p q7-q q7-r q11-a-i q11-a-ii q11-a q11-b q11-b-2 q11-b-3 q11-b-4 q11-c q11-c-2 q11-d-i q11-d-ii',
    'c-oxidation-and-reduction': 'q9-a q9-a-iv',
    'c-electrochemistry-and-the-activity-series': 'q9-a-3 q9-a-4 q9-a-i q9-a-ii q9-a-iii q9-b q9-b-i q9-b-ii q9-b-iii q9-b-iv',
}
notes = {
    'q1-a': 'The ask distinguishes speed from velocity, rather than asking general vector examples.',
    'q1-d': 'Gas-particle kinetic assumptions belong to heat, not conservation of momentum.',
    'q1-h': 'Sound wave nature uses the existing combined-subject waves heading; no sound heading exists.',
    'q1-l': 'The conductor is electrically charged; the word conductor does not mean heat conduction here.',
    'q2-iii': 'Weight and resultant force are Newtonian force calculations, not a vector/scalar definition.',
    'q2-v': 'The elapsed-time calculation uses uniform acceleration from rest.',
    'q5-a-2': 'Ohm law belongs to current electricity despite the old potential-difference topic crosswalk.',
    'q5-a-3': 'The metallic-conductor experiment verifies current-voltage proportionality.',
    'q6-b-3': 'The own ask is the electric-field pattern; the capacitor is its physical setting.',
    'q6-c-i': 'Velocity is found from the supplied momentum; retain the momentum heading.',
    'q7-e': 'Identifies a group of metallic elements with valency two.',
    'q7-g': 'Electronegativity is defined through attraction for shared bonding electrons.',
    'q7-h': 'The mole definition belongs with quantitative chemical equations in the existing heading set.',
    'q7-p': 'The distinguishing aldehyde/ketone test is organic chemistry.',
    'q9-a-2': 'The own ask is properties of transition elements.',
    'q9-a-ii': 'Sanding prepares metals for the activity-series displacement experiment.',
    'q9-a-iii': 'The balanced equation describes the activity-series displacement experiment.',
    'q9-a-iv': 'The own ask identifies the oxidised substance, so use oxidation and reduction.',
    'q10-c-iii': 'The neutralisation equation belongs with this acid-base titration.',
    'q11-d-i': 'Oxidation reagents and colour changes are for an organic alcohol conversion.',
    'q11-d-ii': 'Names and draws the organic oxidation product.',
    'q12-b': 'The published first-three-at-six/next-four-at-one tariff requires one linked card. Its compound classification, ionic crystal structure and molecular polarity sit together under bonding; no artificial split or new tariff.',
    'q12-d-2': 'The own ask is a heat-of-combustion calculation from formation enthalpies.',
}
decisions = {}
for heading, ids in groups.items():
    for short in ids.split():
        cid = prefix + short
        assert cid in by_id and cid not in decisions, cid
        c = by_id[cid]
        decisions[cid] = [heading, notes.get(short, 'Read the complete own question, retained context and published rows; the assessed skill belongs to ' + heading + '.')]
assert set(decisions) == set(by_id), sorted(set(by_id) - set(decisions))

# These are curriculum-node corrections, independent of Atlas filing.
repairs = {
    'q1-d': '1-3', 'q1-l': '6-2', 'q2-iii': '0-2', 'q2-v': '0-0',
    'q5-a-2': '6-11', 'q5-a-3': '6-11', 'q5-b-3': '6-15', 'q5-c': '6-11',
    'q6-a': '5-9', 'q6-b-3': '6-5', 'q7-f': '8-1', 'q7-g': '8-1',
    'q7-p': '8-4', 'q9-a-ii': '8-3', 'q9-a-iii': '8-3',
    'q11-d-i': '8-4', 'q11-d-ii': '8-4', 'q12-a-3': '8-1', 'q12-a-4': '8-1',
}
topics = {
    prefix + short: {'from': by_id[prefix + short]['topicId'],
                     'to': 'physics-and-chemistry-' + node,
                     'question': by_id[prefix + short]['questionText']}
    for short, node in repairs.items()
}
assert all(v['from'] != v['to'] for v in topics.values())
(HERE / 'explicit-filing-decisions.json').write_text(json.dumps(decisions, ensure_ascii=False, indent=2) + '\n')
(HERE / 'topic-repair-proposals.json').write_text(json.dumps(topics, ensure_ascii=False, indent=2) + '\n')
receipt = {'status': 'Personal first filing review complete; production not changed',
           'cards': len(cards), 'topicRepairsProposed': len(topics),
           'sourceSha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
           'questionRowsAndMarksChanged': False,
           'pending': ['Compare proposed headings with canonical filing output',
                       'Lift topic repairs into deferred source ledger and verify exact expected generation',
                       'Actual app acceptance after ordinary deferred generation',
                       'Alex decision on linked indicator card remains pending and unapplied']}
(HERE / 'filing-review-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
