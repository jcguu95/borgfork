"""Bridge compact metadata to the proof-checked Rattle range planner."""

import struct
import subprocess
from pathlib import Path

from .helpers.errors import IntegrityError

_WORD = struct.Struct("<Q")
_RANGE = struct.Struct("<QQ")
_BINARY = Path(__file__).with_name("rattle_compact_ranges")


def plan_compaction(pack_size, drop_ranges, retained_ranges):
    """Return copy spans and relocated offsets; pack bytes stay in the store."""
    try:
        request = bytearray(struct.pack("<QQQ", pack_size, len(drop_ranges), len(retained_ranges)))
        for offset, size in drop_ranges:
            request.extend(_RANGE.pack(offset, size))
        for offset, size in retained_ranges:
            request.extend(_RANGE.pack(offset, size))
    except (struct.error, OverflowError) as exc:
        raise IntegrityError("compact range metadata is outside the unsigned 64-bit domain") from exc
    try:
        process = subprocess.run([str(_BINARY)], input=request, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as exc:
        raise IntegrityError(f"cannot execute the Rattle compact planner: {exc}") from exc
    if process.returncode:
        raise IntegrityError(f"Rattle compact planner rejected range metadata (exit {process.returncode})")
    response = process.stdout
    if len(response) < 16:
        raise IntegrityError("Rattle compact planner returned an incomplete header")
    span_count, retained_count = _RANGE.unpack_from(response)
    if span_count > len(drop_ranges) + 1 or retained_count != len(retained_ranges):
        raise IntegrityError("Rattle compact planner returned invalid counts")
    if len(response) != 16 + 16 * span_count + 8 * retained_count:
        raise IntegrityError("Rattle compact planner returned an invalid response length")
    spans = list(_RANGE.iter_unpack(response[16 : 16 + 16 * span_count]))
    offsets = [value for (value,) in _WORD.iter_unpack(response[16 + 16 * span_count :])]
    return spans, offsets
