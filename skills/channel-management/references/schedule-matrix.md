# Schedule matrix — worked examples [tested]

Capacity: `unverified × 1 + verified × 2` uploads/day.
Window 06:30–20:00 local, verified gap 6–12h, second slot = first +12h.
Same time across different operators/channels/profiles is allowed.

## Example: 17 lead channels + 6 worker channels (all verified)

- Lead channels keep proven slots, never swapped:
  06:45, 07:00, 07:15, 07:30, 12:44, 12:52, 12:56, 12:59, 13:03,
  13:07, 15:20, 16:29, 17:01, 18:35, 19:30, 19:39, 19:46.
- Worker first channels 06:45, second channels 07:00; evening
  repeats 18:45 / 19:00. Total 29 clips/day.
- Verified lead channels get a second evening video; unverified
  channels stay at one midday slot.

## Slot assignment algorithm

1. List channels with verification state from the registry.
2. Assign verified channels two slots (morning + evening, +12h).
3. Assign unverified channels one slot, prefer proven prime times.
4. Stagger same-operator channels by ≥15 minutes; different
   operators may share a minute.
5. Check no channel exceeds quota, no profile serves two channels,
   no slot falls outside 06:30–20:00.
6. Write slots into the daily sheet + upload schedules the day
   before; budget check runs before every slot (platform-router §4).
