"""Independent saved animal statistics and recorded species references."""
import featurelib as fl
import gamelabels


PHOTOS = ("Photos", "photographed", "u32", None)
SOLD = ("Sold", "huntinganimalssold", "u32", None)
CASH = ("Hunting cash collected", "huntingcashcollected", "int64", "money")
INTERACTIONS = (
    ("Petted", "pat", "u32", None), ("Praised", "praised", "u32", None),
    ("Fed", "feed", "u32", None), ("Scolded", "scold", "u32", None),
)
SPECIES_COUNTS = (
    PHOTOS, SOLD, CASH, ("Kills", "kills", "int32", None), ("Attacks on player", "attackedby", "int32", None),
)
NON_MENU = (
    ("Frankenfish", "discoverable_name_frankenfish_standard"),
    ("Two-Headed Gator", "discoverable_name_alligator_twoheaded"),
    ("Karkinos · Non-menu record", "discoverable_name_crab_secrearo"),
    ("Tabby", "discoverable_name_cat_feral"),
    ("House Cat", "discoverable_name_group_cat"),
)
SPECS = (
    ("Photography", "All animals", "animal", (("Unique photographed", "uniquephotographed", "u32", None),)),
    ("Photography", "Fish", "fish", (PHOTOS,)),
    ("Photography", "Birds", "bird", (PHOTOS,)),
    ("Photography", "Flying birds", "flyingbird", (PHOTOS,)),
    ("Hunting totals", "All animals", "animal", (
        SOLD, CASH, ("Unique legendary animals sold", "uniquehuntinglegendaryanimalssold", "u32", None),
    )),
    ("Fishing totals", "Fish", "fish", (
        ("Lost", "totallost", "u32", None), ("Unique caught", "uniquecaught", "u32", None),
        ("Largest catch", "biggestcaught", "float", "kg"),
    )),
    *(("Non-menu records", label, qualifier, SPECIES_COUNTS + INTERACTIONS if label == "Tabby"
       else INTERACTIONS if label == "House Cat" else SPECIES_COUNTS) for label, qualifier in NON_MENU),
)
COUNTERS = {(fl.h(base), fl.h(qualifier)) for _, _, qualifier, metrics in SPECS
            for _, base, _, _ in metrics}
REFERENCES = {
    "Hunting totals": (("Most sold species", "huntingmostsoldanimalspecies"),
                       ("Most profitable species", "huntingmostprofitableanimalspecies")),
    "Fishing totals": (("Largest catch species", "biggestcaughtid"),),
}


def _reference(fields, duplicates, name, qualifier, label, base):
    from editor import ANIMAL_PAGES, CLASSIFIED_ANIMALS

    identity = (fl.h(base), fl.h(qualifier), fl.h(fl.STORY))
    row = fields.stats.row(*identity)
    if (identity in duplicates or not row or row["type"] != "u32"
            or type(row["value"]) is not int or not 0 <= row["value"] <= fl.M32):
        return None
    saved = row["value"]
    allowed = ANIMAL_PAGES["fishing"] if qualifier == "fish" else CLASSIFIED_ANIMALS
    key = fl.hexid(saved)
    known = key in allowed or (qualifier != "fish" and any(fl.h(species) == saved for _, species in NON_MENU))
    species = gamelabels.QUALIFIER_LABELS.get(saved) if known else None
    value = species or ("No species recorded" if saved == 0 else "Unidentified species")
    return dict(label=label, recordName=name, type="string", value=value, readOnly=True, gameType="u32",
                animalSpeciesReference=True, statBase=base, statQualifier=qualifier, owner="Total",
                sourceSection=f"{fl.STATS:08x}", sourcePath=fields.path(fields.root, row["group"], row["row"]))


def _counter_rows(fields, duplicates, include_references=False):
    from category_views import game_stat

    for group, name, qualifier, metrics in SPECS:
        values = []
        for label, base, kind, unit in metrics:
            item = game_stat(fields, fl.STORY, duplicates, label, base, kind, qualifier)
            saved = item["value"]
            if kind == "float":
                if type(saved) is not float or not 0 <= saved <= 3.4028234663852886e38:
                    continue
            elif type(saved) is not int or not 0 <= saved <= fl.savedit.TYPE_RANGE[kind][1]:
                continue
            values.append(dict(item, animalHistory=True, animalHistoryGroup=group, recordName=name,
                               sourcePath=item["path"], unit=unit, value=str(saved) if kind == "int64" else saved))
        if include_references:
            values.extend(fact for label, base in REFERENCES.get(group, ())
                          if (fact := _reference(fields, duplicates, name, qualifier, label, base)) is not None)
        if values:
            yield dict(label=name, description="", sectionName="Animal history", animalHistoryGroup=group, values=values)


def rows(editor, *, include_references=True):
    import category_views as cv

    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return []
    fields = cv.StatFields(editor)
    return list(_counter_rows(fields, cv.duplicate_stat_keys(fields.stats), include_references))


def control(fields, duplicates, path):
    parts = path.split("/")
    if len(parts) not in (6, 7) or not parts[-1].isdigit():
        return None
    group = fields.stats.groups.get(parts[3])
    index = int(parts[-1])
    if not group or index >= len(group["value"]):
        return None
    tables = fields.stats.tables
    base, qualifier, owner = (tables[key][group[key][index]] for key in ("base", "qual", "owner"))
    if owner != fl.h(fl.STORY) or (base, qualifier) not in COUNTERS:
        return None
    return next((v for row in _counter_rows(fields, duplicates) for v in row["values"] if v["path"] == path), None)
