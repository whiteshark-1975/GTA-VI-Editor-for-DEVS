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
    if hashlib.sha256(data).hexdigest() != "6900c9d34f214b7e9686911e384dd54b0a70f66d71f34cf3785b6f0ec2e3b585":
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
