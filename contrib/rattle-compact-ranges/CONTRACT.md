# Compact range planner contract (fixed before implementation)

Borg609e3c18f6bd233b92786f62388b40430671314c; Rattle3237c1496bb7566637d2bacf51c67d8c984d4e56.
Inputs are unsigned 64-bit pack length N, deletion ranges (offset,size), and retained object ranges.
Deletion ranges must be ordered, disjoint, and within [0,N]; zero lengths are allowed.
The implementation checks these conditions and returns an explicit error for invalid input.
Retained ranges must fit in the pack and intersect no positive deletion range; zero-size retained objects
are mapped only at points not interior to a deleted range. Opaque IDs stay in Python.

Required results:
- Copy spans match exactly the complement of deletion ranges, in order, preserving unindexed gaps.
- Sum of copied sizes + sum of deleted sizes = N.
- Retained offsets equal old offset minus deleted lengths whose ranges end before or at that offset.
- Copying spans faithfully preserves every retained byte at its translated position.
- Calculations terminate without integer overflow or out-of-bounds access under Rattle's stated model.
- Errors, empty inputs, no deletion, full deletion and adjacent/zero-length ranges are covered.

First prove mathematical specification lemmas; then prove implementation equals specification.
Actual stream IO/Python adapter are integration-tested, not claimed formally proved.
Liveness selection, storage persistence, authentication, index writes and crash safety remain Borg responsibilities.
Do not weaken contracts, add axioms, disable proofs, or fabricate native artifacts to pass tests.
Acceptance: normal Rattle proof build, negative proof check, and existing Borg compact tests pass after replacement.
Prepared with assistance: aided by Muse Spark, Codex, and Claude.
