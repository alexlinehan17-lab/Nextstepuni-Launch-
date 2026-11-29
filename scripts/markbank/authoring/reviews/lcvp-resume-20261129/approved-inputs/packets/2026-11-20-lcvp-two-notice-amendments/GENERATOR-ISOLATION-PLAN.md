# Prepared isolated seven-candidate generator check

**Prepared and syntax-checked only. No heavy command or generator run has started.** Root schedules the one shared heavy slot. This is a review fixture, not a production deck or release check.

Inputs are the exact five supported 2026 notices (`e2d694170d4532935603c6dcdfa537843f39289453a82cf596e17c3b500e8c37`) and two amendments (`60f8e48f343ada070377df13d792f4623ed15cbf7375f305eebafb58b135556b`): seven existing IDs, 51 marks. The helper verifies these hashes before preparing anything.

The generator resolves its root from its own script location and writes `components/MarkBank/cards/lcvp/common.ts` and `components/MarkBank/cards/sizes.json`; it has no dry-run output flag. Running the lane copy directly would therefore mutate the lane. Instead, the helper copies the exact pinned generator and its static local module graph into a new directory below this review folder. It uses Git blobs from `749f2609bfe556888c4a36bf698e5fc199e6b103`, never mutable lane file contents.

The inventory has **26 files, 3,673,330 bytes**:

- Sixteen unmodified `.mjs` files: the generator and its complete static local dependency graph.
- The Paper Trail index, live-concept identity registry, glyph map, ligature map, card-correction map and source-binding map. The pinned LCVP correction and binding sections are empty, so the seven-card subset does not create stale correction errors.
- The original cached 2015, 2024 and 2026 June scheme transcripts used by the generator.
- A private copy of the sizes manifest to prove other subjects' size entries remain unchanged.

All copies are ordinary new files; there are no symlinks or hardlinks to lane inputs or outputs. No `node_modules`, package installation, server or PDF rendering is needed. The source PDFs were independently hash-verified in the audit; this June generator reads the cached scheme transcripts and index instead of opening PDFs.

Execution must use `tools/heavy.sh`. The helper verifies that the heavy-lock holder is its ancestor, then requires battery **above 25%** and at least **10 GiB** free after acquiring the lock and before each stage. It does not create another worker. It will stop on the first failure, retain evidence and never repair, retry, restore a lane, or change shared code.

The Node process and its children run under macOS `sandbox-exec`: network access is denied and file writes are allowed only inside the new scratch directory. Absence of that sandbox causes a stop, with no weaker fallback. Read-only Git snapshots of both Russian and LCVP lane HEAD/index/diff/status are compared before and after using `GIT_OPTIONAL_LOCKS=0`; candidate hashes are also rechecked. Parent should avoid concurrent light edits to those lanes during this short check so unrelated edits do not invalidate the preservation comparison.

Success requires:

1. Generator exit zero, exactly seven built IDs and zero dropped cards; no source correction, glyph repair, over-cap or unresolved-paper warning.
2. Generated card objects retain each exact question, reference, ID, concept, internal topic, marks, original row controls, fixed notices and context. Every paper binding is present.
3. The only scratch changes are the generated common module and its private sizes manifest; other size entries remain exact.
4. Both lane snapshots and all frozen candidate hashes remain unchanged.

The generated TypeScript is inspected using Node's own TypeScript stripper in the same sandbox; no application import or package install is performed. The generator's existing fixed QA metadata is left as emitted and is **not** treated as UI, Atlas, original-source or release clearance.

The generator's separate best-effort **whole-deck reconciliation callback is intentionally unavailable** in this minimal seven-card directory. Its `LEDGER unavailable` message is expected and recorded. It cannot certify the full subject from seven review cards. No reconciliation pass, zero-open claim or full production validation is made. The unmodified generator's seven-card provenance, marks and source-resolution checks still run normally. If root wants a whole-deck reconciliation later, that needs a separate complete snapshot and sitting inventory rather than interpreting this fixture as one.

Scheduled command, **not executed**:

```sh
bash /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/heavy.sh python3 /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/2026-11-20-lcvp-two-notice-amendments/prepare-run-isolated-seven-generator.py --execute
```

The helper writes all logs, inputs, generated review files, sandbox profile and `result.json` below `generator-isolation/run-<time>-<id>/` in this review folder. It does not delete any old evidence. Parent owns the run decision, backup and subsequent integration.
