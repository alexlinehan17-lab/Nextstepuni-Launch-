from pathlib import Path
p=Path('test/markBankLcvp2023.test.ts');t=p.read_text()
changes={
"const all = CARDS.filter(c => c.id.startsWith('lcvp-2023-cl-'));":"const all = CARDS.filter(c => c.id.startsWith('lcvp-2023-cl-') && !c.id.includes('-deferred-'));",
'covers all 43 independent source leaves and restores both missing profiles':'preserves the original review and covers all 52 independently counted June asks',
'expect(all).toHaveLength(43);':'expect(all).toHaveLength(52);',
'expect(all.map(c => c.id).sort()).toEqual(review.tasks.map(c => c.id).sort());':"expect(all.map(c => c.id).sort()).toEqual([...review.tasks.map(c => c.id), 'lcvp-2023-cl-b3i-2', 'lcvp-2023-cl-b3i-3', 'lcvp-2023-cl-c4c-2', 'lcvp-2023-cl-c4c-3', 'lcvp-2023-cl-c4c-4', 'lcvp-2023-cl-c4d-2', 'lcvp-2023-cl-c5d-2', 'lcvp-2023-cl-c6a-2', 'lcvp-2023-cl-c7b-2'].sort());",
"expect([get('c6a').totalMarks, get('c7b').totalMarks]).toEqual([4, 7]);":"expect([get('c6a').totalMarks, get('c7b').totalMarks]).toEqual([2, 1]);",
"expect(c.rows.map(r => r.parts?.map(p => [p.verbatim, p.marks]))).toEqual(Array(2).fill([['type', 1], ['example', 1], ['advantage', 1]]));":"expect(['b3i', 'b3i-2', 'b3i-3'].map(s => get(s).totalMarks)).toEqual([2, 2, 2]);\n    for (const suffix of ['b3i', 'b3i-2']) expect(get(suffix).rows.map(r => r.marks)).toEqual([1, 1]);\n    expect(get('b3i-3').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 2, unprinted: true });\n    expect(get('b3i-3').rows[0].parts?.map(p => p.permittedMarks)).toEqual([[0, 1], [0, 1]]);",
"toContain('Do not repeat the advantage')":"toContain('No repetition of advantages')",
"expect(get('c4d').rows.map(r => r.parts?.map(p => p.marks))).toEqual(Array(3).fill([1, 1, 1]));":"expect(get('c4d').rows.map(r => r.parts?.map(p => p.marks))).toEqual(Array(3).fill([1, 1]));\n    expect(get('c4d-2').totalMarks).toBe(3);\n    expect(get('c4d-2').rows[0].parts?.map(p => p.marks)).toEqual([1, 1, 1]);\n    expect(get('c4d-2').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });",
"toContain('NO repetition of reasons')":"toContain('No repetition of reasons')",
"expect(get('c6a').rows.map(r => r.parts?.map(p => p.marks))).toEqual([[1, 1], [1, 1]]);":"expect(['c6a', 'c6a-2'].map(s => get(s).rows[0].parts?.map(p => p.marks))).toEqual([[1, 1], [1, 1]]);",
"toContain('THAT subject')":"toContain('the same two chosen subjects on the second part')",
"expect(get('c7b').rows.map(r => r.marks)).toEqual([1, 6]);":"expect(['c7b', 'c7b-2'].map(s => get(s).totalMarks)).toEqual([1, 6]);",
"get('c7b').rows[1]":"get('c7b-2').rows[0]",
}
for old,new in changes.items():
 assert old in t,old;t=t.replace(old,new)
old="""    const marketing = get('c4c');
    expect(marketing.rows).toHaveLength(4);
    expect(marketing.rows.map(r => r.parts?.map(p => p.marks))).toEqual(Array(4).fill([1, 1]));
    expect(marketing.rows.every(r => r.contextNote?.includes('NO marks for headings'))).toBe(true);
    expect(marketing.rows[0].contextNote).toContain('Good design');
    expect(marketing.rows[1].contextNote).toContain('Be in line with competitors');
    expect(marketing.rows[3].contextNote).toContain('giving back to local community');"""
new="""    const marketing = ['c4c', 'c4c-2', 'c4c-4', 'c4c-3'].map(s => get(s));
    expect(marketing.map(c => c.totalMarks)).toEqual([2, 2, 2, 2]);
    expect(marketing.map(c => c.rows[0].parts?.map(p => p.marks))).toEqual(Array(4).fill([1, 1]));
    expect(marketing.every(c => c.rows[0].contextNote?.includes('NO marks for headings'))).toBe(true);
    expect(marketing[0].rows[0].contextNote).toContain('Good design');
    expect(marketing[1].rows[0].contextNote).toContain('Be in line with competitors');
    expect(marketing[3].rows[0].contextNote).toContain('giving back to local community');
    expect(marketing[0].rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });"""
assert old in t;t=t.replace(old,new);p.write_text(t)
