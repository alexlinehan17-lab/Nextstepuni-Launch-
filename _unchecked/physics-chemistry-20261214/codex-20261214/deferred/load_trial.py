"""Build an isolated proposal for deferred-only controls; production reader stays unchanged."""
import trial,types,difflib
from pathlib import Path
HERE=Path(__file__).parent
SOURCE=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry/scripts/markbank/authoring/pc_all.py')
def load():
 original=SOURCE.read_text();code=original
 old="""        else:
            raise ValueError(f'{u.label}: unknown ledger row kind {kind!r}')
    return rows
"""
 new="""        else:
            raise ValueError(f'{u.label}: unknown ledger row kind {kind!r}')
        if 'permittedMarks' in opts:
            # Published partial awards in the separately reviewed deferred sitting.
            # Never infer a partial award or alter a shipped June sitting.
            if not (scheme and scheme.deferred and scheme.year == 2022 and kind != 'any'):
                raise ValueError(f'{home.label}: explicit partial awards require the 2022 deferred source')
            permitted = opts['permittedMarks']
            cap = rows[-1].get('marks')
            if (not isinstance(permitted, list) or not permitted
                    or any(type(n) is not int for n in permitted)
                    or permitted != sorted(set(permitted)) or permitted[0] != 0
                    or permitted[-1] != cap):
                raise ValueError(f'{home.label}: partial awards must be sorted, unique and include 0 and {cap}')
            rows[-1]['permittedMarks'] = permitted
    return rows
"""
 assert code.count(old)==1;code=code.replace(old,new)
 old="""            if note:
                row['contextNote'] = note
            if r.get('route'):
"""
 new="""            if note:
                row['contextNote'] = note
            if 'permittedMarks' in r:
                row.update(kind='criterion', permittedMarks=r['permittedMarks'])
            if r.get('route'):
"""
 assert code.count(old)==1;code=code.replace(old,new)
 old="""                if self.year <= 2013:
                    # The existing criterion-parts controls preserve every
                    # printed award when alternative routes exceed six rows.
                    # Gate to this pending batch; shipped sittings stay exact.
                    awards = {0}
                    for part in grp:
                        awards |= {n + part['marks'] for n in list(awards)}
                    joined.update(kind='criterion', permittedMarks=sorted(awards),
                                  parts=[{'id': f'p{j}', 'verbatim': part['verbatim'],
                                          'marks': part['marks'], 'permittedMarks': [0, part['marks']]}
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
