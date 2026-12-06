"""Exact clinic facts (opening hours, address, phone, email, approved prices) answered without a model.

One source of truth: every value is read from the clinic documents in data/corpus when needed; none is copied here.
Only whole-message patterns match. Anything else, any medical hint, an urgent conversation, or a document
that no longer has the expected row or wording returns None, and the normal RAG pipeline answers instead.
The Evaluator still checks each reply against the source text before it is shown.
"""
import hashlib
import re
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from dentai import config, i18n
from dentai.agents import schedule
from dentai.agents.state import ConversationState

HOURS_DOC, INFO_DOC, PRICE_DOC, FAQ_DOC = "02_opening_hours.md", "01_clinic_info.md", "03_price_list.md", "07_faq.md"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


@dataclass(frozen=True)
class Fact:
    kind: str               # "hours", "address", "phone", "email" or "price:<treatment>"
    reply: str
    sources: tuple          # ((file, exact source text), ...)


# ---------- Reading the documents (cached until a file changes) ----------

_docs: dict[Path, tuple[int, str]] = {}


def document_text(name: str) -> str:
    path = config.CORPUS_DIR / name
    stamp = path.stat().st_mtime_ns
    cached = _docs.get(path)
    if cached is None or cached[0] != stamp:
        cached = _docs[path] = (stamp, re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S))
    return cached[1]


def corpus_version() -> str:
    """Changes whenever any clinic document changes; saved answers from older documents are then ignored."""
    h = hashlib.sha256()
    for path in sorted(config.CORPUS_DIR.glob("*.md")):
        h.update(path.name.encode() + document_text(path.name).encode())
    return h.hexdigest()[:12]


def _rows(name: str) -> dict[str, list[str]]:
    """Markdown table rows: first cell -> the other cells."""
    out = {}
    for line in document_text(name).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) >= 2 and not set(cells[0]) <= set("-: "):
            out[cells[0]] = cells[1:]
    return out


def _line(name: str, pattern: str) -> re.Match | None:
    return re.search(pattern, document_text(name))


# ---------- Opening hours ----------

def hours_table() -> dict[str, str] | None:
    rows = _rows(HOURS_DOC)
    table = {d: rows[d][0] for d in DAYS if d in rows}
    valid = all(re.fullmatch(r"Closed|\d\d:\d\d\s*–\s*\d\d:\d\d", v) for v in table.values())
    return {d: re.sub(r"\s*–\s*", "–", v) for d, v in table.items()} if len(table) == 7 and valid else None


LUNCH = r"From Monday to Friday, there are no appointments between (\d\d:\d\d) and (\d\d:\d\d)\."
HOLIDAYS = r"The clinic is closed on French public holidays\."


def _hours(lang: str, day: str | None) -> Fact | None:
    table, lunch, holidays = hours_table(), _line(HOURS_DOC, LUNCH), _line(HOURS_DOC, HOLIDAYS)
    if not (table and lunch and holidays):
        return None
    fr = lang == "fr"
    name = (lambda d: i18n.DAY_FR[DAYS.index(d)]) if fr else (lambda d: d)
    start, end = lunch.groups()
    rows = [f"| {d} | {_rows(HOURS_DOC)[d][0]} |" for d in DAYS]
    source = ((HOURS_DOC, "\n".join(rows + [holidays.group(0), lunch.group(0)])),)
    if day:
        hours = table[day]
        if hours == "Closed":
            reply = f"Non, nous sommes fermés le {name(day)}." if fr else f"No, we're closed on {day}s."
        else:
            reply = (f"Oui, le {name(day)}, nous sommes ouverts de {hours.replace('–', ' à ')}, sauf les jours fériés." if fr
                     else f"Yes, on {day}s we're open {hours}, except on French public holidays.")
            if DAYS.index(day) < 5 and hours.split("–")[1] > start:
                reply += (f" Il n'y a pas de rendez-vous entre {start} et {end}." if fr
                          else f" There are no appointments between {start} and {end}.")
        return Fact("hours", reply, source)
    groups: dict[str, list[str]] = {}
    for d, hours in table.items():
        groups.setdefault(hours, []).append(name(d))
    opened = "; ".join(f"{_and(days, lang)} {'de ' + h.replace('–', ' à ') if fr else h}" for h, days in groups.items() if h != "Closed")
    closed = _and(groups.get("Closed", []), lang)
    if fr:
        reply = (f"Nos horaires : {opened}." + (f" Nous sommes fermés le {closed} et les jours fériés." if closed else "")
                 + f" Du lundi au vendredi, il n'y a pas de rendez-vous entre {start} et {end}.")
    else:
        reply = (f"Our opening hours are: {opened}." + (f" We're closed on {closed} and on French public holidays." if closed else "")
                 + f" From Monday to Friday, there are no appointments between {start} and {end}.")
    return Fact("hours", reply, source)


def _open_on(lang: str, d: date) -> Fact | None:
    """'Are you open today/tomorrow?': the model does not know the date, the code does."""
    fact = _hours(lang, DAYS[d.weekday()])
    if not fact:
        return None
    label, fr = i18n.day(d, lang), lang == "fr"
    hours = hours_table()[DAYS[d.weekday()]]
    if not schedule.is_open_day(d):
        why = "" if hours == "Closed" else " (jour férié)" if fr else " (public holiday)"
        reply = f"Non, nous sommes fermés le {label}{why}." if fr else f"No, we're closed on {label}{why}."
    else:
        reply = (f"Oui, le {label}, nous sommes ouverts de {hours.replace('–', ' à ')}." if fr
                 else f"Yes, on {label} we're open {hours}.")
    return Fact("hours", reply, fact.sources)


def _and(items: list[str], lang: str) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + (" et " if lang == "fr" else " and ") + items[-1] if items else ""


# ---------- Address, phone, email ----------

def _contact(kind: str, lang: str) -> Fact | None:
    fr = lang == "fr"
    if kind == "address":
        m, metro = _line(INFO_DOC, r"Address: ([^(\n]+?) \("), _line(INFO_DOC, r"Nearest metro: ([^\n]+?)\.(?:\n|$)")
        if not (m and metro):
            return None
        reply = (f"Nous sommes au {m[1]}. Le métro le plus proche est {metro[1].replace('line', 'ligne')}." if fr
                 else f"We're at {m[1]}. The nearest metro is {metro[1]}.")
        return Fact(kind, reply, ((INFO_DOC, f"{m.group(0)}\n{metro.group(0)}"),))
    pattern = r"Phone: (\+33(?: \d{1,2})+)" if kind == "phone" else r"Email: ([\w.+-]+@[\w-]+(?:\.[\w-]+)+)"
    m = _line(INFO_DOC, pattern)
    if not m:
        return None
    if kind == "phone":
        reply = f"Vous pouvez nous appeler au {m[1]}." if fr else f"You can call us on {m[1]}."
    else:
        reply = f"Vous pouvez nous écrire à {m[1]}." if fr else f"You can email us at {m[1]}."
    return Fact(kind, reply, ((INFO_DOC, m.group(0)),))


# ---------- Approved prices ----------
# Which rows of the price list answer which question, and how to say it. The prices come from the document.
PRICES = {
    "check-up": (("A check-up", "Un contrôle"), [("Consultation and check-up", "", "")]),
    "cleaning": (("A cleaning (scale and polish)", "Un détartrage"), [("Scale and polish (teeth cleaning, détartrage)", "", "")]),
    "filling": (("A filling", "Un soin de carie"),
                [("Composite filling (one surface, plombage / soin de carie)", "for one surface", "pour une face"),
                 ("Composite filling (two or more surfaces)", "for two or more surfaces", "pour deux faces ou plus")]),
    "root canal": (("A root canal", "Une dévitalisation"),
                   [("Root canal (front tooth)", "for a front tooth", "pour une dent de devant"),
                    ("Root canal (molar, dévitalisation)", "for a molar", "pour une molaire")]),
    "extraction": (("An extraction", "Une extraction"),
                   [("Simple extraction (tooth removal, extraction dentaire)", "for a simple extraction", "pour une extraction simple"),
                    ("Wisdom tooth extraction", "for a wisdom tooth", "pour une dent de sagesse")]),
    "crown": (("A ceramic crown", "Une couronne en céramique"), [("Ceramic crown", "", "")]),
    "whitening": (("Teeth whitening", "Un blanchiment"),
                  [("Professional teeth whitening (in clinic, blanchiment)", "in the clinic", "au cabinet"),
                   ("Home whitening kit", "with a home kit", "avec un kit à domicile")]),
    "aligners": (("Clear aligner treatment", "Un traitement par aligneurs"), [("Clear aligners (full treatment)", "", "")]),
}
NAMES = {  # exact names a patient may use -> key above ("braces" is left out: it is not the same treatment)
    "check-up": "check-up", "check up": "check-up", "checkup": "check-up", "contrôle": "check-up", "controle": "check-up",
    "cleaning": "cleaning", "teeth cleaning": "cleaning", "dental cleaning": "cleaning", "scale and polish": "cleaning",
    "détartrage": "cleaning", "detartrage": "cleaning", "filling": "filling", "fillings": "filling", "plombage": "filling",
    "soin de carie": "filling", "root canal": "root canal", "dévitalisation": "root canal", "devitalisation": "root canal",
    "extraction": "extraction", "tooth extraction": "extraction", "extraction dentaire": "extraction",
    "crown": "crown", "ceramic crown": "crown", "couronne": "crown", "whitening": "whitening", "teeth whitening": "whitening",
    "blanchiment": "whitening", "blanchiment des dents": "whitening", "aligners": "aligners", "clear aligners": "aligners",
    "aligneurs": "aligners",
}
# How to say each reimbursement cell of the price list. An unknown cell means: let RAG answer.
COVER = {
    "70% of the official base rate": (
        "Social security reimburses 70% of the official base rate, which is not the same as 70% of our price. Your mutuelle may cover the rest.",
        "La Sécurité sociale rembourse 70% du tarif de base officiel, ce qui est différent de 70% de notre prix. Votre mutuelle peut couvrir le reste."),
    'Partly reimbursed by social security; a "100% Santé" crown can be fully reimbursed with a responsible mutuelle': (
        'It\'s partly reimbursed by social security, and a "100% Santé" crown can be fully reimbursed with a responsible mutuelle.',
        "Elle est en partie remboursée par la Sécurité sociale, et une couronne « 100% Santé » peut être entièrement remboursée avec une mutuelle responsable."),
    "None": ("Social security doesn't reimburse it.", "La Sécurité sociale ne rembourse pas ce soin."),
    "None for adults": ("Social security doesn't reimburse it for adults.", "La Sécurité sociale ne rembourse pas ce traitement pour les adultes."),
}
# Where the general reimbursement sentence above comes from, quoted as the source
COVER_NOTE = r"Social security \(Assurance Maladie\) reimburses 70% of its own\s+official base rate[^.]+\. Your mutuelle \(top-up insurance\)\s+may cover the rest\."


def _price(key: str, lang: str, price: bool, cover: bool) -> Fact | None:
    (subject_en, subject_fr), wanted = PRICES[key]
    rows, note = _rows(PRICE_DOC), _line(PRICE_DOC, COVER_NOTE)
    found = [(name, en, fr, rows[name]) for name, en, fr in wanted if len(rows.get(name, [])) == 2]
    amount = re.compile(r"(?:from )?\d[\d ]* €")
    if len(found) != len(wanted) or not note or not all(amount.fullmatch(cells[0]) for *_, cells in found):
        return None
    fr, parts = lang == "fr", []
    if price:
        prices = [f"{cells[0].replace('from', 'à partir de') if fr else cells[0]} {f if fr else e}".strip() for _, e, f, cells in found]
        parts.append(f"{subject_fr} coûte {' ou '.join(prices)}." if fr else f"{subject_en} costs {' or '.join(prices)}.")
    if cover:
        cells = {c[1] for *_, c in found}
        if len(cells) != 1 or next(iter(cells)) not in COVER:
            return None
        parts.append(COVER[next(iter(cells))][1 if fr else 0])
    text = "\n".join(f"| {name} | {cells[0]} | {cells[1]} |" for name, _, _, cells in found)
    return Fact(f"price:{key}", " ".join(parts), ((PRICE_DOC, f"{text}\n{note.group(0)}"),))


# ---------- Implants: not offered, so any price for them would be invented ----------

IMPLANTS = r"\*\*Do you do implants\?\*\*\nNo, (we do not place implants\. We refer patients to a partner implant clinic\.)"


def _implants(lang: str) -> Fact | None:
    m = _line(FAQ_DOC, IMPLANTS)      # reworded in the FAQ: let RAG answer
    if not m:
        return None
    reply = ("Nous ne posons pas d'implants. Nous orientons nos patients vers une clinique partenaire spécialisée." if lang == "fr"
             else m[1][0].upper() + m[1][1:])
    return Fact("implants", reply, ((FAQ_DOC, m.group(0)),))


# ---------- Recognising the question (the whole message must match) ----------

_T = "(?P<t>" + "|".join(sorted(map(re.escape, NAMES), key=len, reverse=True)) + ")"
_DAY_EN = "(?P<day>" + "|".join(d.lower() for d in DAYS) + ")s?"
_DAY_FR = "(?P<day>" + "|".join(i18n.DAY_FR) + ")s?"
_COVER_EN = r"(?:is it covered(?: by (?:insurance|social security))?|does (?:insurance|social security) cover it)"
_COVER_FR = r"(?:est-ce (?:remboursé|couvert)|c'est (?:remboursé|couvert))"
PATTERNS = [(kind, lang, re.compile(p)) for kind, lang, p in [
    ("hours", "en", r"(?:what are your (?:opening )?hours|(?:your )?opening hours|when are you open|what time (?:are you open|do you open and close))"),
    ("hours", "fr", r"(?:quels sont (?:vos|les) horaires(?: d'ouverture)?|(?:vos )?horaires(?: d'ouverture)?|quand êtes-vous ouverts?)"),
    ("hours", "en", rf"are you open on {_DAY_EN}|are you open {_DAY_EN.replace('?P<day>', '?P<day2>')}"),
    ("hours", "fr", rf"(?:êtes-vous|vous êtes|est-ce que vous êtes) ouverts? le {_DAY_FR}"),
    ("open_on", "en", r"are you open (?:today|(?P<next>tomorrow))"),
    ("open_on", "fr", r"(?:êtes-vous|vous êtes|est-ce que vous êtes) ouverts? (?:aujourd'hui|(?P<next>demain))"),
    ("address", "en", r"(?:where are you(?: located| based)?|where is (?:the|your) clinic(?: located)?|what(?:'s| is) (?:your|the clinic's) address|your address)"),
    ("address", "fr", r"(?:où êtes-vous(?: situés?)?|où est (?:le|votre) cabinet|quelle est (?:votre adresse|l'adresse du cabinet))"),
    ("phone", "en", r"(?:what(?:'s| is) (?:your|the clinic's) (?:phone|telephone) number|(?:your )?(?:phone|telephone) number)"),
    ("phone", "fr", r"quel est (?:votre|le) numéro de téléphone(?: du cabinet)?"),
    ("email", "en", r"what(?:'s| is) (?:your|the clinic's) e-?mail(?: address)?"),
    ("email", "fr", r"quelle est (?:votre adresse|l'adresse) e-?mail(?: du cabinet)?"),
    ("price", "en", rf"(?:how much (?:is|are|for)|what(?:'s| is) the (?:price|cost) of|(?:price|cost) of) (?:an? |the )?{_T}(?P<cover>,? and {_COVER_EN})?"),
    ("price", "en", rf"how much (?:does|do) (?:an? |the )?{_T} cost(?P<cover>,? and {_COVER_EN})?"),
    ("price", "fr", rf"(?:combien co[uû]te|quel est le prix d'|prix d')\s?(?:une? |les |des )?{_T}(?P<cover>,? et {_COVER_FR})?"),
    ("implants", "en", r"(?:do you (?:do|offer|place)|how much (?:is|are)|how much do|(?:price|cost) of) (?:an? )?(?:dental )?implants?(?: cost)?"),
    ("implants", "fr", r"(?:faites-vous|posez-vous|vous faites|vous posez) des implants(?: dentaires)?|"
                       r"combien co[uû]te(?:nt)? (?:un|les|des) implants?(?: dentaires?)?"),
    ("cover", "en", rf"(?:is|are) (?:an? |the )?{_T} covered(?: by (?:insurance|social security))?"),
    ("cover_follow_up", "en", rf"(?:and )?{_COVER_EN}"),
    ("cover_follow_up", "fr", rf"(?:et )?{_COVER_FR}"),
]]
OPENING = re.compile(r"^(?:hi|hello|hey|bonjour|good (?:morning|afternoon))[\s,!.]+")


def _read(message: str) -> tuple[str, str, dict] | None:
    text = re.sub(r"\s+", " ", message.lower().replace("’", "'")).strip(" ?!.")
    text = OPENING.sub("", text)
    for kind, lang, pattern in PATTERNS:
        m = pattern.fullmatch(text)
        if m:
            return kind, lang, m.groupdict()
    return None


def find(message: str, state: ConversationState) -> Fact | None:
    """The exact fact that answers this whole message, or None (then the normal pipeline answers)."""
    from dentai.agents.router_agent import MAYBE_MEDICAL, red_flag
    # "number" contains "numb". The medical check itself is not changed: only this word is skipped here, and the
    # whole message must still match one of the patterns below ("my lip is numb" matches none).
    text = re.sub(r"\bnumber\b", "", message, flags=re.IGNORECASE)
    if state.urgency in ("urgent", "life-threatening") or MAYBE_MEDICAL.search(text) or red_flag(message):
        return None
    read = _read(message)
    if not read:
        return None
    kind, lang, groups = read
    if kind == "hours":
        day = groups.get("day") or groups.get("day2")
        if day and lang == "fr":
            day = DAYS[i18n.DAY_FR.index(day)]
        return _hours(lang, day.capitalize() if day else None)
    if kind == "open_on":
        return _open_on(lang, date.today() + timedelta(days=1 if groups["next"] else 0))
    if kind == "implants":
        return _implants(lang)
    if kind in ("address", "phone", "email"):
        return _contact(kind, lang)
    if kind in ("price", "cover"):
        return _price(NAMES[groups["t"]], lang, price=kind == "price", cover=kind == "cover" or bool(groups.get("cover")))
    # "and is it covered?": only straight after a price or cover question about one known treatment
    earlier = [t.text for t in state.history if t.role == "patient"]
    if earlier and earlier[-1] == message:
        earlier = earlier[:-1]
    previous = _read(earlier[-1]) if earlier else None
    if previous and previous[0] in ("price", "cover"):
        return _price(NAMES[previous[2]["t"]], lang, price=False, cover=True)
    return None
