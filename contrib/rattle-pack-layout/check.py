"""Differential and protocol checks; these tests are not formal proofs."""

import itertools
import random
import struct
import subprocess
from borg.helpers.errors import IntegrityError
from borg.rattle_pack import check_pack_layout, _BINARY


def original_check_pack_objects(pack_hex, obj_ranges, pack_size):
    """Validate a pack's indexed objects against the pack's file size.

    obj_ranges: the offset-ordered (obj_offset, obj_size) ranges of the pack's indexed objects.
    An overlap between objects, or an object claiming to end past the pack file (pack_size bytes),
    means index corruption and raises IntegrityError.
    """
    covered = 0
    for offset, size in obj_ranges:
        if offset < covered:
            raise IntegrityError(
                f'pack {pack_hex}: overlapping objects at offset {offset} (index corruption), run "borg check"'
            )
        covered = offset + size
    if covered > pack_size:
        raise IntegrityError(
            f'pack {pack_hex}: object extends past end of file at offset {covered} (index corruption), run "borg check"'
        )


def outcome(function, ranges, length):
    try:
        function("trial", iter(ranges), length)
    except IntegrityError as exc:
        return str(exc)
    return None


def main():
    rng = random.Random(60918)
    pairs = [(0, 0), (0, 1), (1, 0), (1, 2), (3, 0), (4, 1)]
    cases = [(n, list(rs)) for n in range(5) for rs in itertools.product(pairs, repeat=2)]
    cases += [(n, []) for n in [0, 1, 2**64 - 1]]
    cases += [(n, [(0, 0), (n, 0)]) for n in [0, 1, 4]]
    cases += [(2**64 - 1, [(2**32 - 1, 2**32 - 1)])]
    for _ in range(600):
        n = rng.randrange(30)
        ranges = [(rng.randrange(35), rng.randrange(8)) for _ in range(rng.randrange(9))]
        if rng.randrange(2):
            ranges.sort()
        cases.append((n, ranges))
    for length, ranges in cases:
        expected = outcome(original_check_pack_objects, ranges, length)
        actual = outcome(check_pack_layout, ranges, length)
        assert actual == expected, (length, ranges, expected, actual)
    domain = [
        (-1, []),
        (2**64, []),
        (0, [(-1, 0)]),
        (0, [(0, -1)]),
        (2**64 - 1, [(2**32, 0)]),
        (2**64 - 1, [(0, 2**32)]),
    ]
    for length, ranges in domain:
        assert outcome(check_pack_layout, ranges, length) is not None
    u = 2**64 - 1
    core_cases = [
        (u, [(u, 0)]),
        (u, [(u, 1)]),
        (u, [(u - 1, 1)]),
        (u, [(0, u), (u, 0)]),
        (u, [(0, u), (u - 1, 0)]),
        (0, [(u, u)]),
    ]
    for length, ranges in core_cases:
        request = struct.pack("<QQ", length, len(ranges)) + b"".join(struct.pack("<QQ", *pair) for pair in ranges)
        expected = outcome(original_check_pack_objects, ranges, length)
        process = subprocess.run([str(_BINARY)], input=request, capture_output=True)
        assert process.returncode == (0 if expected is None else 2)
        assert not process.stdout and not process.stderr
    malformed = [b"", b"x", struct.pack("<QQ", 1, 1), struct.pack("<QQ", 1, 0) + b"x"]
    for request in malformed:
        assert subprocess.run([str(_BINARY)], input=request, capture_output=True).returncode == 1
    print(
        f"Passed {len(cases)} differential cases, {len(domain)} domain rejections, {len(core_cases)} u64 core cases and {len(malformed)} malformed protocol cases."
    )


if __name__ == "__main__":
    main()
