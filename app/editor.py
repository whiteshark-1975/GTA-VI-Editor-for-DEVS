from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import sys
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEMO_ROOT = Path(__file__).resolve().parent


def _replace_with_retry(temp, target, payload, previous):
    """Retry a transient Windows rename only while both files remain unchanged."""
    import time
    delays = iter((0.025, 0.05, 0.1, 0.2, 0.4))
    while True:
        try:
            temp.replace(target)
            return
        except PermissionError as exc:
            delay = next(delays, None)
            if delay is None or getattr(exc, "winerror", None) not in (5, 32, 33):
                raise
            time.sleep(delay)
            current = target.read_bytes() if target.exists() else None
            if current != previous or temp.read_bytes() != payload:
                raise EditorError("stale_field", "A file changed during save.") from exc


def valid_atlas_pin(pin):
    return (isinstance(pin,dict) and pin.get("verified") is not False and not pin.get("unverified")
            and all(type(pin.get(axis)) in (int,float) and math.isfinite(pin[axis]) for axis in ("x","y")))


PROJECT_ROOT = DEMO_ROOT.parent
ENGINE_ROOT = PROJECT_ROOT / "save-library" / "engine"
LIBRARY_ROOT = PROJECT_ROOT / "save-library"

if str(ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(ENGINE_ROOT))

import featurelib  # noqa: E402
import gamelabels  # noqa: E402
import savedit  # noqa: E402
import checklist  # noqa: E402
import compendium  # noqa: E402
import collectibles2  # noqa: E402
import items  # noqa: E402
import activities  # noqa: E402
import activities2  # noqa: E402
import challenges  # noqa: E402
import gang_fields
import character_fields
import dacity_coin
import garage_fields
import wardrobe_fields
import robbery_fields
import progress_fields
import challenge_counters
import challenge_scores
import variant_fields
import gym_fields
import item_photos
import gangs  # noqa: E402
import hoops  # noqa: E402
import robberies  # noqa: E402
import tasks  # noqa: E402
import guns  # noqa: E402
import weaponunlocks  # noqa: E402
import category_views  # noqa: E402
import phone_records  # noqa: E402
import phone_settings  # noqa: E402
import message_history  # noqa: E402
import social_feed  # noqa: E402
import weapon_coupons  # noqa: E402
import phone_cases  # noqa: E402
import phone_items  # noqa: E402
import treasure_unlocks  # noqa: E402
import bank_payees  # noqa: E402
import weapon_shop_offers  # noqa: E402
import reward_documents  # noqa: E402
import mission_loadouts  # noqa: E402
import help_gates  # noqa: E402
import story_unlocks  # noqa: E402
import persistent_character_deaths
import house_paint  # noqa: E402
import active_content_tags
import world_event_membership
import watch_world_records
import character_schedules  # noqa: E402
import range_waivers  # noqa: E402
import race_access  # noqa: E402
import encounter_fields  # noqa: E402
import radio_fields  # noqa: E402
import race_results
import animal_history
import hunting_sales
import animal_stat_creation
import bottle_records
import contact_progress
import driving_records  # noqa: E402
import consumption_records
import mission_totals
import last_mission
import story_events
import socialposts
import cheat_extras
import optional_cheats
import pocket_supplies
import safehouse_stock
import additional_stats
import favorite_records
import shop_records
import visit_fields
import money_history
import travel_history
import region_visits
import range_counters
import studied_fields
import stunt_examples
import combat_history
import wanted_history
import weapon_records  # noqa: E402
import weapon_discovery
import base_weapon_grants
import menu_counts  # noqa: E402
import scan_records  # noqa: E402


STAT_TYPE_RANGES = {**savedit.TYPE_RANGE, "u8": (0, 255)}


# Guide order matched to the library's animal IDs. See CATEGORY-AUDIT.md.
ANIMAL_PAGES = json.loads(Path(__file__).with_name("animal-pages.json").read_text(encoding="utf8"))
CLASSIFIED_ANIMALS = {key for page in ANIMAL_PAGES.values() for key in page}
ANIMAL_METRICS = {
    "huntinganimalssold": ("Sold", "u32", None),
    "huntingcashcollected": ("Hunting cash collected", "int64", "money"),
    "kills": ("Kills", "int32", None),
    "totalcaught": ("Caught", "int32", None),
    "biggestcaught": ("Largest catch", "float", "kg"),
    "totallost": ("Lost", "u32", None),
    "pat": ("Petted", "u32", None),
    "praised": ("Praised", "u32", None),
    "feed": ("Fed", "u32", None),
    "scold": ("Scolded", "u32", None),
    "photographed": ("Photos", "u32", None),
    "attackedby": ("Attacks on player", "int32", None),
}
ANIMAL_PRIMARY = {
    "hunting": ("huntinganimalssold", "kills"),
    "fishing": ("totalcaught", "biggestcaught", "totallost"),
    "cats-dogs": ("pat", "praised", "feed", "scold"),
}
DOMAINS = (
    {
        "id": "stats",
        "title": "Stats",
        "description": "Named stats, progress counters, and completion totals.",
        "sections": ("0635cbd9",),
        "subnav": (
            {"id": "all-stats", "title": "All Stats", "section": "0635cbd9"},
            {"id": "progression-counters", "title": "Progression counters", "section": "0635cbd9"},
            {"id": "completion", "title": "Completion", "section": "0635cbd9"},
            {"id": "consumption", "title": "Consumption", "section": "0635cbd9"},
            {"id": "shops-venues", "title": "Shops & venues", "section": "0635cbd9"},
            {"id": "money-history", "title": "Money history", "section": "0635cbd9"},
            {"id": "travel", "title": "Travel", "section": "0635cbd9"},
            {"id": "combat", "title": "Combat", "section": "0635cbd9"},
            {"id": "wanted", "title": "Wanted history", "section": "0635cbd9"},
            {"id": "favorites", "title": "Favorites", "section": "0635cbd9"},
        ),
    },
    {
        "id": "character",
        "title": "Character",
        "description": "Jason, Lucia and their relationship",
        "sections": ("22a87829",),
        "subnav": (),
    },
    {
        "id": "wardrobe",
        "title": "Wardrobe",
        "description": "Clothing, accessories and saved outfits",
        "sections": ("d3f59a5e", "9653b39d"),
        "subnav": tuple({"id": who, "title": who.title(), "section": "d3f59a5e"}
                        for who in wardrobe_fields.PEOPLE),
    },
    {
        "id": "vehicles",
        "title": "Vehicles",
        "description": "Vehicle discovery, driving history, standouts and vinyls.",
        "sections": ("7e56d644", "72194fcc", "39f9d084", "4bd07eca", "dbf71c51"),
        "subnav": (
            {"id": "cars", "title": "Cars", "section": "dbf71c51",
             "children": tuple({"id": title.lower(), "title": title} for title in category_views.CAR_CATEGORIES)},
            {"id": "bikes", "title": "Bikes", "section": "dbf71c51"},
            {"id": "watercraft", "title": "Watercraft", "section": "dbf71c51"},
            {"id": "aircraft", "title": "Aircraft", "section": "dbf71c51"},
            {"id": "service", "title": "Service", "section": "dbf71c51",
             "children": tuple({"id": title.lower(), "title": title} for title in category_views.SERVICE_CATEGORIES)},
            {
                "id": "standouts",
                "title": "Standouts",
                "section": "dbf71c51",
                "children": (
                    {"id": "ultra-luxe", "title": "Ultra-Luxe", "target": 19},
                    {"id": "street-racer", "title": "Street Racer", "target": 17},
                    {"id": "stock-car", "title": "Stock Car", "target": 7},
                    {"id": "race-bikes", "title": "Race Bikes", "target": 11},
                    {"id": "demolition-derby", "title": "Demolition Derby", "target": 6},
                    {"id": "mudder", "title": "Mudder", "target": 6},
                    {"id": "donks", "title": "Donks", "target": 5},
                    {"id": "lowriders", "title": "Lowriders", "target": 5},
                    {"id": "hot-rods", "title": "Hot Rods", "target": 10},
                    {"id": "ripped-and-shredded", "title": "Ripped & Shredded", "target": 13},
                    {"id": "retro", "title": "Retro", "target": 20},
                    {"id": "all-terrain", "title": "All-Terrain", "target": 17},
                    {"id": "driveshaft-famous", "title": "DriveShaft Famous", "target": 8},
                    {"id": "chopper", "title": "Chopper", "target": 7},
                    {"id": "topper", "title": "Topper", "target": 6},
                    {"id": "blinged-up", "title": "Blinged Up", "target": 15},
                    {"id": "girlypop", "title": "Girlypop", "target": 16},
                    {"id": "patriot", "title": "Patriot", "target": 12},
                    {"id": "swamp-style", "title": "Swamp Style", "target": 10},
                    {"id": "leonida-man", "title": "Leonida Man", "target": 30},
                    {"id": "fine-art", "title": "Fine Art", "target": 17},
                    {"id": "law-and-order", "title": "Law & Order", "target": 5},
                    {"id": "clout-chaser", "title": "Clout Chaser", "target": 8},
                    {"id": "pedal-power", "title": "Pedal Power", "target": 6},
                    {"id": "throwback", "title": "Throwback", "target": 5},
                ),
            },
            {"id": "vinyls", "title": "Vinyls", "section": "7f587594"},
            {"id": "driving-history", "title": "Driving history", "section": "0635cbd9"},
        ),
    },
    {
        "id": "garage",
        "title": "Garage",
        "description": "Garages and owned vehicles",
        "sections": ("d3f59a5e",),
        "subnav": (),
    },
    {
        "id": "weapons",
        "title": "Weapons",
        "description": "Weapons, kits, variants, ammunition, and discovery.",
        "sections": ("d3f59a5e", "6df5d2cf", "7f587594", "038b7dfc", "84ca8078", "148e710f"),
        "subnav": (
            {"id": "guns", "title": "Guns", "section": "d3f59a5e"},
            {"id": "melee", "title": "Melee", "section": "d3f59a5e"},
            {"id": "explosives", "title": "Explosives", "section": "d3f59a5e"},
            {"id": "variants", "title": "Variants", "section": "d3f59a5e"},
        ),
    },
    {
        "id": "animals",
        "title": "Animals",
        "description": "Animal discoveries and compendium records.",
        "sections": ("dbf71c51",),
        "subnav": (
            {"id": "hunting", "title": "Hunting", "section": "dbf71c51"},
            {"id": "fishing", "title": "Fishing", "section": "dbf71c51"},
            {"id": "mammals", "title": "Mammals", "section": "dbf71c51"},
            {"id": "cats-dogs", "title": "Cats & Dogs", "section": "dbf71c51"},
            {"id": "reptiles-amphibians", "title": "Reptiles & Amphibians", "section": "dbf71c51"},
            {"id": "birds", "title": "Birds", "section": "dbf71c51"},
            {"id": "aquatic", "title": "Aquatic", "section": "dbf71c51"},
            {"id": "other", "title": "Other", "section": "dbf71c51"},
        ),
    },
    {
        "id": "equipment",
        "title": "Equipment",
        "description": "Equipment acquisition flags.",
        "sections": ("0635cbd9",),
        "subnav": (),
    },
    {
        "id": "collections",
        "title": "Collections",
        "description": "Cards, watches, collectibles, and collection tables.",
        "sections": ("e4fcc5fa", "dbf71c51", "0635cbd9"),
        "subnav": (
            {"id": "collectible-cards", "title": "Collectible Cards", "section": "e4fcc5fa"},
            {"id": "waink-locations", "title": "WAiNK Locations", "section": "e4fcc5fa"},
            {"id": "ahol-street-art", "title": "Ahol Street Art", "section": "e4fcc5fa"},
            {"id": "1010-murals", "title": "1010 Murals", "section": "e4fcc5fa"},
            {"id": "exploration", "title": "Exploration", "section": "e4fcc5fa"},
            {"id": "kenton-treasures", "title": "Kenton Treasures", "section": "e4fcc5fa"},
            {"id": bottle_records.TAB, "title": bottle_records.TITLE, "section": "0635cbd9"},
        ),
    },
    {
        "id": "activities",
        "title": "Activities",
        "description": "Races, ranges, challenges, drones, stunts, and game activity records.",
        "sections": ("0635cbd9", "3000010d", "ba7a26ca", "00894282", "8aea0b6b", "3a4cbf5d"),
        "subnav": (
            {"id": "sports", "title": "Sports", "section": "0635cbd9"},
            {"id": "racing", "title": "Racing", "section": "ba7a26ca"},
            {"id": "racing-challenges", "title": "Race Challenges", "section": "3000010d"},
            {"id": "shooting-ranges", "title": "Shooting Ranges", "section": "3000010d",
             "children": [{"id": site, "title": dict(activities2.VENUES)[site],
                           "courseCount": sum(v == site for v, _, _ in activities2.RANGES)}
                          for site in ("rodgers", "griffin")]},
            {"id": "games", "title": "Games", "section": "0635cbd9"},
            {"id": "stunts", "title": "Stunts", "section": "0635cbd9",
             "children": [{"id": key, "title": title}
                          for key, (title, _) in menu_counts.STUNTS.items()]},
            {"id": "top-fun-drones", "title": "Top Fun Drones", "section": "8aea0b6b"},
        ),
    },
    {
        "id": "contacts",
        "title": "Contacts",
        "description": "Individual contact progress and earnings.",
        "sections": ("0635cbd9",),
        "subnav": (),
    },
    {
        "id": "gangs",
        "title": "Gangs",
        "description": "Hideouts by gang, with clearance status, hits and items found.",
        "sections": ("940e954d",),
        "subnav": tuple({"id": key, "title": gang_fields.NAMES[key], "section": "940e954d"}
                        for key in gangs.TOTALS),
    },
    {
        "id": "robberies",
        "title": "Robberies",
        "description": "Robbery locations, types, results, and completion records.",
        "sections": ("940e954d", "0635cbd9", "6296c122"),
        "subnav": tuple({"id": key, "title": title, "section": "940e954d"}
                        for key, (title, _) in robbery_fields.PAGES.items()),
    },
    {
        "id": "challenges",
        "title": "Challenges",
        "description": "Challenge records, rewards, completion, and trackers.",
        "sections": ("3000010d",),
        "subnav": (
            {"id": "combat", "title": "Combat", "section": "3000010d"},
            {"id": "criminal", "title": "Criminal", "section": "3000010d"},
            {"id": "exploration", "title": "Exploration", "section": "3000010d"},
            {"id": "fitness", "title": "Fitness", "section": "3000010d"},
            {"id": "shopping", "title": "Shopping", "section": "3000010d"},
            {"id": "sports", "title": "Sports", "section": "3000010d"},
            {"id": "survival", "title": "Survival", "section": "3000010d"},
            {"id": "vehicle", "title": "Vehicle", "section": "3000010d"},
        ),
    },
    {
        "id": "story-recap",
        "title": "Story Recap",
        "description": "Story completion records and optional tasks by chapter.",
        "sections": ("5299e475",),
        "subnav": (
            {"id": "prologue", "title": "Prologue", "section": "5299e475"},
            *({"id": f"chapter-{n}", "title": f"Chapter {n}", "section": "5299e475"} for n in range(1, 6)),
            {"id": "unassigned", "title": "Unassigned", "section": "5299e475"},
        ),
    },
    {
        "id": "cheats",
        "title": "Cheats",
        "description": "Cheat unlocks and related challenge records.",
        "sections": ("3000010d",),
        "subnav": (
            {"id": "player", "title": "Player", "section": "3000010d"},
            {"id": "combat", "title": "Combat", "section": "3000010d"},
            {"id": "spawn-vehicle", "title": "Spawn Vehicle", "section": "3000010d"},
            {"id": "environment", "title": "Environment", "section": "3000010d"},
            {"id": "screen-filter", "title": "Screen Filter", "section": "3000010d"},
        ),
    },
    {
        "id": "advanced",
        "title": "Advanced / Raw",
        "description": "Every primitive field, with decoded names and exact paths.",
        "sections": (),
        "nav": False,
    },
)


def pointer_escape(value: str) -> str:
    return value.replace("~", "~0").replace("/", "~1")


def pointer_unescape(value: str) -> str:
    return value.replace("~1", "/").replace("~0", "~")


def pointer_tokens(pointer: str) -> list[str]:
    if pointer == "":
        return []
    if not pointer.startswith("/"):
        raise ValueError("JSON Pointer must start with '/'")
    return [pointer_unescape(part) for part in pointer[1:].split("/")]


def pointer_for(tokens: list[str]) -> str:
    return "/" + "/".join(pointer_escape(token) for token in tokens)


def primitive(value: Any) -> bool:
    return value is None or isinstance(value, (bool, int, float, str))


def value_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    return "object"


def walk_value(value: Any, tokens: list[str]) -> Any:
    current = value
    for token in tokens:
        if isinstance(current, dict):
            if token not in current:
                raise KeyError(token)
            current = current[token]
        elif isinstance(current, list):
            if not token.isdigit():
                raise KeyError(token)
            index = int(token)
            if index >= len(current):
                raise KeyError(token)
            current = current[index]
        else:
            raise KeyError(token)
    return current


def collect_fields(value: Any, tokens: list[str] = None) -> list[tuple[list[str], Any]]:
    tokens = tokens or []
    fields: list[tuple[list[str], Any]] = []
    if primitive(value):
        fields.append((tokens, value))
        return fields
    if isinstance(value, dict):
        for key, child in value.items():
            fields.extend(collect_fields(child, tokens + [str(key)]))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            fields.extend(collect_fields(child, tokens + [str(index)]))
    return fields


@dataclass(frozen=True)
class SectionInfo:
    index: int
    hash: str
    name: str
    text_length: int
    field_count: int


class EditorError(Exception):
    def __init__(self, code: str, detail: str | None = None):
        super().__init__(code)
        self.code = code
        self.detail = detail


class SaveEditor:
    def __init__(self, source: Path, work_dir: Path):
        self.source = source.resolve()
        if not self.source.is_file():
            raise EditorError("source_not_found", str(self.source))
        self.work_dir = work_dir.resolve()
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @classmethod
    def from_bytes(cls, data: bytes, name: str, work_dir: Path) -> "SaveEditor":
        work_dir = work_dir.resolve()
        work_dir.mkdir(parents=True, exist_ok=True)
        source = work_dir / "uploaded.sarc"
        source.write_bytes(data)
        instance = cls(source, work_dir)
        instance.source_name = name
        return instance

    def _initialize(self) -> None:
        self.original_path = self.work_dir / "original.sarc"
        self.working_path = self.work_dir / "working.sarc"
        shutil.copy2(self.source, self.original_path)
        # A read-only source can still be edited through the disposable working copy.
        shutil.copyfile(self.original_path, self.working_path)

        self.key_names = self._load_json_map(LIBRARY_ROOT / "generated" / "key-names-catalog.json")
        self.section_names = self._load_section_names()
        self.records_stats = self._load_records_stats()
        self.stunt_names = self._load_stunt_names()
        self.hash_labels = self._load_hash_labels()
        self.standout_vehicle_hashes = self._load_standout_vehicle_hashes()
        self._completion_actuals_cache: dict[str, int] | None = None
        self._weapon_data_cache: dict[str, Any] | None = None
        self._undo_stack: list[bytes] = []
        self._redo_stack = []
        self._history: list[dict[str, Any]] = []
        self._history_path = self.work_dir / "history.json"
        original = self.original_path.read_bytes()
        self._save = featurelib.Save(original)
        self._source_identity = self._describe_source(original)

    def _describe_source(self, original: bytes) -> dict[str, Any]:
        chapter = None
        if sum(entry[0] == socialposts.SEC_TAGS for entry in self._save.ents) == 1:
            try:
                chapter = socialposts.chapter(self._save)
            except last_mission.READ_ERRORS:
                pass
        mission = last_mission.control(self._save)
        current = next((choice for choice in mission["options"] if choice["value"] == mission["value"]), None) if mission else None
        return {
            "sha256": hashlib.sha256(original).hexdigest(),
            "chapter": chapter[0] if chapter else None,
            "completedChapter": (chapter[1] or None) if chapter else None,
            "lastMission": current.get("title") if current else None,
        }

    @staticmethod
    def _load_json_map(path: Path) -> dict[str, str]:
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def _load_section_names(self) -> dict[str, str]:
        path = LIBRARY_ROOT / "generated" / "sarc-sections.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return {
                item["hash"]: item["name"]
                for item in data.get("sections", [])
                if isinstance(item, dict) and item.get("hash") and item.get("name")
            }
        except (OSError, json.JSONDecodeError):
            return self._load_json_map(LIBRARY_ROOT / "generated" / "section-names-catalog.json")

    def _load_records_stats(self) -> list[dict[str, Any]]:
        path = LIBRARY_ROOT / "generated" / "records-stats-catalog.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            stats = data.get("stats", []) if isinstance(data, dict) else []
            return [item for item in stats if isinstance(item, dict)]
        except (OSError, json.JSONDecodeError):
            return []

    def _load_stunt_names(self) -> dict[int, dict[str, Any]]:
        path = LIBRARY_ROOT / "generated" / "named" / "stunt-jumps.json"
        try:
            items = json.loads(path.read_text(encoding="utf-8"))["items"]
            return {int(item["hash"], 16): item for item in items if item.get("grade") == "named"}
        except (OSError, ValueError, KeyError, TypeError):
            return {}

    def _load_hash_labels(self) -> dict[str, str]:
        labels: dict[str, str] = {}
        for filename in (
            "game-item-names.json",
            "clothing.json",
            "guns.json",
            "gunvariants-recipes.json",
            "stunt-jumps.json",
            "cards.json",
            "tattoos.json",
        ):
            path = LIBRARY_ROOT / "generated" / "named" / filename
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            for item in data.get("items", []) if isinstance(data, dict) else []:
                if not isinstance(item, dict):
                    continue
                hash_value = item.get("hash") or item.get("id")
                label = item.get("label")
                if isinstance(hash_value, str) and isinstance(label, str) and label:
                    labels[hash_value.lower()] = label
        return labels

    def _load_standout_vehicle_hashes(self) -> set[int]:
        path = LIBRARY_ROOT / "generated" / "ref-unique-vehicles.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return set()
        items = data.get("items", []) if isinstance(data, dict) else []
        return {
            int(item["hash"], 16) & 0xFFFFFFFF
            for item in items
            if isinstance(item, dict)
            and isinstance(item.get("hash"), str)
            and re.fullmatch(r"[0-9a-fA-F]{8}", item["hash"])
        }

    def _standout_vehicle_count(self) -> int:
        index = self._section_index("dbf71c51")
        try:
            lists = compendium._lists(self._save.secs[index])
        except (json.JSONDecodeError, KeyError, featurelib.FeatureError):
            return 0
        return len(
            {
                hash_value
                for hash_value, flag in lists.get(compendium.T_VEHICLES, [])
                if hash_value in self.standout_vehicle_hashes and flag in (1, 3)
            }
        )

    @staticmethod
    def _card_read_flags(tabs):
        # A missing or duplicate slot is not evidence that the card is absent.
        flags = {}
        for key in collectibles2.CARDS:
            slots = tabs["I"]["pos"].get(key, [])
            if len(slots) != 1:
                continue
            value = collectibles2._entry(tabs, "I", slots[0])[1]
            if type(value) is int and value in (0, 5, 7):
                flags[key] = value
        return flags

    def _card_set_rows(self) -> list[dict[str, Any]]:
        import card_world
        import card_inventory
        import card_hotfix_core
        physical=card_world.paired(self._save)
        try:
            _, count_pickups = card_hotfix_core.pickup_ids()
            pickup_states = card_hotfix_core.pickup_status(self._save)
        except card_hotfix_core.PatchError:
            pickup_states = {}
            count_pickups = ()
        index = self._section_index("e4fcc5fa")
        try:
            tabs = collectibles2._tables(self._save.secs[index])
            flags = self._card_read_flags(tabs)
        except (ValueError, KeyError, featurelib.FeatureError):
            return []
        try:
            pockets,holders=card_inventory.read(self.working_path.read_bytes())
        except card_inventory.READ_ERRORS:
            pockets,holders={},dict.fromkeys(collectibles2.CARD_ITEM.values())

        rows = []
        order = ["Flamingos", "Narcos", "Manatees", "Club Futbol", "Swingers", "Penetrators",
                 "Wrath", "Corkers", "Panic", "Pounders", "BY Wrestling", "Hooker", "Delights",
                 "JOH", "N1N", "Ratface", "Am Hero", "Eduni"]
        rank = {label: n for n, label in enumerate(order)}
        for team in sorted(collectibles2.CARD_TEAMS,
                           key=lambda t: rank.get(collectibles2.carddata.TEAM_NAMES[t], len(rank))):
            keys = [key for key in collectibles2.CARDS if collectibles2.CARD_TEAM[key] == team]
            team_items=[collectibles2.CARD_ITEM[key] for key in keys]
            def held_by(owner):
                if any(k in holders and holders[k] is None for k in team_items):
                    return "Unverified"
                return sum(k in holders and holders[k][0] in (owner,"both") for k in team_items)
            verified = all(key in flags for key in keys)
            values = [
                ("Cards", len(keys)),
                ("Found", sum(flags[key] in (5, 7) for key in keys) if verified else "Unknown"),
                ("Sold", sum(flags[key] == 7 for key in keys) if verified else "Unknown"),
                ("Lucia",held_by("lucia")),
                ("Jason",held_by("jason")),
            ]
            rows.append({
                "label": collectibles2.carddata.TEAM_NAMES[team],
                "description": "Collectible card set",
                "detailRows": [
                    dict(category_views.attach(category_views.row(collectibles2.CARD_LABEL[key], collectibles2.carddata.TEAM_NAMES[team],
                        {0: "Not found", 5: "Found", 7: "Sold"}.get(flags.get(key))),
                        *progress_fields.card_controls(tabs, pockets, key, flags.get(key),holders), group=collectibles2.carddata.TEAM_NAMES[team]),
                         cardKey=f"{key:08x}",worldRecord=physical.get(f"{key:08x}"),
                         pickupRecorded=pickup_states.get(key), countPickup=key in count_pickups)
                    for key in keys],
                "kind": "Collectibles",
                "sectionName": "Cards",
                "values": [
                    {
                        "label": label,
                        "type": "integer" if type(value) is int else "string",
                        "value": value,
                        "readOnly": True,
                        "tone": "good" if label == "Found" and verified else None,
                    }
                    for label, value in values
                ],
            })
        return rows

    def _completion_actuals(self) -> dict[str, int]:
        if self._completion_actuals_cache is not None:
            return self._completion_actuals_cache

        data = self.working_path.read_bytes()
        actuals: dict[str, int] = {}
        self._track_notes = {}
        try:
            task_data = tasks.read(data)
            records = task_data["records"]
            actuals["story"] = records["story"]
            actuals["optionaltasks"] = records["optional"] + records["story and optional"]
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        try:
            info = gangs.read(data)
            actuals["gangs"] = info["counted"]["cleared"]
            others = [g["id"] for g in info["counted"]["notCounted"] if g["cleared"]]
            if (others == ["4f0275f5"] and info["allGangs"]["countersMatchLocations"]
                    and info["allGangs"]["cleared"] == actuals["gangs"] + 1):
                self._track_notes["gangs"] = {"bonusStore": True}
            linked=[x for x in info["locations"] if x["gang"]]
            flags=sum(x["cleared"] for x in linked)
            self._track_notes.setdefault("gangs",{})["gangAudit"]=dict(
                flags=flags, extra=flags-actuals["gangs"], saved=info["allGangs"]["cleared"])
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        try:
            audits = robbery_fields.completion_group_audit(self._save)
            for key, audit in audits.items():
                self._track_notes[key] = {"robberyGroups":audit}
                if isinstance(audit["total"],int):actuals[key]=audit["total"]
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        try:
            collectible = collectibles2.read(data)
            self._track_notes["kenton"] = {"kentonAudit": category_views.kenton_audit(self)}
            for key in ("magazines", "styles"):
                actuals[key] = collectible["lines"][key]["identifiedFound"]
            for key,cat_key,caption in (("flamingos_or_playlists_1","flamingos","World flamingo records"),("flamingos_or_playlists_2","playlists","Music mix locations")):
                cat = next(r for r in collectible["categories"] if r["key"]==cat_key)
                self._track_notes[key] = {"collectionCredit": {"caption":caption,"found":cat["found"] if not (cat["otherState"] or cat["missing"]) else None,"total":cat["entries"]}}
        except (KeyError, TypeError, featurelib.FeatureError, StopIteration):
            pass
        try:
            actuals["meditation"] = activities.read(data)["meditation"]["done"]
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        try:
            lines = activities2.read(data)["lines"]
            activity_data = {line["key"]: line["done"] for line in lines}
            medal_stats=featurelib.Stats(self._save.text(featurelib.STATS))
            repeated=category_views.duplicate_stat_keys(medal_stats)
            import range_access
            for line in lines:
                if line["key"]=="races":
                    evidence = menu_counts.race_evidence(line)
                    activity_data["races"] = evidence["wins"]
                    self._track_notes["races"] = {"raceEvidence":evidence}
                if line["key"] in ("racechallenges","shootingranges","drones"):
                    drone = line["key"]=="drones"
                    if drone:
                        levels=[r["state"] for venue in line["items"] for r in venue["routes"]]
                    else:
                        keys=([(q,activities2.ST) for q,_ in activities2.RACE_CHALLENGES]
                              if line["key"]=="racechallenges" else [(t,r) for _,r,t in activities2._courses()])
                        levels=[medal_stats.value("highestmedal",q,r)
                                if range_access.unique(medal_stats,repeated,"highestmedal",q,r,"u8")
                                else None for q,r in keys]
                    allowed = category_views.DRONE_STATES if drone else category_views.MEDALS
                    known = [n for n in levels if type(n) is int and n in allowed]
                    successes = sum(n in (1,3) if drone else n==activities2.GOLD for n in known)
                    if len(known)!=len(levels):
                        self._track_notes[line["key"]] = dict(partialResults=dict(
                            verified=successes, unknown=len(levels)-len(known), total=len(levels)))
                        activity_data[line["key"]] = None
                    if line["key"]=="shootingranges":
                        audit=range_access.medal_audit(medal_stats)
                        notes=self._track_notes.setdefault(line["key"],{})
                        if audit is None:
                            notes["rangeAudit"]=dict(checked=0,issues=["Course medals could not be verified."])
                            activity_data[line["key"]]=None
                        else:
                            notes["rangeAudit"]=dict(checked=len(audit[2]),issues=list(audit[3].values()))
            for key in (
                "videogames",
                "races",
                "racechallenges",
                "shootingranges",
                "pool",
                "minigolf",
                "drones",
            ):
                if isinstance(activity_data.get(key), int):
                    actuals[key] = activity_data[key]
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        try:
            actuals["hoops"] = sum(
                1 for hoop in hoops.read(data)["hoops"] if hoop["scored"]
            )
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        try:
            groups = challenges.read(data)["categories"]
            breakdown = [
                dict(tab=g["key"], label=g["label"], counter=g.get("counter"),
                     records=sum(bool(c["done"]) for c in g["challenges"]), total=len(g["challenges"]))
                for g in groups
            ]
            actuals["challenges"] = sum(g["records"] for g in breakdown)
            self._track_notes["challenges"] = {"challengeGroups": breakdown}
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        try:
            rows = self._stunt_fields("0635cbd9")
            stats = featurelib.Stats(self._save.text(featurelib.STATS))
            breakdown = []
            for kind, (title, _) in menu_counts.STUNTS.items():
                qualifier = menu_counts.STUNT_KEYS[kind]
                group = [r for r in rows if r["activity"] == kind]
                ids = {f"{k:08x}" for k in savedit.STUNT_KINDS[qualifier]}
                results = [next((v["expected"] for v in r["values"] if v.get("mode")=="stunt_jump"),None)
                           for r in group]
                known = sum(type(v) is int and v in (0,1,3) for v in results)
                valid = (len(group)==len(ids) and {r["atlasId"] for r in group}==ids and known==len(ids))
                runs=[menu_counts.value(r,"Times completed") for r in group]
                counted_runs=sum(runs) if valid and all(type(n) is int and n>=0 for n in runs) else None
                breakdown.append(dict(choice=kind, label=title, total=len(ids),
                                      runs=counted_runs,runCounter=stats.value("stuntscompleted",qualifier),
                                      unknown=len(ids)-known,
                                      records=sum(v!=0 for v in results) if valid else None,
                                      remaining=[dict(label=r["label"],mapped=r["mappedStunt"])
                                                 for r,v in zip(group,results) if v==0] if valid else [],
                                      counter=stats.value("uniquestuntscompleted",qualifier),
                                      mapped=sum(r["mappedStunt"] for r in group)))
            if all(g["records"] is not None for g in breakdown):
                actuals["stunts"] = sum(g["records"] for g in breakdown)
            self._track_notes["stunts"] = {"stuntGroups":breakdown}
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        try:
            models, _, _ = category_views.base_catalog()
            listed = category_views.memory_flags(self._save, compendium.T_VEHICLES)
            actuals["vehicles"] = sum(
                key in models and category_views.base_vehicle_page(key, models[key]["model"]) is not None
                and flag in (1, 3)
                for key, (flag, _) in listed.items()
            )
        except (KeyError, TypeError, featurelib.FeatureError):
            pass
        # Catalog matches include extra records and omit unnamed ones. The saved
        # studied counters remain visible without presenting a guessed recount.
        self._completion_actuals_cache = actuals
        return actuals

    def _animal_stat_controls(self, species):
        if sum(entry[0] == featurelib.STATS for entry in self._save.ents) != 1:
            return {}
        try:
            fields = category_views.StatFields(self)
            repeated = category_views.duplicate_stat_keys(fields.stats)
        except (featurelib.money.SaveError, ValueError, TypeError, KeyError, IndexError):
            return {}
        owner = featurelib.h("story000")
        controls = {}
        for ident in species:
            if ident not in CLASSIFIED_ANIMALS:
                continue
            qualifier = int(ident, 16)
            rows = {}
            for base, (label, kind, unit) in ANIMAL_METRICS.items():
                if (featurelib.h(base), qualifier, owner) in repeated:
                    continue
                row = fields.stats.row(base, qualifier, owner)
                if row is None or row["type"] != kind:
                    continue
                value = row["value"]
                lo, hi = STAT_TYPE_RANGES[kind]
                if type(value) is not (float if kind == "float" else int) or not lo <= value <= hi:
                    continue
                control = dict(section="0635cbd9", path=fields.path(fields.root, row["group"], row["row"]),
                               label=label, unit=unit, mode="animal_stat", expected=[ident, base, str(value)],
                               type="number" if kind == "float" else "integer",
                               value=str(value) if kind == "int64" else value)
                if kind != "float":
                    control["gameType"] = kind
                if base in animal_stat_creation.SPECS:
                    control.update(animalStatBase=base, animalStatId=ident)
                rows[base] = control
            controls[ident] = rows
        return controls

    def _animal_fields(self, category: str) -> list[dict[str, Any]]:
        import animal_discovery
        import animal_study
        raw = self.working_path.read_bytes()
        catalog = compendium.read(raw)
        memory = category_views.memory_flags(self._save, compendium.T_ANIMALS)
        alias_parents = animal_discovery._variant_parents()
        studies = animal_study.catalog()
        try:
            _, variants = animal_discovery.sightings(self._save)
            unconfirmed = animal_discovery.unconfirmed_sightings(self._save)
        except animal_discovery.READ_ERRORS:
            variants = set()
            unconfirmed = set()
        available = animal_discovery.eligible(raw) if any(
            int(k,16) not in memory and int(k,16) not in variants for k in ANIMAL_PAGES[category]) else set()
        animals = next(group for group in catalog["types"] if group["group"] == "animals")
        metrics = ANIMAL_PRIMARY.get(category, ("photographed", "attackedby"))
        stats = self._animal_stat_controls(ANIMAL_PAGES[category])
        missing_stats = animal_stat_creation.missing_controls(self._save, ANIMAL_PAGES[category])
        rows = []
        entries = {entry["id"]: entry for entry in animals["entries"] + animals["otherListed"]}
        for position, ident in enumerate(ANIMAL_PAGES[category], 1):
            entry = entries.get(ident)
            label = entry and entry["label"]
            counters = (missing_stats.get(ident, {}) | stats.get(ident, {})) if label else {}
            flag = entry["flag"] if entry else None
            key = int(ident, 16)
            status = {1: "Seen", 3: "Examined"}.get(flag, "Unresolved" if entry and entry.get("discovered", True) else "Undiscovered")
            study=studies.get(ident,[])
            variant_records=[]
            for child,parent in alias_parents.items():
                if parent!=key or child not in memory or memory[child][0] not in (1,3):
                    continue
                child_id=f"{child:08x}"
                reference=next((r for r in study if r["id"]==child_id),None)
                variant_label=reference["label"] if reference else "Variant record"
                control=category_views.memory_control(child,memory[child],"Examined")
                control.update(recordName=f"{label or 'Animal'} · {variant_label}",hint=f"Edit this recorded {variant_label} variant only.")
                variant_records.append(dict(id=child_id,label=variant_label,control=control))
            if key in variants:
                status = "Examined via variant" if any(r["control"]["value"] for r in variant_records) else "Seen via variant"
            elif key in unconfirmed:
                status = "Variant sighting unconfirmed"
            values = [self._actual_value(status, "")]
            discover_examined = None
            if label and key in memory and flag in (1, 3):
                values.append(category_views.memory_control(key, memory[key], "Examined"))
            elif label and (key in variants or key in unconfirmed) and variant_records:
                if len(variant_records)==1:
                    variant_records[0]["main"] = True
                    values.append(dict(variant_records[0]["control"]))
                else:
                    examined=sum(r["control"]["value"] for r in variant_records)
                    values.append(dict(label="Examined",type="string",value=f"{examined}/{len(variant_records)} variants",readOnly=True))
            elif label and ident in available and status == "Undiscovered":
                values.append(dict(label="Discovered", type="boolean", value=False,
                                   section="dbf71c51", path=f"/animals/{ident}",
                                   mode="animal_discovery", expected=False,
                                   hint="Mark as seen. Examined and species statistics stay unchanged."))
                discover_examined = dict(label="Discover + Examined", type="boolean", value=False, recordName=label,
                                         section="dbf71c51", path=f"/animals-examined/{ident}",
                                         mode="animal_discovery", expected=False,
                                         hint="Mark as discovered and examined. Species statistics stay unchanged.")
            values.extend(counters[base] for base in metrics if base in counters)
            values.extend(dict(control, animalExtra=True) for base, control in counters.items() if base not in metrics)
            rows.append({
                "label": label or f"Unidentified animal {position}",
                "animalKey": ident, "animalStatus": status,
                "description": "",
                "sectionName": "Animals", "kind": "Animal", "values": values,
            })
            if variant_records:
                rows[-1]["animalVariants"] = variant_records
            if key in variants:
                rows[-1]["animalViaVariant"] = True
            if key in unconfirmed:
                rows[-1]["animalAliasUnconfirmed"] = True
                rows[-1]["description"] = "Saved variant; discovery count unconfirmed"
            if study:
                rows[-1]["animalStudy"] = study
                rows[-1]["searchAliases"] = " ".join(" ".join([r.get("label",""),r.get("weapon",""),
                    *r.get("habitat",[]),f"Value tier {r['valueTier']}" if "valueTier" in r else ""]) for r in study)
            if discover_examined:
                rows[-1]["discoverExamined"] = discover_examined
        return rows

    def _weapon_fields(self, category: str) -> list[dict[str, Any]]:
        if self._weapon_data_cache is None:
            data = self.working_path.read_bytes()
            entries = next(g["entries"] for g in compendium.read(data)["types"] if g["group"] == "weapons")
            # The add menu's "owned" list only covers supported templates.
            # Read all saved items, including stored and non-addable entries.
            inventory, grant_states = {}, {}
            inventory_text = self._save.text(guns.SEC)
            try:
                _, inventories = guns._inventories(self._save.text(guns.SEC))
            except (featurelib.FeatureError, ValueError, KeyError, TypeError):
                inventories = None
            if inventories is not None:
                for who, _, index in guns.CHARACTERS:
                    try:
                        inventory[who] = variant_fields.base_counts(inventories[index], who)
                    except featurelib.FeatureError:
                        continue  # Unknown for this character only.
                    try:
                        grant_states[who] = base_weapon_grants.items._State(inventories[index],who)
                    except base_weapon_grants.READ_ERRORS:
                        pass
            self._weapon_data_cache = dict(entries=entries, inventory=inventory,
                grantStates=grant_states, inventoryRevision=hashlib.sha256(inventory_text).hexdigest(),
                discoverable=weapon_discovery.eligible(self._save),
                states=weaponunlocks._lists(self._save)[0])
        cache = self._weapon_data_cache
        if category=="guns" and "setups" not in cache:
            import gun_setups
            try:
                cache["setups"]=gun_setups.catalog(self.working_path.read_bytes(),cache["entries"])[0]
            except (featurelib.FeatureError,gun_setups.gg.money.SaveError,ValueError,TypeError,KeyError,IndexError):
                cache["setups"]=None
        if category == "variants" and "ownership" not in cache:
            import variant_award_history
            cache["ownership"] = variant_fields.fields(self.working_path.read_bytes())
            cache["variantHistory"] = variant_award_history.snapshot(self.working_path.read_bytes(),cache["ownership"])
        stats = category_views.StatFields(self)
        stat = stats.get
        repeated = category_views.duplicate_stat_keys(stats.stats)
        unique_stats = sum(entry[0] == featurelib.STATS for entry in self._save.ents) == 1
        groups = {"autorifle": "Automatic rifles", "tacrifle": "Tactical rifles", "smg": "SMGs",
                  "pistol": "Pistols", "shotgun": "Shotguns", "revolver": "Revolvers", "heavy": "Heavy",
                  "launched": "Launchers", "sniper": "Sniper rifles", "special": "Special", "melee": "Melee"}
        rows = []
        for entry in cache["entries"]:
            name = entry["name"] or ""
            if not name.startswith(("weaponkit_", "weaponspec_")):
                continue
            label = variant_fields.base_name(entry)
            if not label:
                continue
            kind = name.split("_")[1]
            tab = variant_fields.weapon_tab(name)
            if category != tab:
                continue
            q = int(entry["id"], 16)
            if q in weapon_records.EXTRA:
                continue
            group = groups.get(kind, "Other")
            if label == "Wortham W-22":
                group = "Small game rifles"
            if tab == "guns" and (kind == "special" or name in ("weaponspec_launched_rpg_homing", "weaponspec_launched_speargun_default")):
                group = "Additional records"
            if tab == "melee":
                group = "Menu records" if "standard" in entry["counts"] and name != "weaponspec_melee_baton_default" else "Additional records"
            record = category_views.row(label, group if category != "explosives" else "Explosives", entry["discovered"])
            record["weaponKey"] = f"{q:08x}"
            if q in cache["discoverable"]:
                record["values"][0] = dict(label="Discovered", type="boolean", value=False, expected=False,
                                           section=weapon_discovery.SECTION, mode=weapon_discovery.MODE,
                                           path=f"/discover-weapon/{q:08x}", recordName=label)
            elif entry["discovered"]:
                record["values"][0]["hint"] = "Already discovered. This checkbox only adds missing discoveries."
            detail = variant_fields.base_detail(name)
            if detail:
                record["description"] += " · " + detail
            if category in ("guns", "variants", "melee"):
                record["editGroup"] = group
            for who in ("lucia", "jason"):
                count = cache["inventory"].get(who, {}).get(q, 0)
                known = who in cache["inventory"]
                if tab == "variants":
                    control = cache["ownership"].get(f"/variant_owner/{who}/{q:08x}")
                    if control and variant_fields.ownership(control) is None:
                        record["values"].append(dict(label=who.title(), type="string", readOnly=True,
                                                     value="Unknown", hint=control.get("hint")))
                        continue
                    if control:
                        record["values"].append(control)
                        continue
                    record["values"].append(dict(label=who.title(), type="string", readOnly=True,
                        value="Unmapped" if q not in variant_fields.CATALOG else "Unknown"))
                    continue
                cell = dict(label=who.title(), type="string", readOnly=True,
                            weaponRecord=f"/base_weapon/{who}/{q:08x}",
                            inventoryCount=count if known else None,
                            value=("Owned" if count else "Absent") if known else "Unknown",
                            tone="good" if count else "")
                cell["grant"] = base_weapon_grants.offer(who,q,cache["inventoryRevision"],cache["grantStates"].get(who),
                                                         count if known else None)
                record["values"].append(cell)
            if tab == "variants":
                import variant_award_history
                award=variant_award_history.catalog().get(f"{q:08x}")
                if award:
                    record["variantAwards"]=cache["variantHistory"].get(f"{q:08x}",{})
                    if award["shop"]:
                        record["variantShop"]=award["shop"]
                        record["variantPrice"]=award["price"]
                        record["searchAliases"]=f"{award['shop']} {award['price']} ${award['price']:,}"
                state = cache["states"].get(q)
                if state and state[2] in (14, 15) and q in weaponunlocks.VARIANT_KITS:
                    record["values"].append(dict(label="Marked new", mode="variant_new", type="boolean",
                        path=f"/variant_new/{q:08x}", section="d3f59a5e", value=state[2] == 15, expected=state[2]))
                if unique_stats and q in variant_fields.CATALOG:
                    category_views.attach(record, category_views.kit_collected_field(stats, repeated, q))
            else:
                category_views.attach(record, stat("Kills", "kills", q), stat("Held time", "heldduration", q, unit="ms"),
                                      stat("Shots", "shots", q), stat("Hits", "hitspeds", q))
                record["weaponHistory"]=list(weapon_records.extra(stats,repeated,q))
                if category=="guns":
                    if cache["setups"] is None:
                        record["setupUnavailable"]=True
                    elif q in cache["setups"]:
                        record["gunSetups"]=cache["setups"][q]
            rows.append(record)
        order = ["Pistols", "Revolvers", "SMGs", "Shotguns", "Automatic rifles", "Tactical rifles",
                 "Sniper rifles", "Small game rifles", "Heavy", "Launchers", "Melee", "Menu records", "Additional records"]
        rows.sort(key=lambda r: order.index(r["editGroup"]) if r.get("editGroup") in order else len(order))
        category_views.distinguish_records(rows)
        return rows

    @staticmethod
    def _actual_value(value: int | str, unit: str = "count") -> dict[str, Any]:
        return {
            "label": "Actual in save",
            "type": value_type(value),
            "value": value,
            "unit": unit,
            "readOnly": True,
            "tone": "good",
        }

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _hash_name(value: str) -> str:
        if value.startswith("$0x") and len(value) == 11:
            return value[3:]
        if len(value) == 8 and all(char in "0123456789abcdefABCDEF" for char in value):
            return value.lower()
        return ""

    def _humanize(self, value: str) -> str:
        if value.startswith("$0x") and len(value) == 11:
            hash_value = value[3:].lower()
            value = self.key_names.get(hash_value, hash_value)
        elif len(value) == 8 and all(char in "0123456789abcdefABCDEF" for char in value):
            value = self.hash_labels.get(value.lower(), value)
        value = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", value)
        value = value.replace("_", " ").replace("-", " ")
        value = re.sub(r"\s+", " ", value).strip()
        return value[:1].upper() + value[1:] if value else "Value"

    def _value_label(self, tokens: list[str], value: Any) -> str | None:
        if isinstance(value, str):
            candidate = value.lower()
            if len(candidate) == 8 and all(char in "0123456789abcdef" for char in candidate):
                return self.hash_labels.get(candidate)
            return None
        if not isinstance(value, int) or value < 0:
            return None
        context = " ".join(self._humanize(token).lower() for token in tokens)
        if not any(word in context for word in ("item", "hash", "vehicle", "gun", "garment", "clothing", "stunt")):
            return None
        return self.hash_labels.get(f"{value & 0xffffffff:08x}")

    def _stat_base_label(self, name: str | None) -> str:
        if not name:
            return "Unknown record"
        labels = {
            "attackedby": "Attacked By",
            "numconsumed": "Items Consumed",
            "numfound": "Items Found",
            "numcollected": "Items Collected",
            "numtimescompleted": "Times Completed",
            "totalprogressmade": "Progress",
            "lifetimemoneyearned": "Lifetime Money Earned",
            "lifetimemoneyspent": "Lifetime Money Spent",
            "moneyownednow": "Current Money",
            "moneyownednowbank": "Bank Balance",
            "moneyownednowpocket": "Cash on Hand",
            "moneyownednowsavings": "Savings Balance",
            "studied": "Studied",
            "timeinwantedlevel": "Time at Wanted Level",
            "uniquestuntscompleted": "Unique Stunts Completed",
        }
        return labels.get(name, self._humanize(name))

    def _stat_qualifier_label(self, name: str | None, hash_value: int) -> str:
        if hash_value == 0:
            return "Overall"
        label = gamelabels.QUALIFIER_LABELS.get(hash_value)
        if label:
            return label.title()
        if name and name.startswith("discoverable_name_"):
            return self._humanize(name.removeprefix("discoverable_name_"))
        return self._humanize(name) if name else f"Qualifier {hash_value}"

    def _raw_label(self, section, tokens, value):
        # Both leaf IDs have conflicting names in the shared lookup.
        if (len(tokens) == 5 and tokens[3].isdigit() and
                tokens[:2] == ["$0x7a47cb05", "$0x" + section]):
            item = int(tokens[3]) + 1
            if (section == "996ec08e" and tokens[2] == "$0xd85f622f"
                    and tokens[4] == "$0x475340b7" and type(value) is int):
                return f"Photo IDs → Item {item} → Photo tag (integer)"
            if (section == "9eb34864" and tokens[2] == "$0x9eb34864"
                    and tokens[4] == "$0x552dcc09" and type(value) is float):
                return f"Radio stations → Item {item} → Track fraction (unverified)"
        return self._label(tokens)

    def _label(self, tokens: list[str]) -> str:
        if not tokens:
            return "value"
        parts = []
        for token in tokens[-3:]:
            if token.isdigit():
                parts.append(f"Item {int(token) + 1}")
            else:
                parts.append(self._humanize(token))
        return " → ".join(parts)

    def domains(self) -> list[dict[str, Any]]:
        counts = {section.hash: section.field_count for section in self.sections()}
        result = []
        for domain in DOMAINS:
            sources = counts if domain["id"] == "advanced" else domain["sections"]
            sections = [key for key in sources if counts.get(key)]
            fields = sum(counts[key] for key in sections)
            result.append(
                {
                    "id": domain["id"],
                    "title": domain["title"],
                    "description": domain["description"],
                    "sections": sections,
                    "fieldCount": fields,
                    "nav": domain.get("nav", True),
                    "menuCount": menu_counts.TOTALS.get(domain["id"]),
                    "subnav": [{**tab, "menuCount": menu_counts.tab_size(domain["id"], tab["id"], ANIMAL_PAGES)}
                               for tab in domain.get("subnav", [])],
                }
            )
        return result

    def _section_fields(self, hash_value: str) -> list[tuple[list[str], Any]]:
        index = self._section_index(hash_value)
        try:
            return collect_fields(json.loads(self._save.secs[index]))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return []

    def _domain_fields(self, hash_value: str, domain: str) -> list[dict[str, Any]]:
        index = self._section_index(hash_value)
        if domain == "completion":
            rows = self._completion_fields(hash_value)
            return rows or self._stat_fields(hash_value)
        if domain == "stats":
            return self._records_fields(hash_value)
        if domain == "activities":
            rows = self._stunt_fields(hash_value)
            return rows or self._stat_fields(hash_value)

        rows = self._stat_fields(hash_value)
        if rows:
            return rows
        try:
            parsed = json.loads(self._save.secs[index])
        except (json.JSONDecodeError, UnicodeDecodeError):
            return []
        return [
            {
                "path": pointer_for(tokens),
                "label": self._label(tokens),
                "valueLabel": self._value_label(tokens, value),
                "sectionName": self.section_names.get(hash_value, f"Section {hash_value}"),
                "key": tokens[-1] if tokens else "",
                "type": value_type(value),
                "value": value,
            }
            for tokens, value in collect_fields(parsed)
        ]

    def _stat_fields(self, hash_value: str) -> list[dict[str, Any]]:
        if hash_value.lower() != "0635cbd9":
            return []
        index = self._section_index(hash_value)
        try:
            groups, tables = savedit.stat_rows(self._save.secs[index])
            names = savedit.table_names(tables)
            raw_root = json.loads(self._save.secs[index])["$0x7a47cb05"]["$0x0635cbd9"]
        except Exception:
            return []

        rows = []
        for group_key, group in groups.items():
            for row_index, value in enumerate(group["value"]):
                base_index = group["base"][row_index]
                qualifier_index = group["qual"][row_index]
                owner_index = group["owner"][row_index]
                base_name = names["base"][base_index] if base_index < len(names["base"]) else None
                qualifier_name = (
                    names["qual"][qualifier_index] if qualifier_index < len(names["qual"]) else None
                )
                owner_name = names["owner"][owner_index] if owner_index < len(names["owner"]) else None
                base_hash = tables["base"][base_index] if base_index < len(tables["base"]) else 0
                qualifier_hash = (
                    tables["qual"][qualifier_index] if qualifier_index < len(tables["qual"]) else 0
                )
                owner_hash = tables["owner"][owner_index] if owner_index < len(tables["owner"]) else 0
                game_label = gamelabels.GAME_LABELS.get((base_hash, qualifier_hash, owner_hash))
                base_label = self._stat_base_label(base_name)
                qualifier_label = self._stat_qualifier_label(qualifier_name, qualifier_hash)
                owner_label = owner_name or f"Owner {owner_index}"
                path = self._stat_value_path(raw_root, group_key, row_index)
                rows.append(
                    {
                        "path": path,
                        "label": game_label
                        or f"{base_label} — {qualifier_label} — {owner_label}",
                        "key": f"{base_index}:{qualifier_index}:{owner_index}",
                        "type": value_type(value),
                        "value": value,
                        "sectionName": "Stats & Records",
                        "group": group_key,
                        "base": base_label,
                        "qualifier": qualifier_label,
                        "owner": owner_label,
                        "valueType": group["type"],
                    }
                )
        return rows

    def _completion_fields(self, hash_value: str) -> list[dict[str, Any]]:
        if hash_value.lower() != "0635cbd9":
            return []
        index = self._section_index(hash_value)
        try:
            groups, tables = savedit.stat_rows(self._save.secs[index])
            raw_root = json.loads(self._save.secs[index])["$0x7a47cb05"]["$0x0635cbd9"]
        except Exception:
            return []

        def resolve(base: Any, qualifier: Any, owner: Any) -> tuple[str, Any] | None:
            base_hash = featurelib.h(base)
            qualifier_hash = featurelib.h(qualifier) if qualifier else 0
            owner_hash = featurelib.h(owner)
            for group_key, group in groups.items():
                for row_index, value in enumerate(group["value"]):
                    if (
                        tables["base"][group["base"][row_index]] == base_hash
                        and tables["qual"][group["qual"][row_index]] == qualifier_hash
                        and tables["owner"][group["owner"][row_index]] == owner_hash
                    ):
                        return (
                            self._stat_value_path(raw_root, group_key, row_index),
                            value,
                        )
            return None

        rows = []
        overall = resolve("totalprogressmade", 0, "story000")
        if overall:
            rows.append({
                "label": "100% Completion", "track": "overall",
                "description": "Overall completion percentage",
                "kind": "Completion",
                "sectionName": "Completion",
                "values": [self._completion_value("Percentage", overall, "percent")],
            })
        for line in checklist.LINES:
            if line["key"] == "cardsets":
                continue
            values = []
            actual = self._completion_actuals().get(line["key"])
            if actual is not None:
                entry=self._actual_value(actual,unit="sets" if line["key"]=="kenton" else "count")
                if line["key"] in robberies.LINE_SUMS:entry["label"]="Category sum"
                values.append(entry)
            percent = resolve("totalprogressmade", line["qual"], "story000")
            if percent:
                if line["key"] in ("flamingos_or_playlists_1", "flamingos_or_playlists_2"):
                    stat = featurelib.Stats(self._save.secs[index])
                    import range_access
                    if not range_access.unique(stat, category_views.duplicate_stat_keys(stat), "totalprogressmade", line["qual"], "story000", "float"):
                        percent = None
                if percent:
                    values.append(self._completion_value("Percentage", percent, "percent"))
            if line["counter"]:
                base, qualifier, owner = line["counter"]
                counter = resolve(base, qualifier, owner)
                if counter:
                    values.append(self._completion_value("Linked counter", counter, line["unit"]))
            if values or line["key"] in ("races","stunts","flamingos_or_playlists_1","flamingos_or_playlists_2"):
                rows.append({
                    "label": {
                        "story": "Story Completion",
                        "magazines": "Magazines, Books & Comics Found (identified records)",
                        "styles": "Discovered Styles (identified records)",
                        "flamingos_or_playlists_1": "Cocaine Flamingos Destroyed",
                        "flamingos_or_playlists_2": "Unique Playlists Completed",
                    }.get(line["key"], line["label"].title()),
                    "track": line["key"], "target": line["of"], "measure": line["unit"],
                    **getattr(self, "_track_notes", {}).get(line["key"], {}),
                    "fullCredit": tasks.THRESHOLD if line["key"]=="optionaltasks" else line["of"],
                    "description": ("Story-only records · shared tasks also appear in Story Recap"
                                    if line["key"] == "story" else
                                    f"Target {line['of']}" if line["of"] is not None else "Completion line"),
                    "kind": "Completion",
                    "sectionName": "Completion",
                    "values": values,
                })
        card_sets = resolve("numcollected", "sportcardsetscompleted", "story000")
        card_set_percent = resolve("totalprogressmade", "soldsportscards", "story000")
        card_rows = self._card_set_rows()
        if card_sets and card_set_percent:
            states = [[v["value"] for c in r["detailRows"] for v in c["values"]
                       if v.get("role")=="found"] for r in card_rows]
            complete = sum(bool(group) and all(v is True for v in group) for group in states)
            known = sum(type(v) is bool for group in states for v in group)
            total = len(collectibles2.CARDS)
            collected = resolve("numcollected","collectiblecards","story000")
            rows.append({
                "label": "Collectible Card Sets Found", "track": "cardsets",
                "cardAudit":dict(found=sum(v is True for group in states for v in group) if known==total else None,
                                 total=total, teams=len(states), saved=collected[1] if collected else None),
                "target": next(line["of"] for line in checklist.LINES if line["key"]=="cardsets"),
                "description": "Verified card teams and editable completion counter",
                "kind": "Completion",
                "sectionName": "Completion",
                "values": [
                    {
                        "label": "Actual in save",
                        "type": "integer" if known==total else "string",
                        "value": complete if known==total else "Unknown",
                        "unit": "sets",
                        "readOnly": True,
                        "tone": "good" if known==total else None,
                    },
                    self._completion_value("Counter", card_sets, "sets"),
                    self._completion_value("Percentage", card_set_percent, "percent"),
                ],
            })
            if known!=total:
                rows[-1]["partialResults"]=dict(verified=known,total=total,unknown=total-known)
        try:
            stats = featurelib.Stats(self._save.secs[index])
            repeated = category_views.duplicate_stat_keys(stats)
            for record in rows:
                qualifier = {"kenton":"soldkentontreasures","cardsets":"soldsportscards"}.get(record.get("track"))
                if qualifier:
                    record["saleEarnings"] = category_views.sale_earnings(stats,repeated,qualifier)
        except (featurelib.FeatureError, KeyError, ValueError, IndexError, TypeError):
            pass
        rows.extend(card_rows)
        standout_vehicles = resolve("kitscollected", "vehicle", "story000")
        if standout_vehicles:
            rows.append({
                "label": "Standout Vehicles Found", "track": "standouts",
                "description": "Verified list entries and editable save counter",
                "kind": "Completion",
                "sectionName": "Completion",
                "values": [
                    {
                        "label": "Actual in save",
                        "type": "integer",
                        "value": self._standout_vehicle_count(),
                        "unit": "count",
                        "readOnly": True,
                        "tone": "good",
                    },
                    self._completion_value("Counter", standout_vehicles, "count"),
                ],
            })
        return rows

    def _records_fields(self, hash_value: str) -> list[dict[str, Any]]:
        import stats_records

        if hash_value.lower() != "0635cbd9" or sum(entry[0] == featurelib.STATS for entry in self._save.ents) != 1:
            return []
        try:
            text = self._save.text(featurelib.STATS)
            stats = featurelib.Stats(text)
            names = savedit.table_names(stats.tables)
            raw_root = json.loads(text)["$0x7a47cb05"]["$0x0635cbd9"]
            repeated = category_views.duplicate_stat_keys(stats)
        except (featurelib.money.SaveError, ValueError, TypeError, KeyError, IndexError):
            return []

        rows = []
        existing = set()
        for spec in self.records_stats:
            values = []
            base_hash = featurelib.h(spec.get("base"))
            qualifier_hash = featurelib.h(spec.get("qual") or 0)
            for index in spec.get("owners") or [0]:
                if not 0 <= index < len(stats.tables["owner"]):
                    continue
                identity = (base_hash, qualifier_hash, stats.tables["owner"][index])
                stat = stats.row(*identity)
                if (identity in repeated or not stat or stat["owner"] != index or
                        (spec.get("group") and spec["group"] != stat["group"])):
                    continue
                value, storage = stat["value"], stat["type"]
                if type(value) is not {"bool": bool, "float": float}.get(storage, int):
                    continue
                shared_kind = animal_history.SHARED_COUNTERS.get(identity)
                if shared_kind and (storage != shared_kind or not 0 <= value <= STAT_TYPE_RANGES[shared_kind][1]):
                    continue
                path = self._stat_value_path(raw_root, stat["group"], stat["row"])
                if path in existing:
                    continue
                existing.add(path)
                owner = names["owner"][index] or f"Owner {index}"
                field = dict(path=path, label=owner, owner=owner, type=value_type(value),
                             value=str(value) if storage == "int64" else value, unit=spec.get("unit", "value"))
                if storage != "float":
                    field["gameType"] = storage
                if shared_kind:
                    field.update(section="0635cbd9", mode="game_stat", expected=[*identity, storage, str(value)])
                if base_hash == featurelib.h("deaths") and qualifier_hash == 0:
                    field["deathTotal"] = True
                values.append(field)
            if values:
                rows.append(dict(label=spec.get("label") or self._stat_base_label(spec.get("base")),
                                 description=spec.get("unit", "value").title(), kind="Stat", sectionName="Stats",
                                 key=spec.get("id") or spec.get("label"), values=values))
        rows.extend(stats_records.rows(stats, repeated, raw_root, self._stat_value_path, featurelib.h, existing))
        return rows

    def _stunt_fields(self, hash_value: str, choice: str = "") -> list[dict[str, Any]]:
        if hash_value.lower() != "0635cbd9":
            return []
        index = self._section_index(hash_value)
        try:
            groups, tables = savedit.stat_rows(self._save.secs[index])
            raw_root = json.loads(self._save.secs[index])["$0x7a47cb05"]["$0x0635cbd9"]
            groups_by_key = {}
            for group_key, group in groups.items():
                for i, value in enumerate(group["value"]):
                    key = (tables["base"][group["base"][i]], tables["qual"][group["qual"][i]],
                           tables["owner"][group["owner"][i]])
                    groups_by_key[key] = None if key in groups_by_key else (group_key, i, value)
        except Exception:
            return []

        storage = {"completionstate":"u8", "found":"bool", "numtimescompleted":"u32",
                   "partimecompleted":"bool", "fastesttime":"int64", "maxairtime":"int64",
                   "mostflips":"u8", "mostrolls":"u8", "farthestdist":"float",
                   "fastestspeed":"float", "mostheightgained":"float", "maxheightaboveground":"float",
                   "activity_distance_in":"int64"}
        unique_stats = sum(entry[0] == featurelib.STATS for entry in self._save.ents) == 1

        def resolve(base: Any, qualifier: Any, owner: Any = "story000") -> tuple[str, Any] | None:
            key = (featurelib.h(base), featurelib.h(qualifier) if qualifier else 0, featurelib.h(owner))
            found = groups_by_key.get(key)
            if not found:
                return None
            group_key, row_index, value = found
            kind = storage[base]
            if groups[group_key]["type"] != kind or type(value) is not {"bool":bool,"float":float}.get(kind,int):
                return None
            return (
                self._stat_value_path(raw_root, group_key, row_index),
                value,
            )

        labels = {
            "jumps": "Stunt jump",
            "base": "Base jump",
            "bridges": "Under the bridge",
            "knife": "Knife flight",
        }
        rows = []
        base_catalog = category_views.catalog("named/base-jumps")
        base_pins = {p["pin"]: p for p in base_catalog["pins"]}
        bases = {int(p["hash"], 16): p for p in base_catalog["pins"] if p["hash"]}
        guesses = category_views.PAIRINGS["base"]
        for key, number in guesses.items():
            bases.setdefault(int(key, 16), base_pins[number])
        knife = {int(r["hash"], 16) for r in category_views.catalog("named/knife-flights")["items"]}
        positions = {}
        try:
            pins = json.loads((DEMO_ROOT/"static/atlas/pins.json").read_text(encoding="utf-8"))
            counts = Counter(p["key"] for p in pins)
            mapped = {(p["group"],p["key"]) for p in pins if counts[p["key"]]==1 and valid_atlas_pin(p)}
        except (OSError, ValueError, KeyError, TypeError):
            mapped = set()
        for group_id, _, hashes, _, _ in savedit.STUNT_GROUPS:
            if group_id == "jumps":
                hashes = sorted(hashes, key=lambda h: self.stunt_names.get(h, {}).get("pin", math.inf))
            elif group_id == "base":
                hashes = sorted(hashes, key=lambda h: bases.get(h, {}).get("pin", math.inf))
            for stunt_hash in hashes:
                pin = self.stunt_names.get(stunt_hash) if group_id == "jumps" else None
                if group_id == "base":
                    pin = bases.get(stunt_hash)
                kind = "knife" if group_id == "bridges" and stunt_hash in knife else group_id
                if choice and kind != choice:
                    continue
                found = resolve("found", stunt_hash)
                state = resolve("completionstate", stunt_hash)
                times = resolve("numtimescompleted", stunt_hash)
                position = positions[kind] = positions.get(kind, 0) + 1
                if not state or type(state[1]) is not int or state[1] not in (0,1,3):
                    rows.append(dict(label=pin["label"] if pin else f"{labels[kind]} {position}",
                                     activity=kind,atlasId=f"{stunt_hash:08x}",mappedStunt=False,
                                     description="Missing or unknown result · read only",kind="Stunt",sectionName="Stunts",
                                     values=[dict(label=menu_counts.STUNTS[kind][1],type="string",
                                                  value="Unknown",readOnly=True)]))
                    continue
                values = [self._stunt_value("Discovered", found, "boolean")]
                completed_label = {
                    "jumps": "Jumped",
                    "base": "Landed",
                }.get(group_id, "Flight completed")
                values.append(self._stunt_value(
                    completed_label, state, "boolean", mode="stunt_jump",
                    display_value=state[1] in (1, 3),
                ))
                if group_id in ("jumps", "base"):
                    values.append(self._stunt_value(
                        "Jumped with challenge" if group_id == "jumps" else "Landed under par",
                        state, "boolean", mode="stunt_challenge", display_value=state[1] == 3,
                    ))
                if group_id == "base":
                    values.append(self._stunt_value(
                        "Par time beaten", resolve("partimecompleted", stunt_hash), "boolean",
                    ))
                    if pin and pin.get("parMs") is not None:
                        values.append({
                            "label": "Pin par time", "readOnly": True, "type": "number",
                            "value": self._run_display("maxairtime", pin["parMs"]), "unit": "s",
                        })
                    best = resolve("fastesttime", stunt_hash)
                    if best:
                        values.append(self._stunt_value(
                            "Best time", best, "number", mode="run_seconds", unit="s",
                            display_value=self._run_display("maxairtime", best[1]),
                        ))
                        if pin and pin.get("hash") and pin.get("parMs"):
                            values[-1]["maxBestMs"] = pin["parMs"] - 1
                values = [value for value in values if value]
                if times:
                    values.append(self._stunt_value("Times completed", times, "integer"))
                if group_id == "jumps":
                    for key, title in (("mostflips", "Most flips"), ("mostrolls", "Most rolls")):
                        run_count = resolve(key, stunt_hash)
                        if run_count:
                            values.append(self._stunt_value(title, run_count, "integer", group="Run"))
                for base_name, label in (
                    ("farthestdist", "Farthest distance"),
                    ("fastestspeed", "Fastest speed"),
                    ("maxairtime", "Maximum airtime"),
                    ("mostheightgained", "Most height gained"),
                ):
                    run = resolve(base_name, stunt_hash)
                    if run:
                        values.append(
                            self._stunt_value(
                                label,
                                run,
                                "number",
                                group="Run",
                                display_value=self._run_display(base_name, run[1]),
                                unit=self._run_unit(base_name),
                                scale=self._run_scale(base_name),
                                mode=self._run_mode(base_name),
                            )
                        )
                if unique_stats and group_id == "jumps":
                    peak = resolve("maxheightaboveground", stunt_hash)
                    if peak:
                        field = self._stunt_value("Max height above ground", peak, "number", group="Run")
                        field.update(gameType="float")
                        values.append(field)
                if unique_stats and group_id in ("jumps", "bridges"):
                    raw_run = resolve("activity_distance_in", stunt_hash)
                    if raw_run and 0 <= raw_run[1] <= STAT_TYPE_RANGES["int64"][1]:
                        value = str(raw_run[1])
                        field = self._stunt_value("Run value", raw_run, "integer", mode="stunt_run_value",
                                                  group="Run", display_value=value)
                        field.update(gameType="int64", expected=[f"{stunt_hash:08x}", value])
                        values.append(field)
                sample = stunt_examples.RESULTS.get(stunt_hash)
                if sample:
                    suggestions = dict(zip(stunt_examples.LABELS, sample))
                    for field in values:
                        suggested = suggestions.get(field["label"])
                        if suggested is None or suggested <= 0 or field.get("readOnly"):
                            continue
                        if field["label"] == "Best time" and (
                            not field.get("maxBestMs") or round(suggested * 1000) > field["maxBestMs"]
                        ):
                            continue
                        field["suggested"] = str(suggested)
                rows.append({
                    "label": pin["label"] if pin else f"{labels[kind]} {position}",
                    "unverified": group_id == "base" and pin is not None and not pin["hash"],
                    "activity": kind, "atlasId": f"{stunt_hash:08x}",
                    "mappedStunt": bool(pin and pin.get("hash") and (kind,f"{stunt_hash:08x}") in mapped),
                    "description": (
                        "Seen (jumped without challenge)" if group_id == "jumps" and state[1] == 1
                        else labels[kind]
                    ),
                    "kind": "Stunt",
                    "sectionName": "Stunts",
                    "values": values,
                })
        return rows

    @staticmethod
    def _stat_value_path(raw_root: dict[str, Any], group_key: str, row_index: int) -> str:
        value = raw_root[group_key][savedit.K_VAL]
        nested = "$data/" if isinstance(value, dict) else ""
        return f"/$0x7a47cb05/$0x0635cbd9/{group_key}/$0x450ce2f0/{nested}{row_index}"

    @staticmethod
    def _stunt_value(
        label: str,
        resolved: tuple[str, Any] | None,
        value_type_name: str,
        mode: str | None = None,
        display_value: Any = None,
        group: str = "Status",
        unit: str | None = None,
        scale: float = 1,
    ) -> dict[str, Any] | None:
        if not resolved:
            return None
        path, value = resolved
        return {
            "label": label,
            "path": path,
            "type": value_type_name,
            "value": display_value if display_value is not None else value,
            "expected": value,
            "mode": mode,
            "group": group,
            "unit": unit,
            "scale": scale,
        }

    @staticmethod
    def _run_scale(base_name: str) -> float:
        return 1.0

    @staticmethod
    def _run_mode(base_name: str) -> str | None:
        if base_name == "fastestspeed":
            return "run_mph"
        if base_name == "maxairtime":
            return "run_seconds"
        return None

    @staticmethod
    def _run_unit(base_name: str) -> str:
        return {
            "farthestdist": "m",
            "fastestspeed": "mph",
            "maxairtime": "s",
            "mostheightgained": "m",
        }.get(base_name, "")

    @staticmethod
    def _run_display(base_name: str, value: Any) -> Any:
        if base_name == "maxairtime":
            seconds = Decimal(value) / 1000
            return format(seconds, "f") if abs(value) >= 2**52 else float(seconds)
        if base_name == "fastestspeed":
            return round(float(value) * 2.2369362920544, 3)
        return value

    @staticmethod
    def _completion_value(label: str, resolved: tuple[str, Any], unit: str) -> dict[str, Any]:
        path, value = resolved
        return {
            "label": label,
            "path": path,
            "type": value_type(value),
            "value": value,
            "unit": unit,
        }

    def section_hash(self, index: int) -> str:
        return "%08x" % (self._save.ents[index][0] & 0xFFFFFFFF)

    def sections(self) -> list[SectionInfo]:
        result: list[SectionInfo] = []
        for index, section in enumerate(self._save.secs):
            hash_value = self.section_hash(index)
            try:
                parsed = json.loads(section)
                field_count = len(collect_fields(parsed))
            except (json.JSONDecodeError, UnicodeDecodeError):
                field_count = 0
            result.append(
                SectionInfo(
                    index=index,
                    hash=hash_value,
                    name=self.section_names.get(hash_value, f"Section {hash_value}"),
                    text_length=len(section),
                    field_count=field_count,
                )
            )
        return result

    def _section_index(self, hash_value: str) -> int:
        try:
            target = int(hash_value, 16) & 0xFFFFFFFF
        except (TypeError, ValueError):
            raise EditorError("bad_section")
        try:
            return self._save.index(target)
        except Exception as exc:
            raise EditorError("bad_section", str(exc)) from exc

    def fields(
        self,
        hash_value: str,
        query: str = "",
        offset: int = 0,
        limit: int = 100,
        raw: bool = False,
        domain: str = "",
        subnav: str = "",
        choice: str = "",
        stunt_filter: str = "",
        vehicle_family: str = "",
        weapon_shop: str = "",
    ) -> dict[str, Any]:
        index = self._section_index(hash_value)
        definition = next((d for d in DOMAINS if d["id"] == domain), None)
        tabs = definition.get("subnav", ()) if definition else ()
        if tabs and subnav and not any(t["id"] == subnav for t in tabs):
            raise EditorError("bad_category")
        if tabs and not subnav:
            subnav = "stunts" if domain == "activities" else tabs[0]["id"]
        shop_categories = None
        if raw or domain == "advanced":
            try:
                parsed = json.loads(self._save.secs[index])
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise EditorError("section_not_json", str(exc)) from exc
            rows = []
            for tokens, value in collect_fields(parsed):
                path = pointer_for(tokens)
                label = self._raw_label(hash_value, tokens, value)
                rows.append(
                    {
                        "path": path,
                        "label": label,
                        "valueLabel": self._value_label(tokens, value),
                        "sectionName": self.section_names.get(hash_value, f"Section {hash_value}"),
                        "key": tokens[-1] if tokens else "",
                        "type": value_type(value),
                        "value": value,
                    }
                )
        elif domain == "wardrobe":
            current = self.working_path.read_bytes()
            page = wardrobe_fields.snapshot(current, subnav)
            page["body"] = wardrobe_fields.body_fields.snapshot(current, page["who"], self.original_path.read_bytes())
            import body_shapes
            page["bodyShapes"]=body_shapes.snapshot(self._save,page["who"])
            import tattoo_fields
            page["tattoos"]=tattoo_fields.snapshot(current)[page["who"]]
            import tattoo_reward_sets
            page["tattooRewardSets"]=tattoo_reward_sets.snapshot(current)
            import clothing_shop
            page["clothingShop"]=clothing_shop.snapshot(current,page["who"])
            import barber_fields
            page["barber"]=barber_fields.snapshot(current)[page["who"]]
            if page["who"]=="lucia":
                import salon_fields
                page["salon"]=salon_fields.snapshot(current)
            if page["who"]=="lucia":
                import story_hair_fields
                page["storyHair"]=story_hair_fields.snapshot(current)
            rows = [page]
        elif domain == "garage":
            rows = [garage_fields.snapshot(self.working_path.read_bytes())]
        elif domain == "character":
            rows = character_fields.rows(self.working_path.read_bytes())
            character_fields.attach_stat_details(self, rows)
        elif domain == "weapons":
            rows = self._weapon_fields(subnav)
        elif domain == "animals":
            rows = self._animal_fields(subnav or "hunting")
        elif domain == "stats" and subnav == "completion":
            rows = self._completion_fields(hash_value)
        elif domain == "activities" and subnav == "stunts":
            rows = self._stunt_fields(hash_value, choice)
            if not choice:
                rows = category_views.menu_order(rows, "activity", tuple(menu_counts.STUNTS))
        elif domain == "gangs":
            rows, gang_menu = gang_fields.page(self.working_path.read_bytes(), subnav)
        elif domain == "robberies":
            rows, robbery_menu, robbery_summary, _ = robbery_fields.fields(self._save, subnav)
        elif domain=="stats" and subnav=="consumption":
            rows=consumption_records.rows(self)
        elif domain=="stats" and subnav=="progression-counters":
            import stats_progression
            rows=stats_progression.rows(self)
        elif domain=="stats" and subnav=="shops-venues":
            rows=shop_records.rows(self)
            shop_categories=sorted({row["shopCategory"] for row in rows})
            if choice:
                rows=[row for row in rows if row["shopCategory"]==choice]
        elif domain=="stats" and subnav=="money-history":
            rows=money_history.rows(self)
        elif domain=="stats" and subnav=="travel":
            rows=travel_history.rows(self)
        elif domain=="stats" and subnav=="combat":
            rows=combat_history.rows(self, include_death_history=True)
        elif domain=="stats" and subnav=="wanted":
            rows=wanted_history.rows(self)
        elif domain=="stats" and subnav=="favorites":
            rows=favorite_records.rows(self)
        elif domain=="vehicles" and subnav=="driving-history":
            rows=driving_records.rows(self)
        elif domain == "vehicles" and subnav == "vinyls":
            rows = progress_fields.vinyl_rows(self._save)
        elif domain == "collections" and subnav == bottle_records.TAB:
            rows, bottle_menu, bottle_summary = bottle_records.page(self)
        elif definition and domain != "stats":
            rows = category_views.records(self, domain, subnav, choice)
        else:
            rows = self._domain_fields(hash_value, domain)

        if domain in ("animals", "robberies", "story-recap") and not raw:
            category_views.distinguish_records(rows)
        summary = ""
        stunt_totals = None
        medal_totals = None
        race_totals = None
        if domain=="activities" and subnav in ("shooting-ranges","racing-challenges") and not raw:
            medal_totals=menu_counts.medal_totals(self._save,subnav)
        art_status = None
        drone_totals = None
        gym_exercises = None
        gym_exercise_times = None
        gym_activity = None
        driving_history = domain == "vehicles" and subnav == "driving-history" and not raw
        resprays = driving_records.respray_rows(self) if driving_history else []
        driving_stunts = driving_records.stunt_rows(self) if driving_history else []
        play_totals=(menu_counts.play_totals(self._save,rows,subnav)
                     if domain=="activities" and subnav in ("sports","games") and not raw else None)
        if play_totals and subnav=="sports":
            fields=category_views.StatFields(self)
            repeated=category_views.duplicate_stat_keys(fields.stats)
            if sum(entry[0] == featurelib.STATS for entry in self._save.ents) == 1:
                gym_exercises=category_views.gym_exercise_rows(fields,repeated)
                gym_exercise_times=category_views.gym_exercise_rows(fields,repeated,times=True)
                gym_activity=category_views.gym_activity_rows(fields,repeated)
                for group in ("Mini golf", "Basketball"):
                    play_totals[group]["history"] = category_views.sport_history_rows(fields, repeated, group)
            counter=category_views.sport_stat(fields,repeated,
                                              "Course counter","golfcoursescompleted",0,"int32")
            if counter.get("mode")=="game_stat":
                counter["value"]=str(counter["value"])
                play_totals["Mini golf"]["control"]=counter
        if play_totals and subnav=="games":
            fields=category_views.StatFields(self)
            totals=category_views.arcade_totals(fields,category_views.duplicate_stat_keys(fields.stats))
            for v in totals:
                if v["type"]=="integer":
                    v["value"]=str(v["value"])
            times=[v["value"] for row in rows for v in row["values"]
                   if v["label"]=="Play time" and v.get("gameType")=="int64"]
            play_totals["Games"].update(controls=totals,combined=str(sum(map(int,times))) if len(times)==4 else None)
            import arcade_fields
            play_totals["Games"]["scores"]=arcade_fields.cabinet_scores(self._save)
            play_totals["Games"]["worlds"]=arcade_fields.world_fields(self._save)
        if domain == "collections" and subnav == bottle_records.TAB and not raw:
            menu, summary = bottle_menu, bottle_summary
        elif domain == "gangs" and not raw:
            menu = gang_menu
        elif domain == "robberies" and not raw:
            menu, summary = robbery_menu, robbery_summary
            menu[0]["robberyHistory"] = robbery_fields.history_rows(self._save)
        elif domain == "equipment" and not raw:
            menu = category_views.equipment_usage_rows(self)
        else:
            menu = [] if raw else menu_counts.progress(self, domain, subnav, choice, rows)
        menu_count = menu_counts.tab_size(domain, subnav, ANIMAL_PAGES) if subnav else menu_counts.TOTALS.get(domain)
        if (menu and domain not in ("gangs", "robberies", "challenges", "equipment")
                and (domain, subnav) != ("collections", bottle_records.TAB)):
            menu_count = len(menu)
        elif choice or domain == "vehicles":
            menu_count = len(rows)
        if domain == "animals" and not raw:
            states = [menu_counts.value(r) for r in rows]
            variants = states.count("Seen via variant") + states.count("Examined via variant")
            found = states.count("Seen") + states.count("Examined") + variants
            examined = states.count("Examined") + states.count("Examined via variant")
            summary = f"Discovered · {found} of {menu_count} · Examined · {examined}"
            if variants:
                summary += f" · Recorded via variant · {variants}"
            if "Variant sighting unconfirmed" in states:
                summary += " · Female turkey alias discovery count unconfirmed"
            if "Undiscovered" in states and not any(
                    v.get("mode")=="animal_discovery" for r in rows for v in r["values"]):
                import animal_discovery
                summary += " · " + (animal_discovery.discrepancy(self._save) or
                                    "Discovery paused. Check the animal records and completion values.")
            elif subnav == "other":
                import animal_discovery
                offset_note = animal_discovery.other_offset_note(self._save)
                if offset_note:
                    summary += " · " + offset_note
        elif domain == "weapons" and not raw:
            stats = featurelib.Stats(self._save.text(featurelib.STATS))
            studied = stats.value("studied", compendium.C_WEAPONS)
            standard = stats.value("studied", compendium.C_STANDARD)
            if studied is not None and standard is not None:
                summary = f"Studied · {studied} total, {standard} standard. Rows show inventory by character."
        elif domain=="vehicles" and subnav=="driving-history" and not raw:
            menu_count=None
            summary="Stored driving statistics by model. Garage contents and discovery are separate."
        elif domain == "vehicles" and subnav == "vinyls" and not raw:
            menu_count = None  # These are shop options, outside the vehicle Progress totals.
            summary = "Experimental · These flags have not been verified in the shop. Undo restores the original state."
        elif domain == "vehicles" and subnav == "standouts" and choice in category_views.EXTRA_KIT_CHOICES and not raw:
            menu_count = None
        elif domain == "vehicles" and not raw:
            discovered = sum(any(v["label"] == "Discovered" and v["value"] for v in r["values"]) for r in rows)
            summary = f"Discovered · {discovered} of {len(rows)}"
            if subnav == "standouts" and choice:
                summary += " in this inferred group"
        elif domain == "equipment" and not raw:
            acquired = sum(r["values"][0]["value"] == "Yes" for r in rows)
            unknown = sum(r["values"][0]["value"] == "Unknown" for r in rows)
            summary = f"Acquired · {acquired} of {len(rows)}"
            if unknown:
                summary += f" · {unknown} unknown"
        elif domain == "activities" and subnav == "racing-challenges" and not raw:
            counts = category_views.race_medal_counts(rows)
            menu = [progress_fields.reward_row(self._save, mode, counts.get(mode))
                    for mode in progress_fields.RACE_REWARDS]
            summary = f"Gold medals · {sum(menu_counts.value(r) == 'gold' for r in rows)} of {len(rows)}"
            unknown = sum(menu_counts.value(r)=="Unknown" for r in rows)
            if unknown:
                summary += f" · {unknown} unknown"
        elif domain == "activities" and subnav == "stunts" and choice in menu_counts.STUNTS and not raw:
            summary = menu_counts.stunt_summary(choice, rows)
            stunt_totals = menu_counts.stunt_totals(self, choice, rows)
        elif domain == "activities" and menu:
            if subnav == "racing":
                race_totals=menu_counts.race_totals(self._save,rows,menu)
                race_totals["history"] = category_views.race_history(self)
                total = sum(n for _, parts in menu_counts.RACING.values() for _, n in parts)
                summary = f"{total} races across {len(menu)} groups · Gold trials are listed under Race Challenges"
            elif subnav == "shooting-ranges":
                summary = f"Difficulty records with gold · {sum(menu_counts.value(r) == 'gold' for r in rows)} of {len(rows)}"
                unknown = sum(menu_counts.value(r)=="Unknown" for r in rows)
                if unknown:
                    summary += f" · {unknown} unknown"
            elif subnav == "top-fun-drones":
                results = [r["values"][1]["value"] for r in rows]
                beaten = results.count(3)
                flown = beaten+results.count(1)
                summary = f"Routes flown · {flown}/{len(rows)} · Par beaten · {beaten}/{len(rows)}"
                if "Unknown" in results:
                    summary += f" · Unverified · {results.count('Unknown')}"
                drone_totals=menu_counts.drone_totals(self,menu,None if "Unknown" in results else flown)
            elif subnav == "stunts":
                summary = f"Stunts completed · {sum(menu_counts.value(r) for r in menu)} of {len(rows)}"
        elif domain == "collections" and subnav == "kenton-treasures" and not raw:
            audit = category_views.kenton_audit(self)
            ocio = audit["ocio"] if audit["ocio"] is not None else "unknown"
            summary = f"{len(rows)} treasures across {audit['sites']} dive sites · N.S. del Ocio doubloons {ocio} / 10"
        elif domain == "collections" and subnav == "ahol-street-art" and not raw:
            art_status = scan_records.art_status(self._save)
        elif domain == "collections" and subnav == "waink-locations":
            summary = "108 WAiNK locations · 92 named · 1 inferred billboard · 15 tags by count · 32 underwater records"
        elif domain == "collections" and subnav == "collectible-cards":
            found = [v["value"] for team in rows for card in team.get("detailRows", ())
                     for v in card["values"] if v.get("role")=="found" and type(v["value"]) is bool]
            total = len(collectibles2.CARDS)
            summary = f"Cards found · {sum(found)} of {total}"
            if len(found)!=total:
                summary = f"Cards found · {sum(found)} confirmed · {total-len(found)} unknown"
        elif domain == "gangs" and not raw:
            summary = f"Hideouts cleared · {sum(menu_counts.value(r) == 'cleared' for r in rows)} of {len(rows)}"
        elif domain in ("challenges", "cheats"):
            summary = f"{'Completed' if domain == 'challenges' else 'Unlocked'} · {sum(menu_counts.value(r) == 'Yes' for r in rows)} of {len(rows)}"
            if not rows and domain=="cheats":
                summary = "Cheat flags unavailable"
        vehicle_families = None
        if not raw and (domain, subnav) == ("vehicles", "standouts") and choice not in category_views.EXTRA_KIT_CHOICES:
            family_counts = {}
            for record in rows:
                family = record.get("baseFamily")
                if family:
                    key = family["key"]
                    if key not in family_counts:
                        family_counts[key] = dict(family, count=0)
                    family_counts[key]["count"] += 1
            vehicle_families = sorted(family_counts.values(), key=lambda family: family["name"].casefold())
            if vehicle_family:
                rows = [r for r in rows if r.get("baseFamily", {}).get("key") == vehicle_family]
        weapon_shops = None
        if not raw and (domain,subnav)==("weapons","variants"):
            shops=Counter(r["variantShop"] for r in rows if r.get("variantShop"))
            weapon_shops=sorted((dict(name=shop,count=count) for shop,count in shops.items()),key=lambda r:r["name"].casefold())
            if weapon_shop=="__shops__":
                rows=[r for r in rows if r.get("variantShop")]
            elif weapon_shop:
                rows=[r for r in rows if r.get("variantShop")==weapon_shop]
        needle = query.strip().lower()
        if domain=="activities" and subnav=="stunts" and len(needle)>1 and needle[0]==needle[-1]=='"':
            rows = [r for r in rows if r["label"].lower()==needle[1:-1]]
        elif needle:
            rows = [
                row
                for row in rows
                if needle
                in (
                    f"{row.get('path') or ''} {row['label']} "
                    f"{row.get('description') or ''} {row.get('valueLabel') or ''} {row.get('sectionName','')} "
                    f"{row.get('favoriteName') or ''} "
                    f"{row.get('searchAliases', '')} "
                    f"{row.get('courseCode','')} {row.get('courseAlias','')} "
                    f"{self._activity_search_labels(row) if domain=='activities' and subnav in ('sports','games','top-fun-drones') else ''} "
                    f"{' '.join(x['label'] for x in row.get('detailRows', []))} "
                    f"{row.get('value') if 'value' in row else ''}"
                ).lower()
            ]

        limit = max(1, min(limit, 500))
        from stunt_liveries import snapshot as livery_snapshot
        stunt_filters = None
        if stunt_totals:
            flag = menu_counts.STUNTS[choice][1]
            bonus = {"base":"Par time beaten", "jumps":"Jumped with challenge"}.get(choice)
            tests = {
                "all": lambda r: True,
                "open": lambda r: menu_counts.value(r, flag) is False,
                "undiscovered": lambda r: menu_counts.value(r, "Discovered") is False,
            }
            if bonus:
                tests["retry"] = lambda r: (menu_counts.value(r,flag) is True and
                                             menu_counts.value(r,bonus) is False)
            tests["unknown"] = lambda r: type(menu_counts.value(r,flag)) is not bool
            stunt_filters = {key:sum(test(r) for r in rows) for key,test in tests.items()}
            if stunt_filter in tests:
                rows = list(filter(tests[stunt_filter],rows))
            if offset >= len(rows):
                offset = max(0,len(rows)-1) // limit * limit
        if not raw and domain != "advanced":
            item_photos.decorate(domain, subnav, rows)
            item_photos.decorate(domain, subnav, menu)
        total = len(rows)
        offset = max(0, offset)
        studied_counters = studied_fields.rows(self, domain, subnav, choice) if not raw else []
        consumption_history = (consumption_records.history_rows(self)
                               if not raw and (domain, subnav) == ("stats", "consumption") else [])
        weapon_cosmetics = weapon_records.cosmetic_rows(self) if (domain, subnav) == ("weapons", "guns") and not raw else []
        weapon_extras = []
        if not raw and (domain, subnav) in weapon_records.EXTRA_ROUTES:
            weapon_extras = [row for row in weapon_records.extra_rows(self) if (row["area"], row["tab"]) == (domain, subnav)]
        return {
            "section": hash_value,
            "name": self.section_names.get(hash_value, f"Section {hash_value}"),
            "total": total,
            "summary": summary,
            "menuCount": menu_count,
            **({"vehicleFamilies": vehicle_families} if vehicle_families is not None else {}),
            **({"dacityCoin":dacity_coin.snapshot(self._save)} if domain=="character" and not raw else {}),
            **({"weaponShops": weapon_shops} if weapon_shops is not None else {}),
            **({"optionalMelee":base_weapon_grants.optional_snapshot(self._save)} if (domain,subnav)==("weapons","melee") and not raw else {}),
            **({"missionLoadouts": mission_loadouts.snapshot(self._save)} if domain=="weapons" and not raw else {}),
            **({"weaponCoupons": weapon_coupons.snapshot(self._save),"weaponShopOffers":weapon_shop_offers.snapshot(self._save)} if (domain,subnav)==("weapons","guns") and not raw else {}),
            **({"stuntTotals":stunt_totals,"stuntFilters":stunt_filters} if stunt_totals else {}),
            **({"stuntLiveries":livery_snapshot(self._save)} if domain=="activities" and subnav=="stunts" and choice=="jumps" and not raw else {}),
            **({"medalTotals":medal_totals} if medal_totals else {}),
            **({"rangeWaivers":range_waivers.snapshot(self._save)} if domain=="activities" and subnav=="shooting-ranges" and not raw else {}),
            **({"raceTotals":race_totals} if race_totals else {}),
            **({"raceAccess":race_access.snapshot(self._save,subnav)} if domain=="activities" and subnav in race_access.GROUPS and not raw else {}),
            **({"artStatus":art_status} if art_status else {}),
            **({"droneTotals":drone_totals} if drone_totals else {}),
            **({"cheatDifferences":category_views.cheat_differences(self._save)}
               if domain=="cheats" and not raw else {}),
            **({"cheatContext":category_views.cheat_context(self._save)}
               if domain in ("cheats","challenges") and not raw else {}),
            **({"optionalCheats":optional_cheats.snapshot(self._save)} if domain=="cheats" and subnav=="player" and not raw else {}),
            **({"cheatExtras":category_views.cheat_extra_fields(self._save)}
               if domain == "cheats" and subnav == "player" and not raw else {}),
            **({"playTotals":play_totals} if play_totals else {}),
            **({"gymExercises":gym_exercises} if gym_exercises else {}),
            **({"gymExerciseTimes":gym_exercise_times} if gym_exercise_times else {}),
            **({"gymActivity":gym_activity} if gym_activity else {}),
            **({"resprays":resprays} if resprays else {}),
            **({"drivingStunts":driving_stunts} if driving_stunts else {}),
            **({"visitLocations":visit_fields.snapshot(self)} if (domain,subnav)==("stats","shops-venues") and not raw else {}),
            **({"shopCategories":shop_categories} if shop_categories is not None else {}),
            **({"studiedCounters": studied_counters} if studied_counters else {}),
            **({"weaponExtras": weapon_extras} if weapon_extras else {}),
            **({"weaponCosmetics": weapon_cosmetics} if weapon_cosmetics else {}),
            **({"huntingSales": hunting_sales.snapshot(self._save)} if (domain,subnav)==("animals","hunting") and not raw else {}),
            **({"animalHistory": animal_history.rows(self)} if (domain, subnav) == ("animals", "other") and not raw else {}),
            **({"safehouseStock":safehouse_stock.snapshot(self._save)} if domain=="equipment" and not raw else {}),
            **({"watchWorldRecords":watch_world_records.snapshot(self._save)} if (domain, subnav)==("collections", "exploration") and not raw else {}),
            **({"optionalPockets":pocket_supplies.optional_snapshot(self._save)} if (domain, subnav)==("collections", "exploration") and not raw else {}),
            **({"rewardDocuments": reward_documents.snapshot(self._save)} if (domain, subnav)==("collections", "exploration") and not raw else {}),
            **({"radioFlags": radio_fields.snapshot(self.working_path.read_bytes())} if (domain, subnav)==("collections", "exploration") and not raw else {}),
            **({"ocioPickups": category_views.ocio_rows(self), "treasureUnlocks": treasure_unlocks.snapshot(self._save)}
               if (domain, subnav) == ("collections", "kenton-treasures") and not raw else {}),
            **({"consumptionHistory": consumption_history} if consumption_history else {}),
            **({"missionTotals": mission_totals.rows(self), "lastMission": last_mission.control(self._save),
                "storyEvidence": story_events.evidence(self._save),"helpGates":help_gates.snapshot(self._save),
                "storyUnlocks":story_unlocks.snapshot(self._save),
                "characterDeaths":persistent_character_deaths.snapshot(self._save),
                "activeContentTags":active_content_tags.snapshot(self._save),
                "worldEventMembership":world_event_membership.snapshot(self._save),
                "housePaint":house_paint.snapshot(self._save),
                "characterSchedules":character_schedules.snapshot(self._save),
                "encounterCooldowns":encounter_fields.snapshot(self._save)}
               if domain == "story-recap" and not raw else {}),
            **({"contactTotals": category_views.contact_totals(self),
                "phoneRecords": phone_records.snapshot(self.working_path.read_bytes()),
                "phoneSettings":phone_settings.snapshot(self._save),
                "messageHistory":message_history.snapshot(self._save),
                "socialFeed": social_feed.snapshot(self._save),
                "phoneCases": phone_cases.snapshot(self._save),"phoneItems":phone_items.snapshot(self._save),"bankPayees":bank_payees.snapshot(self._save)} if domain == "contacts" and not raw else {}),
            **({"additionalStats": additional_stats.rows(self._save, domain, subnav)} if not raw else {}),
            "menu": menu,
            "offset": offset,
            "limit": limit,
            "fields": rows[offset : offset + limit],
        }

    @staticmethod
    def _activity_search_labels(row):
        labels = [row.get("editGroup","")]
        if row.get("droneRouteId"):
            labels.append(f"{row['label']} · {row['description']}")
            labels.extend(f"{row['label']} · {row['description']} · {v['label']}" for v in row["values"])
        labels.extend(v["label"] for v in row.get("values",[]) if not v.get("readOnly"))
        labels.extend(v["label"] for pair in row.get("holes",[]) for v in pair)
        labels.extend(v["cabinetGroup"] for v in row.get("values",[]) if v.get("cabinetGroup"))
        return " ".join(labels)

    def _locate(self, text: bytes, tokens: list[str]) -> tuple[int, int]:
        position = 0
        current = json.loads(text)
        for token in tokens:
            if isinstance(current, dict):
                if token not in current:
                    raise EditorError("stale_field")
                position, _ = featurelib.member(text, position, token)
                current = current[token]
            elif isinstance(current, list):
                if not token.isdigit():
                    raise EditorError("stale_field")
                index = int(token)
                if index >= len(current):
                    raise EditorError("stale_field")
                position, _ = featurelib.elements(text, position)[index]
                current = current[index]
            else:
                raise EditorError("stale_field")
        start, end = position, featurelib.value_end(text, position)
        return start, end

    @staticmethod
    def _coerce(value: Any, current: Any) -> Any:
        if isinstance(current, bool):
            if isinstance(value, bool):
                return value
            if value in (0, 1):
                return bool(value)
            raise EditorError("bad_value", "Expected a boolean")
        if isinstance(current, int):
            if isinstance(value, bool):
                raise EditorError("bad_value", "Expected an integer")
            if isinstance(value, str):
                if not re.fullmatch(r"[+-]?\d+", value.strip()):
                    raise EditorError("bad_value", "Expected an integer")
                try:
                    value = int(value.strip())
                except ValueError as exc:
                    raise EditorError("out_of_range", "This integer is too long.") from exc
            elif not isinstance(value, (int, float)):
                raise EditorError("bad_value", "Expected an integer")
            if isinstance(value, float) and not value.is_integer():
                raise EditorError("bad_value", "Expected an integer")
            return int(value)
        if isinstance(current, float):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise EditorError("bad_value", "Expected a number")
            try:
                number = float(value)
            except OverflowError as exc:
                raise EditorError("out_of_range", "This number is too large.") from exc
            if not math.isfinite(number):
                raise EditorError("bad_value", "Expected a finite number")
            return number
        if isinstance(current, str):
            if not isinstance(value, str):
                raise EditorError("bad_value", "Expected a string")
            return value
        if current is None:
            if value is not None:
                raise EditorError("bad_value", "Null fields cannot change type")
            return None
        raise EditorError("bad_value", "Only primitive fields can be edited")

    def update(
        self,
        hash_value: str,
        pointer: str,
        value: Any,
        expected: Any,
        mode: str | None = None,
        *,
        expected_map_best: Any = None,
        card_pickups: set[int] | None = None,
    ) -> dict[str, Any]:
        if mode == weapon_discovery.MODE:
            try:
                return weapon_discovery.update(self, hash_value, pointer, value, expected, EditorError)
            except weapon_discovery.READ_ERRORS as exc:
                raise EditorError("not_editable", "The saved weapon discovery could not be verified.") from exc
        if mode == region_visits.MODE:
            try:
                return region_visits.update(self, hash_value, pointer, value, expected, EditorError)
            except region_visits.READ_ERRORS as exc:
                raise EditorError("not_editable", "The saved region visit could not be verified.") from exc
        if mode == base_weapon_grants.MODE:
            try:
                return base_weapon_grants.update(self,hash_value,pointer,value,expected,EditorError)
            except base_weapon_grants.READ_ERRORS as exc:
                raise EditorError("not_editable",f"The base weapon grant could not verify ({exc}). Inventory unchanged.") from exc
        if mode == "base_weapon" or (isinstance(pointer, str) and pointer.startswith("/base_weapon/")):
            raise EditorError("not_editable", "Base weapon counts are inventory evidence. Edit a verified variant separately.")
        if mode == "gym_membership":
            try:
                return gym_fields.update(self, hash_value, pointer, value, expected, EditorError)
            except (featurelib.FeatureError, gym_fields.money.SaveError, KeyError, ValueError, IndexError, TypeError) as exc:
                raise EditorError("not_editable", "Gym inventory unavailable. No membership added.") from exc
        if mode == "variant_owner":
            try:
                return variant_fields.update(self, hash_value, pointer, value, expected, EditorError)
            except featurelib.FeatureError as exc:
                if str(exc) == "keep_one_variant":
                    raise EditorError("not_editable", "Keep at least one variant on each base item. Inventory unchanged.") from exc
                raise EditorError("not_editable", f"Could not verify variant changes ({exc}). Inventory unchanged.") from exc
        if mode == "wardrobe":
            try:
                return wardrobe_fields.update(self, hash_value, pointer, value, expected, EditorError)
            except featurelib.FeatureError as exc:
                raise EditorError("not_editable", f"Wardrobe unchanged. {exc}") from exc
        if mode == "garage":
            try:
                return garage_fields.update(self, hash_value, pointer, value, expected, EditorError)
            except featurelib.FeatureError as exc:
                raise EditorError("not_editable", f"Garage unchanged. {exc}") from exc
        if mode == "character":
            try:
                return character_fields.update(self, hash_value, pointer, value, expected, EditorError)
            except featurelib.FeatureError as exc:
                raise EditorError("not_editable", str(exc)) from exc
        if mode == animal_stat_creation.MODE:
            try:
                return animal_stat_creation.update(self, hash_value, pointer, value, expected, EditorError)
            except animal_stat_creation.READ_ERRORS as exc:
                raise EditorError("not_editable", "The animal counter could not be verified.") from exc
        if mode == additional_stats.MODE:
            try:
                return additional_stats.update(self, hash_value, pointer, value, expected, EditorError)
            except additional_stats.READ_ERRORS as exc:
                raise EditorError("not_editable", "The saved Stats field could not be verified.") from exc
        if mode == cheat_extras.MODE:
            try:
                return cheat_extras.update(self, hash_value, pointer, value, expected, EditorError)
            except cheat_extras.READ_ERRORS as exc:
                raise EditorError("not_editable", "The saved extra cheat flag could not be verified.") from exc
        if mode == last_mission.MODE:
            try:
                return last_mission.update(self, hash_value, pointer, value, expected, EditorError)
            except last_mission.READ_ERRORS as exc:
                raise EditorError("not_editable", "The saved last mission reference could not be verified.") from exc
        if mode == challenge_scores.MODE:
            try:
                return challenge_scores.update(self, hash_value, pointer, value, expected, EditorError)
            except challenge_scores.READ_ERRORS as exc:
                raise EditorError("not_editable", "The saved challenge score could not be verified.") from exc
        if mode == contact_progress.MODE:
            try:
                return contact_progress.update(self,hash_value,pointer,value,expected,EditorError)
            except contact_progress.READ_ERRORS as exc:
                raise EditorError("not_editable", "The target deck counters could not be verified.") from exc
        if mode == challenge_counters.MODE:
            try:
                return challenge_counters.update(self, hash_value, pointer, value, expected, EditorError)
            except challenge_counters.READ_ERRORS as exc:
                raise EditorError("not_editable", "The saved challenge counters could not be verified.") from exc
        if mode in ("card", "collection", progress_fields.COLLECTION_TIME_MODE, progress_fields.OCIO_MODE, "challenge", "cheat", "variant_new",
                    "vinyl", "drone_fee", "arcade_access", *progress_fields.RACE_REWARDS):
            try:
                return progress_fields.update(self, hash_value, pointer, value, expected, mode, EditorError,
                                              card_pickups=card_pickups)
            except featurelib.FeatureError as exc:
                raise EditorError("not_editable", str(exc)) from exc
        if mode == gang_fields.DISCOVERY_MODE:
            try:
                return gang_fields.update_discovery(self, hash_value, pointer, value, expected, EditorError)
            except (featurelib.FeatureError, KeyError, ValueError, IndexError, TypeError) as exc:
                raise EditorError("not_editable", "The saved hideout discovery flag could not be verified.") from exc
        if mode in ("gang", "robbery"):
            try:
                handler = gang_fields if mode == "gang" else robbery_fields
                return handler.update(self, hash_value, pointer, value, expected, EditorError)
            except featurelib.FeatureError as exc:
                raise EditorError("not_editable", str(exc)) from exc
        if mode in ("range_medal", "range_completed"):
            save = featurelib.Save(self.working_path.read_bytes())
            stats = featurelib.Stats(save.text(featurelib.STATS))
            courses = activities2._read_shootingranges(stats)["items"]
            trophy = mode == "range_medal"
            prefix = "/medal/" if trophy else "/completed/"
            course = next((c for c in courses if pointer == prefix + c["id"]), None)
            if not course or hash_value != "0635cbd9":
                raise EditorError("bad_value", "Choose a saved course difficulty")
            key = ("highestmedal" if trophy else "timescompleted", course["tier"], course["range"])
            import range_access
            import category_views as cv
            repeated=cv.duplicate_stat_keys(stats)
            if not range_access.unique(stats,repeated,*key,"u8" if trophy else "u32"):
                raise EditorError("not_editable","Missing or ambiguous shooting result.")
            if type(expected) is not int or stats.value(*key) != expected:
                raise EditorError("stale_field", "Reload the course to check its current value")
            if trophy:
                if expected not in range(5) or type(value) is not int or value not in (2, 3, 4):
                    raise EditorError("bad_value", "Choose Bronze, Silver or Gold")
            else:
                value = self._coerce(value, expected)
                if not 0 <= value <= 4294967295:
                    raise EditorError("out_of_range", "Invalid completion count")
            if value == expected:
                return {"changed": False, "value": value}
            changes = {key: value}
            if trophy:
                blocked = range_access.medal_issues(stats)
                if blocked is None:
                    raise EditorError("not_editable", "A shooting medal is missing or unknown. Shared totals cannot be verified.")
                reasons=blocked.get(course["id"],{}).get(value)
                if reasons:
                    raise EditorError("stale_field","Totals differ from course records. "+" · ".join(reasons))
                medals = {(c["range"], c["tier"]): c["medal"] for c in courses}
                before = activities2._medal_counts(medals)
                medals[course["range"], course["tier"]] = value
                after = activities2._medal_counts(medals)
            else:
                before, after = {}, {}
                for kind in ("range", "venue"):
                    owner = course[kind]
                    counter = ("uniquechallengescompleted", 0, owner)
                    if (value>0)==(expected>0):
                        continue
                    members=[("timescompleted",c["tier"],c["range"]) for c in courses if c[kind]==owner]
                    if not all(range_access.unique(stats,repeated,*entry,"u32") for entry in [counter,*members]):
                        raise EditorError("not_editable","Cannot verify the shared shooting completion totals.")
                    before[counter] = sum(stats.value(*entry)>0 for entry in members)
                    after[counter] = before[counter] + int(value > 0) - int(expected > 0)
            for counter, count in after.items():
                if count != before[counter]:
                    if stats.value(*counter) != before[counter]:
                        raise EditorError("stale_field", "Totals differ from course records")
                    changes[counter] = count
            label = course["rangeLabel"] + " · " + course["tier"].title()
            for (base, qual, owner), amount in changes.items():
                if not stats.set(base, qual, amount, label, owner):
                    raise EditorError("not_editable", "Missing course stat")
            save.set_text(featurelib.STATS, stats.apply()[0])
            built = save.build()
            checked = featurelib.Stats(featurelib.Save(built).text(featurelib.STATS))
            if any(checked.value(*key) != amount for key, amount in changes.items()):
                raise EditorError("write_failed", "Course verification failed")
            self._commit(built, hash_value, pointer, label, activities2.MEDALS[expected] if trophy else expected,
                         activities2.MEDALS[value] if trophy else value)
            return {"changed": True, "value": value, "history": self._history[-1]}
        if mode == "place_discovery":
            import discovery
            if (hash_value != "940e954d" or not re.fullmatch(r"/place/[0-9a-f]{8}", pointer)
                    or value is not True):
                raise EditorError("bad_value", "Select one map category to discover")
            key = int(pointer[-8:], 16)
            meta = discovery.CATEGORIES.get(key)
            if not meta or meta[3] != "place" or not meta[0]:
                raise EditorError("not_editable", "This category has separate progress rules")
            raw = self.working_path.read_bytes()
            names, records = discovery._state(featurelib.Save(raw).text(discovery.SEC))
            if key in names or expected != category_views.place_expected(records,key):
                raise EditorError("stale_field", "Map discoveries have changed")
            category = next(c for c in discovery.read(raw)["categories"] if c["id"] == pointer[-8:])
            if not category.get("padOk",True) or category["locations"] != meta[1]:
                raise EditorError("not_editable", "Unknown map layout")
            built, _ = discovery.apply(raw, {"categories":[key], "mode":"move"})
            after, rest = discovery._state(featurelib.Save(built).text(discovery.SEC))
            if (after != names + [key] or set(rest) != set(records)-{key}
                    or any(category_views.place_expected(rest,k) != category_views.place_expected(records,k)
                           for k in rest)):
                raise EditorError("write_failed", "Map discovery verification failed")
            self._commit(built, hash_value, pointer, category["label"], category["found"], meta[1])
            return {"changed":True, "value":True, "history":self._history[-1]}
        if mode == "standout_discovery":
            import standout_discovery
            standout_discovery.apply(self,[dict(section=hash_value,path=pointer,value=value,expected=expected)],EditorError)
            return {"changed": True, "value":True, "history":self._history[-1]}
        if mode == "vehicle_discovery":
            from studio import discover_models
            discover_models(self, [dict(section=hash_value, path=pointer, value=value, expected=expected)])
            return {"changed": True, "value": True, "history": self._history[-1]}
        if mode == "scan":
            original = self.working_path.read_bytes()
            built, stamp, flags = scan_records.update(original, hash_value, pointer, value, expected, EditorError)
            if built is None:
                return {"changed": False, "value": value}
            number = scan_records.KEYS.index(int(pointer[-8:], 16)) + 1
            label = scan_records.PINS[int(pointer[-8:], 16)]["Display name"] or f"Shared scan {number}"
            self._commit(built, hash_value, pointer, label, scan_records.utc_text(stamp), value)
            return {"changed": True, "value": value, "history": self._history[-1]}
        index = self._section_index(hash_value)
        tokens = pointer_tokens(pointer)
        text = self._save.secs[index]
        map_edit = None
        try:
            parsed = json.loads(text)
            current = walk_value(parsed, tokens)
        except (json.JSONDecodeError, KeyError, IndexError, UnicodeDecodeError) as exc:
            raise EditorError("stale_field", str(exc)) from exc

        if mode in ("stunt_jump","stunt_challenge","run_seconds","run_mph","stunt_run_value"):
            matches = [item for row in self._stunt_fields(hash_value) for item in row["values"]
                       if item.get("path")==pointer and item.get("mode")==mode]
            if len(matches)!=1:
                raise EditorError("not_editable","This field does not match a unique stunt control.")
            if mode == "stunt_run_value":
                if expected != matches[0]["expected"] or str(current) != matches[0]["value"]:
                    raise EditorError("stale_field", "The saved stunt run changed. Reload before editing.")
                expected = current
        if mode == "memory_flag":
            if hash_value != "dbf71c51" or not isinstance(value, bool):
                raise EditorError("bad_value", "Expected a compendium checkbox")
            identity = next((
                [str(key), flag]
                for kind in (compendium.T_VEHICLES, compendium.T_ANIMALS)
                for key, (flag, path) in category_views.memory_flags(self._save, kind).items()
                if path == pointer and flag in (1, 3)
            ), None)
            if identity is None or expected != identity:
                raise EditorError("stale_field", "The compendium entry changed after it was loaded")
            expected = identity[1]
        if mode == "stats_record":
            matches = [item for row in self._records_fields(hash_value) for item in row["values"]
                       if item.get("mode") == mode and item["path"] == pointer]
            if len(matches) != 1:
                raise EditorError("not_editable", "Choose a verified All Stats record.")
            field = matches[0]
            if expected != field["expected"] or type(current) is not int or str(current) != str(field["value"]):
                raise EditorError("stale_field", "This saved statistic changed. Reload before editing.")
            expected = current
        if mode == "animal_stat":
            if (hash_value != "0635cbd9" or not isinstance(expected, list) or len(expected) != 3
                    or any(type(token) is not str for token in expected)):
                raise EditorError("bad_value", "Select a saved animal statistic.")
            species, base, _ = expected
            field = self._animal_stat_controls((species,)).get(species, {}).get(base)
            if field is None or field["path"] != pointer or field["expected"] != expected:
                raise EditorError("stale_field", "This animal statistic changed. Reload before editing.")
            expected = current
        if mode in ("game_stat","driving_stat","weapon_stat","consumption_stat","shop_stat","money_stat","travel_stat","combat_stat","wanted_stat","kit_collected",range_counters.MODE,studied_fields.MODE,favorite_records.MODE,mission_totals.MODE):
            lookup={"consumption_stat":consumption_records.control,"driving_stat":driving_records.control,"weapon_stat":weapon_records.control,
                    "game_stat":category_views.game_control,"shop_stat":shop_records.control,
                    "money_stat":money_history.control,"travel_stat":travel_history.control,"combat_stat":combat_history.control,
                    "wanted_stat":wanted_history.control,"kit_collected":category_views.kit_collected_control,
                    favorite_records.MODE:favorite_records.control,mission_totals.MODE:mission_totals.control,
                    range_counters.MODE:range_counters.control,studied_fields.MODE:studied_fields.control}[mode]
            field = lookup(self,pointer) if hash_value=="0635cbd9" else None
            saved_value = str(current) if mode in ("money_stat", "travel_stat") else current
            if field and type(field["value"]) is str and (
                    field.get("unit") == "ms" or field.get("weaponExtra") or field.get("consumptionHistory")
                    or field.get("equipmentTime") or field.get("contactStat") or field.get("drivingStunt")
                    or field.get("animalHistory") or mode == favorite_records.MODE):
                saved_value = str(current)
            if mode in ("travel_stat", "combat_stat") and type(current) is float:
                saved_value = travel_history.distance_text(current)
            elif mode == "combat_stat" and field and field.get("gameType") == "int64":
                saved_value = str(current)
            if not field or field["value"] != saved_value:
                raise EditorError("not_editable","This game result cannot be verified.")
            if expected != field["expected"]:
                raise EditorError("stale_field","The game record changed. Reload before editing.")
            expected = current if mode in ("travel_stat", "combat_stat") else field["value"]
        if mode=="arcade_script":
            import arcade_fields
            candidates=(arcade_fields.survivor_fields(self._save)+arcade_fields.cabinet_scores(self._save)
                        +arcade_fields.world_fields(self._save))
            match=next((v for v in candidates if v["path"]==pointer and v["section"]==hash_value),None)
            if not match:
                raise EditorError("not_editable","Unknown or ambiguous arcade slot.")
            if "expected" in match:
                if expected!=match["expected"] or type(expected[1]) is not type(current):
                    raise EditorError("stale_field","The cabinet or its value changed.")
                expected=expected[1]
        if type(current) is int and isinstance(expected, str) and str(current) == expected:
            expected = current
        if current != expected or (type(current) is int and type(expected) is not int):
            raise EditorError("stale_field", "The field changed after it was loaded")
        if not primitive(current):
            raise EditorError("not_editable", "Only primitive fields can be edited")

        if mode == "memory_flag":
            new_value = 3 if value else 1
        elif mode == "stats_record":
            if type(value) not in (str, int) or not re.fullmatch(r"[0-9]{1,19}", str(value)):
                raise EditorError("bad_value", "Enter a nonnegative whole number.")
            new_value = int(value)
        elif mode == "animal_stat":
            if field["type"] == "integer" and (type(value) not in (str, int) or not re.fullmatch(r"[0-9]{1,19}", str(value))):
                raise EditorError("bad_value", "Enter a nonnegative whole number.")
            new_value = self._coerce(value, current)
        elif mode in ("travel_stat", "combat_stat") and field["type"] == "number":
            new_value = travel_history.distance_value(value, EditorError)
        elif mode in ("game_stat","driving_stat","weapon_stat","consumption_stat","shop_stat","money_stat","travel_stat","combat_stat","wanted_stat","kit_collected",range_counters.MODE,studied_fields.MODE,favorite_records.MODE,mission_totals.MODE):
            if field["type"]=="integer" and (type(value) not in (str,int) or not re.fullmatch(r"[0-9]{1,19}",str(value))):
                raise EditorError("bad_value","Enter a nonnegative whole number.")
            if field["type"]=="boolean" and type(value) is not bool:
                raise EditorError("bad_value","Use the saved on/off control.")
            new_value = self._coerce(value,current)
            if mode=="consumption_stat" and new_value>=2**(31 if field["gameType"]=="int32" else 63):
                raise EditorError("out_of_range","Count exceeds the saved field limit.")
            if field.get("options") and new_value not in field["options"]:
                raise EditorError("bad_value","Choose a known route result.")
            if field["unit"]=="percent" and not 0 <= new_value <= 100:
                raise EditorError("out_of_range","Accuracy must be between 0 and 100.")
            if (mode in ("driving_stat","weapon_stat") or field.get("challengeGolf") or field.get("cabinetGroup")
                    or field.get("animalHistory") or field.get("activityPerformance")) and field["type"]=="number" and not 0<=new_value<=3.4028234663852886e38:
                raise EditorError("out_of_range","Enter a nonnegative distance within the saved float range.")
            if field["type"]=="number" and float(format(new_value,".6f"))!=new_value:
                raise EditorError("bad_value","Use up to six decimal places.")
        elif mode=="arcade_script" and type(current) is float:
            new_value=self._coerce(value,current)
            if abs(new_value)>3.4028234663852886e38 or float(format(new_value,".6f"))!=new_value:
                raise EditorError("out_of_range","Use a finite position or heading with up to six decimal places.")
        elif mode=="arcade_script" and type(current) is bool:
            if type(value) is not bool:
                raise EditorError("bad_value","Use the cabinet flag.")
            new_value=value
        elif mode=="arcade_script":
            if type(value) not in (str,int) or not re.fullmatch(r"-?[0-9]{1,10}",str(value)):
                raise EditorError("bad_value","Use a whole number.")
            new_value=int(value)
            if not match["minimum"]<=new_value<=2147483647:
                raise EditorError("out_of_range","Outside the editor's range for this slot.")
        elif mode in ("trial_time","trial_score"):
            fields = category_views.StatFields(self)
            repeated = category_views.duplicate_stat_keys(fields.stats)
            base = "besttime" if mode=="trial_time" else "bestscore"
            candidates = []
            for key in category_views.TRIAL_REWARD:
                label,metric,best = category_views.trial_best(fields.stats,repeated,key)
                if metric==base and best is not None and fields.get(label,base,key)["path"] == pointer:
                    candidates.append(key)
            if hash_value!="0635cbd9" or len(candidates)!=1:
                raise EditorError("stale_field","This field is not a verified Race Challenge result.")
            if type(value) not in (str,int):
                raise EditorError("bad_value","Enter a whole number for this result.")
            new_value = self._coerce(value,current)
            if not 0 <= new_value <= (2**63-1 if mode=="trial_time" else 2**32-1):
                raise EditorError("out_of_range","Enter a nonnegative result within the saved range.")
            record = race_results.trial_map_records(self._save).get(candidates[0])
            map_best = record[2] if record else None
            if expected_map_best is not None and not (
                (type(expected_map_best) is int and map_best == expected_map_best)
                or (type(expected_map_best) is str and map_best is not None and str(map_best) == expected_map_best)
            ):
                raise EditorError("stale_field", "The map result changed. Reload before editing.")
            if record and map_best != new_value and (current != new_value or expected_map_best is not None):
                map_edit = record
        elif mode == "race_medal":
            new_value = self._coerce(value, current)
            if hash_value != "0635cbd9" or type(current) is not int or new_value not in category_views.MEDALS:
                raise EditorError("bad_value", "Choose a medal from the list")
            medals = category_views.verified_trial_medals(category_views.StatFields(self))
            if pointer not in {field["path"] for field in medals.values()}:
                raise EditorError("stale_field", "This field is not a verified Race Challenge medal.")
        elif mode == "run_seconds":
            seconds = str(value)
            if not re.fullmatch(r"[0-9]+(?:[.][0-9]{1,3})?", seconds):
                raise EditorError("bad_value", "Enter seconds with up to three decimals")
            milliseconds = int(Decimal(seconds) * 1000)
            new_value = self._coerce(milliseconds, current)
        elif mode == "stunt_run_value":
            if type(value) not in (str, int) or not re.fullmatch(r"[0-9]{1,19}", str(value)):
                raise EditorError("bad_value", "Enter a nonnegative whole number.")
            new_value = int(value)
        elif mode == "run_mph":
            speed = self._coerce(value, current)
            new_value = self._coerce(speed / 2.2369362920544, current)
        elif mode in ("stunt_jump", "stunt_challenge"):
            if not isinstance(value, bool) or type(current) is not int:
                raise EditorError("bad_value", "This control requires a boolean")
            if current not in (0, 1, 3):
                raise EditorError("bad_value", "Unknown stunt result. Check Advanced / Raw.")
            if mode == "stunt_jump":
                new_value = (current or 1) if value else 0
            else:
                new_value = 3 if value else min(current, 1)
        elif mode:
            raise EditorError("bad_value", "Unknown edit mode")
        else:
            new_value = self._coerce(value, current)

        if hash_value.lower() == "0635cbd9" and len(tokens) > 3 and tokens[3] == savedit.K_VAL:
            stat_type = savedit.GROUP_TYPES.get(tokens[2])
            if stat_type in STAT_TYPE_RANGES:
                lo, hi = STAT_TYPE_RANGES[stat_type]
                if not lo <= new_value <= hi:
                    raise EditorError("out_of_range", f"Allowed range: {lo} to {hi}")
        if current == new_value and map_edit is None:
            return {"changed": False, "value": new_value}

        map_index = self._save.index(activities2.SCRIPT_PERSISTENT) if map_edit else None
        map_text = self._save.secs[map_index] if map_edit else None
        try:
            start, end = self._locate(text, tokens)
            replacement = json.dumps(
                new_value, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            ).encode("utf-8")
            if mode in ("game_stat","driving_stat","weapon_stat","arcade_script","travel_stat","combat_stat") and type(new_value) is float:
                replacement = format(new_value,".6f").encode("ascii")
            updated = featurelib.splice(text, start, end, replacement) if current != new_value else text
            if (mode in ("weapon_stat","consumption_stat",mission_totals.MODE) or
                    (mode=="money_stat" and field.get("purchaseCount"))) and not getattr(self,"_staging",False):
                links=weapon_records.linked_totals(self,updated,[field["expected"]],set(),EditorError)
                for linked,old,new in links:
                    a,b=self._locate(updated,linked.split("/")[1:])
                    if json.loads(updated[a:b])!=old:
                        raise EditorError("stale_field","The shared total changed.")
                    updated=featurelib.splice(updated,a,b,str(new).encode())
            json.loads(updated)
            self._save.secs[index] = updated
            if map_edit:
                map_start, map_end, map_best = map_edit
                self._save.secs[map_index] = featurelib.splice(map_text, map_start, map_end, replacement)
            built = self._save.build()
            verified = featurelib.Save(built)
            if map_edit and verified.secs != self._save.secs:
                raise EditorError("write_failed", "The map result did not survive the save rebuild.")
        except EditorError:
            raise
        except Exception as exc:
            raise EditorError("write_failed", str(exc)) from exc
        finally:
            self._save.secs[index] = text
            if map_edit:
                self._save.secs[map_index] = map_text

        if mode in ("animal_stat","kit_collected"):
            label = field["label"]
        elif mode in (favorite_records.MODE, mission_totals.MODE, "stats_record"):
            label = field["recordName"] + " · " + field["label"]
        elif mode == range_counters.MODE:
            label = f"{field['recordName']} · {field['label']}"
        elif mode == studied_fields.MODE:
            label = field["recordName"] + " · Studied" if not field["recordName"].endswith(" studied") else field["recordName"]
        else:
            label = match["label"] if mode=="arcade_script" else self._named_field_label(hash_value, pointer) or self._label(tokens)
        if map_edit and current == new_value:
            self._commit(built, hash_value, pointer, label + " · Map", map_best, new_value)
        else:
            self._commit(built, hash_value, pointer, label, current, new_value)
        display = new_value
        if mode == "memory_flag":
            display = new_value == 3
        elif mode == "stunt_jump":
            display = new_value in (1, 3)
        elif mode == "stunt_challenge":
            display = new_value == 3
        elif mode == "run_mph":
            display = self._run_display("fastestspeed", new_value)
        elif mode == "run_seconds":
            display = self._run_display("maxairtime", new_value)
        elif mode == "stunt_run_value":
            display = str(new_value)
        return {"changed": True, "value": new_value, "display": display, "history": self._history[-1]}

    def _commit(self, built, hash_value, pointer, label, current, new_value, *, review=None):
        import zlib
        entry = {
            "at": self._timestamp(),
            "section": hash_value,
            "path": pointer,
            "label": label,
            "from": current,
            "to": new_value,
        }
        if review is not None:
            entry["review"] = review
        if getattr(self, "_staging", False):
            self._replace_verified(built)
            self._history.append(entry)
            return
        checkpoint = zlib.compress(self.working_path.read_bytes(), 1)
        self._save_with_history(built, [*self._history, entry])
        self._undo_stack.append(checkpoint)
        self._redo_stack.clear()

    def _save_with_history(self, data, history):
        """Keep rollback bytes on disk before either rename. Move the stacks only after both succeed."""
        previous, parsed = self._history, self._save
        rollback = self.working_path.with_suffix(".rollback")
        if rollback.exists():
            raise EditorError("write_failed", "An interrupted edit needs recovery. Keep the working folder and reopen the original.")
        if self.working_path.read_bytes() != parsed.orig:
            raise EditorError("stale_field", "The working file changed. Reload before editing.")
        keep = False
        try:
            rollback.write_bytes(parsed.orig)
            if rollback.read_bytes() != parsed.orig:
                raise EditorError("write_failed", "Could not verify the recovery copy.")
            self._replace_verified(data)
            self._history = history
            try:
                self._write_history()
            except Exception:
                self._history = previous
                try:
                    if self.working_path.read_bytes() != data or rollback.read_bytes() != parsed.orig:
                        raise EditorError("stale_field", "Working files changed during rollback.")
                    _replace_with_retry(rollback, self.working_path, parsed.orig, data)
                except (OSError, EditorError) as exc:
                    keep = True
                    raise EditorError("write_failed", "Rollback blocked. Previous bytes preserved in working.rollback.") from exc
                self._save = parsed
                raise
        finally:
            if not keep:
                try:
                    rollback.unlink(missing_ok=True)
                except OSError:
                    # Preserve the successful transaction. The next edit checks for this file.
                    pass

    def _named_field_label(self, hash_value: str, pointer: str) -> str | None:
        if hash_value.lower() != "0635cbd9":
            return None
        for field in self._completion_fields(hash_value):
            for value in field.get("values", []):
                if value.get("path") == pointer:
                    return f"{field['label']} — {value['label']}"
        for field in self._stat_fields(hash_value):
            if field["path"] == pointer:
                return field["label"]
        for field in self._records_fields(hash_value):
            for value in field.get("values", []):
                if value["path"] == pointer:
                    return f"{field['label']} — {value['label']}"
        for field in self._stunt_fields(hash_value):
            for value in field.get("values", []):
                if value and value.get("path") == pointer:
                    return f"{field['label']} — {value['label']}"
        return None

    def _replace_verified(self, data):
        parsed = featurelib.Save(data)
        for part in parsed.secs:
            json.loads(part)
        temp = self.working_path.with_suffix(".part")
        temp.write_bytes(data)
        if temp.read_bytes() != data:
            raise EditorError("write_failed", "Working copy verification failed.")
        _replace_with_retry(temp, self.working_path, data, self._save.orig)
        self._save = parsed
        self._weapon_data_cache = None
        self._completion_actuals_cache = None

    def undo(self):
        import zlib
        if not self._undo_stack:
            raise EditorError("nothing_to_undo")
        current = zlib.compress(self.working_path.read_bytes(), 1)
        removed = self._history[-1]
        self._save_with_history(zlib.decompress(self._undo_stack[-1]), self._history[:-1])
        self._undo_stack.pop()
        self._redo_stack.append((current,removed))
        return {"undone": removed}

    def redo(self):
        import zlib
        if not self._redo_stack:
            raise EditorError("nothing_to_redo")
        current = zlib.compress(self.working_path.read_bytes(), 1)
        data, event = self._redo_stack[-1]
        self._save_with_history(zlib.decompress(data), [*self._history, event])
        self._redo_stack.pop()
        self._undo_stack.append(current)
        return {"redone":event}

    def revert(self):
        self._save_with_history(self.original_path.read_bytes(), [])
        self._undo_stack.clear()
        self._redo_stack.clear()

    def _write_history(self) -> None:
        temp = self._history_path.with_suffix(".part")
        payload = json.dumps(self._history, indent=2, ensure_ascii=False).encode("utf-8")
        temp.write_bytes(payload)
        if temp.read_bytes() != payload:
            raise EditorError("write_failed", "History verification failed.")
        previous = self._history_path.read_bytes() if self._history_path.exists() else None
        _replace_with_retry(temp, self._history_path, payload, previous)

    def snapshot_id(self, revision: str) -> str:
        # Never put the local path into a download URL.
        return hashlib.sha256(f"{self.working_path}\0{revision}".encode("utf-8")).hexdigest()

    def status(self) -> dict[str, Any]:
        sections = self.sections()
        revision = hashlib.sha256(self.working_path.read_bytes()).hexdigest()
        return {
            "source": str(self.source),
            "sourceName": getattr(self, "source_name", self.source.name),
            "sourceIdentity": dict(self._source_identity),
            "backup": str(self.backup_path) if hasattr(self,"backup_path") else None,
            "original": str(self.original_path),
            "working": str(self.working_path),
            "sectionCount": len(sections),
            "fieldCount": sum(section.field_count for section in sections),
            "domains": self.domains(),
            "historyCount": len(self._history),
            "canUndo": bool(self._undo_stack),
            "canRedo": bool(self._redo_stack),
            "revision": revision,
            "snapshot": self.snapshot_id(revision),
            "session": self.snapshot_id(""),
            "size": self.working_path.stat().st_size,
        }


def create_work_dir(base: Path, source: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    safe_name = "".join(char if char.isalnum() or char in "-_" else "_" for char in source.stem)
    return base / f"{stamp}-{safe_name}"
