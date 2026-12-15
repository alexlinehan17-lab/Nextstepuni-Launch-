"""Unchecked backup only, using a separate index; never merge this branch."""
import os,subprocess,shutil
from pathlib import Path
root=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');out=Path(__file__).parent
def g(*args,env=None):return subprocess.check_output(['git',*args],cwd=root,env=env,text=True).strip()
assert shutil.disk_usage(root).free>=8*1024**3
ref='refs/heads/wip/codex-pc-ledgers-20261214';prev=g('rev-parse',ref)
real_index=g('write-tree')
env={**os.environ,'GIT_INDEX_FILE':str(out/'snapshot-reviewed-progress.index')}
g('read-tree','HEAD',env=env)
files=set(g('diff','--name-only','HEAD').splitlines())
files.update(f'scripts/markbank/authoring/pc_{y}_{l}.py' for y in range(2010,2014) for l in ['hl','ol'])
files.update(f'examiner-reports/physics-and-chemistry/schemes/{y}-{l}.md' for y in [2012,2013] for l in ['hl','ol'])
files.update(['test/physicsChemistry2012Brownian.test.ts','test/physicsChemistry2013Titration.test.ts'])
for p in (root/'public/exam-figures/physics-and-chemistry/markbank').glob('physics-and-chemistry-*.png'):
    if '-2010-' in p.name or '-2011-' in p.name or '-2012-' in p.name or '-2013-' in p.name or '-2022-hl-deferred-' in p.name:files.add(str(p.relative_to(root)))
g('add','--',*sorted(files),env=env)
drafts=[out.parent/'NOTES.md',out.parent/'merge_receipt.py']
for base in [out/'deferred',out/'deferred-cuts',out/'pr6-cuts',out/'pr7-cuts',out/'live-fixes',out/'pr6-photo-review',out/'live-cut-review',out/'capture-samples',out/'live-fixes/preview-generation',out/'live-fixes/app-review',out/'live-fixes/formula-figure-review',out/'live-cut-review/app-refinements-q11-review',out/'live-cut-review/app-refinements-graphs-review',out/'live-cut-review/app-refinements-spectrum-review',out/'live-cut-review/app-refinements-coils-review',out/'independent-filings',out/'independent-filings/writer-trial',out/'live-cut-review/app-refinements-titration-review',out/'live-cut-review/app-refinements-oxygen-review',out/'live-cut-review/app-refinements-athlete-table-review',out/'live-cut-review/app-refinements-mirror-review',out/'live-fixes/scoring-preflight',out/'live-fixes/scoring-source-review',out/'live-cut-review/app-refinements-ohms-review',out/'live-cut-review/app-refinements-resistance-review',out/'live-cut-review/app-refinements-air-housing-orbital-review',out/'live-cut-review/app-refinements-electrolysis-review',out/'live-cut-review/app-refinements-electrolysis-linefit-review',out/'live-cut-review/app-refinements-2026-context-review',out/'live-cut-review/app-refinements-thermometer-graph-review',out/'live-cut-review/app-refinements-thermal-nuclear-circuit-review',out/'live-cut-review/app-refinements-interference-titration-gas-review',out/'live-cut-review/app-refinements-glass-block-review',out/'live-fixes/source-composition-40-baseline',out/'live-cut-review/app-refinements-electrical-gas-table-review',out/'live-cut-review/app-refinements-reaction-equations-review',out/'live-fixes/combined-40-baseline',out/'live-fixes/next-preview-generation',out/'live-fixes/next-preview-generation-v2',out/'live-fixes/combined-67-first-proof',out/'live-fixes/next-preview-generation-v2/app-review',out/'live-fixes/next-preview-generation-v2/app-captures',out/'live-fixes/next-preview-generation-v2/app-fast-captures',out/'live-fixes/next-preview-generation-v2/app-stable-captures',out/'live-cut-review/post-preview-cells-review',out/'live-cut-review/post-preview-chain-graph-review',out/'deferred/linked-indicator',out/'independent-filings/deferred-linked',out/'live-cut-review/post-preview-boyle-ohm-review',out/'live-cut-review/post-preview-spectrum-photons-coils-review',out/'live-cut-review/post-preview-lens-review',out/'live-fixes/post-preview-candidate',out/'deferred/linked-indicator/before-note-spacing',out/'independent-filings/deferred-linked-before-note-spacing']:
    drafts.extend(p for p in base.glob('*') if p.is_file() and p.suffix in {'.py','.sh','.json','.md','.patch','.ts','.mjs'} and p.stat().st_size<2_000_000)
drafts.extend(p for p in out.glob('*') if p.is_file() and p.suffix in {'.py','.sh','.md','.patch','.json'} and p.stat().st_size<2_000_000)
for p in drafts:
    rel=str(p.relative_to(out.parent));blob=g('hash-object','-w',str(p))
    g('update-index','--add','--cacheinfo','100644',blob,'_unchecked/physics-chemistry-20261214/'+rel,env=env)
tree=g('write-tree',env=env)
commit=g('commit-tree',tree,'-p',prev,'-m','UNCHECKED WIP: source/app checkpoints; independent filing gates pending; never merge',env={**os.environ,'GIT_AUTHOR_NAME':'Codex','GIT_AUTHOR_EMAIL':'codex@openai.com','GIT_COMMITTER_NAME':'Codex','GIT_COMMITTER_EMAIL':'codex@openai.com'})
g('update-ref',ref,commit,prev)
assert g('write-tree')==real_index,'Real index unexpectedly changed'
(out/'snapshot-latest.txt').write_text(commit+'\nUnchecked backup only; never merge.\n')
print(commit,len(files),'project files;',len(drafts),'review/helper files',flush=True)
g('push','origin',ref)
