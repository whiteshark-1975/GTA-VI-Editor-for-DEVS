# MonaLi$a trilogy on Genesis

Session 20261223-112956. Times are player reports. All 82 sections parsed in each slot. SARC0000 matches the archived $1,000 control byte for byte. Use this file as baseline. The older 105551 download contains Gold in SARC0000, so a slot name alone is insufficient.

| File | Test | Jason inventory | GUID / ClearData / expiry counts | Pickup GUID |
|---|---|---|---|---|
| SARC0000 | 10:54 control | Empty | 0 / 0 / 0 | — |
| SARC0001 | $2,000 group | Empty | 162 / 162 / 162 | Injected test records |
| SARC0002 | 10:53 Gold | Gold x1 | 0 / 0 / 0 | No record written |
| SARC0003 | 11:20 Silver | Silver x1 | 1 / 1 / 1 | 0xb094a216bb3eec41 |
| SARC0004 | 11:29 Bronze | Bronze x1 | 1 / 1 / 1 | 0xedff1cbe9140e237 |

Silver and Bronze confirm existing mappings individually. Neither GUID is in the 162. Gold was present on the control and absent on the group test. Silver and Bronze remained visible on the group test. Gold changed only 0xc8893d05 and 0xfb8c5018 in Persistence. The injected 0xd2c8e7da35c2b2cb record uses a Bronze proxy prop.

## Gold isolation result

| Jason cash | Injected records | Gold observed |
|---|---|---|
| $1,000 | None | Present |
| $2,000 | All 162 | Absent |
| $3,000 | Only 0xd2c8e7da35c2b2cb | Absent |
| $4,000 | Other 161 | Present |

Player observations confirm suppression with the tested record for collectible 0x55600f1e, inventory 0x91cc9c06. Preserve the proxy designation. This test does not establish a native Gold prop or what the GUID alone would do without its linked data.

In the later Genesis 480 test, Gold remained present with all 480 found counts set to 1 and no ClearData records. Retain the tested Gold world record. See the [fallback rule](final-14.md).

## Historical score at the time of the trilogy test

343/480 distinct editions resolved (71.46%), 137 remaining. Count 342 natural associations plus one suppression result. Of the 39 sibling or shared-type leads, 16 distinct candidate editions remain outside this combined score.
