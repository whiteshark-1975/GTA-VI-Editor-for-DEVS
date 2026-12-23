"""Collection grants link pickups while preserving unrelated history and rewards."""
import unittest

import editor
import card_inventory
import card_hotfix_core as pickups
import featurelib as fl
import progress_fields as pf
import scan_records
from qa_workspace import test_copy
import server
import studio


class CollectionBulkTests(unittest.TestCase):
    def working_copy(self, name):
        source = editor.DEMO_ROOT.parent / name
        if not source.is_file():
            self.skipTest(f"Local collection fixture unavailable: {name}")
        working = editor.SaveEditor(source, test_copy(self, source))
        raw = working.working_path.read_bytes()
        self.addCleanup(lambda: self.assertEqual(source.read_bytes(),raw))
        return working,raw

    @staticmethod
    def edit(field, value):
        return {key:field[key] for key in ("section","path","mode","expected")} | {"value":value,"collectionBulk":True}

    @staticmethod
    def request(working, raw, edits):
        return dict(working=str(working.working_path),revision=studio.digest(raw),changes=edits)

    def test_entire_card_catalog_with_split_recipients_and_reward_review(self):
        working, raw = self.working_copy("SARC0003")
        coll = pf.coll
        rows = [r for t in working._card_set_rows() for r in t["detailRows"]]
        edits = [self.edit(next(f for f in row["values"] if f.get("role")=="found"),
                           dict(found=True,sold=False,jason=i%2==0,lucia=i%2==1)) for i,row in enumerate(rows)]
        self.assertEqual(len(edits),480)
        request = self.request(working,raw,edits)
        preview = studio.batch(working,request,server.standalone_save,preview=True)
        self.assertEqual(working.working_path.read_bytes(),raw)
        offers = {item["mode"]:False for item in preview["rewardOffers"]}
        self.assertIn("challenge_bb75eddf",offers)
        decided = studio.batch(working,dict(request,rewardChoices=offers),server.standalone_save,preview=True)
        studio.batch(working,dict(request,rewardChoices=offers,previewSha256=decided["download"]["sha256"]),server.standalone_save)
        before, after = map(fl.Save,(raw,server.export_copy(working)))
        self.assertTrue(all(pickups.pickup_status(after).values()))
        self.assertEqual(len(pickups.pickup_status(after)),480)
        self.assertEqual([i for i,(a,b) in enumerate(zip(before.secs,after.secs,strict=True)) if a!=b],
                         sorted((before.index(coll.SEC),before.index(pf.items.SEC),before.index(pickups.WORLD))))
        tables = coll._tables(after.text(coll.SEC))
        self.assertTrue(all(coll._entry(tables,"I",tables["I"]["pos"][key][0])==(coll._save_time(before),5,1,0) for key in coll.CARDS))
        holders = card_inventory.read(after.orig)[1]
        self.assertEqual({coll.CARD_ITEM[int(row["cardKey"],16)]:("jason" if i%2==0 else "lucia",1)
                          for i,row in enumerate(rows)},holders)
        working.undo()
        self.assertEqual(working.working_path.read_bytes(),raw)

    def test_give_one_found_card_preserves_all_histories_and_stacks(self):
        working, raw = self.working_copy("chkpoint saves/GTA VI Chapter 4 - Company Cars/SARC0001")
        rows = [r for t in working._card_set_rows() for r in t["detailRows"]]
        before_holders = card_inventory.read(raw)[1]
        self.assertEqual(len(before_holders),6)
        self.assertTrue(any(value[1]==99 for value in before_holders.values()))
        by_card, _ = pickups.pickup_ids()
        row = next(r for r in rows if int(r["cardKey"],16) in by_card and r["pickupRecorded"] is False
                   and pf.coll.CARD_ITEM[int(r["cardKey"],16)] not in before_holders)
        field = next(v for v in row["values"] if v.get("role")=="found")
        value = dict(found=True,sold=False,jason=True,lucia=False)
        edit = self.edit(field,value)
        request = self.request(working,raw,[edit])
        duplicated = dict(request,changes=[edit,edit])
        with self.assertRaises(editor.EditorError):
            studio.batch(working,duplicated,server.standalone_save)
        preview = studio.batch(working,request,server.standalone_save,preview=True)
        studio.batch(working,dict(request,previewSha256=preview["download"]["sha256"]),server.standalone_save)
        result = server.export_copy(working)
        before,after = map(fl.Save,(raw,result))
        key = int(row["cardKey"], 16)
        self.assertEqual(pickups.pickup_status(after), pickups.pickup_status(before) | {key: True})
        self.assertEqual(card_inventory.read(result)[1],before_holders | {pf.coll.CARD_ITEM[int(row["cardKey"],16)]:("jason",1)})
        working.undo()
        self.assertEqual(working.working_path.read_bytes(),raw)

    def test_selected_count_pickup_and_existing_card_repair(self):
        working, raw = self.working_copy("SARC0003")
        _, fallbacks = pickups.pickup_ids()
        rows = [r for t in working._card_set_rows() for r in t["detailRows"]]
        row = next(r for r in rows if int(r["cardKey"], 16) in fallbacks and r["pickupRecorded"] is False)
        field = next(v for v in row["values"] if v.get("role")=="found")
        value = dict(found=True,sold=False,jason=True,lucia=False)
        working.update(field["section"], field["path"], value, field["expected"], "card")
        key = int(row["cardKey"], 16)
        self.assertEqual(pickups.pickup_status(working._save), pickups.pickup_status(fl.Save(raw)) | {key: True})
        working.undo()
        self.assertEqual(working.working_path.read_bytes(),raw)

        # Create a found card with the former editor behavior and repair just its physical pickup.
        by_card, _ = pickups.pickup_ids()
        row = next(r for r in rows if int(r["cardKey"], 16) in by_card and r["pickupRecorded"] is False)
        key = int(row["cardKey"], 16)
        field = next(v for v in row["values"] if v.get("role")=="found")
        legacy, _, _ = pf.change_card(raw, key, value, field["expected"], editor.EditorError)
        working._commit(legacy,"test","/test","Legacy card edit",None,None)
        edit = dict(mode="studio",path="/card-pickup/"+row["cardKey"],expected=studio.digest(legacy),value=True)
        request = self.request(working,legacy,[edit])
        preview = studio.batch(working,request,server.standalone_save,preview=True)
        self.assertEqual(working.working_path.read_bytes(),legacy)
        studio.batch(working,dict(request,previewSha256=preview["download"]["sha256"]),server.standalone_save)
        after = fl.Save(server.export_copy(working))
        self.assertEqual(pickups.pickup_status(after), pickups.pickup_status(fl.Save(legacy)) | {key: True})
        self.assertEqual(after.text(pf.items.SEC), fl.Save(legacy).text(pf.items.SEC))
        working.undo()
        self.assertEqual(working.working_path.read_bytes(),legacy)

    def test_repair_found_and_sold_pickup_counts_without_rewriting_history(self):
        working, original = self.working_copy("SARC0003")
        coll = pf.coll
        _, fallbacks = pickups.pickup_ids()
        rows = [r for t in working._card_set_rows() for r in t["detailRows"]]
        fields = [next(v for v in r["values"] if v.get("role")=="found")
                  for r in rows if int(r["cardKey"], 16) in fallbacks]
        first, second, untouched = fields[:3]
        keys = [int(f["path"][-8:], 16) for f in (first, second, untouched)]
        raw = original
        for field, sold in ((first, False), (second, True)):
            raw, _, _ = pf.change_card(raw, int(field["path"][-8:], 16),
                                       dict(found=True,sold=sold,jason=not sold,lucia=False),
                                       field["expected"], editor.EditorError)

        legacy = fl.Save(raw)
        text = legacy.text(coll.SEC)
        (start, end), ids, counts = pickups._count_table(text)
        counts[ids.index(keys[0])] = b"0"
        counts[ids.index(keys[1])] = b"3"
        legacy.set_text(coll.SEC, fl.splice(text, start, end, b",".join(counts)))
        raw = legacy.build()
        expected = fl.Save(raw)
        counts[ids.index(keys[0])] = b"1"
        expected.set_text(coll.SEC, fl.splice(text, start, end, b",".join(counts)))
        tables = coll._tables(legacy.text(coll.SEC))
        self.assertTrue(all(pf.record_control(tables, key) is None for key in keys[:2]))
        working._commit(raw, "test","/test","Legacy pickup counts",None,None)
        revision = studio.digest(raw)
        edits = [dict(mode="studio", path=f"/card-pickup/{key:08x}", expected=revision, value=True)
                 for key in keys]
        with self.assertRaises(editor.EditorError):
            studio.batch(working,self.request(working,raw,edits),server.standalone_save)
        self.assertEqual(working.working_path.read_bytes(),raw)
        request = self.request(working,raw,edits[:2])
        preview = studio.batch(working,request,server.standalone_save,preview=True)
        studio.batch(working,dict(request,previewSha256=preview["download"]["sha256"]),server.standalone_save)
        self.assertEqual(fl.Save(server.export_copy(working)).secs,expected.secs)
        working.undo()
        self.assertEqual(working.working_path.read_bytes(),raw)

    def test_scans_require_story_and_use_the_working_save_time(self):
        early, original = self.working_copy("SARC0003")
        opened, complete = self.working_copy("SARC0001")
        r = next(r for r in scan_records.rows(early._save) if not r["unverified"] and r["values"] and not r["values"][0]["value"])
        missing = r["values"][0]
        self.assertIn("Story completion",r["bulkScanReason"])
        with self.assertRaises(editor.EditorError) as failure:
            studio.batch(early,self.request(early,original,[self.edit(missing,missing["saveTime"])]),server.standalone_save)
        self.assertEqual(failure.exception.code,"protected")
        self.assertEqual(early.working_path.read_bytes(),original)

        row = next(r for r in scan_records.rows(opened._save) if not r["bulkScanReason"] and r["values"][0]["value"])
        v = row["values"][0]
        opened.update(v["section"],v["path"],"",v["expected"],"scan")
        cleared = opened.working_path.read_bytes()
        empty = next(r["values"][0] for r in scan_records.rows(opened._save) if r["scanPath"]==v["path"])
        edit = self.edit(empty,empty["saveTime"])
        request = self.request(opened,cleared,[edit])
        preview = studio.batch(opened,request,server.standalone_save,preview=True)
        studio.batch(opened,dict(request,previewSha256=preview["download"]["sha256"]),server.standalone_save)
        expected,_,_ = scan_records.update(cleared,v["section"],v["path"],empty["saveTime"],empty["expected"],editor.EditorError)
        self.assertEqual(fl.Save(server.export_copy(opened)).secs,fl.Save(expected).secs)
        opened.undo()
        self.assertEqual(opened.working_path.read_bytes(),cleared)
        opened.undo()
        self.assertEqual(opened.working_path.read_bytes(),complete)

    def test_ahol_and_bottles_preserve_map_and_stored_bottle_count(self):
        working, original = self.working_copy("SARC0003")
        art = working.fields("e4fcc5fa",domain="collections",subnav="ahol-street-art",limit=500)["fields"]
        artwork = next(v for row in art for v in row["values"] if v.get("mode")=="collection" and v["value"]==0)
        bottles = working.fields("0635cbd9",domain="collections",subnav="messages-in-bottles",limit=500)
        message = next(v for row in bottles["fields"] for v in row["values"] if v.get("bottleRecord") and v["value"] is False)
        changes = [self.edit(artwork,5),{k:message[k] for k in ("section","path","mode","expected")} | {"value":True}]
        request = self.request(working,original,changes)
        studio.batch(working,request,server.standalone_save)
        before,after = map(fl.Save,(original,server.export_copy(working)))
        self.assertEqual(scan_records.art_map_count(after),scan_records.art_map_count(before))
        count = bottles["menu"][0]["values"][0]
        self.assertEqual(working.fields("0635cbd9",domain="collections",subnav="messages-in-bottles")["menu"][0]["values"][0]["value"], count["value"])
        working.undo()
        self.assertEqual(working.working_path.read_bytes(),original)


if __name__ == "__main__":
    unittest.main()
