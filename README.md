# GTA VI Editor for DEVS

**Whiteshark Gaming · Windows x64 · Developer Preview 07**

[All Windows releases](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/releases) | [Version history](CHANGELOG.md) | [Preview 07](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/releases/tag/dev-preview-07)

Read a decrypted GTA VI story save, explore its progress on the offline map and inspect individual records. Editing is optional. Review changes, apply them to a working copy, then export a separate file. Keep your original and check your results in game.

In **Activities → Shooting Ranges**, choose Rodgers or Griffin. Filter to a course or keep the entire venue visible. **Auto-set values** stages results for every difficulty of the displayed courses. Use **Stats for** to review each tier, then **Apply changes**. Access and rewards are separate. In **Stunts**, Auto-set works one location at a time.

In **Weapons → Variants**, search for **Nightmare KZ-59**. Tick the photo to add a missing discovery. Tick Lucia or Jason to give that character the weapon. Use **Apply changes** once, then export the working copy. A shooting range award alone does not establish ownership. Existing discoveries are read-only.

## Modified engine

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

NotHGM does not make, check or support this unofficial build. The editor uses the [modified Python engine](save-library/engine/) included here. The editor loads it directly from source. Follow development in the [Whiteshark engine fork](https://github.com/whiteshark-1975/save-garage). The [pinned engine revision](https://github.com/whiteshark-1975/save-garage/tree/3e7a4f2817b2e505beff3918ad7ff2e444c77b48/engine) matches the bundled files byte for byte. Keep the [license](save-library/engine/LICENSE) and [original notices](save-library/engine/NOTICE) with redistributed copies. [Support the original project](https://savegarage.dev/support).

## Run locally

Use Windows 10 or 11 with Python 3.12 x64 and the Microsoft Edge WebView2 Runtime. The desktop preview was tested on Windows 11. From the repository root in PowerShell, run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B smoke_test.py
.\.venv\Scripts\python.exe app\server.py
```

Choose **Read my save** and open [SARC0001](save-library/sample-save/SARC0001) to try the included sample. Export to a different directory. The desktop app uses a local loopback port and closes its service when the window closes. Working files and dated backups live under `%LOCALAPPDATA%\Whiteshark GTA VI Editor`.

## Developer guide

- [Desktop source](app/) and [local save engine](save-library/engine/)
- [Library index](save-library/README.md) and [field dictionaries](save-library/sections/stats/field-index.tsv)
- Hash lookup ([part 1](save-library/generated/hashes-and-pairings-1.tsv) and [part 2](save-library/generated/hashes-and-pairings-2.tsv)) · run `python save-library/join_hashes.py` to recreate one verified TSV. Preserve IDs as strings.
- [Card evidence](save-library/11-collectible-cards.md) · 226 linked pickups and 351 observed world records. A saved inventory item alone cannot prove map clearance.

The reader evolves as more saves are compared. Unverified mappings, some stunt units and in-game persistence need further checks. Report the tab, expected value, observed value and what happened after export and reopen. Keep personal saves and console IDs out of issues.

## Credits and licensing

Thanks to **Skiller** for hash research and **XenonKing** for the pre-made outfits.

See [GPLv3](LICENSE), [additional terms and upstream credits](save-library/engine/NOTICE), [GTADB map attribution](app/static/atlas/LICENSE-DATA-gtadb.txt) and [animal image credits](Animal%20photos.txt). The software license does not grant rights to third-party game artwork or trademarks.
