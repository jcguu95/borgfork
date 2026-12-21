# Semantic audit: successful pack reorganization

Status: current theorem semantically reviewed and ordinary Rattle proof builds checked, including concrete witnesses and three deliberate proof rejections followed by exact source restoration. Historical draft counterexamples are not claims that Borg has these bugs.

The historical `DreamGoal` quantifies over arbitrary `Reorganizes`. Choosing this relation to be always true makes the goal false. A content-preservation proof requires structural planning and index-transition premises, not just storage-copy faithfulness.

## Necessary distinctions

- Original expected bytes are independent of the final state.
- `IndexCorrect` must provide a real source location, matching object length, an existing bounded pack, and `Some expected_byte` for every in-range byte.
- Every selected retained object must have a move in the plan. A policy saying `needed → keep` does not supply that move.
- The destination offset must be derived from the copy interval containing the source object. Actual destination index updates must be generated from or match that plan.
- Copy faithfulness describes only the requested byte spans. It does not show that requested spans cover retained objects or that later deletion/overwrite preserves destination bytes.
- The faithful-copy premise is about the final store, after any deletion. If it were about an intermediate store, a separate no-overwrite/no-delete result would be needed.
- Zero-length objects require a destination location and an existing pack with valid endpoint even though their byte equality premise is vacuous.
- The abstract model concerns stored object bytes; plaintext identity, authentication, reachability marking, on-disk index encoding, real storage behavior, and crash recovery remain separate obligations.

## Concrete counterexamples to insufficient premises

1. Omitted index update: copy byte 65 from pack A offset 0 into B offset 0 faithfully, delete A, leave index pointing to A. Old index was correct and copying was faithful; retained read is `None`.
2. Wrong new offset: copy the same byte into B offset 0; index points to B offset 1. Faithful copy does not establish a correct index offset.
3. Missing coverage: execute an empty copy plan and delete the source. Faithful-copies of an empty list holds; no retained bytes survive.
4. Zero-length object: no bytes need copying, but deleting its source and leaving its old index makes the object absent. A byte-only theorem cannot detect this.
5. Intermediate-only faithfulness: copy to B correctly, then delete B. An intermediate copy receipt holds but the final read fails.

These demonstrate why `Reorganizes` must be a concrete relation rather than a synonym for successful preservation. The chosen proof should derive the final object read from plan completeness, a pure index update, copy containment/translation, source correctness, and final-store faithfulness.

Aided by Muse Spark, Codex, and Claude.

## Model review after API lock

The concrete model uses `Store = PackId → Option Pack`, with `Pack = (length, offset → Option byte)`. A missing pack is distinct from a present zero-length pack; reads are guarded by the declared pack length. Per-byte optional contents permit corrupt/missing bytes without forcing them to be valid. The initial `object-correct` predicate must rule out such holes for every byte of each expected object.

`object-correct` also requires an index location, exact size, a present pack, and a legal endpoint. Those obligations are included even for zero-length objects. Byte values are mathematical naturals, constrained below 256 for the original expected bytes; the transfer proof preserves those values.

`plan-complete moved plan copies` provides a structural copy witness for every affected object; `plan-sources` ties each move's old location to the original index. Every retained object is classified either as affected or as having no move. Neither condition mentions final bytes. `apply-index` is a defined metadata update rather than an assumption that final reads succeed. Copy containment and `destination-for` state exact interval arithmetic, and the storage lemmas bridge these to successful reads.

This is an exact stored-byte preservation goal for compact/merge. It does not apply unchanged to transforms that recompress or reencrypt objects, whose stored bytes can change while decoded plaintext remains equal.

## Current main theorem review

`retained-index-transition` is the specialized all-retained-objects-moved case. Its index equality is required only for retained IDs. Dropped index entries may be removed without violating this relation. It contains no byte-preservation conclusion.

The general `retained-reorganization-preserved` theorem separates affected objects from untouched objects. `plan-complete moved plan copies` covers only affected objects. The classification premise gives every retained object either an affected witness or a proof that its plan entry is `none`. `retained-index-update` constrains only retained index entries. `untouched-pack-frame` preserves only each untouched retained object's source pack. There is no assumption that the entire repository store is unchanged or that every repository object gets copied.

In the affected branch, the proof identifies the original indexed location by uniqueness, transports its size, obtains destination existence/bounds from the requested copy, and transfers each actual `Some expected_byte` through final-store faithfulness. In the untouched branch, `unplanned-object-correct` combines the defined no-move index update with the object's own pack frame. Both branches retain a real location, exact object size, a present bounded pack, and actual byte reads. This includes zero-length objects: their byte quantification is empty, but location/existence/bounds obligations remain.

`dream-theorem` additionally applies `retention-sound needed keep`, so every needed object is covered by the retained theorem. The general theorem already guarantees preservation of every selected retained object; the named dream theorem gives the policy consequence for needed objects. Extra retained objects are permitted.

## Final-store and deletion scope

`copy-faithful` concerns the final store, after any deletion or overwrite. It requires the destination pack to exist and contain the complete requested destination interval. Its byte-equality clause is indexed by copy positions, not object IDs or final index reads. The initial object's actual `Some` source bytes, containment arithmetic, and index-update lemmas derive the final object reads. Thus optional `None = None` copy reads do not establish preservation of a real object byte.

The model leaves dropped IDs and their final index entries unconstrained. Actual cleanup may remove them, but correctness of that cleanup is not proved. The proof does not define storage execution, physical disk persistence, authentication, reachability analysis, or crash recovery. It is a conditional abstract preservation theorem for compact/merge stored bytes, not a proof that Borg's implementation satisfies every premise.

## Checked nonvacuity witnesses

- A moved zero-length object at a nonzero offset: no byte-equality obligation, but the final index location and destination pack endpoint must be present and legal.
- A nonempty untouched object in one pack while an unrelated pack changes: the local frame proves preservation without a whole-store equality premise.
- A nonempty object moved across two pack identifiers: the source index, copy containment, destination index, and actual `Some byte` transfer are all exercised.

A concrete nonempty cross-pack move is checked in `specs/Examples.antt`. The untouched nonempty-object and moved zero-length endpoint witnesses are checked in `specs/StorageExamples.antt`. The zero-length witness is a defensive abstract-model case, not a claim that a zero-length byte sequence is a valid serialized Borg object. Actual full two-pack merge instantiation remains separate from the one-object cross-pack witness.

## Verification receipts

- Base ordinary proof: `jobs/reorganization-base-positive-proof.json`.
- Ordinary proof including examples: `jobs/reorganization-examples-positive-proof.json`; StorageExamples source hash f561f8bcaf5ab831fc7cd8b930c13f026f564154cfd8ae5b99dc1dd59d5925fa.
- Negative checks: `jobs/reorganization-negative-checks-receipt.json`. Wrong destination offset, omitted index update, and missing end-coverage each failed with actual proof/type refusals and mathematical countermodels, rather than parser/scope errors.
- Restored ordinary proof: `jobs/bazel-reorganization-build-receipt.json`, exit 0, all source hashes equal the positive source snapshot. Actual restored log: `jobs/reorganization-build-20261221T043343227318Z.log`.
- Persistent independent audit: `reorganization-storage-negative-audit-g2.json`; checked Storage/Frame/examples receipts also saved under `reorganization-storage-*`.

No additional axioms, unproved flags, or holes were found in the project sources. This verification establishes the abstract conditional theorem and its witnesses; it does not discharge the explicitly listed real Borg/storage/reachability obligations.
