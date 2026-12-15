# Booklet reference: source-cutter integration finding

Shared reader/builder support at6c0533 is locally accepted. This separate source-owner integration check exercises the current canonical picture cutter with the four exact reference attachments and the already reviewed live-card content. It does not modify any source, generated file, preview or shared code.

All four references resolve through `question_blocks.source_path` to the2026Ordinary examination PDF `LC023GLP000EV.pdf`. `build.cut_card` consequently adds a failed source1 entry: `page out of range` for physical pages80–82. This occurs with both ordinary and table-fault inputs. All four source0 question-crop results remain exactly unchanged. No card loss or UI failure is claimed.

The reference booklet is a separate reading document, not another examination page-set for question cropping. Please extend the shared support so registered reference sources are excluded from examination-question cutting and cannot fall back to the examination PDF through source resolution. Preserve the existing four question cuts and every booklet reader field. A focused regression should exercise the actual cutter with these four attachments and assert no bogus reference cuts/out-of-range failures. The32 accepted reader images need not be repeated when their rendered inputs/code are unchanged.

Reproducer: `live-fixes/check-booklet-cutter.py` (run through heavy.sh). It reads the shared fixture at6c0533, verifies its SHA256 and uses the immutable859apreview. Result: `live-fixes/booklet-cutter-diagnostic.json`. The PC owner retains whole-card application/photos/release work. No shared source has been edited here.
