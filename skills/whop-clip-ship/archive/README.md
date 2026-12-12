# Campaign Archive — The Clip Ship

> This folder holds campaign rules that **have ended** — not
> active campaigns. Archived rules MUST NOT be used as active rules.

---

## Current status (2026-12-04): NO campaigns archived

**No campaigns are archived in this round.** All three campaigns
(Mumford & Sons / Chris Stapleton, Ella Langley x Kameron Marlowe, Slash)
proved **ACTIVE** from a live check of the public Content Rewards pages on
4 Dec 2026 00:10 WIB — all three accept clips and their budgets keep
being spent. The 3 Dec 2026 audit recommendation to archive Mumford (based on an
old brief deadline of 31 May 2026) proved wrong and has been withdrawn; see the
dated correction in `../campaign-rules.md` §0.

This folder was created ready for future use — not because it has contents
now.

---

## When to move a campaign here

Move a campaign block from `../campaign-rules.md` to an archive file in this
folder only if **ALL** are met (proven by a live check, not an old brief date):

1. The campaign page no longer accepts clips (status not "Menerima klip"),
   OR the budget is exhausted with nothing left payable, OR the deadline
   listed on the campaign page has passed.
2. The live check was done directly on the public Content Rewards page and
   its date recorded (`last_verified`).
3. No submissions are still awaiting review for that campaign
   (check the Kiriman list) — or, if there are, they are recorded in the archive file.

**Do not archive just because an old brief date has passed.**
Lesson of 4 Dec 2026: the old Mumford brief said 31 May 2026, but the
campaign stayed live, accepting clips, with its budget moving. An old brief
date without a live check is NOT proof of ending.

---

## Archive file format

One file per campaign: `archive/<nama-campaign>.md` (lowercase, hyphen
separators). Minimum contents:

```yaml
status: diarsipkan
last_verified: YYYY-MM-DD        # tanggal cek live terakhir
archived_on: YYYY-MM-DD          # tanggal pemindahan ke arsip
archived_reason: ...             # bukti berakhir (bukan tebakan)
rate: $X per 1.000 views
min_payout: $X
max_payout: $X
budget_total: $X
budget_terpakai: $X
budget_sisa: $X
creators: N
```

Below the metadata block, copy that campaign's DO/DON'T rules as-is
(so its history is not lost), then add notes: the last submission
still running (if any) and the archiving date.

After moving, update:

- The comparison table in `../campaign-rules.md` §1 (remove that campaign's row).
- The `../scripts/campaign_calc.py` preset (remove that campaign's preset if any).
- The `../references/submission-tracker.csv` tracker is NOT changed — submission
  history stays there.

---

## References

- Active campaign rules: `../campaign-rules.md`
- Mumford archive correction (4 Dec 2026): `../campaign-rules.md` §0
