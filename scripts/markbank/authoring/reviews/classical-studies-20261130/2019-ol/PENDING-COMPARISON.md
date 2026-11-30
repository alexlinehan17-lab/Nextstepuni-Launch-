# Manual reading saved; comparison pending

The first source reading is complete: 95 printed parts and 100 provisional
asks. The original reading ledger and note were hashed before the existing
reader was run. Fourteen earlier reading ledgers and application/shared-reader
files remain unchanged; see preservation.json.

The existing-reader command is queued through the shared heavy.sh gate behind
the audit-fixes browser preview. No reader comparison or cumulative integrity
pass for this sitting is claimed yet. The root measurement-progress.json still
describes the fourteen fully compared readings (969 asks, 42 source hashes).

After the queued reader finishes, inspect every printed-part match and its text
faults, save the count bridge, run verify_measurement.py through heavy.sh, and
update the cumulative progress and resume records. Preserve the frozen manual
ledger and before-reader hashes. Independent second review and card authoring
remain subsequent work.
