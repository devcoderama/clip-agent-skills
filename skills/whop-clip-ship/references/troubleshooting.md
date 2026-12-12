# Troubleshooting — Whop Clip Ship

> Tidied from the old SKILL.md §6.1–§6.8. All fixes here are
> `[from-repo]` (field observations, not retested) unless stated
> otherwise. If a fix does not work, report it as-is — do not blindly retry
> in the same run if the failure needs account-owner action
> (login, checkpoint, OTP).

---

## 6.1 Whop / Content Rewards session expired

**Symptoms:** asked to log in again, blank page, or an action fails with no
clear message.

**Fix:**

1. Sign in again **directly at https://contentrewards.com/login** (not
   via the Whop iframe).
2. Request a new code (old codes expire within 5 minutes).
3. Check the inbox for the correct sender (Whop: `no-reply@whop.com`; Content
   Rewards: `noreply@contentrewards.com` — both SYSTEM sender addresses,
   not personal).
4. If the Whop login was also kicked out, log back into Whop first, then Content
   Rewards.

Login is done by the account owner personally — see `accounts.md` §3.

---

## 6.2 Account shows "Masuk lagi" status in Content Rewards

**Symptoms:** submission fails, or the account cannot be selected in the form — even though
in Whop the account looks connected.

**Cause:** the Whop and Content Rewards account lists are **separate**
(see `accounts.md` §1).

**Fix:**

1. Open Content Rewards → Settings → Accounts.
2. Reconnect the account showing "Masuk lagi" **directly inside
   Content Rewards**.
3. Make sure the status changes to **"Terhubung"** (green check) before submitting.
4. Do not only fix it in Whop — that does not sync to Content
   Rewards.

---

## 6.3 Verification code not arriving / expired

**Fix:**

1. Make sure you are checking the **correct sender** (see the table in
   `accounts.md` §3 — Whop and Content Rewards use different senders).
2. Check the spam / promotions folder.
3. Codes are valid only **5 minutes** — if expired, request a new code.
4. Do not use a code from an old email.
5. The agent must NOT guess, store, or resend codes — the account owner
   requests a new code and enters it personally.

---

## 6.4 Clip does not appear in the clip picker

**Symptoms:** in the submission form, an already-posted clip is not in the picker
list — especially common for **YouTube**.

**Fix (proven `[from-repo]`):**

1. Cancel the clip picker selection.
2. **Paste the clip's public URL directly into the form's link box**.
3. Send as usual. The "Klip terkirim" dialog signals success.
4. Verify in the Kiriman list (https://contentrewards.com/c/submissions) —
   the submission must appear with MENUNGGU REVIEW status.

---

## 6.5 Submission fails even though the account looks connected

**Fix:**

1. Check the account status in **Content Rewards → Settings → Accounts** (not
   only in Whop) — see 6.2.
2. Make sure the clip was posted on the **same** account selected in the
   form.
3. Make sure the clip is posted **publicly** (not private / draft).
4. Retry after confirming the account is "Terhubung".

---

## 6.6 Clip hit by a Content ID claim (YouTube)

**Symptoms:** YouTube shows "Konten yang diklaim ditemukan" (e.g. a song
melody/lyrics claim).

**What to know:**

- A claim is **not a copyright strike**.
- Generally **no impact on the video's reach/visibility** and no
  impact on the channel — YouTube writes "Video ini dapat dilihat sesuai
  dengan setelan Anda".
- A claim **does not block publishing** and does not block submission to
  Whop.
- **However:** a claim means YouTube ad revenue (if any) goes to the
  rights holder — Whop payment (per 1K views) stays separate and
  unaffected.
- YouTube warns the check result is **not final** — issues may
  arise in the future. Record the claim and monitor.

---

## 6.7 Video rejected / not paid

**Check these first (most common rejection causes):**

- Did the footage come from the approved folder? (Sources outside the folder
  = rejected.)
- Was live audio covered with music even though the brief prohibits it?
- Is there a watermark? (Unless the campaign allows it.)
- Is on-screen text present? (If required.)
- Was the same clip posted cross-platform even though the campaign prohibits it?
- Was the video posted more than 1x per platform (including reposts with
  a different edit)?
- Is there AI / deepfake content?
- Is the title misleading / identical for all clips?

Before the next submission, run preflight so machine-checkable rejections
are caught earlier:

```bash
python3 ../scripts/preflight.py clip.json
```

If everything is correct but it is still rejected, the specific rejection reason
**needs checking in the campaign** (detailed rejection criteria are locked until joining —
and each rejection reason usually shows in the Kiriman list).

---

## 6.8 Social media session kicked out while posting

**Fix:**

- Re-login is done by the **account owner personally** (especially TikTok —
  login via QR scan; do not force the email/password flow).
- Do not try to bypass phone verification / security checkpoints another
  way — only the account owner can resolve them.
- If the session is lost mid-upload, first check whether a draft / post
  was already saved before re-uploading (avoid duplicates).

---

## References

- Accounts & login: `accounts.md`
- Full workflow: `../SKILL.md`
- Per-campaign rules: `../campaign-rules.md`
- Content Rewards (Kiriman list): https://contentrewards.com/c/submissions
