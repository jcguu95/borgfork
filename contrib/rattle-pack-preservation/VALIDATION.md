# Checked conditional preservation theorem

The ordinary Rattle build accepted Model, Plan, Storage, Frame, Theorem and both concrete example modules. The final `dream-theorem` guarantees every needed object's original size, an existing bounded final index location, and actual `Some` reads of the independent original stored bytes. The general theorem covers all selected retained objects through either a covering copy or their own untouched-pack frame; it does not require re-copying the entire repository.

Three parseable metadata corruptions were rejected: destination offset +1, retaining the old index location, and containment of the object start without its end. Their failures include genuine arithmetic counterexamples/type mismatches, not parser/scope errors. The exact original source snapshot was restored and a further ordinary build exited0. All final checker-input hashes match the successful positive proof. No axiom, hole, or unproved bypass was added.

Concrete accepted witnesses exercise a nonempty cross-pack move with the old pack deleted, a zero-length object moved to the destination EOF with a valid present location, and an untouched nonempty object while unrelated storage changes. Expected bytes are specified independently, rather than extracted from the final store. These witnesses demonstrate that the premises can hold together; they are not a complete two-pack Borg merge instance or proof that an empty byte sequence is a valid serialized Borg object.

## Explicit remaining premises

Initial expected-object observations, known retained objects, and needed → keep soundness are required. They are not sufficient alone: the plan must match original locations, cover affected objects with correctly translated copies, update retained index entries, and classify the others as unplanned. The final store must satisfy requested copies, including destination presence/bounds, and preserve each unplanned retained object's own pack.

These structural metadata/final-storage/frame obligations are not the desired object-read conclusion. The proof derives that conclusion from them. Faithfulness concerns the final store after deletion/overwrite; an intermediate write receipt alone is insufficient. Copy byte equality can be None=None outside retained objects, but initial object correctness supplies actual Some source bytes for every retained object byte, and location/existence/bounds remain even when object length is zero.

Actual Borg planner refinement, real storage/index/deletion execution, reachability marking, cleanup/global index validity, non-overlap/authentication, index encoding, persistence and crash recovery remain separate obligations. `index-correct` here concerns the independently expected objects, not every possible index entry. Dropped index entries are unconstrained and may be removed. Exact stored-byte preservation covers byte-copy compact/merge semantics; transform/recompression needs a separate decoded-content theorem.

This is a checked conditional parent theorem, not a new Borg implementation, proof that every concrete Borg operation satisfies its premises, or whole-product correctness. Previous pack-layout and compact results were preserved without rebuild/retest.

See [VALIDATION.json](VALIDATION.json) for exact hashes, [SOURCES.md](SOURCES.md) for read primary-code excerpts, and [audit/SEMANTIC-AUDIT.md](audit/SEMANTIC-AUDIT.md) for the scope audit. Five previously completed executable countermodels concern the historical underdefined draft, not discovered Borg bugs; they were not replayed.

Aided by Muse Spark, Codex, and Claude.
