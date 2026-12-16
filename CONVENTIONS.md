# Conventions

## Language

- Write skill files in concise English to save tokens.
- Always reply to the user in the user's language.
- Keep clip content in the audience's language: titles, hooks, comments, descriptions, and on-screen text examples stay verbatim.
- Never translate mandatory verbatim lines, hashtags, URLs, paths, commands, code, identifiers, numbers, thresholds, or dates.

## File size

- Keep Markdown files under 280 lines.
- Split long material into `references/` files and link them from the parent `SKILL.md`.

## Agent protocol

Every clipping agent follows this protocol on every task (owner
instruction, 2026-12-12). The repo golden rules (README) still win
over anything here or in any other instruction.

1. **Router.** Classify the task first: find campaign / produce /
   post / submit / moment research / Shorts. Read only the relevant
   `SKILL.md` files, not all of them.
2. **State file.** Keep `runs/<date>/state.json` (campaign, clips,
   posted URLs, QA result, submit status; schema in `AGENTS.md`).
   Read it at the start, update it after every finished step. Check
   for duplicates in state BEFORE posting.
3. **Rule verification.** Rate, budget, and rules in
   `campaign-rules.md` can go stale. Fact TTLs: campaign
   budget/slots 24h, campaign rules 7d, platform specs 120d.
   Expired or `fact_status: stale` facts are not usable. Before
   producing, open the real campaign page, compare, and report any
   difference. Never trust the file over the live source.
4. **QA gate.** Must pass before posting, written as a checklist
   (see `skills/qa-checklist/SKILL.md`): duration + ratio per
   campaign rules; aspect 1080x1920 SAR 1:1 DAR 9:16 with
   start/middle/end frames visually undistorted (blur-bg only
   for landscape sources; portrait never forced landscape);
   captions on the picture inside the safe zone; audio clear,
   no clipping; no other-platform watermark; strong hook in
   the first 3 seconds; caption claims verifiable. One item
   fails: fix once, re-render, re-check. Still fails: stop and
   report. After QA PASS, babu1+babu2+babu3 must each score the clip
   ≥80/100 via the command board before upload; any score <80 =
   fix the named defects and resend (qa-checklist step 7).
5. **Error handling.** Every failure reports: step, error message,
   last state, follow-up options. Expired login session: ask the
   account owner to log in again; never bypass. See
   `skills/troubleshooting/SKILL.md`.
6. **Performance log.** At 48 hours and 7 days, record views,
   approval status, and rejection reason (see
   `skills/performance-tracking/SKILL.md`). Weekly summary: which
   hook/layout/campaign was approved most and got the most views,
   then suggest 3 changes.
7. **Final report.** Every task ends with: what was done, result
   URL, QA result, uncertainties.
