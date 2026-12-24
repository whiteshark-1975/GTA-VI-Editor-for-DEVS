"""Exact animal study references and progress aliases from the local metadata catalogue."""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import sqlite3
import xml.etree.ElementTree as ET
import zlib

import featurelib as fl


HERE=Path(__file__).resolve().parent
SPECIAL_LABELS={
    "857c0438":"Two-Headed Gator", "de2a7a6f":"Special variant", "14a7b0c8":"Golf course variant",
    "bcd77190":"Brian's snake", "c1e1e145":"Watercraft variant", "c66bf56f":"Colorful variant",
    "d19aac7f":"Clive", "35be9c27":"Black panther variant", "3510b1cf":"Special variant",
    "bf2b065a":"Peaches", "dabd068c":"Cheddar",
}
WEAPONS={"SMALLGAME_RIFLE":"Small game rifle","HUNTING_RIFLE":"Hunting rifle","TACTICAL_RIFLE":"Tactical rifle"}


def generate(database):
    menu={key for keys in json.loads((HERE/"animal-pages.json").read_text(encoding="utf8")).values() for key in keys}
    roots=[]
    with sqlite3.connect(database.resolve().as_uri()+"?mode=ro",uri=True) as db:
        for payload, in db.execute("select payload from metadata"):
            try:
                raw=zlib.decompress(payload)
            except zlib.error:
                continue
            if raw.startswith(b"<?xm") and b"CPlayerDiscoverableDataCollection" in raw[:500]:
                root=ET.fromstring(raw)
                if root.tag=="CPlayerDiscoverableDataCollection":
                    roots.append(root)
    if len(roots)!=1:
        raise ValueError("Expected one animal discoverable catalogue")
    aliases={}
    study=defaultdict(list)
    for node in roots[0][0]:
        name=node.attrib["key"]
        ident=fl.hexid(fl.h(name.lower()))
        alias=node.findtext("ProgressRecordAlias")
        parent=fl.hexid(fl.h(alias.lower())) if alias else ident
        if parent not in menu or ident!=parent and ident in menu:
            continue
        if ident!=parent:
            if ident in aliases and aliases[ident]!=parent:
                raise ValueError("Conflicting animal alias")
            aliases[ident]=parent
        variant=ident!=parent
        suffix=name.rsplit("_",1)[-1]
        label=SPECIAL_LABELS.get(ident) or (suffix.title() if suffix in ("ADULT","ADOLESCENT","JUVENILE","MALE","FEMALE") else "Variant record")
        row=dict(id=ident,label=label if variant else "Species reference")
        weapon=node.findtext("AnimalStudyData/Weapon")
        habitat=node.findtext("AnimalStudyData/Habitat")
        value=node.findtext("AnimalStudyData/Value")
        if weapon:
            row["weapon"]=WEAPONS[weapon.removeprefix("ANIMAL_DISCOVERY_WEAPON_")]
        if habitat:
            row["habitat"]=[word.title() for word in habitat.removeprefix("ANIMAL_DISCOVERY_HABITAT_").split("_")]
        if value:
            row["valueTier"]=int(value.removeprefix("ANIMAL_DISCOVERY_VALUE_"))
        if variant or weapon or habitat or value:
            study[parent].append(row)
    return dict(sorted(aliases.items())),dict(sorted(study.items()))


@lru_cache(maxsize=1)
def catalog():
    return json.loads((HERE/"animal-study.json").read_text(encoding="utf8"))


if __name__=="__main__":
    _,study=generate(HERE.parent/"opensix/research/metadata/research.sqlite")
    (HERE/"animal-study.json").write_text(json.dumps(study,ensure_ascii=False,separators=(",",":")),encoding="utf8")
