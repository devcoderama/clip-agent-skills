# Weight & Rubric Calibration for `find_moments.py` — Procedure

> **This document is ONLY a procedure. There are no new weights here.**
> The default `find_moments.py` weights are an uncalibrated starting
> point (procedural reason in
> [find-moments.md](find-moments.md) §1). New weights may ONLY be
> set via the procedure below — inventing numbers from guesswork is
> prohibited (UPGRADE-PLAN.md risk R8).
>
> `last_verified: 2026-12-04`.

## 1. Principles

- Calibration = comparing a moment's original score (from `moments.json`) with
  that clip's real results (retention, completion, shares) in
  `clip-performance-loop`, then proposing weight changes.
- One viral clip ≠ a pattern. Don't change anything based on 1 clip.
- **The copyright-risk criterion's weight is never lowered for
  performance** — policy beats growth tactics
  ([policies.md](../../../references/policies.md)).
- Rubric changes are decided and made in the `youtube-clipping` skill,
  not in `clip-performance-loop` (which only proposes).

## 2. Minimum sample requirements (before any proposal is valid)

1. **≥ 5 clips** with complete moment scores (all seven criteria recorded in
   metrics-log `notes`, e.g. `skor-hook:16, skor-emosi:14, ...`) AND
   7-day metrics (retention, completion, shares, views).
2. Those clips come from **≥ 2 platforms** OR, if only one platform,
   the proposal applies only to that platform (don't generalize).
3. Compared clips are **alike** (same content type + campaign, or
   differences recorded). Clips from different campaigns / content types /
   very different durations aren't compared directly without recording
   the differences.
4. QA-failed clips (not aired, no metrics) are STILL recorded with reasons —
   don't learn only from clips that passed (survivorship bias).

## 3. Calibration steps (done in the performance-loop weekly review)

1. **Collect:** for each clip, the original 7-criterion scores + 7-day metrics
   (retention %, completion %, shares, views). Write n clips + mean
   numbers per criterion, split into top group (highest retention)
   vs bottom.
2. **Compare:** which criteria score high on high-retention clips
   AND low on low-retention clips
   (discriminating)? Which don't discriminate (same score in
   both groups)?
3. **Propose (written as a PROPOSAL — not yet applied):** each proposal
   names the criterion, weight-change direction (up/down), supporting data
   (n clips + both groups' mean numbers), and example clips.
   Example format (EXAMPLE numbers, not data):
   > "PROPOSAL — 5 clips: criterion 'bisa dikutip' scores 9–10 on the top 3
   > clips (retention 62–71%) and 4–5 on the bottom 2 clips (retention
   > 38–44%) → propose raising the 'bisa dikutip' weight; top clip example
   > ... , bottom ..."
4. **Apply ONLY if:** the proposal meets §2 + is approved by the repo owner
   (or a designated reviewer). The change is written in `find_moments.py`
   (`DEFAULT_WEIGHTS` / rubric mapping) + `config.example.yaml` if
   relevant + date + sample n recorded in `CHANGELOG.md` (by the
   coordinator) and in `find-moments.md` §1.
5. **Re-test:** after the change, run `tests/test_find_moments.py`
   + 1 real video; ensure no regression (scores of proven-good candidates
   don't drop drastically without reason).

## 4. What is NOT valid as a calibration basis

- n < 5 clips.
- One platform then generalized to all platforms.
- Without numbers (only "feels better").
- From views alone without retention/completion/shares (vanity metric:
  high views + low retention = people click then leave).
- From clips with misleading hooks (high clicks, broken completion) —
  such hooks must not be repeated even if views are high
  (clickbait ban: [policies.md](../../../references/policies.md) §5).

## 5. Current status

- **No calibration yet.** n = 0 clips with complete scores + 7-day metrics
  as of 2026-12-04. Default weights stay in use until §2 is met.
- Once `clip-performance-loop` has ≥ 5 clips, start from §3
  step 1 at the next weekly review.
