from pathlib import Path
p=Path('test/markBankLcvp2022.test.ts');t=p.read_text()
changes={
"const all = CARDS.filter(c => c.id.startsWith('lcvp-2022-cl-'));":"const all = CARDS.filter(c => c.id.startsWith('lcvp-2022-cl-') && !c.id.includes('-deferred-'));",
'preserves 46 leaves as 45 coherent tasks and distinguishes 230 offered from 130 candidate marks':'preserves the original review and covers 49 independently counted June asks',
'expect(all).toHaveLength(45);':'expect(all).toHaveLength(49);',
'expect(all.map(c => c.id).sort()).toEqual(review.tasks.map(c => c.id).sort());':"expect(all.map(c => c.id).sort()).toEqual([...review.tasks.map(c => c.id), 'lcvp-2022-cl-b2i-2', 'lcvp-2022-cl-c2aii', 'lcvp-2022-cl-c5d-2', 'lcvp-2022-cl-c7c-2'].sort());",
'.toEqual([2, 8, 4, 4, 9, 4, 8]);':'.toEqual([1, 8, 1, 4, 9, 4, 8]);',
"expect(get('b2i').rows.map(r => r.marks)).toEqual([1, 1]);":"expect(['b2i', 'b2i-2'].map(s => get(s).totalMarks)).toEqual([1, 1]);",
"get('b2i').rows[1]":"get('b2i-2').rows[0]",
"expect(get('c2a').questionText).toContain('(ii)');":"expect(get('c2aii').questionText).toContain('(ii)');",
"expect(get('c2a').rows.map(r => r.marks)).toEqual([1, 3]);":"expect(['c2a', 'c2aii'].map(s => get(s).totalMarks)).toEqual([1, 3]);\n    for (const suffix of ['c2a', 'c2aii']) expect(get(suffix).rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });",
"get('c2a').rows[1]":"get('c2aii').rows[0]",
"career you named":"All three duties concern the career selected in (i).",
"expect(get('c2b').rows.map(r => r.marks)).toEqual([1, 3]);":"expect(get('c2b').rows.map(r => r.marks)).toEqual([1, 3, 0]);\n    expect(get('c2b').rows[2]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });",
"expect(get('c5d').rows.map(r => r.parts?.map(p => p.marks))).toEqual(Array(3).fill([2, 1]));":"expect(get('c5d').rows.map(r => r.marks)).toEqual([2, 2, 2]);\n    expect(get('c5d-2').rows.map(r => r.marks)).toEqual([1, 1, 1]);",
"expect(get('c5d').rows[0].parts?.[0].permittedMarks).toEqual([0, 1, 2]);":"expect(get('c5d').rows[0].permittedMarks).toEqual([0, 1, 2]);\n    expect(get('c5d-2').rows[0].permittedMarks).toEqual([0, 1]);",
}
for old,new in changes.items():
 assert old in t,old;t=t.replace(old,new)
p.write_text(t)
