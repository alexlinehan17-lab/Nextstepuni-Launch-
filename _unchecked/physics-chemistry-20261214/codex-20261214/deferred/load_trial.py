"""Build an isolated proposal for deferred-only controls; production reader stays unchanged."""
import trial,types,difflib
from pathlib import Path
HERE=Path(__file__).parent
SOURCE=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry/scripts/markbank/authoring/pc_all.py')
def load():
 original=SOURCE.read_text();code=original
 old="""            if not (scheme and scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit')):
                raise ValueError(f'{home.label}: explicit partial awards require the reviewed 2013 Higher Q9(e) source')
"""
 new="""            if not (scheme and ((scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit'))
                    or (scheme.deferred and scheme.year == 2022 and kind != 'any'))):
                raise ValueError(f'{home.label}: explicit partial awards require a reviewed source')
"""
 assert code.count(old)==1;code=code.replace(old,new)
 old="""            rows[-1]['permittedMarks'] = permitted
    return rows
"""
 new="""            rows[-1]['permittedMarks'] = permitted
        if opts.get('alone'):
            if not (scheme and scheme.deferred and scheme.year == 2022 and opts.get('route')):
                raise ValueError(f'{home.label}: a partial-only route requires the 2022 deferred source and a route')
            rows[-1]['alone'] = True
    return rows
"""
 assert code.count(old)==1;code=code.replace(old,new)
 old="""            if 'permittedMarks' in r:
                row.update(kind='criterion', permittedMarks=r['permittedMarks'])
            if r.get('route'):
"""
 new="""            if 'permittedMarks' in r:
                row.update(kind='criterion', permittedMarks=r['permittedMarks'])
            if r.get('alone'):
                row['alone'] = True
            if r.get('route'):
"""
 assert code.count(old)==1;code=code.replace(old,new)
 old="""        if routes:
            vals = set(routes.values())
            if len(vals) != 1:
                self.problems.append(f'{u.label}: routes pay {routes}')
                return None, 0
            total += vals.pop()
"""
 new="""        if routes:
            alone = {name for name in routes if all(r.get('alone') for r in out if r.get('route') == name)}
            vals = {value for name, value in routes.items() if name not in alone}
            valid_partial = (not alone or (self.deferred and self.year == 2022 and len(vals) == 1
                             and all(0 < routes[name] < next(iter(vals)) for name in alone)))
            if len(vals) != 1 or not valid_partial:
                self.problems.append(f'{u.label}: routes pay {routes}')
                return None, 0
            total += vals.pop()
"""
 assert code.count(old)==1;code=code.replace(old,new)
 old="""                if self.year <= 2013:
                    # The existing criterion-parts controls preserve every
                    # printed award when alternative routes exceed six rows.
                    # Gate to this pending batch; shipped sittings stay exact.
                    awards = {0}
                    for part in grp:
                        awards = {n + a for n in awards for a in part.get('permittedMarks', [0, part['marks']])}
                    joined.update(kind='criterion', permittedMarks=sorted(awards),
                                  parts=[{'id': f'p{j}', 'verbatim': part['verbatim'],
                                          'marks': part['marks'],
                                          'permittedMarks': part.get('permittedMarks', [0, part['marks']])}
                                         for j, part in enumerate(grp, 1)])
"""
 new="""                if self.year <= 2013 or (self.deferred and self.year == 2022):
                    # Preserve each published partial award inside an alternative
                    # route; June 2014 onward remains byte-identical.
                    awards = {0}
                    for part in grp:
                        awards = {n + a for n in awards for a in part.get('permittedMarks', [0, part['marks']])}
                    joined.update(kind='criterion', permittedMarks=sorted(awards),
                                  parts=[{'id': f'p{j}', 'verbatim': part['verbatim'],
                                          'marks': part['marks'],
                                          'permittedMarks': part.get('permittedMarks', [0, part['marks']]),
                                          **({'contextNote': part['contextNote']} if self.deferred and part.get('contextNote') else {})}
                                         for j, part in enumerate(grp, 1)])
"""
 assert code.count(old)==1;code=code.replace(old,new)
 (HERE/'deferred-controls.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),code.splitlines(True),fromfile='a/scripts/markbank/authoring/pc_all.py',tofile='b/scripts/markbank/authoring/pc_all.py')))
 mod=types.ModuleType('pc_deferred_trial');mod.__file__=str(SOURCE)
 exec(compile(code,str(SOURCE),'exec'),mod.__dict__)
 def no_write(*a,**k):raise RuntimeError('Isolated trial never writes a release')
 mod.Sitting.write=no_write
 return mod
