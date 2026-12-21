# Pack layout contract

The mathematical equivalence lemma passed an ordinary RattleTheorem build before implementing the validator. Source: Borg 609e3c18f6bd233b92786f62388b40430671314c, repository.py check_pack_objects and its three callers. This is a project-defined contract, not a claim from a textbook.

For pack length N and ranges (oᵢ,sᵢ), let c₀ = 0 and cᵢ₊₁ = oᵢ + sᵢ. Accept iff each cᵢ ≤ oᵢ and oᵢ + sᵢ ≤ N. Empty input is accepted. Gaps and adjacent ranges are allowed. Empty ranges obey the same offset-order rule; an empty range at EOF is allowed. A range beyond EOF is rejected even when its size is zero.

Python accepts integer pack length in [0,2⁶⁴−1] and integer offsets/sizes in [0,2³²−1], rejecting values outside the domain. The verified core accepts u64 words and checks bounds before adding, so no arithmetic overflow is assumed away. No requires clause restricts valid or invalid layouts.

The predicate Layout uses natural-number endpoint arithmetic; valid-iff-layout connects the Boolean contract to this predicate in both directions. The implementation contract must equal valid N 0 ranges, so rejection as well as acceptance is covered. The core scans O(n) metadata with a cursor. The stdio bridge buffers O(n) metadata and runs once per pack. Pack bytes are never sent to the validator.

Only the core and its mathematical specification are formally checked. Python, protocol, subprocess wiring, diagnostics, actual disk contents, index authenticity, liveness, durable writes, and crash safety are outside this theorem. They must be stated separately from integration test results.

Aided by Muse Spark, Codex, and Claude.
