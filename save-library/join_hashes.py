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
    if hashlib.sha256(data).hexdigest() != "f1b0a3e3226dc42855b831c1965bffe61b3900cb050ae18f34a23b65d8d7f0a4":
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
