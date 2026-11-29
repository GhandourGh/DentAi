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
# English then French 3-letter stems; index % 12 gives the month
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec",
          "janv", "fév", "mars", "avr", "mai", "juin", "juil", "août", "sept", "oct", "nov", "déc"]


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


def parse_date(text: str, today: date | None = None) -> date | None:
    today = today or date.today()
    t = text.lower().strip()
    if "today" in t or "aujourd" in t:
        return today
    if "tomorrow" in t or "demain" in t:
        return today + timedelta(days=1)
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", t)        # 2026-12-03 (checked first: unambiguous)
    if m:
        try:
            return date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            return None
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(" + "|".join(MONTHS) + r")[a-zé]*\b", t)  # "1 December", "3 déc"
    if m:
        month = MONTHS.index(m[2]) % 12 + 1
        try:
            d = date(today.year, month, int(m[1]))
        except ValueError:
            return None
        return d if d >= today else date(today.year + 1, month, d.day)
    m = re.search(r"\b(" + "|".join(MONTHS) + r")[a-zé]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b", t)  # "December 2"
    if m:
        month = MONTHS.index(m[1]) % 12 + 1
        try:
            d = date(today.year, month, int(m[2]))
        except ValueError:
            return None
        return d if d >= today else date(today.year + 1, month, d.day)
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
        return d if d >= today or m[3] else date(year + 1, d.month, d.day)
    return None


def parse_time(text: str) -> time | None:
    t = text.lower().replace(" ", "")
    if "morning" in t or "matin" in t:
        return time(10, 0)
    if "afternoon" in t or "après-midi" in t or "apres-midi" in t:
        return time(15, 0)
    m = re.search(r"(\d{1,2})(?:[:h](\d{2}))?(am|pm|h)?", t)
    if not m:
        return None
    h, mins, suffix = int(m[1]), int(m[2] or 0), m[3]
    if suffix == "pm" and h < 12:
        h += 12
    if suffix == "am" and h == 12:
        h = 0
    if not suffix and not m[2] and 1 <= h <= 7:  # "at 3" in a clinic means 15:00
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
