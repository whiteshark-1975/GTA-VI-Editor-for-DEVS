"""Independent saved animal statistics and recorded species references."""
import compendium
import featurelib as fl
import gamelabels


PHOTOS = ("Photos", "photographed", "u32", None)
SOLD = ("Sold", "huntinganimalssold", "u32", None)
SPECIES_SOLD = ("Species sold", "uniquehuntinganimalssold", "u32", None)
CAUGHT = ("Caught", "totalcaught", "int32", None)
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
NAMED_SIGHTINGS = ((0xBF2B065A, "Peaches"), (0xDABD068C, "Cheddar Biscuit"))
BRET_SPECIES_SOLD = (fl.h(SPECIES_SOLD[1]), fl.h("animal"), fl.h(fl.STORY))
SHARED_COUNTERS = {
    (fl.h(metric[1]), fl.h(qualifier), fl.h(fl.STORY)): metric[2]
    for metric, qualifier in ((PHOTOS, "animal"), (CAUGHT, "fish"), (SPECIES_SOLD, "animal"))
}
SPECS = (
    ("Photography", "All animals", "animal", (PHOTOS, ("Unique photographed", "uniquephotographed", "u32", None))),
    ("Photography", "Fish", "fish", (PHOTOS,)),
    ("Photography", "Birds", "bird", (PHOTOS,)),
    ("Photography", "Flying birds", "flyingbird", (PHOTOS,)),
    ("Hunting totals", "All animals", "animal", (
        SOLD, SPECIES_SOLD, CASH, ("Unique legendary animals sold", "uniquehuntinglegendaryanimalssold", "u32", None),
    )),
    ("Fishing totals", "Fish", "fish", (
        CAUGHT, ("Lost", "totallost", "u32", None), ("Unique caught", "uniquecaught", "u32", None),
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

    sightings = list(_named_sightings(editor._save)) if include_references else []
    if sum(entry[0] == fl.STATS for entry in editor._save.ents) != 1:
        return sightings
    fields = cv.StatFields(editor)
    return [*_counter_rows(fields, cv.duplicate_stat_keys(fields.stats), include_references), *sightings]


def _named_sightings(save):
    from animal_discovery import READ_ERRORS, _memory

    if sum(entry[0] == compendium.SEC for entry in save.ents) != 1:
        return
    try:
        text = save.text(compendium.SEC)
        _memory(text)
        flags = dict(compendium._lists(text)[compendium.T_ANIMALS])
    except READ_ERRORS:
        return
    for key, name in NAMED_SIGHTINGS:
        if flags.get(key) == 1:
            yield dict(label=name, description="Seen in the save", sectionName="Animal history",
                       animalHistoryGroup="Named sightings", values=[])


def check_batch(editor, changes, error):
    """Prevent edits from different views or Raw from targeting one shared counter."""
    from category_views import StatFields

    def parts(path):
        return tuple((token.lstrip("0") or "0") if token.isascii() and token.isdecimal() else token
                     for token in path.split("/"))

    paths = sorted(parts(change["path"]) for change in changes
                   if str(change.get("section", "")).lower().removeprefix("0x") == f"{fl.STATS:08x}")
    conflicts = [first for first, second in zip(paths, paths[1:]) if second[:len(first)] == first]
    if not conflicts:
        return
    fields = StatFields(editor)
    for identity in SHARED_COUNTERS:
        row = fields.stats.row(*identity)
        if row:
            canonical = parts(fields.path(fields.root, row["group"], row["row"]))
            if any(path == canonical[:len(path)] or canonical == path[:len(canonical)] for path in conflicts):
                raise error("bad_request", "Choose one edit for each shared animal counter.")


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
