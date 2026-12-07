"""A small appointment calendar in SQLite: the Booking agent's tools.

Design choice: the LLM only *extracts* what the patient wants. Plain Python code calls these tools.
The model never writes to the calendar directly, so a hallucination cannot create or delete a booking.

With DENTAI_SAMPLE_BOOKINGS=1 (the default while the clinic data is sample data), each new day starts with about
40% of its slots taken by placeholder bookings, so availability looks realistic. Set it to 0 for a real calendar.
"""
import hashlib
import random
import sqlite3
from contextlib import closing, contextmanager
from datetime import date, datetime, time, timedelta

from dentai import config
from dentai.agents.schedule import HOURS, LUNCH, is_open_day

DB = config.LOGS_DIR / "calendar.db"
SLOT_MINUTES = 30
DAYS_AHEAD = 21
BUSY_RATE = 0.4


@contextmanager
def _conn():
    """Commit on success, roll back on error and always close (sqlite3's own `with` does not close)."""
    with closing(sqlite3.connect(DB, timeout=10)) as c, c:
        _create(c)
        yield c


def _create(c) -> None:
    c.execute("""CREATE TABLE IF NOT EXISTS slots (
        day TEXT, start TEXT, status TEXT, reference TEXT, patient TEXT, phone TEXT, treatment TEXT,
        PRIMARY KEY (day, start))""")


def _day_slots(d: date) -> list[str]:
    if not is_open_day(d):
        return []
    hours = HOURS[d.weekday()]
    t = datetime.combine(d, time.fromisoformat(hours[0]))
    end = datetime.combine(d, time.fromisoformat(hours[1]))
    lunch = (time.fromisoformat(LUNCH[0]), time.fromisoformat(LUNCH[1]))
    out = []
    while t < end:
        if not (d.weekday() < 5 and lunch[0] <= t.time() < lunch[1]):
            out.append(t.strftime("%H:%M"))
        t += timedelta(minutes=SLOT_MINUTES)
    return out


def _ensure_day(c, d: date) -> None:
    """Create a day's slots the first time we look at it; some are already 'taken' (deterministic per date)."""
    if c.execute("SELECT 1 FROM slots WHERE day=?", (d.isoformat(),)).fetchone():
        return
    for s in _day_slots(d):
        seed = int(hashlib.md5(f"{d}{s}".encode()).hexdigest(), 16)
        busy = config.SAMPLE_BOOKINGS and (seed % 100) < BUSY_RATE * 100
        c.execute("INSERT INTO slots VALUES (?,?,?,?,?,?,?)",
                  (d.isoformat(), s, "taken" if busy else "free", None, None, None, None))


def check_availability(d: date, around: time | None = None, limit: int = 4) -> list[str]:
    """Free start times on day d, closest to `around` first."""
    if not is_open_day(d):      # also covers days saved before public holidays were checked
        return []
    with _conn() as c:
        _ensure_day(c, d)
        free = [r[0] for r in c.execute("SELECT start FROM slots WHERE day=? AND status='free' ORDER BY start",
                                         (d.isoformat(),))]
    if d == date.today():
        now = datetime.now().strftime("%H:%M")
        free = [s for s in free if s > now]
    if around:
        target = around.hour * 60 + around.minute
        free.sort(key=lambda s: abs(int(s[:2]) * 60 + int(s[3:]) - target))
    return sorted(free[:limit])


def has_passed(d: date, t: time) -> bool:
    return datetime.combine(d, t) <= datetime.now()


def free_cancel_until(d: date, t: time) -> str | None:
    """Last moment to cancel for free (24 h before, data/corpus/05_cancellation_policy.md), or None if it has passed."""
    limit = datetime.combine(d, t) - timedelta(hours=24)
    return limit.isoformat(timespec="minutes") if limit > datetime.now() else None


def is_free(d: date, t: time) -> bool:
    if not is_open_day(d):
        return False
    with _conn() as c:
        _ensure_day(c, d)
        row = c.execute("SELECT status FROM slots WHERE day=? AND start=?", (d.isoformat(), t.strftime("%H:%M"))).fetchone()
    return bool(row) and row[0] == "free"


def next_free_days(start: date, n: int = 2) -> list[tuple[date, list[str]]]:
    out, d = [], start
    for _ in range(DAYS_AHEAD):
        d += timedelta(days=1)
        slots = check_availability(d, limit=3)
        if slots:
            out.append((d, slots))
        if len(out) == n:
            break
    return out


def book_slot(d: date, t: time, patient: str, treatment: str, phone: str = "") -> str | None:
    """Book a free slot. Returns the booking reference, or None if the slot is not free."""
    if has_passed(d, t) or not is_open_day(d):
        return None
    with _conn() as c:
        _ensure_day(c, d)
        used = {r[0] for r in c.execute("SELECT reference FROM slots WHERE reference IS NOT NULL")}
        free = [n for n in range(1000, 10000) if f"DA-{n}" not in used]     # a shared one would cancel both bookings
        if not free:
            return None
        ref = f"DA-{random.choice(free)}"
        cur = c.execute("""UPDATE slots SET status='booked', reference=?, patient=?, phone=?, treatment=?
                           WHERE day=? AND start=? AND status='free'""",
                        (ref, patient, phone, treatment, d.isoformat(), t.strftime("%H:%M")))
    return ref if cur.rowcount == 1 else None


def update_patient(reference: str, patient: str) -> bool:
    with _conn() as c:
        cur = c.execute("UPDATE slots SET patient=? WHERE reference=?", (patient, reference.upper()))
    return cur.rowcount == 1


def find_booking(reference: str) -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT day, start, treatment, patient FROM slots WHERE reference=?",
                        (reference.upper(),)).fetchone()
    return {"date": row[0], "time": row[1], "treatment": row[2], "patient": row[3]} if row else None


def cancel_booking(reference: str) -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT day, start, treatment, patient FROM slots WHERE reference=?",
                        (reference.upper(),)).fetchone()
        if not row:
            return None
        c.execute("UPDATE slots SET status='free', reference=NULL, patient=NULL, phone=NULL, treatment=NULL "
                  "WHERE reference=?", (reference.upper(),))
    return {"date": row[0], "time": row[1], "treatment": row[2], "patient": row[3]}
