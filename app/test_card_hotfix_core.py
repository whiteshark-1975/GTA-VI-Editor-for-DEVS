import csv
import hashlib
import json
import struct
import unittest
from pathlib import Path

import card_hotfix_core as hotfix

transfer = hotfix.transfer
fl = hotfix.fl


def section(section_hash, data):
    return json.dumps({fl.CODE: {fl.key(section_hash): data}}, separators=(",", ":")).encode("ascii")


class CardHotfixTests(unittest.TestCase):
    def test_resource_matches_audit(self):
        audit = Path(__file__).resolve().parents[1] / "save-library/sections/cards/fixed-card-audit.tsv"
        resource = json.loads((hotfix.ROOT / "card_hotfix_data/cards.json").read_text(encoding="utf-8"))
        with audit.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        world, fallbacks = hotfix._data()
        self.assertEqual(resource["audit_sha256"], hashlib.sha256(audit.read_bytes()).hexdigest())
        self.assertEqual(world.keys(), {int(r["World GUID"], 16) for r in rows if r["Confirmed"] == "Yes"})
        self.assertEqual(fallbacks, {int(r["Collectible32"], 16) for r in rows if r["Confirmed"] == "No"})

    def test_repair_preserves_unrelated_links_and_positive_counts(self):
        donors, fallbacks = hotfix._data()
        target = next(iter(donors))
        guide, _, expiry = [json.loads(row) for row in donors[target]]
        guide[transfer.CLEAR_INDEX] = guide[transfer.EXPIRATION_INDEX] = 0
        unrelated = {**guide, transfer.GUID: 1, transfer.CLEAR_INDEX: 1, transfer.EXPIRATION_INDEX: 1}
        unrelated_clear = {hotfix.PROP: {"$data": "0x0000000000000000"}}
        world = section(hotfix.WORLD, {transfer.GUIDS: [guide, unrelated],
                                       transfer.CLEAR: [unrelated_clear, unrelated_clear],
                                       transfer.EXPIRATION: [expiry, expiry],
                                       "$0xc8893d05": 23})
        keys = sorted(fallbacks) + [2]
        counts = [0] * 12 + [4, 9]
        collectibles = section(hotfix.COLLECTIBLES, {hotfix.INFINITE: {
            hotfix.KEYS: {"$data": keys}, hotfix.FOUND: {"$data": counts},
            "$0xcab27d5f": {"$data": [0] * len(keys)}}})
        inventory = section(fl.INVENTORY, {"$unchanged": 4})
        rows = [(hotfix.WORLD, world), (hotfix.COLLECTIBLES, collectibles), (fl.INVENTORY, inventory)]
        header = bytearray(struct.pack("<4sIII", b"JSAV", 3, 0, len(rows)) + bytes(20 * len(rows)))
        for i, (section_hash, payload) in enumerate(rows):
            struct.pack_into("<IIIII", header, 16 + 20 * i, section_hash, 0, 0, len(header), len(payload))
            header += payload
        raw = bytes(header) + bytes(16)
        output, summary = hotfix.patch(raw)
        self.assertEqual(summary, dict(world_added=466, world_repaired=1, world_present=0,
                                       counts_raised=12, counts_present=1, changed=True))
        reopened = fl.Save(output)
        before_links = transfer.links(transfer.persistence(fl.Save(raw))[2])
        after_links = transfer.links(transfer.persistence(reopened)[2])
        self.assertEqual(before_links[1], after_links[1])
        self.assertEqual(len(after_links), 468)
        self.assertEqual(reopened.text(fl.INVENTORY), inventory)
        self.assertEqual(reopened.text(hotfix.COLLECTIBLES),
                         collectibles.replace(b",".join(str(n).encode("ascii") for n in counts),
                                              b",".join([b"1"] * 12 + [b"4", b"9"])))
        self.assertEqual(hotfix.patch(output)[0], output)

    def test_rejects_non_jsav_and_truncated_header(self):
        for invalid in (b"SARC", b"JSAV" + bytes(12)):
            with self.subTest(invalid=invalid), self.assertRaises(hotfix.PatchError):
                hotfix.patch(invalid)
