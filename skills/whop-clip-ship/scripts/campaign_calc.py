#!/usr/bin/env python3
"""The Clip Ship (Whop) campaign viability calculator.

Assesses whether a campaign is worth doing from its public numbers:
rate per 1.000 views, min/max payout per clip, remaining budget, creator
count, time left, and owned account platforms.

Usage:
    python3 campaign_calc.py --campaign ella --expected-views 5000
    python3 campaign_calc.py --demo            # all three preset campaigns
    python3 campaign_calc.py --name Ella --rate 3 --min-payout 4.50 \\
        --max-payout 400 --budget-total 4144 --budget-used 1673 \\
        --creators 31 --expected-views 5000 \\
        --budget-verified-at 2026-12-12T20:56:26+07:00 \\
        --slots-verified-at 2026-12-12T20:56:26+07:00 \\
        --rules-verified-at 2026-12-12T20:56:26+07:00

Fact TTLs: campaign budget/slots 24 hours, campaign rules 7 days.
Expired facts are refused with exit code 3; the message names the
campaign, fact, verified timestamp, age, and TTL. Built-in presets
verified 2026-12-04 are stale until rechecked live.

Rules:
- View thresholds are computed from rate and min/max payout (not guessed).
- Rough profit estimate = payout per clip at the assumed view count,
  capped at max payout, and ZERO if views are below the min-payout
  threshold. This is a rough estimate, NOT an earnings promise — real
  views cannot be predicted; no technique guarantees FYP/viral.
- Budget-exhaustion risk is judged from remaining budget vs maximum
  payout per clip and the number of creators competing for the same budget.
- ROI (v2.1.0): payout is shown as a RANGE of three scenarios
  (pesimis / realistis / optimis), NOT a single number — each scenario
  uses its own view assumption, minus the 10% platform fee, then divided
  by work hours per clip into net $/hour. Default view assumptions
  (1.000 / 5.000 / 20.000) MUST be replaced with own-channel data
  (24-hour median views from submission-tracker.csv) before deciding;
  default 1 hour/clip is also an assumption — measure your own production
  time and fill in --hours-per-clip.
- 10% platform fee: Content Rewards deducts 10% from payout (net
  $1,80/1K at $2 rate; $2,70/1K at $3 rate) — reported by
  ClippingAlpha (mirror of the public Content Rewards page) + dev.to,
  crawl 3 Dec 2026.

Fact labels:
- Mumford/Ella/Slash preset numbers below [teruji] from the public
  Content Rewards page, verified 2026-12-04 (without login).
- Each campaign deadline [perlu-verifikasi] — not listed on the public
  page; treated as "until budget runs out" until there is other evidence.

Stdlib only — no dependencies.
"""

import argparse
import json
import re
import sys
from datetime import date, datetime, time, timedelta, timezone

BUDGET_TTL = timedelta(hours=24)
SLOTS_TTL = timedelta(hours=24)
RULES_TTL = timedelta(days=7)

# Live preset numbers [teruji] 2026-12-04 (public Content Rewards page,
# rechecked 4 Dec 2026 02:39 WIB — direct crawl of campaign pages):
# - Mumford: used $2.782 -> $2.785, remaining $9.649 -> $9.646, 58 creators.
# - Ella: used $1.666 -> $1.673, remaining $2.478 -> $2.471, 30 -> 31 creators.
# - Slash: remaining $765 [perlu-verifikasi] (Slash Content Rewards page
#   URL not in repo); ClippingAlpha 3 Dec: budget estimated to run out
#   in ~2-3 days.
# rate/min/max in USD; budget in USD; creators = creator count.
# daily_burn_usd / budget_days_left_est: burn-rate ESTIMATES from
# ClippingAlpha (mirror of Content Rewards page), crawl 3 Dec 2026 —
# projection, NOT a deadline.
PLATFORM_FEE_PCT = 0.10  # Content Rewards platform fee (see docstring)
PRESETS = {
    "mumford": {
        "label": "Mumford & Sons / Chris Stapleton",
        "rate": 2.0,
        "min_payout": 3.0,
        "max_payout": 600.0,
        "budget_total": 12431.0,
        "budget_used": 2785.0,
        "creators": 58,
        "days_left": None,  # [perlu-verifikasi] — not listed on the page
        "platforms_required": ["youtube", "instagram", "tiktok"],
        "cross_platform": True,
        "daily_burn_usd": 58.0,
        "budget_days_left_est": 52,
        "fact_status": "stale",
        "last_verified": "2026-12-04",
        "budget_verified_at": "2026-12-04",
        "slots_verified_at": "2026-12-04",
        "rules_verified_at": "2026-12-04",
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
        "cross_platform": False,  # 1 clip = 1 platform only
        "daily_burn_usd": 46.0,
        "budget_days_left_est": 38,
        "fact_status": "stale",
        "last_verified": "2026-12-04",
        "budget_verified_at": "2026-12-04",
        "slots_verified_at": "2026-12-04",
        "rules_verified_at": "2026-12-04",
    },
    "slash": {
        "label": "Slash",
        "rate": 3.0,
        "min_payout": 6.0,
        "max_payout": 200.0,
        "budget_total": 1825.0,
        "budget_used": 1060.0,  # [perlu-verifikasi] — cannot be rechecked
        "creators": 5,  # [perlu-verifikasi]
        "days_left": None,  # [perlu-verifikasi]
        "platforms_required": ["youtube", "instagram", "tiktok"],
        "cross_platform": None,  # [perlu-verifikasi] — brief locked
        "daily_burn_usd": None,  # [perlu-verifikasi]
        "budget_days_left_est": 2.5,  # ClippingAlpha estimate ~2-3 days
        "fact_status": "stale",
        "last_verified": "2026-12-04",
        "budget_verified_at": "2026-12-04",
        "slots_verified_at": "2026-12-04",
        "rules_verified_at": "2026-12-04",
    },
}


def parse_fact_time(value: str) -> datetime:
    """Parse YYYY-MM-DD or ISO datetime; date-only means start of day UTC."""
    value = str(value).strip().replace(" ", "T")
    if len(value) == 10:
        return datetime.combine(date.fromisoformat(value), time.min,
                                tzinfo=timezone.utc)
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    m = re.search(r"([+-]\d{2})(\d{2})$", value)
    if m:
        value = value[:-5] + m.group(1) + ":" + m.group(2)
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _age_label(age: timedelta) -> str:
    return f"{age.days}d {age.seconds // 3600}h"


def stale_facts(campaign: str, data: dict,
                now: datetime | None = None) -> list[str]:
    """Expired budget/slots/rules facts for one campaign.

    Missing explicit timestamps fall back to `last_verified`; missing
    both is itself stale because freshness cannot be proven.
    """
    now = now or datetime.now(timezone.utc)
    checks = (
        ("budget", "budget_verified_at", BUDGET_TTL, "24h"),
        ("slots", "slots_verified_at", SLOTS_TTL, "24h"),
        ("rules", "rules_verified_at", RULES_TTL, "7d"),
    )
    expired = []
    for fact, field, ttl, ttl_label in checks:
        raw = data.get(field) or data.get("last_verified")
        if not raw:
            expired.append(
                f"STALE: campaign={campaign} fact={fact} "
                f"verified_at=missing age=unknown TTL={ttl_label} "
                "— re-check live before use")
            continue
        age = now - parse_fact_time(raw)
        if age > ttl:
            expired.append(
                f"STALE: campaign={campaign} fact={fact} "
                f"verified_at={raw} age={_age_label(age)} "
                f"TTL={ttl_label} — re-check live before use")
    return expired


def views_for_payout(payout_usd: float, rate_per_1k: float) -> float:
    """Views needed to reach a given payout."""
    return payout_usd / rate_per_1k * 1000.0


def estimate_payout(views: float, rate: float, min_payout: float,
                    max_payout: float) -> float:
    """Rough profit estimate per clip at a given view count.

    ZERO if views below the min-payout threshold; capped at max payout.
    GROSS (before 10% platform fee) — for net figures use roi_range.
    """
    min_views = views_for_payout(min_payout, rate)
    if views < min_views:
        return 0.0
    return min(views / 1000.0 * rate, max_payout)


def roi_range(rate: float, min_payout: float, max_payout: float,
              views_pessimistic: float, views_realistic: float,
              views_optimistic: float, hours_per_clip: float = 1.0,
              fee_pct: float = PLATFORM_FEE_PCT) -> dict:
    """ROI score: three-scenario payout range vs production time.

    Each scenario: GROSS payout (estimate_payout) -> NET payout after
    platform fee -> net $/hour (net / work hours per clip).
    Return a JSON/print-ready dict. NOT a prediction — scenarios are only
    as good as their view assumptions; replace defaults with own-channel
    median views (see module docstring).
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
        "note": ("Range is NOT a prediction — real views cannot be "
                 "predicted. Default view assumptions (1.000/5.000/20.000) "
                 "must be replaced with own-channel median views."),
    }


def budget_risk(budget_total: float, budget_used: float,
                max_payout: float, creators: int) -> dict:
    """Risk of budget running out before the clip can earn."""
    remaining = budget_total - budget_used
    pct_left = (remaining / budget_total * 100.0) if budget_total else 0.0
    # How many more max-payout clips the remaining budget can still pay.
    max_clips_left = int(remaining // max_payout) if max_payout else 0
    if pct_left <= 0 or remaining < max_payout:
        level = "TINGGI"
        note = "remaining budget is not enough for one more max-payout clip"
    elif pct_left < 25:
        level = "SEDANG"
        note = "remaining budget < 25% of total"
    elif max_clips_left < 5:
        level = "SEDANG"
        note = (f"only {max_clips_left} more max-payout clips can be "
                "paid from the remaining budget")
    else:
        level = "RENDAH"
        note = "remaining budget is still large relative to max payout"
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
    """Assess one campaign; return result dict (JSON/print-ready)."""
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
            f"expected views ({expected_views:.0f}) below min-payout "
            f"threshold ({min_views:.0f} views) — estimated payout $0")
    if risk["level"] == "TINGGI":
        verdict = "LEWATI"
        reasons.append(f"budget-exhaustion risk TINGGI: {risk['note']}")
    if missing_platforms:
        verdict = "LEWATI" if verdict == "KERJAKAN" else verdict
        reasons.append(
            "account platforms not owned/connected: "
            + ", ".join(missing_platforms))
    if risk["level"] == "SEDANG" and verdict == "KERJAKAN":
        verdict = "KERJAKAN DENGAN HATI-HATI"
        reasons.append(f"budget-exhaustion risk SEDANG: {risk['note']}")
    if days_left is not None and days_left <= 0:
        verdict = "LEWATI"
        reasons.append("deadline has passed")
    if days_left is None:
        reasons.append(
            "deadline [perlu-verifikasi] — assumed 'until budget runs "
            "out'; recheck the campaign page before submitting")
    if cross_platform is False:
        reasons.append(
            "1 clip = 1 platform only — one moment must not be used "
            "across platforms; need a different moment per platform")
    if budget_days_left_est is not None and budget_days_left_est <= 7:
        reasons.append(
            f"remaining budget estimated to run out in ~{budget_days_left_est:g} days "
            "(ClippingAlpha burn-rate estimate, NOT a deadline) — "
            "do it only if the clip is ready to submit")
    if not reasons:
        reasons.append("numbers meet thresholds; budget risk RENDAH")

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
    """Render the result as human-readable text."""
    lines = [
        f"Campaign: {result['campaign']}",
        f"  Rate: ${result['rate_per_1k_usd']}/1K views "
        f"(net after 10% fee: ${result.get('net_rate_per_1k_usd')}/1K)",
        f"  View thresholds: min {result['min_views']:,} views "
        f"(starts paying) | max {result['max_views']:,} views (payout cap)",
        f"  Expected views: {result['expected_views']:,.0f} -> "
        f"rough profit estimate: ${result['estimated_payout_usd']:.2f}/clip",
    ]
    roi = result.get("roi")
    if roi:
        lines.append(
            f"  ROI per clip ({roi['hours_per_clip']:g} work hours/clip; "
            f"net after {roi['fee_pct']:.0%} fee):")
        for name in ("pesimis", "realistis", "optimis"):
            s = roi["scenarios"][name]
            per_hour = (f"${s['net_usd_per_hour']:.2f}/hour"
                        if s["net_usd_per_hour"] is not None else "-")
            lines.append(
                f"    {name:<9} {s['views']:>10,.0f} views -> "
                f"${s['payout_gross_usd']:.2f} gross / "
                f"${s['payout_net_usd']:.2f} net ({per_hour})")
        lines.append("    (Range is NOT a prediction — replace view assumptions "
                     "with own-channel median.)")
    lines += [
        f"  Budget: ${result['budget_used_usd']:,.0f} used of "
        f"${result['budget_total_usd']:,.0f} "
        f"(remaining ${result['budget_remaining_usd']:,.0f}, "
        f"{result['budget_left_pct']}%)",
        f"  Creators: {result['creators']} | "
        f"Budget-exhaustion risk: {result['budget_risk']} "
        f"({result['budget_risk_note']})",
    ]
    if result.get("daily_burn_usd") or result.get("budget_days_left_est"):
        burn = (f"~${result['daily_burn_usd']:,.0f}/day"
                if result.get("daily_burn_usd") else "burn rate [perlu-verifikasi]")
        days = (f"~{result['budget_days_left_est']:g} days"
                if result.get("budget_days_left_est") else "[perlu-verifikasi]")
        lines.append(
            f"  Budget burn rate (ClippingAlpha estimate 3 Dec): {burn} "
            f"-> remaining budget {days} (projection, NOT a deadline)")
    lines += [
        f"  Deadline: {result['days_left'] if result['days_left'] is not None else '[perlu-verifikasi]'}",
        f"  Platforms not owned: "
        f"{', '.join(result['missing_platforms']) or 'none'}",
        f"  REKOMENDASI: {result['verdict']}",
    ]
    for r in result["reasons"]:
        lines.append(f"    - {r}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="The Clip Ship (Whop) campaign viability calculator.")
    p.add_argument("--campaign", choices=sorted(PRESETS) + ["custom"],
                   help="use preset (mumford/ella/slash) or custom live numbers")
    p.add_argument("--name", help="campaign name for custom mode")
    p.add_argument("--demo", action="store_true",
                   help="assess all three preset campaigns at once")
    p.add_argument("--rate", type=float, help="USD per 1.000 views")
    p.add_argument("--min-payout", type=float, help="min payout USD/clip")
    p.add_argument("--max-payout", type=float, help="max payout USD/clip")
    p.add_argument("--budget-total", type=float, help="total budget USD")
    p.add_argument("--budget-used", type=float, help="budget used USD")
    p.add_argument("--budget-remaining", type=float,
                   help="remaining budget USD (with total or used)")
    p.add_argument("--budget-verified-at",
                   help="ISO timestamp budget was checked live (TTL 24h)")
    p.add_argument("--slots-verified-at",
                   help="ISO timestamp slots/creators were checked live (TTL 24h)")
    p.add_argument("--rules-verified-at",
                   help="ISO timestamp campaign rules were checked live (TTL 7d)")
    p.add_argument("--now", help="override current ISO time (tests)")
    p.add_argument("--creators", type=int, default=0,
                   help="creator count in campaign")
    p.add_argument("--days-left", type=int, default=None,
                   help="days left until deadline (optional)")
    p.add_argument("--expected-views", type=float, default=5000,
                   help="assumed views per clip (default 5000; this is an ASSUMPTION, "
                   "not a prediction)")
    p.add_argument("--views-pesimis", type=float, default=1000,
                   help="ROI pesimis scenario view assumption (default 1000; "
                   "replace with own-channel lower percentile)")
    p.add_argument("--views-realistis", type=float, default=None,
                   help="ROI realistis scenario view assumption (default: "
                   "follows --expected-views; replace with channel median)")
    p.add_argument("--views-optimis", type=float, default=20000,
                   help="ROI optimis scenario view assumption (default 20000)")
    p.add_argument("--hours-per-clip", type=float, default=1.0,
                   help="production work hours per clip for ROI $/hour "
                   "(default 1.0; measure your own time)")
    p.add_argument("--platforms", default="youtube,instagram,tiktok",
                   help="owned account platforms, comma-separated")
    p.add_argument("--json", action="store_true",
                   help="output result as JSON")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    owned = [p.strip() for p in args.platforms.split(",") if p.strip()]

    now = parse_fact_time(args.now) if args.now else datetime.now(timezone.utc)
    targets = []
    if args.demo:
        targets = [(name, dict(PRESETS[name]))
                   for name in ("mumford", "ella", "slash")]
    elif args.campaign and args.campaign != "custom":
        targets = [(args.campaign, dict(PRESETS[args.campaign]))]
    else:
        missing = [f for f in ("rate", "min_payout", "max_payout",
                               "budget_verified_at", "slots_verified_at",
                               "rules_verified_at")
                   if getattr(args, f) is None]
        budget_values = [args.budget_total, args.budget_used,
                         args.budget_remaining]
        if sum(v is not None for v in budget_values) < 2:
            missing.append("budget_total/budget_used/budget_remaining (pick two)")
        if missing:
            print("ERROR: custom mode required: "
                  f"{', '.join('--' + m.replace('_', '-') for m in missing)}",
                  file=sys.stderr)
            return 2
        budget_total = args.budget_total
        budget_used = args.budget_used
        if budget_total is None:
            budget_total = budget_used + args.budget_remaining
        if budget_used is None:
            budget_used = budget_total - args.budget_remaining
        targets = [("custom", {
            "label": args.name or "Custom campaign",
            "rate": args.rate,
            "min_payout": args.min_payout,
            "max_payout": args.max_payout,
            "budget_total": budget_total,
            "budget_used": budget_used,
            "creators": args.creators,
            "days_left": args.days_left,
            "platforms_required": [],
            "cross_platform": None,
            "budget_verified_at": args.budget_verified_at,
            "slots_verified_at": args.slots_verified_at,
            "rules_verified_at": args.rules_verified_at,
        })]

    # Fresh live-check timestamps may override a stale preset. Without
    # them, expired preset facts are refused before any ROI is printed.
    expired = []
    for key, preset in targets:
        for field in ("budget_verified_at", "slots_verified_at",
                      "rules_verified_at"):
            value = getattr(args, field)
            if value is not None:
                preset[field] = value
        expired.extend(stale_facts(preset["label"], preset, now=now))
    if expired:
        for line in expired:
            print(line, file=sys.stderr)
        print("REFUSED: stale campaign facts; re-check live and pass "
              "fresh --budget-verified-at/--slots-verified-at/"
              "--rules-verified-at.", file=sys.stderr)
        return 3

    results = []
    for _key, preset in targets:
        # Manual flags override the preset when given.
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
    # Exit 1 if any campaign verdict is LEWATI (useful in pipelines).
    return 1 if any(r["verdict"] == "LEWATI" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
