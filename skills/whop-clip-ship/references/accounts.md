# Accounts — Whop vs Content Rewards

> Account reference for the `whop-clip-ship` skill. All social accounts here
> are generic placeholders — real account data must NOT enter the repo (see
> `../../config.example.yaml` for the placeholder format).
>
> **Login rule (mandatory):** login is always done by the **account owner**,
> not the agent. The agent does NOT store, guess, or resend any login
> code/OTP. If a step needs login, the agent explains the step and stops
> until the account owner completes it.

---

## 1. Two systems, two account lists — TRAP #1

Whop and Content Rewards keep **their own separate social-account
lists**. Refreshing does NOT sync the two.

Real example `[from-repo]`: Whop already showed the TikTok / YouTube accounts
as connected, but Content Rewards still showed the old list with
**"Masuk lagi"** status for every account. Submissions will **fail** until the accounts
are connected directly in Content Rewards.

**Always check BOTH sides before submitting:**

| Side | Location |
|---|---|
| Content Rewards | Settings → Accounts — https://contentrewards.com/c/settings, Accounts tab |
| Whop | Settings → External Accounts — https://whop.com/@me/settings/external-accounts/ |

The account used to submit must have **"Terhubung"** status (green check)
on **both** sides. Do not assume an account is connected just because it looks
connected on one side.

### How to fix a "Masuk lagi" account in Content Rewards

1. Open **Content Rewards → Settings → Accounts**.
2. Reconnect the "Masuk lagi" account **directly inside
   Content Rewards** (not in Whop).
3. Make sure the status changes to **"Terhubung"** (green check) before submitting.
4. Do not only fix it in Whop — that does not sync to Content
   Rewards.

---

## 2. Whop account

- Register / log in to Whop with your own account.
- Join **The Clip Ship** community (free).
- Inside Whop, open the **Content Rewards** app.

---

## 3. Content Rewards sign-in — IMPORTANT

Content Rewards is a **separate** app inside Whop and needs its **own
email-code sign-in**.

| Item | Fact |
|---|---|
| Whop login code | Sent from **no-reply@whop.com** (SYSTEM sender address, not personal) |
| Content Rewards login code | Sent from **noreply@contentrewards.com** (SYSTEM sender address, not personal) |
| Code validity | **5 minutes** (expires fast — use immediately) |
| Safest sign-in | **Directly at https://contentrewards.com/login** |

**Do NOT sign in via the Whop iframe.** Automated code entry into the Content
Rewards iframe inside Whop **DOES NOT WORK** due to cross-origin (the Verify page is
in a different-origin iframe from the Whop tab). If directed to the iframe, close it and
open it directly: `https://contentrewards.com/login`.

**How the code flow works correctly:**

1. Request a code (from the Content Rewards or Whop login page).
2. Check the inbox for the matching sender (see the table above — check **both**
   senders if unsure; also check spam/promotions).
3. Enter the 6-digit code **within 5 minutes**.
4. If the code expires, request a new one (do not use the old code).

**OTP security (explicit):**

- The agent does NOT store login codes/OTPs in files, memory, or chat.
- The agent does NOT guess or "recover" code digits from placeholders.
- The agent does NOT resend codes on the account owner's behalf.
- Codes are entered only by the account owner, via a supported
  mechanism (direct input / protected reference).
- If the account owner sends a code to the agent (e.g. pasted in chat), the agent
  does NOT use it and does NOT store it — ask the owner to
  enter it themselves, or request a new code if the old one was exposed.

---

## 4. Social accounts that must be connected

The following social accounts must be connected to Whop **AND** to Content Rewards:

- **TikTok**
- **Instagram**
- **YouTube**

Check their status on both sides (see §1) before the first submission of each
campaign.

---

## 5. Instagram verification via bio code

To connect Instagram to Whop:

1. In Whop, choose connect Instagram — Whop gives a **verification code**.
2. Add that code to the **Instagram bio** of the account to connect.
3. Back in Whop, click **Verifikasi** — Whop reads the bio and confirms.
4. **AFTER verification, DELETE the code from the bio** (restore the bio).

Do not leave the verification code in the bio — it is a one-time code that
does not need to be displayed.

### Changing the connected Instagram account

Doable from Whop → Settings → External Accounts: **Disconnect** the old
account, then **Connect** the new one and verify with a bio code as
above. Make sure the new account is also connected in Content Rewards (see §1).

---

## 6. Social session kicked out (re-login)

- Re-login is done by the **account owner** — especially TikTok
  (login via QR scan; do not force the email/password flow).
- Do not try to bypass phone verification / security checkpoints another
  way — only the account owner can complete them.
- If the session is lost mid-upload, first check whether the draft / post
  was already saved before re-uploading (avoid duplicates).

---

## 7. References

- The Clip Ship (Whop): https://whop.com/theclipship/exp_gELKSum0xoWk9l/app/?type=clipping
- Content Rewards (direct login): https://contentrewards.com/login
- Content Rewards (account settings): https://contentrewards.com/c/settings
- Whop (external account settings): https://whop.com/@me/settings/external-accounts/
- Login/submission troubleshooting: `troubleshooting.md`
- Full workflow: `../SKILL.md`
