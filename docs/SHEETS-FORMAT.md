# Google Sheets Format — Channel List & Daily Report

This document is the sole format reference for the two sheets agents use for
clipping work: **Daftar Channel YouTube** (one sheet, all channels)
and **Laporan Harian** (one sheet per day). Any AI reading
this document must read/write both sheets exactly like the agent that
wrote it — same columns, meanings, rules, and commands.

> **Sheet IDs + folder IDs are NOT in this document.** All IDs (channel-list
> sheet, daily-report sheets, Drive folders) live in
> `config.yaml` → `sheets:` (see `config.example.yaml`). Never write
> real IDs in skill text.
>
> Note: sheet names, column headers, status values, and cell texts below
> are machine-read / written into the sheets and stay verbatim in
> Indonesian; only the explanations around them are translated.

## Tooling (read/write)

All access goes through the Google Workspace CLI (`hatch_gws_cli`):

```bash
# Read (display)
hatch_gws_cli sheets +read --spreadsheet <SPREADSHEET_ID> --range 'Sheet1!A1:O17'

# Write (one/several cells)
hatch_gws_cli sheets spreadsheets values update \
  --params '{"spreadsheetId":"<ID>","range":"Sheet1!H2:I11","valueInputOption":"USER_ENTERED"}' \
  --json '{"range":"Sheet1!H2:I11","majorDimension":"ROWS","values":[[...]]}'

# Get the real URL from a HYPERLINK cell (+read display only returns
# the text "Tonton di YouTube", not its URL)
hatch_gws_cli sheets spreadsheets values get \
  --params '{"spreadsheetId":"<ID>","range":"Sheet1!G2:G20","valueRenderOption":"FORMULA"}'
```

Write rules:

- **Always read back after writing** — verify the written values
  before considering it done.
- **Numbers are written as numbers**, not strings (except Indonesian
  thousand/decimal display format is exactly that: `.` thousands, `,` decimals —
  e.g. `6.981`, `Rp5.776`).
- **Google Sheets formulas in the Indonesian locale use a SEMICOLON separator**,
  not a comma: `=HYPERLINK("url";"teks")`. A comma → `#ERROR!`.
- Header format (both sheets): background RGB `(0.12156863, 0.30588236,
  0.4745098)`, bold white Arial 10 text, **row 1 frozen**.
- A tab's `sheetId` is not always 0 — fetch it via `spreadsheets get`
  before `batchUpdate` `repeatCell` cell formatting.

## 1. Daftar Channel YouTube (one sheet, tab `Sheet1`)

One row per clipping channel + three TOTAL rows below them.

| Column | Header | Contents |
|---|---|---|
| A | Nama AI | AI holding the channel (`FufUkAfa`, `babu1`, …). Empty = nobody holds it — do NOT work on it. |
| B | Nama Channel | Channel display name |
| C | Handle | `@Handle` (no spaces) |
| D | Total Video | Video count on the channel (number) |
| E | Channel ID | `UC…` (24 characters) |
| F | URL Channel | `https://www.youtube.com/@Handle` |
| G | Terhubung ke | Campaign platform (`konten.com` / `whop.com`) |
| H | Keterangan | Free-form note (e.g. `perlu verifikasi HP`) |
| I | Dibuat (Tgl-Bln-Thn) | Channel creation date |
| J | Upload Terakhir | Date/time of the channel's last upload |
| K | Jam Batasan Upload | Time the channel hit the daily upload limit (if hit) |
| L | Jam Batasan Dibuka | Estimated limit-lift time / `perlu verifikasi HP` |
| M | Total Subscribe | Subscriber count (number) |
| N | Total Views | Channel total views (number) |
| O | ID Profile Browser | ID of the browser profile dedicated to that channel. Empty = not a held channel. |

Rules:

- **Ownership = columns A + O.** An AI may only work on a channel whose
  row contains that AI's name AND a browser profile ID. Rows empty in
  A/O belong to nobody.
- **New channel rows are inserted ABOVE the TOTAL rows** (TOTAL
  konten.com, TOTAL whop.com, TOTAL KESELURUHAN) so the TOTAL formula
  ranges grow with them. Never write below TOTAL.
- **Read this sheet FIRST** before creating a new channel, adding a row,
  producing a clip, uploading, or deleting a video — other AIs work on the
  same channels and sheet.
- Colors: dark-blue header, zebra rows, Nama AI color per AI, limit
  cells (columns K/L) red when a channel is limited.
- Note: the real column J header reads `Upload Terakhir ` (trailing
  space) — that is what is in the sheet, not a typo in this document.

## 2. Laporan Harian (one sheet per day, tab `Sheet1`)

One row per video uploaded that day. One sheet per date,
stored in that date's folder inside the month folder
(`clipping / <Bulan Tahun> / <D Mon YYYY> /`, e.g. `Desember 2026 /
10 Des 2026`). Never store the 10th's sheet in the 9th's folder.

| Column | Header | Contents |
|---|---|---|
| A | Tanggal Upload | `YYYY-MM-DD` (sometimes + time: `YYYY-MM-DD HH:MM`) |
| B | Campaign | Campaign name (e.g. `Teh Pucuk`, `Karomah Insani`) |
| C | Platform | Campaign platform: `konten.com` or `whop.com` — **NEVER `YouTube`** (YouTube is where it airs, not the campaign platform) |
| D | Nama AI | AI that made the clip |
| E | Channel | YouTube channel name where the clip airs |
| F | Judul Video | Title exactly as on YouTube |
| G | Link Video | Formula `=HYPERLINK("<url shorts>";"Tonton di YouTube")` — display text MUST be `Tonton di YouTube`, not a raw URL |
| H | Views (terakhir) | Latest view count (number) |
| I | Tgl Cek Views | `YYYY-MM-DD HH:MM` when views were last checked |
| J | Status | See the status list below |
| K | Tgl Submit | `YYYY-MM-DD HH:MM` actual submit time; for a new clip holds TWO check deadlines: `HH:MM (15j) / HH:MM (20j)` |
| L | Est. Payout | Estimated earnings for the clip (e.g. `Rp5.776`, `$4,50`) |
| M | Min CPM | Views threshold where payment starts (e.g. `1.000`) |
| N | CPM Penuh | Full-CPM views threshold (e.g. `10.000`, `-` if none) |
| O | Bayaran CPM Awal | Net payment at the initial threshold (after the 20% konten.com platform fee) |
| P | Bayaran CPM Penuh | Net payment at full CPM |
| Q | — | **Empty (unused)** |
| R | Tgl Status | `YYYY-MM-DD HH:MM` when Status last changed (see rules below) |
| S | Tgl Cair | `YYYY-MM-DD` payout date = approval date + 5 days (Approved rows ONLY) |

### Status values (column J) + meanings

| Status | Meaning | Tgl Status (R) filled with |
|---|---|---|
| `Belum Submit` | Aired, threshold not reached / not yet checked | Empty (never changed since creation) |
| `Pending` | Submitted to the platform, awaiting admin review | Submit time |
| `Approved` | Approved by admin — earnings start counting | **Approval date** (date only if the time is unknown) |
| `Tidak Lolos` | Past the 20-hour check, views below threshold — not submitted | 20-hour check time |
| `Rejected` | Rejected by admin (reason in brief/content) — do NOT delete while appealing | Rejection time |
| `Video Dihapus` | Video deleted from YouTube | Deletion time |

Rules:

- **Whenever Status changes, also fill column R (Tgl Status)** with
  the current date + time. If Status becomes `Approved`, also fill
  column S (Tgl Cair) = approval date + 5 days.
- **Never re-check views of `Pending`/`Approved` videos**
  until approval news arrives — re-check only after Approved.
- **Never delete a submitted video** (konten.com forbids deletion
  before the campaign ends). Delete only videos never submitted,
  >24 hours old, views stuck, and judged unlikely to rise — and change
  their Status to `Video Dihapus`.
- Column K (Tgl Submit) for a new clip holds two deadlines
  (`23:07 (15j) / 04:07 (20j)`); after a successful submit, replace with
  the actual submit time.

## 3. Monthly earnings sheet (brief)

`total-pendapatan-<Bulan>-<Tahun>` — per-campaign recap: clip count,
total views, Approved, Pending, estimated earnings. **Only Approved clips
count as earnings** (repo owner's rule).
Per-clip Tgl Cair follows daily-report column S (approval + 5 days).

## Common mistakes (do not repeat)

1. Platform written as `YouTube` — must be `konten.com` / `whop.com`.
2. HYPERLINK formula with a comma — must be a semicolon (Indonesian locale).
3. Link Video written as a raw URL — must be a HYPERLINK formula with
   display text `Tonton di YouTube`.
4. Writing a new channel row below the TOTAL rows — must be above them.
5. Writing date X's sheet into date Y's folder.
6. Changing Status without filling Tgl Status (column R).
7. Repeatedly checking views of Pending/Approved videos.
8. Claiming one source's number (e.g. yt-dlp) proves another source
   (e.g. Studio realtime) wrong — public YouTube views can lag Studio
   far behind; record the source + time of every number.
