# Proof-checked pack layout validation (prototype)

`repository.check_pack_objects` delegates its acceptance decision to Rattle `validate`. Its contract is `result ≡ valid N 0 ranges`. The AnTT lemma `valid-iff-layout` proves this is equivalent, in both directions, to each indexed range starting at or after the previous endpoint and ending at or before the pack length. Empty input, gaps, adjacency and zero-length ranges follow [SPEC.md](SPEC.md).

The core is total, has no input precondition, checks arithmetic bounds before adding, and scans each range once. Python restricts index fields to Borg's u32 domain and pack length to u64. It invokes one native subprocess per pack, buffering O(n) metadata; no pack contents cross the bridge. This prototype does not claim a performance improvement.

The theorem covers the Rattle core and its stated mathematical model. The Python/protocol bridge, diagnostics and Borg integration are tested, not proved. It does not prove the index describes actual disk contents, preservation, restoration, persistence, crash safety, or overall Borg correctness.

The ordinary RattleTheorem build must pass. Changing the rejection branch to return true is a negative proof check and must fail, then the original code must be restored and proved again. `check.py` compares against the pinned original Python function and checks boundary/malformed inputs. Relevant unchanged Borg tests cover compact_pack, merge_packs, transform_pack, compact/GC and repo-compress. Missing frozen `borg.exe` cases must remain explicit skips.

Build with the pinned canonical anthropics/rattle commit 3237c1496bb7566637d2bacf51c67d8c984d4e56 and the source-built stage5 compiler; do not use third-party compiler artifacts. The module override expects a sibling `rattle` checkout. Run the resulting binary through `src/borg/rattle_pack.py`; the binary must be installed as package data.

Aided by Muse Spark, Codex, and Claude.
