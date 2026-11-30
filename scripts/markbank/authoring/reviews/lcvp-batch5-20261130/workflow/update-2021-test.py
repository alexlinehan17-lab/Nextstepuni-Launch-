from pathlib import Path
p=Path('test/markBankLcvp2021.test.ts');t=p.read_text()
changes={
'reconciles 49 printed leaves with 45 whole tasks and the adjusted 130-mark candidate route':'preserves the original review and covers 49 independently counted source asks',
'expect(all).toHaveLength(45);':'expect(all).toHaveLength(49);',
'expect(all.map(c => c.id).sort()).toEqual(review.tasks.map(c => c.id).sort());':"expect(all.map(c => c.id).sort()).toEqual([...review.tasks.map(c => c.id), 'lcvp-2021-cl-a6i-2', 'lcvp-2021-cl-b3i-2', 'lcvp-2021-cl-c2aii', 'lcvp-2021-cl-c3b-2'].sort());",
'.toEqual([4, 2, 4, 6, 6]);':'.toEqual([2, 2, 2, 6, 6]);',
"expect(get('a6i').rows.map(r => r.marks)).toEqual([2, 2]);":"expect(['a6i', 'a6i-2'].map(s => get(s).totalMarks)).toEqual([2, 2]);\n    for (const suffix of ['a6i', 'a6i-2']) expect(get(suffix).rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });",
"get('a6i').rows[1].contextNote":"get('a6i-2').rows[0].contextNote",
"expect(get('b3i').totalMarks).toBe(4);":"expect(['b3i', 'b3i-2'].map(s => get(s).totalMarks)).toEqual([2, 2]);",
"expect(get('b3i').rows.map(r => r.parts?.map(p => p.marks))).toEqual([[1, 1], [1, 1]]);":"expect(get('b3i').rows[0].group).toMatchObject({ claimMax: 2, perOption: 1 });\n    expect(get('b3i-2').rows[0].parts?.map(p => p.marks)).toEqual([1, 1]);\n    expect(get('b3i-2').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });",
"expect(get('b3i').rows[0].contextNote).toContain('Recession');":"expect(get('b3i').rows[0].group?.options).toContain('Recession');",
"expect(get('c2a').questionText).toContain('(ii)');":"expect(get('c2aii').questionText).toContain('(ii)');",
"expect(get('c2a').rows.map(r => r.marks)).toEqual([2, 2]);":"expect(['c2a', 'c2aii'].map(s => get(s).totalMarks)).toEqual([2, 2]);\n    expect(get('c2a').rows[0].permittedMarks).toEqual([0, 2]);",
"get('c2a').rows[1]":"get('c2aii').rows[0]",
"SAME named employer":"Both reasons must concern the same employer/placement selected in (i).",
"expect(get('c3b').rows.map(r => r.group?.claimMax)).toEqual([2, 2]);":"expect(['c3b', 'c3b-2'].map(s => get(s).rows[0].group?.claimMax)).toEqual([2, 2]);",
"expect(get('c3b').rows.map(r => r.group?.options.length)).toEqual([6, 9]);":"expect(['c3b', 'c3b-2'].map(s => get(s).rows[0].group?.options.length)).toEqual([6, 9]);",
}
for old,new in changes.items():
 assert old in t,old;t=t.replace(old,new)
needle="expect(get('b1').rows[0].parts).toHaveLength(3);";assert needle in t;t=t.replace(needle,needle+"\n    expect(get('b1').questionText).toBe('Explain three of the following terms\\n(i) Market research\\n(ii) To invest\\n(iii) Diversification\\n(iv) Unique selling point');")
p.write_text(t)
