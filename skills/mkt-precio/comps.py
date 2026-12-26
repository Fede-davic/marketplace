#!/usr/bin/env python3
# Basado en marketplace-skill de Maverick Maltin (MIT, ver LICENSE). Adaptado a pesos, castellano y Argentina por DAVIC SYSTEMS.
"""Price an item from what the same thing actually sold for.

  python3 comps.py --sold 55 60 62 70 75 80 85 90
  python3 comps.py --sold 55 60 62 70 75 --asking 95 110 80 --item "Beats Studio3"
  python3 comps.py sales.txt --item "Beats Studio3"

sales.txt has one sale per line: the price first, then anything you like (date, site,
title), e.g. "$45.000 | 2026-12-03 | Marketplace | Logitech G305 negro".
A line containing the word "asking" is a price someone is asking, not a sale.
Lines starting with # are skipped.

Prints the price panel: what it really sells for, what to list it at, and the lowest
offer worth taking. Plain Python 3.9+, nothing to install.
"""
import argparse
import json
import math
import re
import sys
import unicodedata
from datetime import date, datetime

NUM = r"(\d{1,3}(?:[.,]\d{3})+(?!\d)|\d+)(?:[.,](\d{1,2})(?!\d))?"
MIL = r"\s?(?:mil|milo|k|lks|lu[ck]a?s?|luquitas?|millon(?:es)?|palos?)\b"
PRICE_RE = re.compile(r"\$?\s?" + NUM + "(" + MIL + ")?", re.I)


def scale(word):
    word = (word or "").strip().lower()
    return 1 if not word or word.startswith("peso") else 1000000 if word.startswith(("millon", "palo")) else 1000


def number(m, i=1):
    """45.000 · 45,000 · 45000 · 1.250.000,50 · 45 mil · 45k -> float"""
    value = float(re.sub(r"[.,]", "", m.group(i)) + "." + (m.group(i + 1) or "0"))
    return value * scale(m.group(i + 2))


def plain(text):
    """minusculas y sin tildes"""
    return "".join(c for c in unicodedata.normalize("NFD", (text or "").lower()) if unicodedata.category(c) != "Mn")

ISO = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")
WORDY = re.compile(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2}),?\s+(20\d\d)\b", re.I)


def money(text):
    m = PRICE_RE.search(text)
    return number(m) if m else None


def sale_date(text):
    m = ISO.search(text)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    m = WORDY.search(text)
    if m:
        try:
            return datetime.strptime(f"{m.group(1)[:3].title()} {m.group(2)} {m.group(3)}", "%b %d %Y").date()
        except ValueError:
            return None
    return None


def quantile(values, q):
    """Linear interpolation between closest ranks (the usual spreadsheet method)."""
    s = sorted(values)
    if len(s) == 1:
        return s[0]
    pos = (len(s) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def step(price):
    """Saltos de precio en pesos."""
    for limit, size in ((1000, 50), (10000, 500), (50000, 1000), (200000, 5000), (1000000, 10000), (5000000, 50000)):
        if price < limit:
            return size
    return 100000


def round_up(price):
    s = step(price)
    return math.ceil(price / s - 1e-9) * s


def round_near(price):
    s = step(price)
    return round(price / s) * s


def round_down(price):
    s = step(price)
    return math.floor(price / s + 1e-9) * s


def usd(x):
    text = f"{x:,.0f}" if abs(x - round(x)) < 0.005 else f"{x:,.2f}"
    return "$" + text.replace(",", "_").replace(".", ",").replace("_", ".")


def analyse(sold, asking=None, dates=None, today=None):
    today = today or date.today()
    asking = asking or []
    dropped = []
    kept = list(sold)
    if len(kept) >= 5:
        q1, q3 = quantile(kept, 0.25), quantile(kept, 0.75)
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        dropped = [p for p in kept if p < lo or p > hi]
        kept = [p for p in kept if lo <= p <= hi]
    median = quantile(kept, 0.5)
    q1, q3 = quantile(kept, 0.25), quantile(kept, 0.75)

    list_at = round_up(median * 1.10)
    lowest = min(round_near(q1), round_down(median))
    if lowest >= list_at:
        lowest = round_down(list_at * 0.85)

    n = len(kept)
    confidence = "HIGH" if n >= 8 else "MEDIUM" if n >= 4 else "LOW"
    notes = []
    known = [d for d in (dates or []) if d]
    if known:
        oldest = (today - min(known)).days
        if oldest > 90:
            notes.append(f"Some sales are {oldest} days old. Newer sales are a better guide.")
            if confidence == "HIGH" and (today - sorted(known)[len(known) // 2]).days > 90:
                confidence = "MEDIUM"
    if n < 4:
        notes.append(f"Only {n} real sale{'s' * (n != 1)}. Treat this as a rough guide and look for more.")
    if median and (q3 - q1) / median > 0.6:
        notes.append("Prices are all over the place, so the exact model or condition probably matters. "
                     "Check you're only comparing the same version.")

    nearby = None
    if asking:
        cheapest = min(asking)
        nearby = {"count": len(asking), "low": cheapest, "high": max(asking), "median": quantile(asking, 0.5)}
        if cheapest < lowest:
            notes.append(f"Someone nearby is asking {usd(cheapest)}, below what it really sells for. "
                         f"Don't chase them under {usd(lowest)}: let theirs sell first.")
        elif cheapest < list_at:
            under = sum(1 for a in asking if a < list_at)
            notes.append(f"{under} nearby {'is' if under == 1 else 'are'} asking less than {usd(list_at)} "
                         f"(from {usd(cheapest)}). If yours isn't better (condition, extras), list at "
                         f"{usd(max(round_near(cheapest), lowest))}.")

    return {"sales_used": n, "dropped": dropped, "typical": median, "middle_low": q1, "middle_high": q3,
            "list_at": list_at, "lowest": lowest, "confidence": confidence, "nearby": nearby, "notes": notes}


def panel(r, item=None, sources=None, today=None):
    checked = today or date.today()
    head = "PRICE CHECK" + (f"   {item}" if item else "")
    dropped = ""
    if r["dropped"]:
        dropped = f" ({len(r['dropped'])} left out as odd ones: " + ", ".join(usd(p) for p in sorted(r["dropped"])) + ")"
    lines = [head,
             f"Real sales     {r['sales_used']} used{dropped}" + (f"   from {sources}" if sources else "")
             + f"{',' if sources else '  '} checked {checked:%b} {checked.day}",
             f"It sells for   {usd(round(r['typical']))} typically   "
             f"(middle half: {usd(round(r['middle_low']))} to {usd(round(r['middle_high']))})",
             f"LIST IT AT     {usd(r['list_at'])}",
             f"LOWEST TO TAKE {usd(r['lowest'])}   private: never put this in the listing"]
    if r["nearby"]:
        nb = r["nearby"]
        lines.append(f"Nearby         {nb['count']} for sale near you, asking {usd(nb['low'])} to {usd(nb['high'])} "
                     f"(asking prices, not sales)")
    lines.append(f"Confidence     {r['confidence']}")
    for note in r["notes"]:
        lines.append(f"Note           {note}")
    lines.append(f"Want it gone today? List it at {usd(r['lowest'])} and say \"priced to sell\".")
    return "\n".join(lines)


def main():
    for stream in (sys.stdout, sys.stderr, sys.stdin):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Price an item from real sold prices.")
    ap.add_argument("file", nargs="?", help="one sale per line, price first (see the top of this script)")
    ap.add_argument("--sold", nargs="*", default=[], help="sold prices")
    ap.add_argument("--asking", nargs="*", default=[], help="asking prices nearby (not sales)")
    ap.add_argument("--item", help="what you're selling, for the panel")
    ap.add_argument("--sources", help="where the sales came from, e.g. 'Mercari, eBay'")
    ap.add_argument("--today", help="YYYY-MM-DD (defaults to today)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    sold = [money(s) for s in args.sold]
    asking = [money(s) for s in args.asking]
    dates = []
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                price = money(line)
                if price is None:
                    continue
                if re.search(r"\b(?:asking|publicado|piden?|disponible)\b", line, re.I):
                    asking.append(price)
                else:
                    sold.append(price)
                    dates.append(sale_date(line))
    sold = [p for p in sold if p]
    asking = [p for p in asking if p]
    if not sold:
        sys.exit("No sold prices given. Find real sales first (Marketplace with Disponibilidad > Vendidos), "
                 "then pass them with --sold or a file.")
    today = datetime.strptime(args.today, "%Y-%m-%d").date() if args.today else None
    result = analyse(sold, asking, dates, today)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(panel(result, args.item, args.sources, today))


if __name__ == "__main__":
    main()
