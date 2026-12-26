#!/usr/bin/env python3
# Basado en marketplace-skill de Maverick Maltin (MIT, ver LICENSE). Adaptado a pesos, castellano y Argentina por DAVIC SYSTEMS.
"""Plan when to post a Marketplace listing, and what to do if it sits.

  python3 when.py --item "Beats Studio3"
  python3 when.py --item "oak dresser" --price 400 --lowest 320 --ics dresser.ics
  python3 when.py --item "kids bike" --free "weekdays 18-21, sat 9-13" --tz America/Chicago

Facebook doesn't publish when Marketplace buyers browse, so this starts from when people
have free time to browse and come get things (evenings, weekend mornings, a day before the
weekend for big items), skips holidays, and checks the item's season. Once your own buyers'
message times are logged (~/.claude/marketplace/buyer-times.csv, written by the
negotiator), it plans from those instead.

--ics writes calendar reminders you can double-click to add. Plain Python 3.9+.
"""
import argparse
import csv
import math
import os
import re
import sys
import unicodedata
import uuid
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9
    ZoneInfo = None

DAYS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
BIG = ["sillon", "sofa", "mesa", "cama", "colchon", "sommier", "heladera", "freezer", "lavarropas", "secarropas",
       "lavavajillas", "cocina", "horno", "cinta de correr", "bicicleta fija", "piano", "parrilla", "placard", "ropero",
       "biblioteca", "escritorio", "cuna", "modular", "rack", "cajonera", "comoda", "aparador", "alacena", "vajillero",
       "respaldo", "cucheta", "banco", "alfombra", "pileta", "cortadora de cesped", "aire acondicionado", "silla"]
SEASONS = [
    (["arbol de navidad", "navidad", "navideno", "pesebre"], [11, 12], [1, 2, 3, 4, 5, 6, 7, 8], "lo de Navidad se vende en noviembre y hasta mediados de diciembre"),
    (["estufa", "calefactor", "caloventor", "campera", "nieve", "snowboard", "frazada", "acolchado", "radiador"],
     [4, 5, 6, 7], [10, 11, 12, 1, 2], "lo de invierno se vende de abril a julio"),
    (["aire acondicionado", "ventilador", "pileta", "piscina", "heladerita", "conservadora"],
     [11, 12, 1, 2], [4, 5, 6, 7, 8], "lo de verano se vende de noviembre a febrero"),
    (["bici", "bicicleta", "parrilla", "jardin", "cortadora", "kayak", "carpa", "camping", "monopatin", "patio"],
     [9, 10, 11, 12], [5, 6, 7], "lo de aire libre se vende en primavera y al empezar el verano"),
    (["mochila", "calculadora", "notebook", "escritorio", "cartuchera", "guardapolvo", "silla de oficina"],
     [2, 3], [], "lo de estudio se vende en febrero y marzo"),
    (["juguete", "lego", "playstation", "ps5", "ps4", "xbox", "nintendo", "switch", "auriculares", "mouse", "teclado",
      "airpods", "ipad", "tablet", "juego", "camara", "reloj", "parlante"],
     [8, 12], [], "lo que se regala se vende en agosto (Día del Niño) y en diciembre"),
]


def local_zone(name=None):
    if name and ZoneInfo:
        return ZoneInfo(name)
    real = os.path.realpath("/etc/localtime")
    if "zoneinfo/" in real and ZoneInfo:
        try:
            return ZoneInfo(real.split("zoneinfo/", 1)[1])
        except Exception:
            pass
    return datetime.now().astimezone().tzinfo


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


def zone_name(tz):
    return getattr(tz, "key", None) or datetime.now(tz).strftime("%Z")


def holidays_for(year, us=True):
    def nth(month, weekday, n):
        d = date(year, month, 1)
        d += timedelta(days=(weekday - d.weekday()) % 7)
        return d + timedelta(weeks=n - 1)

    def last(month, weekday):
        d = date(year, month + 1, 1) - timedelta(days=1)
        return d - timedelta(days=(d.weekday() - weekday) % 7)

    days = {date(year, 1, 1): "New Year's Day", date(year, 12, 24): "Christmas Eve",
            date(year, 12, 25): "Christmas", date(year, 12, 31): "New Year's Eve"}
    if us:
        days.update({last(5, 0): "Memorial Day", date(year, 7, 4): "the Fourth of July",
                     nth(9, 0, 1): "Labor Day", nth(11, 3, 4): "Thanksgiving"})
    return days


def money(text):
    m = PRICE_RE.search(str(text))
    if not m:
        raise argparse.ArgumentTypeError("precio ilegible")
    return number(m)


def usd(x):
    text = f"{x:,.0f}" if abs(x - round(x)) < 0.005 else f"{x:,.2f}"
    return "$" + text.replace(",", "_").replace(".", ",").replace("_", ".")


def has(text, words):
    text = plain(text)
    return any(re.search(r"\b" + re.escape(w) + r"s?\b", text) for w in words)


DAY_WORDS = {"mon": 0, "monday": 0, "mondays": 0, "tue": 1, "tues": 1, "tuesday": 1, "tuesdays": 1,
             "wed": 2, "weds": 2, "wednesday": 2, "wednesdays": 2, "thu": 3, "thur": 3, "thurs": 3,
             "thursday": 3, "thursdays": 3, "fri": 4, "friday": 4, "fridays": 4, "sat": 5, "saturday": 5,
             "saturdays": 5, "sun": 6, "sunday": 6, "sundays": 6}
RANGE_RE = re.compile(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.|a|p)?\s*(?:-|–|—|to|until|till)\s*"
                      r"(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.m\.|p\.m\.|a|p)?", re.I)
AFTER_RE = re.compile(r"after\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm|a|p)?", re.I)
PART_OF_DAY = {"anytime": (540, 1260), "any time": (540, 1260), "all day": (540, 1260), "mornings": (540, 720), "morning": (540, 720), "afternoons": (720, 1020),
               "afternoon": (720, 1020), "evenings": (1080, 1260), "evening": (1080, 1260),
               "nights": (1080, 1260), "night": (1080, 1260), "lunch": (720, 780)}


def days_in(text):
    text = text.lower()
    out = []
    if re.search(r"\bweekdays?\b|\bweek ?nights?\b", text):
        out += [0, 1, 2, 3, 4]
    if re.search(r"\bweekends?\b", text):
        out += [5, 6]
    if re.search(r"\b(every ?day|daily|any ?day|all week)\b", text):
        out += list(range(7))
    for a, b in re.findall(r"\b([a-z]{3,9})\s*(?:-|–|to|through|thru)\s*([a-z]{3,9})\b", text):
        if a in DAY_WORDS and b in DAY_WORDS:
            i, j = DAY_WORDS[a], DAY_WORDS[b]
            out += list(range(i, j + 1)) if i <= j else list(range(i, 7)) + list(range(0, j + 1))
    for word in re.findall(r"[a-z]+", text):
        if word in DAY_WORDS:
            out.append(DAY_WORDS[word])
    seen = []
    for d in out:
        if d not in seen:
            seen.append(d)
    return seen


def to_min(h, mi, ap):
    h, mi = int(h), int(mi or 0)
    if ap:
        ap = ap.lower()[0]
        if ap == "p" and h < 12:
            h += 12
        if ap == "a" and h == 12:
            h = 0
    return h * 60 + mi


def range_minutes(m):
    h1, m1, ap1, h2, m2, ap2 = m.groups()
    if ap2 and not ap1:
        a_try = to_min(h1, m1, ap2)
        b = to_min(h2, m2, ap2)
        a = a_try if a_try < b else to_min(h1, m1, None)
    else:
        a, b = to_min(h1, m1, ap1), to_min(h2, m2, ap2)
    if not ap1 and not ap2 and int(h1) <= 12 and int(h2) <= 12:
        if b <= a:
            b += 720
        elif int(h1) <= 7:
            a, b = a + 720, b + 720
    if b <= a:
        b = min(a + 180, 1440)
    return a, min(b, 1440)


ES_DAYS = {"lunes": "monday", "martes": "tuesday", "miercoles": "wednesday", "jueves": "thursday", "viernes": "friday",
           "sabados?": "saturday", "domingos?": "sunday", "lun": "monday", "mie": "wednesday", "jue": "thursday",
           "vie": "friday", "sab": "saturday", "dom": "sunday"}


def to_english(spec):
    """'lunes a viernes de 18 a 21, sábados de 9 a 13' -> lo que entiende parse_free."""
    s = "".join(c for c in unicodedata.normalize("NFD", (spec or "").lower()) if unicodedata.category(c) != "Mn")
    s = re.sub(r"(\d{1,2}(?::\d{2})?)\s*(?:hs?|horas)?\.?\s*de la (?:tarde|noche)\b", r"\1pm", s)
    s = re.sub(r"(\d{1,2}(?::\d{2})?)\s*(?:hs?|horas)?\.?\s*de la manana\b", r"\1am", s)
    s = re.sub(r"\bentre las (\d{1,2}(?::\d{2})?)\s*(?:hs?)?\s*y las (\d)", r"\1-\2", s)
    s = re.sub(r"\b(?:hasta|antes de) las (\d)", r"9-\1", s) if not re.search(r"\d\s*(?:hs?)?\s*hasta", s) else s
    s = re.sub(r"\btodo el dia\b|\b(?:a )?cualquier hora\b", "all day", s)
    s = re.sub(r"\bdias? (?:de semana|habiles)\b|\bentre semana\b|\ben la semana\b", "weekdays", s)
    s = re.sub(r"\b(?:los )?fin(?:es)? de semana\b|\bfindes?\b", "weekends", s)
    s = re.sub(r"\btodos los dias\b|\bcualquier dia\b", "every day", s)
    s = re.sub(r"\b(?:a|por) la manana\b|\bde manana\b|\bmananas?\b", "morning", s)
    s = re.sub(r"\b(?:a|por) la tarde\b|\bde tarde\b|\btardes?\b", "afternoon", s)
    s = re.sub(r"\b(?:a|por) la noche\b|\bde noche\b|\bnoches?\b", "evening", s)
    s = re.sub(r"\bmediodias?\b", "lunch", s)
    for es, en in ES_DAYS.items():
        s = re.sub(r"\b" + es + r"\b", en, s)
    s = re.sub(r"\b(?:despues|a partir|desde) de las\b|\b(?:desde|despues de) las\b", "after", s)
    s = re.sub(r"(\d)\s*(?:hs?|horas)\b\.?", r"\1", s)
    s = re.sub(r"(\d)\s*(?:a|hasta)\s*(?:las\s*)?(\d)", r"\1-\2", s)
    s = re.sub(r"([a-z]{6,9})\s+a\s+([a-z]{6,9})", r"\1 to \2", s)
    return re.sub(r"\s+y\s+", " and ", s)


def parse_free(spec):
    """'weekdays 18-21, sat 9-13' or 'weekday evenings, Sat 9am-1pm' -> {weekday: [(start_hour, end_hour)]}"""
    out = {}
    if not spec:
        return out
    carry, last = [], []
    for part in re.split(r"[;,\n]|\band\b|\bor\b|\bplus\b", to_english(spec)):
        part = part.strip().lower()
        if not part:
            continue
        m = RANGE_RE.search(part)
        after = AFTER_RE.search(part)
        window = None
        if m:
            window, cut = range_minutes(m), m.start()
        elif after:
            start = to_min(after.group(1), after.group(2), after.group(3) or ("p" if int(after.group(1)) <= 9 else None))
            window, cut = (start, min(start + 180, 1440)), after.start()
        else:
            cut = len(part)
            for word, rng in PART_OF_DAY.items():
                if re.search(r"\b" + word + r"\b", part):
                    window = rng
                    break
        end = m.end() if m else after.end() if after else cut
        days = (days_in(part[:cut]) or days_in(part[end:])) if (m or after) else days_in(part)
        if window is None:
            carry += days
            continue
        days, carry = carry + days, []
        days = days or last or list(range(7))
        last = days
        for d in days:
            hours = (window[0] // 60, min(24, -(-window[1] // 60)))
            if hours not in out.setdefault(d, []):
                out[d].append(hours)
    return out


def own_pattern(path):
    home = os.environ.get("MARKETPLACE_HOME") or "~/.claude/marketplace"
    path = os.path.expanduser(path or os.path.join(home, "buyer-times.csv"))
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) < 15:
        return {"count": len(rows)}
    blocks = Counter()
    for r in rows:
        try:
            hour = int(r["hour"])
            day = DAYS.index(r["weekday"][:3].lower())
        except (KeyError, ValueError):
            continue
        blocks[(day, hour // 3 * 3)] += 1
    return {"count": len(rows), "top": blocks.most_common(3)}


def candidates(start, tz, big, holidays, free, mine):
    """Score posting times over the next 8 days."""
    out = []
    now = datetime.now(tz) if start == datetime.now(tz).date() else None
    for offset in range(8):
        day = start + timedelta(days=offset)
        if day in holidays:
            continue
        wd = day.weekday()
        if mine and mine.get("top"):
            slots = [(time(h, 0), 10 * n, f"your buyers write most on {DAYS[d]} {h % 12 or 12}"
                      f"{'am' if h < 12 else 'pm'} to {(h + 3) % 12 or 12}{'am' if h + 3 < 12 or h + 3 == 24 else 'pm'}")
                     for (d, h), n in mine["top"] if d == wd]
        else:
            slots = []
            if wd < 5:
                score = 3 + (2 if wd in (3, 4) else 0) + (2 if big and wd in (3, 4) else 0) - (1 if big and wd in (0, 1) else 0)
                why = ("buyers browse after work, and it's fresh for the weekend" if wd in (3, 4)
                       else "buyers browse after work")
                if big and wd in (3, 4):
                    why = "buyers browse after work, and big things get picked up on the weekend"
                slots.append((time(18, 30), score, why))
            else:
                score = 3 if wd == 5 else 2
                slots.append((time(9, 0), score, "a weekend morning, when people have time to come get it"))
        for t, score, why in slots:
            when = datetime.combine(day, t, tzinfo=tz)
            if now and when < now + timedelta(minutes=20):
                continue
            if free:
                windows = free.get(wd, [])
                if not any(a <= t.hour < b and t.hour + 1 <= b for a, b in windows):
                    continue
            out.append((score, when, why))
    out.sort(key=lambda x: (-x[0], x[1]))
    return out


def shift_off_holiday(d, holidays):
    while d in holidays:
        d += timedelta(days=1)
    return d


def step(price):
    """Saltos de precio en pesos."""
    for limit, size in ((1000, 50), (10000, 500), (50000, 1000), (200000, 5000), (1000000, 10000), (5000000, 50000)):
        if price < limit:
            return size
    return 100000


def round_down(price):
    s = step(price)
    return math.floor(price / s + 1e-9) * s


def fmt(dt):
    return f"{DAYS[dt.weekday()]} {dt.day}/{dt.month}, {dt:%H:%M} h"


def ics_event(start, title, note, tz, minutes=30):
    utc = start.astimezone(timezone.utc) if start.tzinfo else start
    end = utc + timedelta(minutes=minutes)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    esc = lambda s: s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")
    return "\r\n".join([
        "BEGIN:VEVENT", f"UID:{uuid.uuid4()}@marketplace-skill", f"DTSTAMP:{stamp}",
        f"DTSTART:{utc.strftime('%Y%m%dT%H%M%SZ')}", f"DTEND:{end.strftime('%Y%m%dT%H%M%SZ')}",
        f"SUMMARY:{esc(title)}", f"DESCRIPTION:{esc(note)}",
        "BEGIN:VALARM", "TRIGGER:-PT10M", "ACTION:DISPLAY", f"DESCRIPTION:{esc(title)}", "END:VALARM",
        "END:VEVENT"])


def main():
    for stream in (sys.stdout, sys.stderr, sys.stdin):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Plan when to post a Marketplace listing.")
    ap.add_argument("--item", required=True, help="what you're selling")
    ap.add_argument("--kind", choices=["big", "small"], help="big = needs a truck, small = fits in a car")
    ap.add_argument("--price", type=money, help="the list price")
    ap.add_argument("--lowest", type=money, help="the lowest you'll take (private)")
    ap.add_argument("--tz", help="time zone, e.g. America/New_York (defaults to this computer's)")
    ap.add_argument("--from", dest="start", help="YYYY-MM-DD (defaults to today)")
    ap.add_argument("--free", help="when you can answer messages, e.g. 'weekdays 18-21, sat 9-13'")
    ap.add_argument("--times", help="your buyer-times.csv (defaults to ~/.claude/marketplace/buyer-times.csv)")
    ap.add_argument("--no-holidays", action="store_true", help="don't skip US holidays")
    ap.add_argument("--ics", help="write calendar reminders to this .ics file")
    args = ap.parse_args()

    tz = local_zone(args.tz)
    today = datetime.now(tz).date()
    start = datetime.strptime(args.start, "%Y-%m-%d").date() if args.start else today
    item = args.item.strip()
    text = item.lower()
    big = args.kind == "big" if args.kind else has(text, BIG)
    us = False
    holidays = {} if args.no_holidays else {**holidays_for(start.year, us), **holidays_for(start.year + 1, us)}
    mine = own_pattern(args.times)
    free = parse_free(args.free)

    picks = candidates(start, tz, big, holidays, free, mine)
    if not picks and free:
        picks = candidates(start, tz, big, holidays, {}, mine)
        free_note = "None of the best times fit the hours you gave, so these assume you can answer then."
    else:
        free_note = ""
    if not picks:
        sys.exit("No posting time found in the next 8 days. Try --no-holidays or a later --from date.")
    best = picks[0]
    backup = next((p for p in picks[1:] if p[1].date() != best[1].date()), None)

    lines = [f"WHEN TO POST   {item} · {'big (needs a truck)' if big else 'small (fits in a car)'} · {zone_name(tz)}",
             f"POST IT        {fmt(best[1])}   ({best[2]})"]
    if backup:
        lines.append(f"BACKUP         {fmt(backup[1])}   ({backup[2]})")
    until = best[1] + timedelta(hours=2)
    lines.append(f"FIRST HOURS    Stay near your phone until about {until:%H:%M}. "
                 "New listings get their first messages soon after posting, and buyers often go with whoever answers first.")
    if free_note:
        lines.append(f"NOTE           {free_note}")

    season = next(((peak, slow, line) for words, peak, slow, line in SEASONS if has(text, words)), None)
    if season:
        peak, slow, line = season
        month = start.month
        if "Navidad" in line and month == 12 and start.day > 18:
            lines.append("SEASON         Last call: Christmas things stop selling after about the 20th. Post now and price it to go.")
        elif month in peak:
            lines.append(f"SEASON         In season now: {line}.")
        elif month in slow:
            lines.append(f"SEASON         Slow season: {line}. If you can wait, post then. If not, price it to move.")
        else:
            lines.append(f"SEASON         Fine to post now. For next time: {line}.")

    window_days = [start + timedelta(days=i) for i in range(16)]
    skipped = sorted({h for h in window_days if h in holidays})
    if skipped:
        names = ", ".join(f"{holidays[d]} ({d.strftime('%b')} {d.day})" for d in skipped)
        lines.append(f"HOLIDAYS       Skipped: {names}. Fewer people come out for pickups.")

    post = best[1]
    ladder = []
    d3 = shift_off_holiday(post.date() + timedelta(days=3), holidays)
    d7 = shift_off_holiday(post.date() + timedelta(days=7), holidays)
    d14 = shift_off_holiday(post.date() + timedelta(days=14), holidays)
    at = lambda d: datetime.combine(d, post.timetz()) if post.tzinfo else datetime.combine(d, post.time())
    drop1 = drop2 = None
    if args.price:
        floor = args.lowest or 0
        drop1 = max(floor, round_down(args.price * 0.9))
        drop2 = max(floor, round_down(drop1 * 0.9))
    step1 = (f"¿Sin mensajes? Bajalo a {usd(drop1)}" if drop1 and drop1 < (args.price or 0)
             else "¿Sin mensajes? Bajá el precio cerca de un 10 %") + ", o cambiá la primera foto por una mejor."
    step2 = ("Si Facebook ofrece renovarla, renovala para que aparezca de nuevo"
             + (f", y bajala a {usd(drop2)}." if drop2 and drop1 and drop2 < drop1 else "."))
    final = drop2 or drop1
    step3 = (f"¿Nada a {usd(final)}? No es el precio: fotos nuevas, un título más claro u otro sitio."
             if final else "¿Todavía nada? No es el precio: fotos nuevas, un título más claro u otro sitio.")
    ladder = [(at(d3), step1), (at(d7), step2), (at(d14), step3)]
    lines.append(f"IF IT SITS     {fmt(ladder[0][0]).ljust(19)}   {ladder[0][1]}")
    for when, what in ladder[1:]:
        lines.append(f"               {fmt(when).ljust(19)}   {what}")

    if mine and mine.get("top"):
        (d, h), n = mine["top"][0]
        lines.append(f"YOUR BUYERS    Planned from your own {mine['count']} logged messages: most come on {DAYS[d]} "
                     f"{h % 12 or 12}{'am' if h < 12 else 'pm'}-{(h + 3) % 12 or 12}{'am' if h + 3 < 12 or h + 3 == 24 else 'pm'} ({n}).")
    else:
        have = mine["count"] if mine else 0
        lines.append(f"YOUR BUYERS    {have} message time{'s' * (have != 1)} logged so far. After about 15, "
                     "this plans from when your own buyers actually write.")

    if args.ics:
        path = os.path.expanduser(args.ics)
        events = [ics_event(post, f"Publicar en Marketplace: {item}" + (f" ({usd(args.price)})" if args.price else ""),
                            "Publicalo ahora y quedate cerca del celular las primeras dos horas.", tz)]
        events += [ics_event(w, f"{item}: {'revisar el precio y las fotos'}", what, tz) for w, what in ladder]
        body = "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//marketplace-skill//when.py//EN",
                            "CALSCALE:GREGORIAN"] + events + ["END:VCALENDAR"]) + "\r\n"
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(body)
        lines.append(f"REMINDERS      {path}: {len(events)} reminders. Double-click it to add them to your calendar.")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
