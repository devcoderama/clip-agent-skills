# Campaign Rules — How to Submit, Template, References (§7–§9)

> Split from `campaign-rules.md` (12 Dec 2026, parent file too long).
> Content unchanged; § numbers same as in the parent file.

## 7. How to Submit (Summary)

Full submission details live in one source: **`SKILL.md` Step 5**
(clip picker → paste URL if the clip does not appear → record submission ID →
verify in the Kiriman list). **Pre-submit requirement: the 15-hour window
rule (§2.4) — the clip must already have 1.500 views within 15 hours after
posting; if not, do NOT submit, report to the repo owner.** Summary:

1. Open the campaign at https://contentrewards.com → **Kiriman / Submit**.
2. Choose the account + clip via the **form's built-in clip picker**.
3. **If the clip does not appear in the picker (especially YouTube):** cancel the picker, then **paste the clip's public URL directly into the link box**.
4. Send — the **"Klip terkirim"** dialog signals success.
5. **Record the submission ID** (UUID) in `references/submission-tracker.csv`.
6. Verify at https://contentrewards.com/c/submissions — status must be **MENUNGGU REVIEW**.
7. Account totals on the Kiriman page: **Klip, Menunggu, Disetujui, Ditolak, Dihapus**.

---

## 8. New Campaign Rules Template

> Copy this block when adding a new campaign. Fill from the public
> Content Rewards page (no login) + the brief after joining. Write
> `[needs-verification]` for anything unknown — do not guess. Once filled, run
> `python3 scripts/lint_skills.py` from the repo root: every campaign block must
> pass the `status:` + `last_verified:` check.

```yaml
status: aktif            # aktif | kandidat | (arsip -> pindah ke archive/)
fact_status: fresh       # fresh | stale (stale = quarantined, do not use)
last_verified: YYYY-MM-DD
budget_verified_at: YYYY-MM-DDTHH:MM:SS+07:00  # TTL 24h
slots_verified_at: YYYY-MM-DDTHH:MM:SS+07:00   # TTL 24h
rules_verified_at: YYYY-MM-DDTHH:MM:SS+07:00   # TTL 7d
expires: [perlu-verifikasi]   # YYYY-MM-DD date if any, or [perlu-verifikasi]
rate: $X per 1.000 views
min_payout: $X
max_payout: $X
budget_total: $X
budget_terpakai: $X
budget_sisa: $X
creators: N
```

Fill-in checklist:

1. Rate, min/max payout, total/spent/remaining budget, creators — from the public campaign page; state the check date as `last_verified`.
2. Deadline — write a date only if listed on the campaign page or brief. If there is no date, write `[needs-verification]` and treat it as "until the budget runs out". **Do not use an old brief date as an archive basis without a live check** (see correction §0).
3. Cross-platform: ALLOWED (1x per platform) / PROHIBITED (1 clip = 1 platform) / `[needs-verification]`.
4. DO/DON'T rules: audio (live/replaced), on-screen text (required/optional + text list), mandatory hashtags + title words, min duration + range, daily posting limit, Overlays format (required/optional), watermark (prohibited/allowed), when to send analytics, max payout per clipper.
5. Type: join directly / apply-only (+ screening requirements if any).
6. If the campaign ends (live check: not accepting clips + budget exhausted + deadline passed), move its block to `archive/` with date + proof notes — do not delete silently.
7. Update the comparison table (§1) and the `scripts/campaign_calc.py` preset if this campaign enters the preset.

---

## 9. References

- The Clip Ship (Whop): https://whop.com/theclipship/exp_gELKSum0xoWk9l/app/?type=clipping
- Content Rewards (direct login): https://contentrewards.com/login
- Content Rewards (Kiriman list): https://contentrewards.com/c/submissions
- Content Rewards (account settings): https://contentrewards.com/c/settings
- Whop (external account settings): https://whop.com/@me/settings/external-accounts/
- Overlays folder: https://drive.google.com/drive/folders/1tNb55mmteEYkZIs2GRyl-yI3pqQBEvYP
- Full workflow guide: see `SKILL.md` in this skill folder.
- Mumford campaign: https://contentrewards.com/c/campaigns/ab601e43-9404-4375-8e1e-2b49db1aef26
- Ella campaign: https://contentrewards.com/c/campaigns/73994536-d25c-4577-b351-ddfee2e18586
- Ended-campaign archive: `archive/README.md`
