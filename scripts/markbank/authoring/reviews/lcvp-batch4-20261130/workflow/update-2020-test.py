from pathlib import Path
p=Path('test/markBankLcvp2020.test.ts');t=p.read_text()
changes={
"distinguishes 49 visual leaves from the 46 raw boundaries and 46 whole practice tasks":"preserves the original leaf review and covers 47 independently counted source asks",
"expect(all).toHaveLength(46);":"expect(all).toHaveLength(47);",
"expect(all.map(c => c.id).sort()).toEqual(review.tasks.map(c => c.id).sort());":"expect(all.map(c => c.id).sort()).toEqual([...review.tasks.map(c => c.id), 'lcvp-2020-cl-c4ai-2'].sort());",
"expect(get('c4ai').rows.map(r => r.marks)).toEqual([1, 1]);":"expect(['c4ai', 'c4ai-2'].map(s => get(s).totalMarks)).toEqual([1, 1]);",
"for (const term of ['(i) mentor', '(ii) bookkeeping', '(iii) sole trader', '(iv) upskill']) expect(get('b1').questionText).toContain(term);":"expect(get('b1').questionText).toBe('Explain three of the following terms.\\n(i) mentor\\n(ii) bookkeeping\\n(iii) sole trader\\n(iv) upskill');",
}
for old,new in changes.items():
 assert t.count(old)==1,old;t=t.replace(old,new)
p.write_text(t)
