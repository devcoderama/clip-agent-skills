# Daily loop detail [tested]

## State per clip

`planned → produced → qc-passed → scheduled → aired → checked-15h →
checked-20h → submitted → pending → approved/rejected`, plus
`deleted-stuck` and `budget-habis`. One state record per clip in the
daily sheet; check duplicates before producing or posting.

## Backup batch rule

When main-campaign budget is thin (≤20%) or queue risk exists,
produce the backup batch the same day: full capacity, QC ≥80,
Drive `vidio/backup-<campaign>/` with worker subfolders, JSON
metadata complete, no upload schedule until triggered. Trigger:
budget ≤10%, exhausted, or queue full at a slot check.

## Reupload pool

Stuck clips (views <800 at +15/+20h, never submitted, QC ≥80) enter
the pool with origin channel + scores. Reuse only on a different
channel, varied metadata, marked used. Never pool submitted,
approved, pending, appealed, or viral videos.

## Report format per slot

`channel HH:MM link | budget X% queue Y checked HH:MM | campaign`
plus exceptions first: missing upload, limit hit, wrong channel,
budget switch. Silence on routine success is not allowed for
airings — every airing is reported with its link.
