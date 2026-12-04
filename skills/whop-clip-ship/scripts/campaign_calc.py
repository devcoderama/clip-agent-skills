#!/usr/bin/env python3
"""Kalkulator kelayakan campaign The Clip Ship (Whop).

Menilai apakah sebuah campaign layak dikerjakan dari angka publiknya:
rate per 1.000 views, min/max payout per klip, sisa budget, jumlah creator,
durasi tersisa, dan platform akun yang dimiliki.

Pemakaian:
    python3 campaign_calc.py --campaign mumford
    python3 campaign_calc.py --campaign ella --expected-views 5000
    python3 campaign_calc.py --demo            # ketiga campaign live
    python3 campaign_calc.py --rate 2 --min-payout 3 --max-payout 600 \\
        --budget-total 12431 --budget-used 2782 --creators 58 \\
        --expected-views 5000 --platforms youtube,instagram,tiktok

Aturan:
- Ambang views dihitung dari rate dan min/max payout (bukan ditebak).
- Estimasi laba kasar = payout per klip pada jumlah views yang diasumsikan,
  dibatasi max payout, dan NOL bila views di bawah ambang min payout.
  Ini estimasi kasar, BUKAN janji penghasilan — views nyata tidak bisa
  diprediksi; tidak ada teknik yang menjamin FYP/viral.
- Risiko budget habis dinilai dari sisa budget vs payout maksimum per klip
  dan jumlah creator yang berebut budget yang sama.
- ROI (v2.1.0): payout ditampilkan sebagai RENTANG tiga skenario
  (pesimis / realistis / optimis), BUKAN angka tunggal — tiap skenario
  memakai asumsi views sendiri, dipotong fee platform 10%, lalu dibagi
  jam kerja per klip menjadi $/jam bersih. Asumsi views default
  (1.000 / 5.000 / 20.000) WAJIB diganti dengan data kanal sendiri
  (median views 24 jam dari submission-tracker.csv) sebelum dipakai
  memutuskan; jam kerja default 1 jam/klip juga asumsi — ukur waktu
  produksi sendiri dan isi --hours-per-clip.
- Fee platform 10%: Content Rewards memotong 10% dari payout (net
  $1,80/1K untuk rate $2; $2,70/1K untuk rate $3) — dilaporkan
  ClippingAlpha (cermin halaman publik Content Rewards) + dev.to,
  crawl 3 Des 2026.

Label fakta:
- Angka preset Mumford/Ella/Slash di bawah [teruji] dari halaman publik
  Content Rewards, diverifikasi 2026-12-04 (tanpa login).
- Deadline tiap campaign [perlu-verifikasi] — tidak tercantum di halaman
  publik; diperlakukan sebagai "sampai budget habis" sampai ada bukti lain.

Stdlib saja — tanpa dependensi.
"""

import argparse
import json
import sys

# Preset angka live [teruji] 2026-12-04 (halaman publik Content Rewards,
# dicek ulang 4 Des 2026 02:39 WIB — crawl langsung halaman campaign):
# - Mumford: terpakai $2.782 -> $2.785, sisa $9.649 -> $9.646, 58 kreator.
# - Ella: terpakai $1.666 -> $1.673, sisa $2.478 -> $2.471, 30 -> 31 kreator.
# - Slash: angka sisa $765 [perlu-verifikasi] (URL halaman Content Rewards
#   Slash tidak ada di repo); ClippingAlpha 3 Des: budget diperkirakan
#   habis ~2-3 hari.
# rate/min/max dalam USD; budget dalam USD; creators = jumlah kreator.
# daily_burn_usd / budget_days_left_est: ESTIMASI laju bakar dari
# ClippingAlpha (cermin halaman Content Rewards), crawl 3 Des 2026 —
# proyeksi, BUKAN deadline.
PLATFORM_FEE_PCT = 0.10  # fee platform Content Rewards (lihat docstring)
PRESETS = {
    "mumford": {
        "label": "Mumford & Sons / Chris Stapleton",
        "rate": 2.0,
        "min_payout": 3.0,
        "max_payout": 600.0,
        "budget_total": 12431.0,
        "budget_used": 2785.0,
        "creators": 58,
        "days_left": None,  # [perlu-verifikasi] — tidak tercantum di halaman
        "platforms_required": ["youtube", "instagram", "tiktok"],
        "cross_platform": True,
        "daily_burn_usd": 58.0,
        "budget_days_left_est": 52,
        "last_verified": "2026-12-04",
    },
    "ella": {
        "label": "Ella Langley x Kameron Marlowe",
        "rate": 3.0,
        "min_payout": 4.5,
        "max_payout": 400.0,
        "budget_total": 4144.0,
        "budget_used": 1673.0,
        "creators": 31,
        "days_left": None,  # [perlu-verifikasi]
        "platforms_required": ["youtube", "instagram", "tiktok"],
        "cross_platform": False,  # 1 klip = 1 platform saja
        "daily_burn_usd": 46.0,
        "budget_days_left_est": 38,
        "last_verified": "2026-12-04",
    },
    "slash": {
        "label": "Slash",
        "rate": 3.0,
        "min_payout": 6.0,
        "max_payout": 200.0,
        "budget_total": 1825.0,
        "budget_used": 1060.0,  # [perlu-verifikasi] — tidak bisa dicek ulang
        "creators": 5,  # [perlu-verifikasi]
        "days_left": None,  # [perlu-verifikasi]
        "platforms_required": ["youtube", "instagram", "tiktok"],
        "cross_platform": None,  # [perlu-verifikasi] — brief terkunci
        "daily_burn_usd": None,  # [perlu-verifikasi]
        "budget_days_left_est": 2.5,  # estimasi ClippingAlpha ~2-3 hari
        "last_verified": "2026-12-04",
    },
}


def views_for_payout(payout_usd: float, rate_per_1k: float) -> float:
    """Views yang dibutuhkan untuk mencapai payout tertentu."""
    return payout_usd / rate_per_1k * 1000.0


def estimate_payout(views: float, rate: float, min_payout: float,
                    max_payout: float) -> float:
    """Estimasi laba kasar per klip pada jumlah views tertentu.

    NOL bila views di bawah ambang min payout; dibatasi max payout.
    BRUTO (sebelum fee platform 10%) — untuk angka bersih pakai roi_range.
    """
    min_views = views_for_payout(min_payout, rate)
    if views < min_views:
        return 0.0
    return min(views / 1000.0 * rate, max_payout)


def roi_range(rate: float, min_payout: float, max_payout: float,
              views_pessimistic: float, views_realistic: float,
              views_optimistic: float, hours_per_clip: float = 1.0,
              fee_pct: float = PLATFORM_FEE_PCT) -> dict:
    """Skor ROI: rentang payout tiga skenario vs waktu produksi.

    Tiap skenario: payout BRUTO (estimate_payout) -> payout BERSIH
    setelah fee platform -> $/jam bersih (net / jam kerja per klip).
    Kembalikan dict siap JSON/print. BUKAN prediksi — skenario hanya
    sebagus asumsi views-nya; ganti asumsi default dengan median views
    kanal sendiri (lihat docstring modul).
    """
    scenarios = {}
    for name, views in (("pesimis", views_pessimistic),
                        ("realistis", views_realistic),
                        ("optimis", views_optimistic)):
        gross = estimate_payout(views, rate, min_payout, max_payout)
        net = round(gross * (1.0 - fee_pct), 2)
        per_hour = (round(net / hours_per_clip, 2)
                    if hours_per_clip and hours_per_clip > 0 else None)
        scenarios[name] = {
            "views": views,
            "payout_gross_usd": round(gross, 2),
            "payout_net_usd": net,
            "net_usd_per_hour": per_hour,
        }
    return {
        "hours_per_clip": hours_per_clip,
        "fee_pct": fee_pct,
        "scenarios": scenarios,
        "note": ("Rentang BUKAN prediksi — views nyata tidak bisa "
                 "diprediksi. Asumsi views default (1.000/5.000/20.000) "
                 "wajib diganti median views kanal sendiri."),
    }


def budget_risk(budget_total: float, budget_used: float,
                max_payout: float, creators: int) -> dict:
    """Risiko budget habis sebelum klip sempat menghasilkan."""
    remaining = budget_total - budget_used
    pct_left = (remaining / budget_total * 100.0) if budget_total else 0.0
    # Berapa klip max-payout lagi yang masih bisa dibayar dari sisa budget.
    max_clips_left = int(remaining // max_payout) if max_payout else 0
    if pct_left <= 0 or remaining < max_payout:
        level = "TINGGI"
        note = "sisa budget tidak cukup untuk satu klip max payout lagi"
    elif pct_left < 25:
        level = "SEDANG"
        note = "sisa budget < 25% dari total"
    elif max_clips_left < 5:
        level = "SEDANG"
        note = (f"hanya {max_clips_left} klip max-payout lagi yang bisa "
                "dibayar dari sisa budget")
    else:
        level = "RENDAH"
        note = "sisa budget masih besar relatif terhadap max payout"
    return {
        "remaining_usd": round(remaining, 2),
        "pct_left": round(pct_left, 1),
        "max_clips_payable": max_clips_left,
        "level": level,
        "note": note,
    }


def assess(label: str, rate: float, min_payout: float, max_payout: float,
           budget_total: float, budget_used: float, creators: int,
           days_left, expected_views: float,
           platforms_owned: list, platforms_required: list,
           cross_platform, views_pessimistic: float = 1000.0,
           views_realistic: float = None, views_optimistic: float = 20000.0,
           hours_per_clip: float = 1.0, daily_burn_usd=None,
           budget_days_left_est=None) -> dict:
    """Nilai satu campaign; kembalikan dict hasil (siap JSON/print)."""
    min_views = views_for_payout(min_payout, rate)
    max_views = views_for_payout(max_payout, rate)
    payout = estimate_payout(expected_views, rate, min_payout, max_payout)
    risk = budget_risk(budget_total, budget_used, max_payout, creators)
    roi = roi_range(rate, min_payout, max_payout,
                    views_pessimistic,
                    expected_views if views_realistic is None
                    else views_realistic,
                    views_optimistic, hours_per_clip)

    missing_platforms = [p for p in (platforms_required or [])
                         if p not in (platforms_owned or [])]
    reasons = []
    verdict = "KERJAKAN"

    if expected_views < min_views:
        verdict = "LEWATI"
        reasons.append(
            f"ekspektasi views ({expected_views:.0f}) di bawah ambang min "
            f"payout ({min_views:.0f} views) — estimasi payout $0")
    if risk["level"] == "TINGGI":
        verdict = "LEWATI"
        reasons.append(f"risiko budget habis TINGGI: {risk['note']}")
    if missing_platforms:
        verdict = "LEWATI" if verdict == "KERJAKAN" else verdict
        reasons.append(
            "platform akun belum dimiliki/terhubung: "
            + ", ".join(missing_platforms))
    if risk["level"] == "SEDANG" and verdict == "KERJAKAN":
        verdict = "KERJAKAN DENGAN HATI-HATI"
        reasons.append(f"risiko budget habis SEDANG: {risk['note']}")
    if days_left is not None and days_left <= 0:
        verdict = "LEWATI"
        reasons.append("deadline sudah lewat")
    if days_left is None:
        reasons.append(
            "deadline [perlu-verifikasi] — diasumsikan 'sampai budget "
            "habis'; cek ulang halaman campaign sebelum submit")
    if cross_platform is False:
        reasons.append(
            "1 klip = 1 platform saja — satu momen tidak boleh dipakai "
            "lintas platform; butuh momen berbeda per platform")
    if budget_days_left_est is not None and budget_days_left_est <= 7:
        reasons.append(
            f"sisa budget diperkirakan habis ~{budget_days_left_est:g} hari "
            "(estimasi laju bakar ClippingAlpha, BUKAN deadline) — "
            "kerjakan hanya bila klip sudah siap submit")
    if not reasons:
        reasons.append("angka memenuhi ambang; risiko budget RENDAH")

    return {
        "campaign": label,
        "rate_per_1k_usd": rate,
        "net_rate_per_1k_usd": round(rate * (1.0 - PLATFORM_FEE_PCT), 2),
        "min_views": round(min_views),
        "max_views": round(max_views),
        "expected_views": expected_views,
        "estimated_payout_usd": round(payout, 2),
        "roi": roi,
        "budget_total_usd": budget_total,
        "budget_used_usd": budget_used,
        "budget_remaining_usd": risk["remaining_usd"],
        "budget_left_pct": risk["pct_left"],
        "daily_burn_usd": daily_burn_usd,
        "budget_days_left_est": budget_days_left_est,
        "creators": creators,
        "days_left": days_left,
        "budget_risk": risk["level"],
        "budget_risk_note": risk["note"],
        "missing_platforms": missing_platforms,
        "verdict": verdict,
        "reasons": reasons,
    }


def render(result: dict) -> str:
    """Tampilkan hasil sebagai teks yang bisa dibaca manusia."""
    lines = [
        f"Campaign: {result['campaign']}",
        f"  Rate: ${result['rate_per_1k_usd']}/1K views "
        f"(bersih setelah fee 10%: ${result.get('net_rate_per_1k_usd')}/1K)",
        f"  Ambang views: min {result['min_views']:,} views "
        f"(mulai dibayar) | max {result['max_views']:,} views (cap payout)",
        f"  Ekspektasi views: {result['expected_views']:,.0f} -> "
        f"estimasi laba kasar: ${result['estimated_payout_usd']:.2f}/klip",
    ]
    roi = result.get("roi")
    if roi:
        lines.append(
            f"  ROI per klip ({roi['hours_per_clip']:g} jam kerja/klip; "
            f"bersih setelah fee {roi['fee_pct']:.0%}):")
        for name in ("pesimis", "realistis", "optimis"):
            s = roi["scenarios"][name]
            per_hour = (f"${s['net_usd_per_hour']:.2f}/jam"
                        if s["net_usd_per_hour"] is not None else "-")
            lines.append(
                f"    {name:<9} {s['views']:>10,.0f} views -> "
                f"${s['payout_gross_usd']:.2f} bruto / "
                f"${s['payout_net_usd']:.2f} bersih ({per_hour})")
        lines.append("    (Rentang BUKAN prediksi — ganti asumsi views "
                     "dengan median kanal sendiri.)")
    lines += [
        f"  Budget: ${result['budget_used_usd']:,.0f} terpakai dari "
        f"${result['budget_total_usd']:,.0f} "
        f"(sisa ${result['budget_remaining_usd']:,.0f}, "
        f"{result['budget_left_pct']}%)",
        f"  Kreator: {result['creators']} | "
        f"Risiko budget habis: {result['budget_risk']} "
        f"({result['budget_risk_note']})",
    ]
    if result.get("daily_burn_usd") or result.get("budget_days_left_est"):
        burn = (f"~${result['daily_burn_usd']:,.0f}/hari"
                if result.get("daily_burn_usd") else "laju bakar [perlu-verifikasi]")
        days = (f"~{result['budget_days_left_est']:g} hari"
                if result.get("budget_days_left_est") else "[perlu-verifikasi]")
        lines.append(
            f"  Laju bakar budget (estimasi ClippingAlpha 3 Des): {burn} "
            f"-> sisa budget {days} (proyeksi, BUKAN deadline)")
    lines += [
        f"  Deadline: {result['days_left'] if result['days_left'] is not None else '[perlu-verifikasi]'}",
        f"  Platform belum dimiliki: "
        f"{', '.join(result['missing_platforms']) or 'tidak ada'}",
        f"  REKOMENDASI: {result['verdict']}",
    ]
    for r in result["reasons"]:
        lines.append(f"    - {r}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Kalkulator kelayakan campaign The Clip Ship (Whop).")
    p.add_argument("--campaign", choices=sorted(PRESETS),
                   help="pakai preset angka live (mumford/ella/slash)")
    p.add_argument("--demo", action="store_true",
                   help="nilai ketiga campaign live sekaligus")
    p.add_argument("--rate", type=float, help="USD per 1.000 views")
    p.add_argument("--min-payout", type=float, help="min payout USD/klip")
    p.add_argument("--max-payout", type=float, help="max payout USD/klip")
    p.add_argument("--budget-total", type=float, help="total budget USD")
    p.add_argument("--budget-used", type=float, help="budget terpakai USD")
    p.add_argument("--creators", type=int, default=0,
                   help="jumlah creator di campaign")
    p.add_argument("--days-left", type=int, default=None,
                   help="hari tersisa sampai deadline (opsional)")
    p.add_argument("--expected-views", type=float, default=5000,
                   help="asumsi views per klip (default 5000; ini ASUMSI, "
                   "bukan prediksi)")
    p.add_argument("--views-pesimis", type=float, default=1000,
                   help="asumsi views skenario pesimis ROI (default 1000; "
                   "ganti dengan persentil bawah kanal sendiri)")
    p.add_argument("--views-realistis", type=float, default=None,
                   help="asumsi views skenario realistis ROI (default: "
                   "ikut --expected-views; ganti dengan median kanal)")
    p.add_argument("--views-optimis", type=float, default=20000,
                   help="asumsi views skenario optimis ROI (default 20000)")
    p.add_argument("--hours-per-clip", type=float, default=1.0,
                   help="jam kerja produksi per klip untuk $/jam ROI "
                   "(default 1.0; ukur waktu sendiri)")
    p.add_argument("--platforms", default="youtube,instagram,tiktok",
                   help="platform akun yang dimiliki, dipisah koma")
    p.add_argument("--json", action="store_true",
                   help="keluarkan hasil sebagai JSON")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    owned = [p.strip() for p in args.platforms.split(",") if p.strip()]

    targets = []
    if args.demo:
        targets = [(name, PRESETS[name]) for name in ("mumford", "ella", "slash")]
    elif args.campaign:
        targets = [(args.campaign, PRESETS[args.campaign])]
    else:
        missing = [f for f in ("rate", "min_payout", "max_payout",
                               "budget_total", "budget_used")
                   if getattr(args, f) is None]
        if missing:
            print(f"ERROR: tanpa --campaign/--demo, wajib isi: "
                  f"{', '.join('--' + m.replace('_', '-') for m in missing)}",
                  file=sys.stderr)
            return 2
        targets = [("custom", {
            "label": "Campaign kustom",
            "rate": args.rate,
            "min_payout": args.min_payout,
            "max_payout": args.max_payout,
            "budget_total": args.budget_total,
            "budget_used": args.budget_used,
            "creators": args.creators,
            "days_left": args.days_left,
            "platforms_required": [],
            "cross_platform": None,
        })]

    results = []
    for _key, preset in targets:
        # Flag manual menimpa preset bila diberikan.
        days_left = (args.days_left if args.days_left is not None
                     else preset.get("days_left"))
        results.append(assess(
            label=preset["label"],
            rate=args.rate if args.rate is not None else preset["rate"],
            min_payout=(args.min_payout if args.min_payout is not None
                        else preset["min_payout"]),
            max_payout=(args.max_payout if args.max_payout is not None
                        else preset["max_payout"]),
            budget_total=(args.budget_total if args.budget_total is not None
                          else preset["budget_total"]),
            budget_used=(args.budget_used if args.budget_used is not None
                         else preset["budget_used"]),
            creators=args.creators if args.creators else preset["creators"],
            days_left=days_left,
            expected_views=args.expected_views,
            platforms_owned=owned,
            platforms_required=preset.get("platforms_required") or [],
            cross_platform=preset.get("cross_platform"),
            views_pessimistic=args.views_pesimis,
            views_realistic=args.views_realistis,
            views_optimistic=args.views_optimis,
            hours_per_clip=args.hours_per_clip,
            daily_burn_usd=preset.get("daily_burn_usd"),
            budget_days_left_est=preset.get("budget_days_left_est"),
        ))

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print("\n\n".join(render(r) for r in results))
    # Exit 1 bila ada campaign yang verdict-nya LEWATI (berguna di pipeline).
    return 1 if any(r["verdict"] == "LEWATI" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
