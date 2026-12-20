# Stunt measurements

Match the Total owner and the stunt qualifier in [the field table](stunts-fields.tsv). On the shared sample, all 130 jumps have a float named `maxheightaboveground` (0x29dd3497). This is separate from `mostheightgained`. The peak height control uses the stored value without conversion. Its scale has not been verified independently in game.

Run value uses `activity_distance_in` on 130 jumps, 202 bridges and 40 knife flights. Preserve it as an exact integer. The editor accepts zero through 9223372036854775807 and rejects negative values, decimals and overflow. Its unit is unresolved. Some positive values match airtime in milliseconds, others differ on the same save. Do not copy one field into the other.

BASE jumps keep their separate best time in milliseconds. Use the existing per-location par and challenge controls for those records.

Personal records adds five floats outside the individual stunt rows. Stunt Jumps uses farthest distance and most height gained for the stuntjumps qualifier. BASE shows the unqualified longest skydive, longest survived freefall and longest survived freefall from ejection. The last three are shared records with no confirmed conversion. Changing one does not award a par time.
