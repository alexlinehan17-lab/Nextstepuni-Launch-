from pathlib import Path
p=Path('test/markBankLcvp2019.test.ts');t=p.read_text()
changes={
"reconciles the independent 45-leaf census and restores six omissions and the named-enterprise mark":"preserves the original review and covers 49 independently counted source asks",
"expect(all).toHaveLength(45);":"expect(all).toHaveLength(49);",
"expect(all.map(c => c.id).sort()).toEqual(review.tasks.map(c => c.id).sort());":"expect(all.map(c => c.id).sort()).toEqual([...review.tasks.map(c => c.id), 'lcvp-2019-cl-b3i-2', 'lcvp-2019-cl-c1a-2', 'lcvp-2019-cl-c4a-2', 'lcvp-2019-cl-c5d-2'].sort());",
"toEqual([9, 1, 3, 3, 2, 6]);":"toEqual([9, 1, 3, 1, 2, 3]);",
"expect(get('b3i').rows.map(r => r.marks)).toEqual([1, 2]);":"expect(['b3i', 'b3i-2'].map(s => get(s).totalMarks)).toEqual([1, 2]);\n    expect(get('b3i-2').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 2, unprinted: true });",
"expect(get('c4a').rows.map(r => r.marks)).toEqual([1, 2]);":"expect(['c4a', 'c4a-2'].map(s => get(s).totalMarks)).toEqual([1, 2]);\n    for (const suffix of ['c4a', 'c4a-2']) expect(get(suffix).rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });",
"for (const row of get('c5d').rows) expect(row.parts?.map(p => p.marks)).toEqual([1, 1]);":"expect(['c5d', 'c5d-2'].map(s => get(s).totalMarks)).toEqual([3, 3]);\n    for (const row of get('c5d').rows) expect(row.permittedMarks).toEqual([0, 1]);\n    expect(get('c5d-2').rows[0].parts?.map(p => p.permittedMarks)).toEqual([[0, 1], [0, 1], [0, 1]]);\n    expect(get('c5d-2').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });",
"expect(get('c1a').rows[1].group?.options)":"expect(get('c1a-2').rows[0].group?.options)",
}
for old,new in changes.items():
 assert t.count(old)==1,old;t=t.replace(old,new)
p.write_text(t)
