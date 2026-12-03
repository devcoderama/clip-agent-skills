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

# Preset angka live [teruji] 2026-12-04 (halaman publik Content Rewards).
# rate/min/max dalam USD; budget dalam USD; creators = jumlah kreator.
PRESETS = {
    "mumford": {
        "label": "Mumford & Sons / Chris Stapleton",
        "rate": 2.0,
        "min_payout": 3.0,
        "max_payout": 600.0,
        "budget_total": 12431.0,
        "budget_used": 2782.0,
        "creators": 58,
        "days_left": None,  # [perlu-verifikasi] — tidak tercantum di halaman
        "platforms_required": ["youtube", "instagram", "tiktok"],
        "cross_platform": True,
    },
    "ella": {
        "label": "Ella Langley x Kameron Marlowe",
        "rate": 3.0,
        "min_payout": 4.5,
        "max_payout": 400.0,
        "budget_total": 4144.0,
        "budget_used": 1666.0,
        "creators": 30,
        "days_left": None,  # [perlu-verifikasi]
        "platforms_required": ["youtube", "instagram", "tiktok"],
        "cross_platform": False,  # 1 klip = 1 platform saja
    },
    "slash": {
        "label": "Slash",
        "rate": 3.0,
        "min_payout": 6.0,
        "max_payout": 200.0,
        "budget_total": 1825.0,
        "budget_used": 1060.0,
        "creators": 5,
        "days_left": None,  # [perlu-verifikasi]
        "platforms_required": ["youtube", "instagram", "tiktok"],
        "cross_platform": None,  # [perlu-verifikasi] — brief terkunci
    },
}


def views_for_payout(payout_usd: float, rate_per_1k: float) -> float:
    """Views yang dibutuhkan untuk mencapai payout tertentu."""
    return payout_usd / rate_per_1k * 1000.0


def estimate_payout(views: float, rate: float, min_payout: float,
                    max_payout: float) -> float:
    """Estimasi laba kasar per klip pada jumlah views tertentu.

    NOL bila views di bawah ambang min payout; dibatasi max payout.
    """
    min_views = views_for_payout(min_payout, rate)
    if views < min_views:
        return 0.0
    return min(views / 1000.0 * rate, max_payout)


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
           cross_platform) -> dict:
    """Nilai satu campaign; kembalikan dict hasil (siap JSON/print)."""
    min_views = views_for_payout(min_payout, rate)
    max_views = views_for_payout(max_payout, rate)
    payout = estimate_payout(expected_views, rate, min_payout, max_payout)
    risk = budget_risk(budget_total, budget_used, max_payout, creators)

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
    if not reasons:
        reasons.append("angka memenuhi ambang; risiko budget RENDAH")

    return {
        "campaign": label,
        "rate_per_1k_usd": rate,
        "min_views": round(min_views),
        "max_views": round(max_views),
        "expected_views": expected_views,
        "estimated_payout_usd": round(payout, 2),
        "budget_total_usd": budget_total,
        "budget_used_usd": budget_used,
        "budget_remaining_usd": risk["remaining_usd"],
        "budget_left_pct": risk["pct_left"],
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
        f"  Rate: ${result['rate_per_1k_usd']}/1K views",
        f"  Ambang views: min {result['min_views']:,} views "
        f"(mulai dibayar) | max {result['max_views']:,} views (cap payout)",
        f"  Ekspektasi views: {result['expected_views']:,.0f} -> "
        f"estimasi laba kasar: ${result['estimated_payout_usd']:.2f}/klip",
        f"  Budget: ${result['budget_used_usd']:,.0f} terpakai dari "
        f"${result['budget_total_usd']:,.0f} "
        f"(sisa ${result['budget_remaining_usd']:,.0f}, "
        f"{result['budget_left_pct']}%)",
        f"  Kreator: {result['creators']} | "
        f"Risiko budget habis: {result['budget_risk']} "
        f"({result['budget_risk_note']})",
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
        ))

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print("\n\n".join(render(r) for r in results))
    # Exit 1 bila ada campaign yang verdict-nya LEWATI (berguna di pipeline).
    return 1 if any(r["verdict"] == "LEWATI" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
