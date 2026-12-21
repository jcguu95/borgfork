# Proof-first compact range replacement

This experiment targets Borg commit 609e3c18f6bd233b92786f62388b40430671314c and Rattle commit 3237c1496bb7566637d2bacf51c67d8c984d4e56.

`specs/Lib.antt` defines ordered range validity, the complement spans, and the retained offset formula. `specs/Theorems.antt` proves complement coverage, preserved length, bounds, the retained position formula, and retained object bytes assuming the store faithfully copies the planned spans. `src/main.rt` implements validation, complement planning and relocation; normal `rattle_binary` builds enforce their contracts. No axioms or unproved functions are enabled.

The Python adapter sends unsigned64-bit range metadata to one native process per rewritten pack. The process returns copy spans and relocated offsets. Borg retains its existing store reads/writes, index updates, interruption handling and deletion order. Native stream parsing and Python integration are checked by tests; this is no proof of the whole storage system or of the Python implementation.

The initial relocation implementation scans the drop list for each retained object. It is a proof experiment and has quadratic worst-case metadata work; production performance has not been established.

Source, proof and test receipts are retained separately in the OD checkpoint. The compiler is the completed canonical source bootstrap, never the quarantined third-party binary.

Aided by Muse Spark, Codex, and Claude.

## Validation

After installing this checkout on x86-64 Linux, run the original compact tests:

```sh
python -m pytest -q -o addopts= src/borg/testsuite/repository_test.py -k compact_pack
python -m pytest -q -o addopts= src/borg/testsuite/archiver/compact_cmd_test.py
python contrib/rattle-compact-ranges/check.py
```

The standalone check covers2051 valid byte-preservation cases,8 invalid range cases and4 malformed protocol cases. It verifies the installed native artifact hash in its output. The mathematical proof is rebuilt through the ordinary `rattle_binary` target `//:compact_ranges`, using Bazel9.3.1, the pinned Rattle checkout at `../rattle`, its completed source-built compiler, and Rust nightly2026-08-15. The `.dev` target is insufficient for acceptance.

This draft currently ships an x86-64 Linux binary. Other architectures and operating systems require a matching proved build before this adapter can be used there.

## Proof and test boundaries

For ordered, disjoint drop ranges within the pack, the proved computational core returns precisely the complement spans and the retained-object offset formula. The specification also proves that retained object bytes match at their new positions, assuming the store faithfully copies those spans. It does not prove which objects Borg chooses to drop, the Python/stream bridge, storage persistence or crash safety.

The original test results are10 compact_pack cases plus79 compact command/GC cases (22 local,22 remote and35 direct cases), all passing. They include stored-pack/index readback and archive create/delete/compact/extract byte comparisons. All22 skips are frozen-binary variants reporting `No borg.exe binary available`; that packaging path was not built. The Rattle executable itself was built and exercised. These tests support the integration in their covered scenarios, not a whole-Borg correctness theorem.
