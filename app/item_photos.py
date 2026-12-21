"""Index the companion website's original photos by section and unambiguous title."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import unicodedata
from collections import defaultdict

BASE = Path(__file__).resolve().parent
INDEX = BASE / "item-photos.json"
PHOTOS = json.loads(INDEX.read_text(encoding="utf8")) if INDEX.exists() else {}
CATEGORIES = {
    "vehicles": "vehicles", "wildlife": "animals", "equipment": "equipment", "characters": "contacts",
    "robberies": "robberies", "activities": "activities", "story-missions": "story-recap",
    "standard-issue": "weapons", "unique-weapons": "variants", "collectible-cards": "cards",
}
TEAMS = ("Flamingos", "Narcos", "Manatees", "Club Futbol", "Swingers", "Penetrators", "Wrath",
         "Corkers", "Panic", "Pounders", "BY Wrestling", "Hooker", "Delights", "JOH", "N1N",
         "Ratface", "Am Hero", "Eduni")


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]", "", text.lower())


def photo_key(domain, tab, row):
    if (domain == "vehicles" and tab == "standouts") or row.get("editGroup") == "Wyman's Cars":
        return "standouts/" + slug(row["label"])
    if row.get("inferred") or row.get("unverified") or "Record " in row.get("description", ""):
        return None
    if domain == "cheats" and tab == "spawn-vehicle":
        return "vehicles/" + slug(row["label"])
    if tab == "variants":
        domain = "variants"
    if domain in ("collections", "stats") and row.get("editGroup") in TEAMS:
        domain = "cards/" + row["editGroup"]
    return domain + "/" + slug(row["label"])


def scan_portraits(rows):
    # The atlas uses the exact scan ID. Never join these by label or row order.
    try:
        atlas = json.loads((BASE / "static/atlas/pins.json").read_text(encoding="utf8"))
        pins = defaultdict(list)
        for pin in atlas:
            pins[pin["key"]].append(pin)
    except (OSError, ValueError, TypeError, KeyError):
        return
    for row in rows:
        hits = pins.get(row.get("scanPath", "").removeprefix("/scan/"), [])
        if len(hits) != 1 or row.get("unverified") or hits[0]["group"] != row.get("scanGroup"):
            continue
        row["mappedScan"] = True
        url = hits[0].get("photo")
        if url and re.fullmatch(r"/atlas/photos/[a-zA-Z0-9._-]+", url) and (BASE / "static" / url[1:]).is_file():
            row["photo"] = url


def decorate(domain, tab, rows, photos=None):
    if domain == "collections" and tab == "waink-locations":
        scan_portraits(rows)
    photos = PHOTOS if photos is None else photos
    for row in rows:
        key = photo_key(domain, tab, row)
        if domain == "cheats" and tab == "spawn-vehicle" and key and key not in photos:
            # Some spawn names identify standouts rather than base vehicles.
            key = "standouts/" + slug(row["label"])
        if domain == "weapons" and tab != "variants" and row.get("weaponKey"):
            specific = "weapons/id-" + row["weaponKey"]
            if specific in photos:
                key = specific
        if key in photos:
            row["photo"] = photos[key]
        if domain == "weapons" and tab == "guns" and row.get("gunSetups"):
            # Keep presentation data off the cached inventory and writable kit records.
            row["kitPhotos"] = {
                kit["id"]: image for setup in row["gunSetups"] for kit in setup["kits"]
                if (image := photos.get(key if kit["standard"] else "variants/" + slug(kit["name"])))
            }
        if row.get("detailRows"):
            decorate(domain, tab, row["detailRows"], photos)


def weapon_photo(paths):
    """Two spellings of a filename are safe only if the images are identical."""
    paths = sorted(paths)
    if not paths:
        return None
    data = paths[0].read_bytes()
    return paths[0] if all(p.read_bytes() == data for p in paths[1:]) else None


def catalog(root):
    matches = defaultdict(set)
    for folder, domain in CATEGORIES.items():
        doc = json.loads((root / "data" / (folder + ".json")).read_text(encoding="utf-8-sig"))
        files = defaultdict(list)
        for path in (root / "images/items" / folder).iterdir():
            if path.suffix.lower() not in (".webp", ".png", ".jpg", ".jpeg", ".avif") or not path.is_file():
                continue
            if re.search(r"-[2-9]$|-location$", path.stem):
                continue
            stem = path.stem.removesuffix("-1")
            files[slug(stem)].append(path)
            # Some melee items have photos but no entry in standard-issue.json.
            if folder == "standard-issue" and path.stem.endswith("-1") and slug(stem) in {
                "baton", "huntingknife", "divingknife", "edcknife", "bushcraftknife"
            }:
                matches["weapons/" + slug(stem)].add(path)
            if folder == "activities" and stem.startswith("stunt-jump-") and path.stem.endswith("-1"):
                matches["activities/" + slug(stem[11:])].add(path)
        for i, group in enumerate(doc["categories"]):
            if folder == "vehicles" and group["name"].startswith("Not in"):
                continue
            namespace = "standouts" if folder == "vehicles" and group["name"].startswith("Standouts") else domain
            if folder == "collectible-cards":
                team = TEAMS[i]
                if slug(team) not in slug(group["name"]) and team not in ("Club Futbol", "BY Wrestling", "JOH", "N1N", "Am Hero", "Eduni"):
                    raise ValueError(group["name"])
                namespace += "/" + team
            for item in group["items"]:
                if folder == "robberies" and item["id"].startswith(("vault-", "fence-")):
                    continue
                title = item["name"].split(" (Griffin")[0].split(" (Rodgers")[0]
                if folder == "unique-weapons" and title == "Black Eagle Import Kalinga":
                    title += " .50"
                if folder == "wildlife":
                    title = {"American Red Fox": "Red Fox",
                             "Leonida Cottonmouth": "Leonida Cottonmouth Snake",
                             "White River Otter": "North American White River Otter",
                             "Gulf Coast Sheep": "Gulf Coast Ewe",
                             "Chimpanzee": "Western Chimpanzee"}.get(title, title)
                if folder == "activities":
                    title = title.removeprefix("Top Fun Drones – ")
                    title = {"Gellhorn Dragway Trial": "Gellhorn drag strip", "Mud Club Drag Trial": "Mud Club drag strip",
                             "Kalaga Cycling Trial": "Mount Kalaga downhill"}.get(title, title)
                    title = title.removesuffix(" Trial").removesuffix(" Stunt Run")
                if folder == "characters":
                    title = {"Donnie": "Donnie Carter", "Dunk": "Dunk Porter", "Kenton": "Kenton Rees",
                             "Moses": "Moses Watkins", "Pilot Pete": "Pete Wozniak", "Randy": "Randy Kozlov",
                             "Tyrone": "Tyrone Russo", "Yasmani": "Yasmani Cabrera"}.get(title, title)
                if folder == "collectible-cards" and team == "Flamingos":
                    title = title.removesuffix(" (White)")
                if namespace == "standouts":
                    title = {"venturas-blvd-elegy-90": "Venturas Blvd Elegy",
                             "brimstone-golfer-so": "Brimstone Golfer",
                             "truth-and-justice-caracara": "Truth & Justice Caracara"}.get(item["id"], item["id"])
                key = namespace + "/" + slug(title)
                candidates = files.get(slug(item["id"]), [])
                if len(candidates) > 1:
                    candidates = [p for p in candidates if p.stem.endswith("-1")]
                if not candidates:
                    candidates = files.get(slug(title), [])
                matches[key].update(candidates)
    for key, filename in {
        "variants/buntosaurusbat": "footage-nov20-buntosaurus-bat.webp",
        "weapons/arrasflasher": "footage-nov20-flasher-flare-gun.webp",
        "weapons/coilshocker": "footage-shocker-stun-gun.webp",
        "weapons/crowbar": "footage-crowbar.webp",
    }.items():
        path = root / "images/items/weapons" / filename
        if path.is_file() and not matches[key]:
            matches[key].add(path)
    result = {k: next(iter(v)) for k, v in matches.items() if len(v) == 1}
    for key, paths in matches.items():
        if len(paths) > 1 and key.startswith(("variants/", "weapons/")):
            photo = weapon_photo(paths)
            if photo:
                result[key] = photo
    return result


def retain_weapon_photos(selected, previous, static):
    # A partial save or an incomplete companion catalog must not strip bundled photos.
    for key, url in previous.items():
        if key.startswith(("variants/", "weapons/")) and key not in selected:
            if not url.startswith("/photos/") or not (static / url[1:]).is_file():
                raise ValueError(f"Missing bundled weapon photo for {key}")
            selected[key] = url


def build(root):
    import editor
    from server import DEFAULT_SOURCE
    candidates = catalog(root)
    folder = editor.create_work_dir(BASE / "work", DEFAULT_SOURCE)
    folder.mkdir(exist_ok=False)
    selected = {}
    out = BASE / "static" / "photos"
    out.mkdir(exist_ok=True)
    try:
        instance = editor.SaveEditor(DEFAULT_SOURCE, folder)
        for d in instance.domains():
            if d["id"] in ("stats", "advanced", "gangs", "cheats", "challenges"):
                continue
            for tab in d["subnav"] or [dict(id="", section=d["sections"][0])]:
                page = instance.fields(tab["section"], domain=d["id"], subnav=tab["id"], limit=500)
                rows = page["fields"] + page["menu"]
                for row in rows + [c for r in rows for c in r.get("detailRows", [])]:
                    key = photo_key(d["id"], tab["id"], row)
                    # Preserve supplemental portraits when the website has only a map or no image.
                    if d["id"] == "animals" and key and key not in candidates:
                        local = PHOTOS.get(key, "")
                        if local.startswith("/photos/") and (BASE / "static" / local[1:]).is_file():
                            selected[key] = local
                        else:
                            raise ValueError(f"Missing animal portrait: {row['label']}")
                        continue
                    if key not in candidates or key in selected:
                        continue
                    src = candidates[key]
                    digest = hashlib.sha256(src.read_bytes()).hexdigest()[:20]
                    target = out / (digest + src.suffix.lower())
                    if not target.exists():
                        shutil.copyfile(src, target)
                    if target.read_bytes() != src.read_bytes():
                        raise ValueError(src)
                    selected[key] = "/photos/" + target.name
        retain_weapon_photos(selected, PHOTOS, BASE / "static")
        INDEX.write_text(json.dumps(selected, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf8")
        from collections import Counter
        print(Counter(k.split("/")[0] for k in selected))
    finally:
        shutil.rmtree(folder)


if __name__ == "__main__":
    import sys
    build(Path(sys.argv[1]))
