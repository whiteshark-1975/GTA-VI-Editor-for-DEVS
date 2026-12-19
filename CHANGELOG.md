# Editor release history

[All downloads](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/releases)

Each published build has a permanent tag and a complete Windows ZIP. The root `VERSION` file holds the tag. Developer previews use consecutive numbers such as `dev-preview-05` and `dev-preview-06`. Stable builds will use `vMAJOR.MINOR.PATCH`, starting at `v1.0.0`. The engine has its own Git history. Each editor release pins its engine source.

## [Developer Preview 06](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/releases/tag/dev-preview-06) · 2026-12-19

- Add missing weapon discoveries from the photo checkbox, including Nightmare KZ-59. Discovery updates the relevant compendium count. Existing discoveries stay locked.
- Give the variant to Lucia, Jason or both in the same Apply. Pending ownership changes are labelled separately from shooting range history.
- Recover from a stalled file upload and try again. An incomplete upload no longer blocks other editor requests.
- Inspect saved compendium counters separately from discovered items.

Tested on Windows 11 with decrypted saves. In-game equipment and Windows 10 compatibility still need confirmation.

[Editor source](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/tree/dev-preview-06) · [Engine snapshot](https://github.com/whiteshark-1975/save-garage/tree/3e7a4f2817b2e505beff3918ad7ff2e444c77b48/engine)

Windows ZIP SHA-256 `846294d35265ebe9c71a847ec6773b1112139f70be3eebcb6b4b553c2bf7a329`

## [Developer Preview 05](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/releases/tag/dev-preview-05) · 2026-12-19

- Explore saved progress on the offline map and compare inventories by ID.
- Inspect lifetime crimes, robbery details, stunt jump heights and separate hideout flags.
- Open a saved range counter from Compare, preview edits and undo changes on a working copy.
- Some stunt units and kit names still need in-game confirmation.

[Editor source](https://github.com/whiteshark-1975/GTA-VI-Editor-for-DEVS/tree/dev-preview-05) · [Engine snapshot](https://github.com/whiteshark-1975/save-garage/tree/3e7a4f2817b2e505beff3918ad7ff2e444c77b48/engine)

Windows ZIP SHA-256 `84452a4d56be599c438cd65b109722315a26b8317277a7acc8b0746573884356`
