"""Turn words like 'next Thursday' or '12/12' into a real date, and check it against the opening hours.

Assumption: the hours below copy data/corpus/02_opening_hours.md by hand. If you change one, change the other.
"""
import re
from datetime import date, datetime, time, timedelta

# weekday -> (open, close); None = closed. Monday = 0.
HOURS = {0: ("09:00", "19:00"), 1: ("09:00", "19:00"), 2: ("09:00", "13:00"), 3: ("09:00", "19:00"),
         4: ("09:00", "18:00"), 5: ("09:00", "13:00"), 6: None}
LUNCH = ("13:00", "14:00")  # Monday to Friday
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
DAYS_FR = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
# Whole month names and usual short forms: "3 decayed teeth" is not 3 December
_MONTHS = [r"jan(?:uary|vier|v)?", r"feb(?:ruary)?|f[ée]v(?:rier|r)?", r"mar(?:ch|s)?", r"apr(?:il)?|avr(?:il)?", r"may|mai",
           r"june?|juin", r"july?|juil(?:let)?", r"aug(?:ust)?|ao[ûu]t", r"sept?(?:ember|embre)?", r"oct(?:ober|obre)?",
           r"nov(?:ember|embre)?", r"d[ée]c(?:ember|embre)?"]
_MONTH = "(?:" + "|".join(_MONTHS) + ")"
_UNITS = {"day": 1, "days": 1, "jour": 1, "jours": 1, "week": 7, "weeks": 7, "semaine": 7, "semaines": 7}


def _month_day(month: str, day: str, year: str | None, today: date) -> date | None:
    number = next(n for n, names in enumerate(_MONTHS, 1) if re.fullmatch(names, month))
    for y in [int(year)] if year else [today.year, today.year + 1]:
        try:
            d = date(y, number, int(day))
        except ValueError:
            continue
        if year or d >= today:
            return d
    return None


def public_holidays(year: int) -> set[date]:
    """The 11 French public holidays (metropolitan France). Easter: Anonymous Gregorian algorithm."""
    a, b, c = year % 19, year // 100, year % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    n = h + k - 7 * m + 114
    easter = date(year, n // 31, n % 31 + 1)
    fixed = {date(year, mo, d) for mo, d in ((1, 1), (5, 1), (5, 8), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25))}
    return fixed | {easter + timedelta(days=x) for x in (1, 39, 50)}     # Easter Monday, Ascension, Whit Monday


def is_open_day(d: date) -> bool:
    return HOURS[d.weekday()] is not None and d not in public_holidays(d.year)


def exact_date(text: str, today: date | None = None) -> date | None:
    """A date that can only mean one day: "2026-12-03", "2 December", "the day after tomorrow", "in 3 days".
    Code reads these, so a model that shortens or changes one cannot book the wrong day."""
    today = today or date.today()
    t = text.lower().strip().replace("’", "'")
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", t)        # 2026-12-03 (checked first: unambiguous)
    if m:
        try:
            return date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            return None
    m = re.search(rf"\b(\d{{1,2}})(?:st|nd|rd|th|er)?\s+(?:of\s+)?({_MONTH})\b\.?(?:\s+(\d{{4}}))?", t)   # "1 December", "1er janvier 2027"
    if m:
        return _month_day(m[2], m[1], m[3], today)
    m = re.search(rf"\b({_MONTH})\b\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?![:h])(?:,?\s+(\d{{4}}))?", t)            # "December 2"
    if m:
        return _month_day(m[1], m[2], m[3], today)
    if re.search(r"day after tomorrow|apr[èe]s[- ]demain", t):      # it was booked a day early, as "tomorrow"
        return today + timedelta(days=2)
    m = re.search(r"\b(?:in|dans)\s+(\d{1,2}|a|an|one|une?)\s+(days?|weeks?|jours?|semaines?)\b", t)
    if m:
        return today + timedelta(days=(int(m[1]) if m[1].isdigit() else 1) * _UNITS[m[2]])
    return None


def parse_date(text: str, today: date | None = None) -> date | None:
    today = today or date.today()
    t = text.lower().strip()
    exact = exact_date(t, today)
    if exact or re.search(r"\d{4}-\d{1,2}-\d{1,2}", t):
        return exact
    if "today" in t or "aujourd" in t:
        return today
    if "tomorrow" in t or "demain" in t:
        return today + timedelta(days=1)
    for i, name in enumerate(DAYS):
        if name in t or re.search(rf"\b{DAYS_FR[i]}\b", t):
            ahead = (i - today.weekday()) % 7 or 7          # always a future day
            if "next week" in t or "semaine prochaine" in t:
                ahead += 7
            return today + timedelta(days=ahead)
    m = re.search(r"(\d{1,2})[/.](\d{1,2})(?:[/.](\d{2,4}))?", t)  # 3/12 or 03.12.2026 (day first, French style)
    if m:
        year = int(m[3]) if m[3] else today.year
        year += 2000 if year < 100 else 0
        try:
            d = date(year, int(m[2]), int(m[1]))
        except ValueError:
            return None
        if d >= today or m[3]:
            return d
        try:
            return date(year + 1, d.month, d.day)
        except ValueError:      # 29 February
            return None
    return None


def parse_time(text: str) -> time | None:
    t = text.lower().replace("’", "'")
    later = bool(re.search(r"afternoon|evening|tonight|apr[èe]s-midi|\bsoir", t))
    early = bool(re.search(r"morning|\bmatin", t))
    words = re.search(r"(half past|quarter past|quarter to)\s+(\d{1,2})\b", t)      # "half past 2" was read as 14:00
    if words:
        h, mins = int(words[2]), {"half past": 30, "quarter past": 15, "quarter to": 45}[words[1]]
        h, suffix = h - (words[1] == "quarter to"), "pm" if re.search(r"\d\s*pm\b", t) else "am" if re.search(r"\d\s*am\b", t) else ""
    else:
        m = re.search(r"(\d{1,2})\s*(?:(?:heures?|[:.h])\s*(\d{2})?)?\s*(am|pm|et demie|et quart)?", t)
        if not m:
            return time(12, 0) if re.search(r"\bnoon\b|(?<!apr[èe]s-)\bmidi\b", t) else time(10, 0) if early else \
                time(15, 0) if "afternoon" in t or re.search(r"apr[èe]s-midi", t) else None
        h, mins, suffix = int(m[1]), int(m[2] or 0), m[3]
        if suffix in ("et demie", "et quart"):
            mins, suffix = (30 if suffix == "et demie" else 15), None
    if h < 12 and (suffix == "pm" or (later and not suffix)):
        h += 12
    elif suffix == "am" and h == 12:
        h = 0
    elif not suffix and not early and 1 <= h <= 7:      # "at 3" or "2:30" in a clinic means the afternoon
        h += 12
    return time(h, mins) if 0 <= h < 24 and 0 <= mins < 60 else None


def check_slot(d: date, t: time | None, lang: str = "en") -> str | None:
    """Return a short explanation if the clinic is closed at that day/time, else None."""
    from dentai import i18n
    hours = HOURS[d.weekday()]
    day = i18n.DAY_FR[d.weekday()] if lang == "fr" else d.strftime("%A")
    if hours is None:
        return i18n.t("closed_day", lang, day=day)
    if not is_open_day(d):
        return i18n.t("closed_holiday", lang, day=i18n.day(d, lang))
    if t is None:
        return None
    open_, close = (time.fromisoformat(x) for x in hours)
    if not (open_ <= t < close):
        return i18n.t("outside_hours", lang, day=day, open=hours[0], close=hours[1])
    if d.weekday() < 5 and time.fromisoformat(LUNCH[0]) <= t < time.fromisoformat(LUNCH[1]):
        return i18n.t("lunch", lang)
    return None


def pretty(d: date) -> str:
    return d.strftime("%A %d %B %Y")
