import itertools, struct, subprocess, json, pathlib, hashlib
import borg.rattle_compact as bridge

cases = 0
for n in range(11):
    original = bytes(range(n))
    for bits in itertools.product([False, True], repeat=n):
        drops = []
        i = 0
        while i < n:
            if not bits[i]:
                i += 1
                continue
            j = i + 1
            while j < n and bits[j]:
                j += 1
            drops.append((i, j - i))
            i = j
        kept = [(i, 1) for i in range(n) if not bits[i]]
        spans, offsets = bridge.plan_compaction(n, drops, kept)
        actual = b"".join(original[s : s + z] for s, z in spans)
        expected = bytes(i for i in range(n) if not bits[i])
        assert actual == expected, (n, bits, spans)
        assert len(actual) == n - sum(z for _, z in drops)
        for (old, size), new in zip(kept, offsets):
            assert actual[new : new + size] == original[old : old + size]
        cases += 1
for n, drops, kept in [
    (0, [], []),
    (10, [(0, 0), (3, 0), (3, 2), (10, 0)], [(0, 3), (5, 5), (10, 0)]),
    (2**64 - 1, [(1, 1)], [(0, 1), (2, 2), (2**64 - 1, 0)]),
    (2**64 - 1, [(0, 2**64 - 1)], []),
]:
    spans, offsets = bridge.plan_compaction(n, drops, kept)
    assert sum(z for _, z in spans) == n - sum(z for _, z in drops)
    assert offsets == [o - sum(z for s, z in drops if s < o) for o, _ in kept]
    cases += 1
invalid = [
    (10, [(5, 2), (4, 1)], []),
    (10, [(1, 5), (3, 2)], []),
    (10, [(9, 2)], []),
    (10, [(11, 0)], []),
    (10, [(1, 2)], [(2, 1)]),
    (10, [(1, 2)], [(2, 0)]),
    (10, [], [(9, 2)]),
    (-1, [], []),
]
for args in invalid:
    try:
        bridge.plan_compaction(*args)
    except bridge.IntegrityError:
        pass
    else:
        raise AssertionError(("accepted invalid", args))
for data in [b"", b"\0" * 23, struct.pack("<QQQ", 1, 2, 0), struct.pack("<QQQ", 1, 0, 0) + b"x"]:
    assert subprocess.run([str(bridge._BINARY)], input=data, capture_output=True).returncode != 0
print(
    json.dumps(
        {
            "status": "PASSED",
            "byte_preservation_cases": cases,
            "invalid_metadata_cases": len(invalid),
            "malformed_protocol_cases": 4,
            "installed_binary_sha256": hashlib.sha256(bridge._BINARY.read_bytes()).hexdigest(),
        },
        indent=2,
    )
)
