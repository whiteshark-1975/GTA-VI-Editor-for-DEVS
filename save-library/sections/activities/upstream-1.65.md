# Differences from the installed Save Garage 1.65.0

Compared the two activities2.py implementations. These differences describe the local fork and the installed build. They do not date every change to this release.

| Full writer | Local modified engine | Installed 1.65.0 |
|---|---|---|
| _apply_pool | Visits existing tablecompleted rows and marks them complete | Omits that loop |
| _apply_minigolf | Marks existing challenge coursecompleted rows in addition to the mini courses | Omits that challenge loop |

The installed range writer also has a medal adjustment helper that preserves excess counter credit when a medal is lowered. Its range cheat helper checks eligible counters against 25 and leaves the story marker alone. These observations do not change the local editor or prove in-game access. Follow the [local write rules](field-guide.md) for this package.
