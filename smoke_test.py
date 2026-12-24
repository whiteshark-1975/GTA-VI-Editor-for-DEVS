"""Read the bundled example on a disposable working copy."""
from pathlib import Path
import hashlib
import json
import sys
import tempfile

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "app"))
import server
import webview

library = root / "save-library"
sample = library / "sample-save/SARC0001"
expected = json.loads((library / "manifest.json").read_text("utf8"))["sample-save/SARC0001"]["sha256"]
assert hashlib.sha256(sample.read_bytes()).hexdigest() == expected
work = root / "demo/work" if (root / "demo/work").is_dir() else None
with tempfile.TemporaryDirectory(dir=work) as tmp:
    session = server.SaveEditor(sample, Path(tmp) / "copy")
    assert server.export_copy(session) == sample.read_bytes()
    import progression_catalog as pc
    import progress_fields as pf
    report = pc.read(session.working_path.read_bytes(), session._stat_value_path)
    assert len(report["awards"]) == 70 and len(report["cheats"]) == 62
    assert len(report["branches"]) == 143
    assert sum(len(g["cards"]) for g in report["collectionGroups"]) == 480
    assert sum(len(g["records"]) for g in report["collectionGroups"]) == 605
    assert sum(g["total"] for g in report["unlockGroups"]) == 28028
    assert len(pf.EXTRA_KEYS) == 43
    assert server.export_copy(session) == sample.read_bytes()
    count = 0
    for area in session.domains():
        if not area.get("nav", True) or not area.get("sections"):
            continue
        for tab in area.get("subnav") or [{}]:
            session.fields(area["sections"][0], domain=area["id"], subnav=tab.get("id", ""), limit=10)
            count += 1
    assert count > 0
    print("Views read", count)
assert hashlib.sha256(sample.read_bytes()).hexdigest() == expected
print("Sample read and byte-identical export passed")
