# Shooting range results and saved totals

The [field table](shooting-fields.tsv) uses owner, qualifier and base together. An individual result belongs to a course and difficulty. Rodgers has 24 results. Griffin has 18. Griffin's 3-Point, Hook and Loop start at Beginner, while Compound, Maze and Villa start at Intermediate and include Master.

## What the counters mean

The editor reads 92 medal counters. Each of 12 courses, eight venue and difficulty combinations, two venue totals and one overall total has Bronze, Silver, Gold and Total medals. The counts are cumulative. A gold result contributes one to each medal colour and three to Total medals. A silver contributes one Bronze, one Silver and two total. Recount from the 42 highest medals only when their records are valid.

The other 21 fields in Saved shooting range counters are 14 unique completion counters, a difficulty count and a venue unlock flag for each venue, and three overall access counts. The venue flag is Boolean. Counts use unsigned 32-bit integers. The separate Range access view keeps course and difficulty flags, whose values can disagree with the counts.

## Editing

Rodgers has 60 controls including seven shared controls. Griffin has 53 and links to the shared controls. Overall Gold shares its saved address with the linked Shooting Range Gold Medals counter in Stats → Completion. The saved completion percentage has a separate address.

An explicit counter change leaves individual results alone. Changing a trophy or completion result still runs the existing linked updates. For a counter affected by that update, apply the edits separately and reread the saved value. A disputed total can block a linked change. Neither a counter nor a medal proves a weapon finish is owned.
