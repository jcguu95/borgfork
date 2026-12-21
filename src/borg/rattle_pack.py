"""Tested Python/stdio bridge to the proof-checked pack layout validator."""

import struct
import subprocess
from pathlib import Path

from .helpers.errors import IntegrityError

_RANGE = struct.Struct("<QQ")
_BINARY = Path(__file__).with_name("rattle_pack_layout")
_U32_MAX = (1 << 32) - 1
_U64_MAX = (1 << 64) - 1


def check_pack_layout(pack_hex, obj_ranges, pack_size):
    """Validate one pack's index metadata; pack bytes are never passed to Rattle."""
    ranges = list(obj_ranges)
    if not isinstance(pack_size, int) or not 0 <= pack_size <= _U64_MAX:
        raise IntegrityError(f"pack {pack_hex}: pack size is outside the unsigned 64-bit domain")
    request = bytearray(_RANGE.pack(pack_size, len(ranges)))
    for offset, size in ranges:
        if (
            not isinstance(offset, int)
            or not isinstance(size, int)
            or not (0 <= offset <= _U32_MAX and 0 <= size <= _U32_MAX)
        ):
            raise IntegrityError(f"pack {pack_hex}: index metadata is outside the unsigned 32-bit domain")
        request.extend(_RANGE.pack(offset, size))
    try:
        process = subprocess.run([str(_BINARY)], input=request, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as exc:
        raise IntegrityError(f"pack {pack_hex}: cannot execute the Rattle pack validator: {exc}") from exc
    if process.stdout or process.stderr:
        raise IntegrityError(f"pack {pack_hex}: Rattle pack validator returned unexpected output")
    if process.returncode == 0:
        return
    if process.returncode != 2:
        raise IntegrityError(f"pack {pack_hex}: Rattle pack validator failed (exit {process.returncode})")
    # Format Borg's existing corruption diagnostics only after Rattle rejects.
    # Acceptance is decided solely by the verified core; this diagnostic path is tested.
    covered = 0
    for offset, size in ranges:
        if offset < covered:
            raise IntegrityError(
                f'pack {pack_hex}: overlapping objects at offset {offset} (index corruption), run "borg check"'
            )
        covered = offset + size
    if covered > pack_size:
        raise IntegrityError(
            f'pack {pack_hex}: object extends past end of file at offset {covered} (index corruption), run "borg check"'
        )
    raise IntegrityError(f"pack {pack_hex}: Rattle pack validator rejected valid metadata")
