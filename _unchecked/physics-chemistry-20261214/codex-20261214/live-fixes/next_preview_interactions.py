"""Visible controls for the twelve reviewed route/deduction/matching cases.

Produces existing-probe actions and read-only DOM assertions. All numeric
expectations come from the source-reviewed compiled cards, with known identity
and exact published tariff guards. No internal app state is changed directly.
"""
import json
from pathlib import Path

def total_step(earned, total):
    wanted = f'You claimed {earned} of {total} marks'
    return 'eval=(()=>{const wanted='+json.dumps(wanted)+";const guidance=document.querySelector('#mark-bank-grade-guidance');if(!guidance||!guidance.getBoundingClientRect().height||!guidance.innerText.includes(wanted))throw Error('Wrong grade guidance '+guidance?.innerText);return {verifiedTotal:wanted};})()"

def initial_step():
    return "eval=(()=>{const p=document.querySelector('#mark-bank-grade-guidance');if(!p||!p.getBoundingClientRect().height||!/(No marks|No points|Nothing) selected yet\\./.test(p.innerText))throw Error('Expected unassessed initial guidance');return {initialGuidance:p.innerText};})()"

def award(row, mark):
    return 'aria='+f"Award {mark} marks for {row['verbatim']}"

def selected_step(row, mark, disabled=None):
    label = f"Award {mark} marks for {row['verbatim']}"
    code = 'eval=(()=>{const label='+json.dumps(label)+";const b=[...document.querySelectorAll('button.mb-mark-btn')].find(x=>x.getAttribute('aria-label')===label);if(!b)throw Error('Missing award '+label);"
    if disabled is None:
        code += "if(b.getAttribute('aria-pressed')!=='true')throw Error('Award not selected');"
    else:
        code += 'if(b.disabled!=='+json.dumps(disabled)+")throw Error('Wrong route lock');"
    return code+"return {label,selected:b.getAttribute('aria-pressed'),disabled:b.disabled};})()"

def complex_steps(cid, card, stem):
    total, rows = card['totalMarks'], card['rows']
    steps, images = [initial_step()], []

    def click(action, score):
        steps.extend([action, 'sleep=200', total_step(score, total)])

    def shot(name):
        path = Path(str(stem)+'-'+name+'.png')
        images.append(path)
        steps.append('whole='+str(path))

    if cid == 'pc-2025-ol-q12-b-i':
        assert total == 21 and len(rows) == 1
        group = rows[0]['group']
        assert group['perOptionSteps'] == [6, 5, 2, 2, 2, 2, 2] and len(group['options']) == 7
        options = group['options']
        steps.append('eval=(()=>{const wanted='+json.dumps(options)+";const got=[...document.querySelectorAll('button.mb-anyn-option .mb-claim-text')].map(b=>b.innerText.trim());if(JSON.stringify(got)!==JSON.stringify(wanted))throw Error('Incomplete matching descriptions '+JSON.stringify(got));return {completeOptions:got};})()")
        earned = 0
        for i, marks in enumerate(group['perOptionSteps']):
            earned += marks
            click(f'sel=button.mb-anyn-option:nth-of-type({i+1})', earned)
            if i in (0, 1, 6):
                shot(f'matched-{i+1}')
        for i in reversed(range(7)):
            earned -= group['perOptionSteps'][i]
            click(f'sel=button.mb-anyn-option:nth-of-type({i+1})', earned)
        return steps, images

    if cid == 'pc-2026-ol-q3-a-ii':
        assert total == 9 and rows[2]['permittedMarks'] == [0, 2, 3]
        click(award(rows[2], 0), 0)
        click('sel=button.mb-pt:not([data-claimed="true"])', 3)
        click('sel=button.mb-pt:not([data-claimed="true"])', 6)
        for mark in [0, 2, 3]:
            click(award(rows[2], mark), 6+mark)
            steps.append(selected_step(rows[2], mark))
            if mark:
                shot('label-c-'+str(mark))
        click(award(rows[2], 0), 6)
        click('sel=button.mb-pt[data-claimed="true"]', 3)
        click('sel=button.mb-pt[data-claimed="true"]', 0)
        return steps, images

    routes = list(dict.fromkeys(r['route'] for r in rows))
    assert len(routes) in (2, 3)
    alternative = rows[-1]
    assert alternative['permittedMarks'] == [0, alternative['marks']]
    assert sum(r['route'] == alternative['route'] for r in rows) == 1
    partial = alternative['marks']
    click(award(alternative, 0), 0)
    click(award(alternative, partial), partial)
    steps.append(selected_step(alternative, partial))
    shot('alternative-'+str(partial))
    # Multirow route buttons clear the other route through the real UI. A
    # single menu route has no Select-all button, so clear the partial first.
    for ordinal, route in enumerate(routes[:-1], 1):
        normal = [r for r in rows if r['route'] == route]
        if len(normal) > 1:
            assert all(r['kind'] == 'point' for r in normal)
            assert sum(r['marks'] for r in normal) == total
            click('aria=Select all in Route '+str(ordinal), total)
            steps.append(selected_step(alternative, partial, disabled=True))
            shot('full-route-'+str(ordinal))
            earned = total
            for row in normal:
                earned -= row['marks']
                if earned:
                    click('sel=button.mb-pt[data-claimed="true"]', earned)
                else:
                    # Select-all cleared this alternative to unassessed. Once
                    # ordinary credit is cleared, deliberately assess zero.
                    steps.extend(['sel=button.mb-pt[data-claimed="true"]', 'sleep=200'])
                    click(award(alternative, 0), 0)
        else:
            assert len(normal) == 1 and normal[0]['kind'] == 'anyN'
            click(award(alternative, 0), 0)
            group = normal[0]['group']
            tariff = group.get('perOptionSteps', [group['perOption']]*group['claimMax'])
            assert sum(tariff) == total
            earned = 0
            for i, marks in enumerate(tariff):
                earned += marks
                click(f'sel=button.mb-anyn-option:nth-of-type({i+1})', earned)
            steps.append(selected_step(alternative, partial, disabled=True))
            shot('full-route-'+str(ordinal))
            for i in reversed(range(len(tariff))):
                earned -= tariff[i]
                click(f'sel=button.mb-anyn-option:nth-of-type({i+1})', earned)
    # Clear all ordinary credit before taking the alternative again; confirm
    # it never adds to the full route, and the zero choice resets the total.
    click(award(alternative, partial), partial)
    steps.append(selected_step(alternative, partial))
    shot('alternative-after-full')
    click(award(alternative, 0), 0)
    return steps, images
