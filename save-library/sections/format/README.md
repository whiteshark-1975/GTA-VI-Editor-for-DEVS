# Save layout, safety and engine

[All topics](../README.md) · [AI file list](index.json)

Work on a copy. Check expected values, rebuild, parse and compare unrelated fields.

## Guides and data

- [02-save-format-and-sections.md](../../02-save-format-and-sections.md)
- [03-engine-modules.md](../../03-engine-modules.md)
- [05-hard-won.md](../../05-hard-won.md)
- [29-misc-modules.md](../../29-misc-modules.md)
- [32-apply-surface-and-audit.md](../../32-apply-surface-and-audit.md)
- [packaged-engine.tsv](../../sections/format/packaged-engine.tsv)
- [world-event-candidates-20261217.tsv](../../generated/world-event-candidates-20261217.tsv)

## Catalogs

- [apply-modules-index.json](../../generated/apply-modules-index.json)
- [domain-coverage.json](../../generated/domain-coverage.json)
- [key-names-catalog.json](../../generated/key-names-catalog.json)
- [sarc-sections.json](../../generated/sarc-sections.json)
- [savebrowse-catalog.json](../../generated/savebrowse-catalog.json)
- [savedit-catalog.json](../../generated/savedit-catalog.json)
- [section-aliases-live.json](../../generated/section-aliases-live.json)
- [section-names-catalog.json](../../generated/section-names-catalog.json)
- [world-catalog.json](../../generated/world-catalog.json)

## Reference logic

- [progress_compare.py](../../../app/progress_compare.py)
- [editor.py](../../../app/editor.py)
- [studio.py](../../../app/studio.py)
- [xboxsave.py](../../engine/xboxsave.py)
- [featurelib.py](../../engine/featurelib.py)
- [jsonedit.py](../../engine/jsonedit.py)
- [savedit.py](../../engine/savedit.py)
- [savekeys.py](../../engine/savekeys.py)
- [savetimes.py](../../engine/savetimes.py)
- [savebrowse.py](../../engine/savebrowse.py)
- [world.py](../../engine/world.py)
- [winpath.py](../../engine/winpath.py)

## Constants

- [savedit__AMMO_FULL.json](../../generated/named/full/savedit__AMMO_FULL.json)
- [savedit__AMMO_NONLETHAL.json](../../generated/named/full/savedit__AMMO_NONLETHAL.json)
- [savedit__AMMO_TYPES.json](../../generated/named/full/savedit__AMMO_TYPES.json)
- [savedit__COMPLETION_PARTS.json](../../generated/named/full/savedit__COMPLETION_PARTS.json)
- [savedit__EXTRA_HELP.json](../../generated/named/full/savedit__EXTRA_HELP.json)
- [savedit__GROUP_TYPES.json](../../generated/named/full/savedit__GROUP_TYPES.json)
- [savedit__LUCIA_JASON.json](../../generated/named/full/savedit__LUCIA_JASON.json)
- [savedit__SPEC_MAX.json](../../generated/named/full/savedit__SPEC_MAX.json)
- [savedit__STAT_PATH.json](../../generated/named/full/savedit__STAT_PATH.json)
- [savedit__STUNT_COUNTIES.json](../../generated/named/full/savedit__STUNT_COUNTIES.json)
- [savedit__STUNT_DISCOVERY.json](../../generated/named/full/savedit__STUNT_DISCOVERY.json)
- [savedit__STUNT_DISCOVERY_IDS.json](../../generated/named/full/savedit__STUNT_DISCOVERY_IDS.json)
- [savedit__STUNT_EXTRA_OPTION.json](../../generated/named/full/savedit__STUNT_EXTRA_OPTION.json)
- [savedit__STUNT_OPTIONS.json](../../generated/named/full/savedit__STUNT_OPTIONS.json)
- [savedit__STUNT_RECORD.json](../../generated/named/full/savedit__STUNT_RECORD.json)
- [savedit__STUNT_RUN_BASES.json](../../generated/named/full/savedit__STUNT_RUN_BASES.json)
- [world__K.json](../../generated/named/full/world__K.json)

## Review and stage individual save repairs

A race reward suggestion requires all 13 known result rows, the group’s full gold count (6 for Coal Roll or 7 for Red Headlights), one reward section and a locked state of 13. Apply rechecks the reward against both original and staged results. An inventory repair targets one character and compares the proposed structural changes again before applying. An unlinked garage record is a review finding. Missing weapon ownership, ammunition and sold cards alone do not prove damage.

## Reuse your 999% Me choices across saves

A version 1 preset contains the format identifier whiteshark-999-preset, the version number, a list of option names in choices, and rewards containing mode and a boolean grant. The 64 KiB limit applies to the whole file. The editor exports choices without save data, source IDs, completion values or paths. Eligibility comes from the current save. A newly eligible linked reward stays off unless explicitly granted by the file. Cancel import to keep the current checkboxes.
