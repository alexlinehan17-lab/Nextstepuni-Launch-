Initial batch-eight verification remains incomplete.

Four sitting commits cover 165 paper-counted asks, with five new cards and fifteen existing-card corrections. The batch run passed generated known-miss checks, both type checks and production build; dist was removed. Its 54-file suite had 4,847 passing tests and six failed assertions across three files. Original logs and test files are retained here.

The joint-question assertions still expect the superseded single 2011 summary card rather than four approved cards. Two text assertions also expect superseded confidence-only wording. The separate whole-question-scoring note explains why merely updating those words would not settle the shared scoring issue. PR #451 remains a draft; no full pass is claimed.

The source/anchor tests now pass (13/13); all four summary screen cases pass, including 12-mark scoring and the discretionary cap. Test types passed in both multi-file retries; the final anchor-lookup correction passes its single-file tests and lint. Both mistaken test-update attempts are preserved. Two unchanged confidence-wording assertions still fail, and the real shared confidence-only scoring issue remains open. This is not a whole-batch pass.
