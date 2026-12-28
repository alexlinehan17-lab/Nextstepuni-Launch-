"""Printed choice boundaries on the Agricultural Science review cards."""


def subset(label, start, end, cap=1):
    return {'label': label, 'options': list(range(start, end)), 'claimMax': cap}


def pairs(row, labels, limit, columns=False):
    """Two cells per comparison. The first correct field still earns the first price."""
    group = row['group']
    answers = group['options']
    count = len(labels)
    assert len(answers) == count * 2 and group['claimMax'] == limit * 2
    if columns:
        # The earlier transcription read down each column. Place each name
        # beside its own description, as on the scheme's printed line.
        group['options'] = [cell for pair in zip(answers[:count], answers[count:]) for cell in pair]
        row['verbatim'] = ' / '.join(group['options'])
    group['subsets'] = [subset(label, i * 2, i * 2 + 2, 2) for i, label in enumerate(labels)]
    group['subsetLimit'] = limit


def apply_allocations(cards):
    by_id = {card['id']: card for card in cards}

    def row(key):
        return by_id['agsci-' + key]['rows'][0]

    # 2011 Higher p.11, three comparisons, both members of each.
    pairs(row('2011-hl-q8c'), [
        '(i) Essential and non-essential amino acids', '(ii) Annual and biennial plants',
        '(iii) Drainage and irrigation', '(iv) Eelworms and wireworms',
    ], 3)

    # 2014 Higher p.6 awards 2m + 2m for one way explained. The list
    # illustrates what can be explained, it is not two separate picks.
    way = row('2014-hl-q2aiii')
    del way['group']
    way.update(kind='criterion', permittedMarks=[0, 2, 4])

    # 2023 Higher pp.16, 20. The three wrapped names end below their descriptions.
    actions = row('2023-hl-q7b')
    assert actions['group']['options'][1:4] == ['ASSAP (water)', 'Increasing EBI', 'Improving soil']
    actions['group']['options'][1:4] = ['ASSAP (water) assessment', 'Increasing EBI of the herd', 'Improving soil health']
    pairs(actions, [f'Action {i} · Description' for i in range(1, 9)], 2, columns=True)
    actions['contextNote'] = (actions['contextNote'].split(' The first eight options')[0]
                              + ' Count a description only for an action you gave. '
                              + 'The worked example (protected urea) does not score.')
    factors = row('2023-hl-q13ai')
    pairs(factors, [f'Factor {i} · Description' for i in range(1, 6)], 2, columns=True)
    factors['contextNote'] = (factors['contextNote'].split(' The first five options')[0]
                              + ' Count a description only for a factor you named.')

    # 2025 Ordinary. Temperature and precipitation each have one impact.
    # On the breed question an overprinted instruction is not an extra rule.
    crops = by_id['agsci-2025-ol-q14a-ii']
    for variant in crops['answerVariants']:
        start = {'potatoes': 2, 'barley': 2, 'kale': 3}[variant['id']]
        group = variant['rows'][1]['group']
        assert len(group['options']) == 5
        group['subsets'] = [subset('Temperature', 0, start), subset('Precipitation', start, 5)]
    crops['rows'] = crops['answerVariants'][0]['rows']
    livestock = by_id['agsci-2025-ol-q17d']
    for variant in livestock['answerVariants']:
        for breed in variant['rows'][::2]:
            breed['contextNote'] = breed['contextNote'].replace('. Named breed must be linked to the choice;', ';')
    livestock['rows'] = livestock['answerVariants'][0]['rows']

    # 2026 Higher pp.12, 21, 23, 26. A single named answer needs no separate
    # limit. Cap only the alternatives for the other field.
    pairs(row('2026-hl-q2ai'), [f'Plant structure {i} · Role' for i in range(1, 7)], 2)
    row('2026-hl-q13bi')['group']['subsets'] = [subset('Importance for Soil Structure', 1, 6)]
    row('2026-hl-q14bii')['group']['subsets'] = [subset('Reason', 1, 4)]
    row('2026-hl-q16ai')['group']['subsets'] = [subset('Stages of grass growth', 0, 4, 3)]

    # 2026 Ordinary p.21, one benefit per type of housing.
    row('2026-ol-q16biii')['group']['subsets'] = [subset('Straw bedding', 0, 3), subset('Slats', 3, 7)]

    # Keep the full-credit diagram requirements on the claim line, followed
    # by the printed partial price. The whole-task allocations stay intact.
    for key in ('2013-ol-q13di', '2015-ol-q12ai'):
        diagram = row(key)
        price, full, partial = diagram['contextNote'].split(' [')
        assert diagram['verbatim'] == 'Diagram' and full.endswith(']') and partial.endswith(']')
        diagram.update(verbatim='[' + full, contextNote=price + ' [' + partial)
