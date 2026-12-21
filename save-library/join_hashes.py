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
    if hashlib.sha256(data).hexdigest() != "15fceb281e1714ad1b0e0f48866239fb4545ceb549907f34738b9bc1c2d2279e":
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
