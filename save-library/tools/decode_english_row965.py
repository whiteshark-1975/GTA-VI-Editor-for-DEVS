"""Decode the row 965 English 0DRP resource as 32-bit text labels."""

import argparse
import json
import struct
from pathlib import Path


VIRTUAL_BASE = 0x50000000
ENTRY = struct.Struct("<IIII")
DESCRIPTOR = struct.Struct("<IIQ")
QWORD = struct.Struct("<Q")
PREFIX = 0x10
BUCKET_SIZE = 0x110


def _unpack(fmt, data, at):
    if not 0 <= at <= len(data) - fmt.size:
        raise ValueError(f"Entry outside the resource at {at:#x}")
    return fmt.unpack_from(data, at)


def _regions(data):
    if data[0x20:0x24] != b"0DRP":
        raise ValueError("Missing 0DRP signature")

    pointer, = _unpack(QWORD, data, 0x48)
    directory = pointer - VIRTUAL_BASE + PREFIX
    last, = _unpack(QWORD, data, 0x18)
    if directory + 5 * DESCRIPTOR.size != last - VIRTUAL_BASE:
        raise ValueError("Unexpected resource directory")

    descriptors = [_unpack(DESCRIPTOR, data, directory + i * DESCRIPTOR.size) for i in range(6)]
    if tuple(kind for kind, _, _ in descriptors) != (0xA8478889, 0x99331089, 0x101, 16, 16, 16):
        raise ValueError("Unsupported resource directory layout")

    def region(index):
        _, size, pointer = descriptors[index]
        start = pointer - VIRTUAL_BASE + PREFIX
        end = start + size
        if not 0 <= start < end <= directory:
            raise ValueError(f"Invalid resource span for descriptor {index}")
        return start, end

    ids, index = region(2), region(0)
    pages = {kind: region(kind - 1) for kind in (4, 5, 6)}
    ordered = [ids, pages[4], pages[5], index, pages[6]]
    if any(left[1] > right[0] for left, right in zip(ordered, ordered[1:])):
        raise ValueError("Overlapping resource spans")
    if ids[1] - ids[0] != 4096 * BUCKET_SIZE or (index[1] - index[0]) % ENTRY.size:
        raise ValueError("Unexpected identifier or string index size")
    return ids, index, pages


def _ids(data, span):
    ids = []
    for bucket in range(*span, BUCKET_SIZE):
        empty_seen = False
        for lane, low in enumerate(data[bucket:bucket + PREFIX]):
            at = bucket + PREFIX + lane * ENTRY.size
            ident, reserved, low_ordinal, high_ordinal = ENTRY.unpack_from(data, at)
            if low == 0x80:
                if ident or reserved or low_ordinal or high_ordinal:
                    raise ValueError(f"Nonempty padding at {at:#x}")
                empty_seen = True
                continue
            ordinal = (high_ordinal << 8) | (low_ordinal >> 24)
            if (empty_seen or ident & 0x7F != low or reserved != 0
                    or low_ordinal & 0xFFFFFF != 1 or ordinal != len(ids)):
                raise ValueError(f"Invalid table entry at {at:#x}")
            ids.append(ident)
    if len(set(ids)) != len(ids):
        raise ValueError("Repeated 32-bit identifiers")
    return ids


def _texts(data, span, pages):
    next_text = {number: start for number, (start, _) in pages.items()}
    result = []
    for at in range(*span, ENTRY.size):
        a, b, low, high = ENTRY.unpack_from(data, at)
        packed = low | (high << 32)
        number = packed & 0xFFFFF
        if a or b or number not in pages:
            raise ValueError(f"Unsupported text index entry at {at:#x}")
        page_start, page_end = pages[number]
        start = page_start + (packed >> 20)
        if start != next_text[number] or start >= page_end:
            raise ValueError(f"Invalid string start at {at:#x}")
        end = data.find(b"\x00", start, page_end)
        if end == -1:
            raise ValueError(f"Unterminated string at {start:#x}")
        result.append(data[start:end].decode("utf-8"))
        next_text[number] = end + 1

    for number, (_, end) in pages.items():
        if any(data[next_text[number]:end]):
            raise ValueError(f"Unindexed bytes at the end of text page {number}")
    return result


def decode(data: bytes) -> dict[str, str]:
    """Return the exact English text keyed by eight lowercase hexadecimal digits."""
    ids_span, index, pages = _regions(data)
    ids = _ids(data, ids_span)
    strings = _texts(data, index, pages)
    if len(ids) != len(strings):
        raise ValueError("Identifier and text index lengths disagree")
    return {f"{ident:08x}": text for ident, text in zip(ids, strings, strict=True)}


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=folder / "0x0691181643bace08-row-965.raw.bin")
    parser.add_argument("output", type=Path, nargs="?", default=folder / "labels.json")
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("The output must differ from the input")
    result = decode(args.input.read_bytes())
    args.output.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(f"Decoded {len(result):,} labels ({sum(not value for value in result.values())} empty).")


if __name__ == "__main__":
    main()
