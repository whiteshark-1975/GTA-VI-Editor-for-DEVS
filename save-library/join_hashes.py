"""Rebuild the original single TSV from both published parts."""
from pathlib import Path
import hashlib

def main():
    folder = Path(__file__).resolve().parent / "generated"
    first, second = [(folder / f"hashes-and-pairings-{i}.tsv").read_bytes() for i in (1, 2)]
    header, sep, body = second.partition(b"\n")
    if not sep or not first.startswith(header + sep):
        raise SystemExit("TSV headers differ")
    data = first + body
    if hashlib.sha256(data).hexdigest() != "4c0fcd6c2a9dcdaca58b448635d51860c2ab72d72365c7d479229fdab058abd5":
        raise SystemExit("Pairing table checksum mismatch")
    output = folder / "hashes-and-pairings.tsv"
    if output.exists():
        if output.read_bytes() != data:
            raise SystemExit("Existing file differs. Move it before rebuilding.")
    else:
        with output.open("xb") as stream:
            stream.write(data)
    print("Verified", output)

if __name__ == "__main__":
    main()
