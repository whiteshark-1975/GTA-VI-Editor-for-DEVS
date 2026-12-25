# Radio and news

## Podcast playback and saved displays

The same 20 episode IDs appear in six series in each of 43 distinct readable snapshots. Normalize signed podcast and episode identifiers to unsigned 32-bit values for lookup only. The table aggregates 860 observations. Series names are mapped. Episode numbers describe order within the save, without a verified episode title.

FinishedListening is independent of elapsed time. A finished example still had elapsed time below duration and zero progress. Preserve zero duration when absent from playback history. WasLastPlayedPodcast applies across the series and WasLastPlayedEpisode identifies an episode within that series. Check playback on reload before inferring how the game resumes.

129 display observations cover six saved entities. Match by entity identity, preserve missing displays and unknown fields. Observed volume values are negative. Channel names do not identify a location.

[All topics](../README.md) · [AI file list](index.json)

Use the saved station key and its own statistics.

## Guides and data

- [records.md](../../sections/radio/records.md)

## Catalogs

- [newsapp-catalog.json](../../generated/newsapp-catalog.json)
- [radio-catalog.json](../../generated/radio-catalog.json)
- [radio-stations.json](../../generated/radio-stations.json)

## Reference logic

- [radio.py](../../engine/radio.py)
- [newsapp.py](../../engine/newsapp.py)

## Constants

- [radio__STATIONS.json](../../generated/named/full/radio__STATIONS.json)
