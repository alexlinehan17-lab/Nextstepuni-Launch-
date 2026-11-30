from pathlib import Path
p=Path('test/markBankLcvp2018.test.ts');t=p.read_text()
changes={
"LCVP 2018: full source tasks, preserved identities and marketing allocation hold":"LCVP 2018: source asks, preserved identities and approved marketing guidance",
"reconciles 43 printed leaves to 40 tasks while preserving every existing identity and full emitted content":"preserves the original review and covers 48 independently counted source asks",
"expect(all).toHaveLength(40);":"expect(all).toHaveLength(48);",
"toEqual([6, 8, 3, 3, 8, 3, 6, 8]);":"toEqual([6, 2, 1, 3, 4, 3, 6, 8]);",
"expect(get('a8').rows.map(r => r.marks)).toEqual([2, 4]);":"expect(['a8', 'a8-2'].map(s => get(s).totalMarks)).toEqual([2, 4]);",
"get('a8').rows[1]":"get('a8-2').rows[0]",
"expect(get('a8').questionText).toContain('How can he ensure that IT development continues to be beneficial?');":"expect(get('a8-2').questionText).toBe('How can he ensure that IT development continues to be beneficial?');",
"expect(get('b2i').rows.map(r => r.marks)).toEqual([4, 4]);":"expect(['b2i', 'b2i-2'].map(s => get(s).totalMarks)).toEqual([4, 4]);",
"expect(get('b2i').rows.map(r => r.group?.options.length)).toEqual([6, 6]);":"expect(['b2i', 'b2i-2'].map(s => get(s).rows[0].group?.options.length)).toEqual([6, 6]);",
"for (const row of get('c1c').rows) expect(row.parts?.map(p => p.marks)).toEqual([1, 3]);":"expect(get('c1c').rows.map(r => r.marks)).toEqual([1, 1]);\n    expect(get('c1c-2').rows.filter(r => !r.unprinted).map(r => r.marks)).toEqual([3, 3]);\n    expect(get('c1c-2').rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });",
"expect(get('c1d').rows.map(r => r.marks)).toEqual([3, 3, 3]);":"expect(['c1d', 'c1d-2', 'c1d-3'].map(s => get(s).totalMarks)).toEqual([3, 3, 3]);",
"expect(get('c1d').rows.map(r => r.group?.options.length)).toEqual([8, 8, 4]);":"expect(['c1d', 'c1d-2', 'c1d-3'].map(s => get(s).rows[0].group?.options.length)).toEqual([8, 8, 4]);",
"expect(get('c2a').rows.map(r => r.marks)).toEqual([1, 2]);":"expect(['c2a', 'c2a-2'].map(s => get(s).totalMarks)).toEqual([1, 2]);\n    for (const suffix of ['c2a', 'c2a-2']) expect(get(suffix).rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', unprinted: true });",
"expect(get('c2d').rows.map(r => r.marks)).toEqual([4, 4]);":"expect(['c2d', 'c2d-2'].map(s => get(s).totalMarks)).toEqual([4, 4]);",
"expect(get('c2d').rows[1].verbatim).toContain('2 routes to same profession');":"expect(get('c2d-2').rows[0].contextNote).toContain('2 routes to same profession');\n    expect(get('c2d-2').rows[0]).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 4, unprinted: true });",
"expect(get('c3b').rows.map(r => r.marks)).toEqual([2, 2, 2, 2]);":"expect(get('c3b').rows.filter(r => !r.unprinted).map(r => r.marks)).toEqual([2, 2, 2, 2]);\n    expect(get('c3b').rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: 0, unprinted: true });",
"for (const row of get('c3b').rows)":"for (const row of get('c3b').rows.filter(r => !r.unprinted))",
"expect(get('c4c').rows.map(r => r.marks)).toEqual([3, 3]);":"expect(['c4c', 'c4c-2'].map(s => get(s).totalMarks)).toEqual([3, 3]);",
"expect(get('c4c').rows.map(r => r.group?.options.length)).toEqual([6, 7]);":"expect(['c4c', 'c4c-2'].map(s => get(s).rows[0].group?.options.length)).toEqual([6, 7]);",
"holds the whole marketing report with every heading and no invented choose-four scoring":"retains the approved eight-mark whole-response guidance without inventing a heading allocation",
"expect(card.rows.map(r => r.verbatim)).toEqual(":"expect(card.rows.filter(r => !r.unprinted).map(r => r.verbatim)).toEqual(",
"['2 points under each heading', 'No marks for headings', '4@2(1+1)', 'confidence review only']":"['2 points under each heading', 'No marks for headings', '4@2(1+1)', 'Assess the complete response against the printed total of 8 marks']",
"expect(card.sourceMaterial?.pages).toEqual([32]);":"expect(card.sourceMaterial?.pages).toEqual([32]);\n    expect(card.rows.at(-1)).toMatchObject({ verbatim: 'The scheme prints no answer for this part.', marks: null, unprinted: true });\n    // This verifies source guidance only. Shared confidence-only scoring is still unresolved.",
}
for old,new in changes.items():
 assert old in t,old;t=t.replace(old,new)
p.write_text(t)
