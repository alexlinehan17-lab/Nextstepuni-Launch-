from pathlib import Path
p=Path('test/markBankLcvp2026.test.ts');t=p.read_text()
changes={
"const all = CARDS.filter(c => c.id.startsWith('lcvp-2026-cl-'));":"const all = CARDS.filter(c => c.id.startsWith('lcvp-2026-cl-') && !c.id.includes('-deferred-'));",
'preserves 45 source leaves as 44 coherent tasks, offering 235 marks':'preserves the original review and covers all 47 independently counted asks, offering 235 marks',
'expect(all).toHaveLength(44);':'expect(all).toHaveLength(47);',
'toEqual([8, 7, 29])':'toEqual([8, 7, 32])',
'expect(all.map(c => c.id).sort()).toEqual(review.tasks.map(c => c.id).sort());':"expect(all.map(c => c.id).sort()).toEqual([...review.tasks.map(c => c.id), 'lcvp-2026-cl-c2c-2', 'lcvp-2026-cl-c5aii', 'lcvp-2026-cl-c5c-2'].sort());",
"expect(row.marks).toBe(2);":"expect(row.marks).toBe(2);\n    expect(row).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });",
"expect(get('c2c').rows.map(r => r.parts?.map(p => p.marks))).toEqual([[1, 2], [1, 2], [1, 2]]);":"expect(get('c2c').rows.map(r => r.marks)).toEqual([1, 1, 1]);\n    expect(get('c2c-2').rows.map(r => r.marks)).toEqual([2, 2, 2]);\n    expect(get('c2c-2').rows.map(r => r.permittedMarks)).toEqual([[0, 1, 2], [0, 1, 2], [0, 1, 2]]);\n    expect(get('c2c-2').rows[0].contextNote).toContain('No repetition of descriptions');",
"expect(get('c4c').rows.map(r => r.marks)).toEqual(Array(8).fill(1));":"expect(get('c4c').rows.map(r => r.marks)).toEqual([...Array(8).fill(1), 0]);\n    expect(get('c4c').rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });",
"expect(get('c4c').rows.map(r => r.verbatim))":"expect(get('c4c').rows.slice(0, 8).map(r => r.verbatim))",
"expect(get('c5a').rows.map(r => r.permittedMarks)).toEqual([[0, 2], [0, 2]]);":"expect(['c5a', 'c5aii'].map(s => get(s).rows[0].permittedMarks)).toEqual([[0, 2], [0, 2]]);\n    for (const suffix of ['c5a', 'c5aii']) expect(get(suffix).rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 2, unprinted: true });\n    expect(get('c5aii').rows[0].contextNote).toContain('must help achieve the career/job selected in (i)');",
"expect(get('c5c').rows.map(r => r.marks)).toEqual([1, 2, 6]);":"expect(get('c5c').rows.map(r => r.marks)).toEqual([1, 2, 0]);\n    expect(get('c5c').rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });\n    expect(get('c5c-2').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 6, unprinted: true });\n    expect(get('c5c-2').rows[0].parts?.map(p => p.permittedMarks)).toEqual([[0, 1, 2, 3], [0, 1, 2, 3]]);\n    expect(get('c5c-2').rows[0].contextNote).toContain('Both pieces must come from the same career-investigation activity');",
}
for old,new in changes.items():
 assert old in t,old;t=t.replace(old,new)
p.write_text(t)
