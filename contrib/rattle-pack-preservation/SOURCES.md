# Primary source excerpts

Borg609e3c18f6bd233b92786f62388b40430671314c, src/borg/repository.py. These excerpts were actually read to compare the abstract metadata/copy/index/delete interface. They motivate the custom contract; they are not a verification of Python or a textbook-backed mathematical claim.

Lines 2310–2335; excerpt SHA-256 d036bd60c628bc998fc1c6da8a4052339c9d35ed8d82cb286baf6fb529e6176b:

```python
        pack_key = "packs/" + bin_to_hex(pack_id)

        assert keep_ids & drop_ids == set(), "an id cannot appear in both keep_ids and drop_ids"

        # collect every listed object's range, tagged with whether it is kept, ordered by offset.
        located = []  # (obj_offset, obj_id, obj_size, keep)
        for obj_id in keep_ids | drop_ids:
            keep = obj_id in keep_ids
            entry = chunks[obj_id]
            assert entry.pack_id == pack_id, f"{bin_to_hex(obj_id)} is not in pack {bin_to_hex(pack_id)}"
            located.append((entry.obj_offset, obj_id, entry.obj_size, keep))
        located.sort()

        # validate the listed objects. an overlap is index corruption; so is an object ending past
        # the pack file: store.defrag would short-read it into a truncated object in the new pack,
        # then the intact source pack is deleted.
        pack_size = self.store.info(pack_key).size
        obj_ranges = [(offset, size) for offset, _, size, _ in located]
        check_pack_objects(bin_to_hex(pack_id), obj_ranges, pack_size)

        # record the dropped objects' byte ranges; every other byte (kept objects and gaps that no
        # index entry covers) is copied into the new pack unchanged. superseded duplicates found in
        # the gaps are dropped along with them (see superseded_gap_ranges).
        drop_ranges = [(offset, size) for offset, _, size, keep in located if not keep]
        if superseded_ranges is None:
            reader = PackReader(store=self.store, pack_id=pack_id)
```

Lines 2355–2404; excerpt SHA-256 53d5eba3544523c56b3402ab96eab86aa3b7efeda0f974cad88edb0817752fce:

```python
            if offset > cursor:
                sources.append((pack_hex, cursor, offset - cursor))
            cursor = offset + size
        if cursor < pack_size:
            sources.append((pack_hex, cursor, pack_size - cursor))

        # write the new pack (named by the store hash of its content) from those spans before touching the index
        # or the old pack, so a failed read-back leaves everything unchanged. a span reading back short
        # (defrag raises ReadRangeError) means the pack file is truncated or corrupt.
        if sources:
            try:
                new_pack_id = hex_to_bin(self.store.defrag(sources, algorithm=STORE_HASH_NAME, namespace="packs"))
            except ReadRangeError as e:
                raise IntegrityError(f'pack {pack_hex}: {e}, run "borg check"') from e
        else:
            new_pack_id = None  # every byte was dropped: no replacement pack

        # the new pack is not in the index/ fragments yet, so they still match the store; deleting the old
        # pack makes them point at a deleted pack.
        if before_old_pack_delete is not None and new_pack_id != pack_id:
            before_old_pack_delete()

        for drop_id in drop_ids:  # remove dropped objects from the index
            del chunks[drop_id]

        if new_pack_id is None:  # nothing kept: drop the pack, no replacement
            self.store_delete(pack_key)
            return None, dropped_bytes

        # repoint kept objects at the new pack; an object's new offset is its old offset minus the
        # dropped bytes lying before it. both lists are offset-ordered, so a single walk over the
        # drop ranges keeps the running total of dropped bytes.
        new_locations = []
        dropped_before = 0
        di = 0
        for offset, obj_id, size, keep in located:
            while di < len(drop_ranges) and drop_ranges[di][0] < offset:
                dropped_before += drop_ranges[di][1]
                di += 1
            if keep:
                new_locations.append((obj_id, new_pack_id, offset - dropped_before, size))
        chunks.update_pack_info(new_locations)

        # delete the old pack last, after the new one is stored and indexed, so kept bytes are never the
        # only copy. with nothing dropped, defrag reproduced the pack (new_pack_id == pack_id) and
        # deleting it would drop what we kept, so skip.
        if new_pack_id != pack_id:
            self.store_delete(pack_key)
        return new_pack_id, dropped_bytes

```

Lines 2481–2509; excerpt SHA-256 6cce5a838686ac301bacb60d6c7e8f479f01eaf721306b00b00ac993012a0486:

```python
            try:
                new_pack_id = hex_to_bin(self.store.defrag(sources, algorithm=STORE_HASH_NAME, namespace="packs"))
            except ReadRangeError as e:  # a source pack shrank or is corrupt
                raise IntegrityError(f'merge_packs: {e}, run "borg check"') from e
            produced.add(new_pack_id)
            new_locations = []
            pack_base = 0
            for pid in batch:
                for offset, obj_id, size in per_pack[pid]:
                    new_locations.append((obj_id, new_pack_id, pack_base + offset, size))
                pack_base += pack_size[pid]
            chunks.update_pack_info(new_locations)
            # delete this batch's sources; skip any pack a batch reproduced (a one-pack batch hashes
            # to the same content-addressed name), which now holds the merged data.
            for pid in batch:
                if pid in produced:
                    continue
                try:
                    self.store_delete("packs/" + bin_to_hex(pid))
                except StoreObjectNotFound:
                    logger.warning(f"Pack {bin_to_hex(pid)} to merge was already gone.")
            pi.show(increase=1)
        pi.finish()

    def transform_pack(
        self, pack_id, ids, transform, *, validate, chunks=None, before_change=None, untrusted_pack_ids=frozenset()
    ):
        """Rewrite pack <pack_id>, passing each indexed object's bytes through <transform>.

```

Observed sequence: compute copy sources, defrag, apply retained index locations, then delete old source packs; compact also removes dropped index entries. The abstract parent constrains only retained index entries, so cleanup is allowed. Final-store faithfulness includes the post-deletion state; intermediate copying alone does not discharge it. Actual code refinement remains unproved.

Aided by Muse Spark, Codex, and Claude.
