#!/usr/bin/env python3
"""make.fun entry for news-image-20261126.

Publishes the artwork that ships beside this script (``entry.png``, drawn by
``generate_image.py`` from the news of Thursday 26 November 2026) into the
directory the competition harness watches, ``$MAKEFUN_OUTPUT_DIR`` or
``/output`` when that variable is unset.

The published file must pass the submission gate before it is allowed to
appear, so the artwork is loaded once, checked in memory, and only then
staged and renamed into place. Nothing outside the Python standard library is
used, no network is touched, and the emitted bytes are a byte-for-byte copy of
the artwork, so repeated runs are identical.
"""

from __future__ import annotations

import hashlib
import os
import struct
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# Gate limits. The artwork is only 1024x1024 and well under a megabyte, so
# these are the hard ceilings declared by the competition.
# --------------------------------------------------------------------------
SIGNATURE = b"\x89PNG\r\n\x1a\n"
BYTE_CEILING = 1 << 20      # 1 MiB of encoded image
EDGE_CEILING = 1024         # 1024 px on either axis
IHDR_BODY = 13              # IHDR payload: w, h, depth, colour, comp, filt, inter
IEND_TAIL = len(SIGNATURE) + 2 * (4 + 4 + 4)  # signature + one chunk's worth

DEFAULT_OUTPUT = Path("/output")
ARTWORK = "entry.png"
STAGING = ARTWORK + ".partial"


class Refused(Exception):
    """The artwork cannot be published; the run exits non-zero."""


def read_artwork(repo: Path) -> bytes:
    """Return the artwork's bytes, or raise :class:`Refused`."""
    source = repo / ARTWORK
    try:
        payload = source.read_bytes()
    except FileNotFoundError:
        raise Refused(f"{ARTWORK} is not present next to main.py") from None
    except OSError as exc:
        raise Refused(f"{ARTWORK} cannot be read: {exc.strerror or exc}") from None

    if not payload:
        raise Refused(f"{ARTWORK} is empty")
    if len(payload) > BYTE_CEILING:
        raise Refused(
            f"{ARTWORK} is {len(payload)} bytes; the gate accepts at most "
            f"{BYTE_CEILING}"
        )
    return payload


def check_signature(payload: bytes) -> None:
    if len(payload) < len(SIGNATURE) or payload[: len(SIGNATURE)] != SIGNATURE:
        raise Refused("the file does not open with the 8-byte PNG signature")


def walk_chunks(payload: bytes) -> None:
    """Confirm every chunk is structurally sound and that IEND ends the file.

    Each chunk is ``length | type | data | CRC``; lengths are big-endian and
    exclude the length, type and CRC fields. Walking to the end catches a
    truncated download as well as a missing IEND chunk.
    """
    cursor = len(SIGNATURE)
    total = len(payload)
    if total < IEND_TAIL:
        raise Refused("the file is too short to hold a PNG chunk")

    first = True
    while True:
        if cursor + 12 > total:
            raise Refused("a chunk header runs past the end of the file")
        (length,) = struct.unpack(">I", payload[cursor : cursor + 4])
        kind = payload[cursor + 4 : cursor + 8]
        if not kind.strip(b" ") or not all(
            65 <= byte <= 90 or 97 <= byte <= 122 for byte in kind
        ):
            raise Refused(f"chunk at offset {cursor} has a malformed type")

        if first:
            if kind != b"IHDR":
                raise Refused("the first chunk is not IHDR")
            if length != IHDR_BODY:
                raise Refused(f"IHDR payload is {length} bytes, expected {IHDR_BODY}")
            first = False

        cursor += 12 + length
        if cursor > total:
            raise Refused(f"chunk {kind.decode('ascii')} extends past the end")
        if kind == b"IEND":
            break

    if first:
        raise Refused("no IHDR chunk was found")
    if cursor != total:
        raise Refused(f"{total - cursor} trailing bytes follow the IEND chunk")


def check_dimensions(payload: bytes) -> tuple[int, int]:
    """Read width and height out of IHDR and apply the pixel ceilings."""
    width, height = struct.unpack(">II", payload[16:24])
    for label, value in (("width", width), ("height", height)):
        if value == 0:
            raise Refused(f"{label} is zero")
        if value > EDGE_CEILING:
            raise Refused(
                f"{label} is {value} px; the gate accepts at most {EDGE_CEILING}"
            )
    return width, height


def gate(payload: bytes) -> tuple[int, int]:
    """Run every check, returning the dimensions of an acceptable artwork."""
    check_signature(payload)
    walk_chunks(payload)
    return check_dimensions(payload)


def output_dir() -> Path:
    override = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(override) if override else DEFAULT_OUTPUT


def publish(payload: bytes, target_dir: Path) -> Path:
    """Stage the bytes beside their destination, then atomically swap them in."""
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise Refused(f"cannot create {target_dir}: {exc.strerror or exc}") from None
    if not target_dir.is_dir():
        raise Refused(f"{target_dir} exists but is not a directory")

    destination = target_dir / ARTWORK
    staged = target_dir / STAGING
    try:
        with open(staged, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(staged, destination)
    except OSError as exc:
        try:
            staged.unlink()
        except OSError:
            pass
        raise Refused(f"cannot publish {destination}: {exc.strerror or exc}") from None
    return destination


def main(argv: list[str]) -> int:
    del argv  # this entry point takes no arguments
    repo = Path(__file__).resolve().parent
    try:
        payload = read_artwork(repo)
        width, height = gate(payload)
        destination = publish(payload, output_dir())
    except Refused as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 1
    sys.stdout.write(
        f"{destination} written: {width}x{height}, {len(payload)} bytes, "
        f"sha256 {hashlib.sha256(payload).hexdigest()}\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
