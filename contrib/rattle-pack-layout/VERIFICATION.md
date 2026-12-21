# Validation receipt

The ordinary RattleTheorem build accepted the mathematical equivalence before implementing `validate`, accepted the final core, rejected a deliberately incorrect rejection branch (`return true`), and accepted the restored source again. The restored native binary has the same SHA-256 as the initial successful build. No axiom or unproved exemption was added.

- Original pack tests: 14 passed, 0 skipped; no failures or errors.
- Original compact tests: 79 passed, 22 skipped; no failures or errors.
- Original transform tests: 15 passed, 0 skipped; no failures or errors.

All skips are the original `binary_archiver` fixture lacking a frozen packaged `borg.exe`. Those tests and fixtures remain unchanged; no fake binary was supplied. The selected repository cases exercise compact_pack and merge_packs. The repo-compress file includes direct transform_pack tests, corrupt/truncated/overlapping packs, index preservation and interruption paths. The compact file covers command/GC behavior through local and remote archivers. This is a targeted integration suite, not the complete Borg suite.

At testing commit46976157, the installed adapter, repository entry point and native binary matched the source byte for byte. The final formatting update removes one extra blank line in repository.py; its AST is identical to the tested installed source, and Black checks all three changed Python files. The three original test files matched pinned Borg609e3c18 by SHA-256. An additional787 differential cases compare acceptance and original IntegrityError diagnostics;6 domain rejections,6 u64 core boundary cases and4 malformed protocol cases passed.

See [VERIFICATION.json](VERIFICATION.json) for exact hashes and counts and [SPEC.md](SPEC.md) for the theorem boundary. Python, serialization, process wiring and diagnostics are tested, not proved. The theorem does not establish actual disk contents, persistence, crash safety, or the correctness of all Borg.

Aided by Muse Spark, Codex, and Claude.
