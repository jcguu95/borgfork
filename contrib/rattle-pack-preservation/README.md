# Conditional preservation after pack reorganization

The ordinary Rattle proof build has accepted the conditional parent theorem and concrete witnesses. Three parseable metadata corruptions were rejected and the exact original sources were restored and accepted again. The proof container models byte-preserving reorganization, such as compact and merge. It is not a replacement for `Repository.compact_pack`, `merge_packs`, or the storage implementation. No proof of Borg's Python, disk persistence, index serialization, authentication, crash recovery, or whole-product correctness is claimed.

## Target and concrete observations

For each retained object, the final index must contain a location of the original size in an existing pack, with its endpoint within that pack. Every byte read through that final index must be `Some` of the independent original byte. This also checks the existence and location of empty objects. `Expected` is independent of the final state. Byte values are natural numbers with the original correctness premise constraining them below 256.

`index-correct` here means correctness of observations for independently expected objects, not all-index-entry completeness, non-overlap, object-ID authentication, or valid serialized Borg headers. The abstract state is an index function and a store function. Packs have a length and optional byte data; reads check pack existence, object bounds, and pack bounds. This is a mathematical observation model, not an instruction to materialize the whole repository in memory.

## Lemma decomposition

1. Unique index location from two successful lookups.
2. A retained byte lies inside its covering copy span.
3. Source and destination offsets agree with the copy-relative position.
4. Pure index application points a moved object to the new location.
5. A contained object's destination pack exists and has sufficient length.
6. Final-store copy faithfulness transfers the source `Some` byte to the destination.
7. A moved object has a correct final index location and every original byte.
8. Retained-object completeness assembles the object results.
9. A sound retention policy extends the result to every needed object.
10. Frame reasoning preserves objects in packs untouched by the reorganization.

## Assumptions that must remain visible

Initial index correctness provides successful original observations. Every selected object must be known to the original object model. The retention policy covers every needed object. Metadata planning must cover each affected retained object, use its actual original index location, and derive its destination location from a copy containing it. Final index updates must match the plan for retained objects. Unaffected objects require a frame condition. Final storage must satisfy the specified copy spans, including destination existence and bounds.

Metadata correctness is a separate premise to be discharged by component proofs. It is not a consequence of copy faithfulness. The theorem must not be advertised as having proved arbitrary planners correct under only initial correctness, retention correctness, and faithful copying. The successful transition relation describes the abstract retained-object interface, not the full Borg execution. Unretained index entries and their deletion are outside the preservation observation, and must be handled by a separate cleanup specification.

Copy faithfulness concerns the final store after deletion or overwrites. If an implementation guarantees it only immediately after a write, preservation through subsequent operations remains an additional obligation. Compatible copy spans and actual successful executions are not implied merely by accepting a plan.

`transform_pack` can change stored bytes through recompression or re-encryption. Its appropriate target would be decoded plaintext preservation, with separate decoder and authentication semantics. This theorem does not silently include it.

## Connection to inspected Borg code

Primary source: Borg commit `609e3c18f6bd233b92786f62388b40430671314c`, plus the completed compact experiment in own-fork PR1. Actually inspected `repository.py` methods `compact_pack` and `merge_packs`, and `archiver/compact_cmd.py` classification, keep/drop collection, index invalidation and update calls. Source excerpts are saved as receipts. The observed implementation copies retained spans or whole packs, updates retained locations, and deletes old packs. These observations motivate the model; they do not constitute a refinement proof.

The original compact planner and pack-layout validator are independently proved components. Their contracts can help discharge structural metadata premises. No formal connection between those existing modules and this entire parent theorem is claimed until an explicit composition proof is provided.

## Validation and reproducibility

The ordinary `bazel build //:reorganization` accepted these exact source modules using the official Rattle checkout at commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` and its source-built stage5 compiler. The compiler SHA-256 is `8f5140d09f7489eb9b32af216e8c6eacdf1c604f44d6a2401d414d3f1dbc3502`. `VALIDATION.json` records the checked source hashes and positive/negative results. This contribution only adjusts the relative `local_path_override` to its location under `contrib`; the mathematical modules are unchanged.

To build, provide the pinned, bootstrapped official Rattle checkout as a sibling of this Borg checkout named `rattle` (the module points to `../../../rattle/rattle`), or override the Rattle module path. From this directory, run `bazel build //:reorganization` with the pinned toolchain. No custom axioms, holes, or unproved modules are enabled. A `.dev` invocation is not a proof verdict.

`retained-reorganization-preserved` composes moved and untouched branches; `dream-theorem` applies the needed → keep policy and guarantees every needed object. `retained-index-transition` is only the specialized all-selected-objects-moved relation; the general theorem uses retained-index-update and local frames.

The accepted examples include a real nonempty cross-pack move with old-pack deletion, a zero-length object at the destination EOF, and a nonempty untouched object while an unrelated pack changes. The cross-pack witness is not a complete two-pack Borg merge instance. A zero-length modeled object is a defensive semantic boundary case, not proof that an empty byte string is a valid serialized Borg object.

Five executable countermodels under `audit/` demonstrate why the historical underdefined target is insufficient. They are counterexamples to missing premises, not discovered Borg bugs.

Aided by Muse Spark, Codex, and Claude.

See [VALIDATION.md](VALIDATION.md) and [VALIDATION.json](VALIDATION.json) for exact proof receipts and remaining premises. No new Borg adapter or implementation replacement was made in this parent-theorem task.
