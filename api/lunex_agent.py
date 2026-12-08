"""Tools the public AI receptionist can call.

Safety rules enforced in code, not in the prompt:
- The model can only book a slot id that check_availability issued in the same conversation.
- book_appointment never writes to the calendar. It creates a single-use proposal that the
  visitor must confirm with a button; only that confirmation creates the appointment.
- A contact detail is accepted only if it appears in the visitor's own messages.
- Each conversation can record at most one callback request and one lead.
"""

import json
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException

AGENT_SCHEMA = """
CREATE TABLE IF NOT EXISTS agent_offers (
  conversation TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  slot_id TEXT NOT NULL, starts INTEGER NOT NULL, ends INTEGER NOT NULL,
  PRIMARY KEY (conversation, slot_id)
);
CREATE TABLE IF NOT EXISTS agent_proposals (
  id TEXT PRIMARY KEY, conversation TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  starts INTEGER NOT NULL, ends INTEGER NOT NULL, name TEXT NOT NULL, contact TEXT NOT NULL,
  created INTEGER NOT NULL, appointment TEXT
);
CREATE TABLE IF NOT EXISTS agent_picks (
  conversation TEXT PRIMARY KEY REFERENCES conversations(id) ON DELETE CASCADE, slot_id TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS agent_actions (
  conversation TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  action TEXT NOT NULL, created INTEGER NOT NULL, PRIMARY KEY (conversation, action)
);
"""

MAX_OFFERS = 6
MAX_ROUNDS = 4
PROPOSAL_SECONDS = 1800


def _function(name, description, properties, required=()):
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {
        "type": "object", "properties": properties, "required": list(required)}}}


CHECK_AVAILABILITY = _function(
    "check_availability",
    "List free appointment times. Call this before offering or booking any time. Returns slot ids.",
    {"date": {"type": "string", "description": "Optional day wanted, YYYY-MM-DD in the business timezone."},
     "part_of_day": {"type": "string", "enum": ["morning", "afternoon", "any"],
                     "description": "Optional preference."}})
BOOK_APPOINTMENT = _function(
    "book_appointment",
    "Prepare a booking for a slot the customer chose. Shows the customer a confirmation button; "
    "the booking is only made when they press it. Requires the customer's name and email or phone.",
    {"slot_id": {"type": "string", "description": "A slot id returned by check_availability."},
     "name": {"type": "string", "description": "Customer's name as they gave it."},
     "contact": {"type": "string", "description": "Customer's email or phone exactly as they typed it."}},
    ("slot_id", "name", "contact"))
REQUEST_CALLBACK = _function(
    "request_callback",
    "Ask the business team to contact the customer, e.g. for a quote, a question you cannot answer, "
    "or when they want a human. Requires name and email or phone.",
    {"name": {"type": "string"}, "contact": {"type": "string", "description": "Email or phone exactly as typed."},
     "reason": {"type": "string", "description": "Short summary of what the customer needs."}},
    ("name", "contact", "reason"))
CAPTURE_LEAD = _function(
    "capture_lead",
    "Save the customer as a sales lead when they show interest in a service but are not booking now.",
    {"name": {"type": "string"}, "contact": {"type": "string", "description": "Email or phone exactly as typed."},
     "service": {"type": "string", "description": "Service they are interested in."},
     "notes": {"type": "string", "description": "Short summary, no sensitive data."}},
    ("name", "contact", "service"))


def tools_for(facts):
    tools = [REQUEST_CALLBACK, CAPTURE_LEAD]
    if facts.get("direct_booking_enabled"):
        tools = [CHECK_AVAILABILITY, BOOK_APPOINTMENT, *tools]
    return tools


def system_prompt(facts, base):
    zone = ZoneInfo(facts["timezone"])
    today = datetime.now(zone)
    booking = (f"You can book '{facts['booking_service']}' ({facts['booking_minutes']} minutes). "
               "Booking steps: 1) As soon as the customer wants an appointment, call check_availability right away "
               "(do not ask for their name first) and offer at most three of the returned times. "
               "2) When they pick a time, ask for their name and email or phone if missing. "
               "3) Call book_appointment, then tell them to press the Confirm booking button below; "
               "the booking is not made until they press it. "
               if facts.get("direct_booking_enabled") else "Online booking is not available; offer a callback instead. ")
    upcoming = ", ".join((today + timedelta(days=offset)).strftime("%A %Y-%m-%d") for offset in range(1, 8))
    return (base + " Today is " + today.strftime("%A %Y-%m-%d") + f" ({facts['timezone']}). Next days: {upcoming}. "
            + booking +
            "Use request_callback when the customer wants a human, a quote or something you cannot answer. "
            "Use capture_lead when they are interested but not booking. Ask for missing name or contact before "
            "calling a tool; never invent them. Only state that something happened if a tool result says so. "
            "Never mention slot ids or tool names to the customer. Business facts: ")


def _customer_text(connection, conversation, message):
    rows = connection.execute("SELECT text FROM messages WHERE conversation=? AND role='user'", (conversation,))
    return " ".join([row[0] for row in rows] + [message]).casefold()


def _contact(lunex, raw, said):
    try:
        contact = lunex.normalize_contact(str(raw or ""))
    except HTTPException:
        return None, "That is not a valid email or phone number. Ask the customer for it."
    spoken = said.replace(" ", "").replace("-", "").replace(".", "")
    probe = contact.lstrip("+").replace(".", "") if "@" not in contact else contact
    if probe not in (said if "@" in contact else spoken):
        return None, "The customer has not typed this contact detail. Ask them for it; do not guess."
    return contact, None


def _when(starts, zone):
    return datetime.fromtimestamp(starts, zone).strftime("%A %d %B %Y, %H:%M")


FR_DAYS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
FR_MONTHS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
             "novembre", "décembre")
FRENCH = re.compile(r"[àâçéèêëîïôûùüœ]|\b(?:bonjour|je|j'|vous|voudrais|rendez|oui|merci|s'il|demain|matin|"
                    r"après-midi|lundi|mardi|mercredi|jeudi|vendredi|samedi|le|la|les|pour|est)\b", re.I)


def is_french(text):
    return len(FRENCH.findall(text)) >= 2


def spoken_time(starts, zone, french):
    local = datetime.fromtimestamp(starts, zone)
    if french:
        return f"{FR_DAYS[local.weekday()]} {local.day} {FR_MONTHS[local.month - 1]} à {local:%H:%M}"
    return local.strftime("%A %d %B at %H:%M")


def check_availability(lunex, connection, ctx, args):
    business, profile, conversation = ctx["business"], ctx["profile"], ctx["conversation"]
    zone = ZoneInfo(profile["timezone"])
    wanted, part = args.get("date"), args.get("part_of_day") or "any"
    try:
        wanted = date.fromisoformat(wanted) if wanted else None
    except (TypeError, ValueError):
        wanted = None
    free = [(starts, ends) for starts, ends in lunex.public_slots(profile, lunex.now())
            if not lunex.overlaps(connection, business, starts, ends)]

    def fits(starts):
        local = datetime.fromtimestamp(starts, zone)
        return ((wanted is None or local.date() == wanted)
                and (part == "any" or (local.hour < 12) == (part == "morning")))

    chosen = [slot for slot in free if fits(slot[0])]
    # Small models often fill in today's date unasked; only apologise for what the customer actually asked.
    asked_today = re.search(r"\b(?:today|aujourd'hui|ce soir|tonight)\b", ctx.get("message", ""), re.I)
    narrowed = (wanted is not None and (wanted != datetime.now(zone).date() or asked_today)) or part != "any"
    note = None
    if not chosen:
        chosen = free
        note = "Nothing free matches that request; these are the nearest free times." if narrowed else None
    # Spread offers over several days instead of listing one morning in 30-minute steps.
    picked, days = [], {}
    for starts, ends in chosen:
        day = datetime.fromtimestamp(starts, zone).date()
        if days.get(day, 0) < 3:
            picked.append((starts, ends))
            days[day] = days.get(day, 0) + 1
        if len(picked) == MAX_OFFERS:
            break
    count = connection.execute("SELECT COUNT(*) FROM agent_offers WHERE conversation=?", (conversation,)).fetchone()[0]
    slots = []
    for index, (starts, ends) in enumerate(picked, start=count + 1):
        slot_id = f"S{index}"
        connection.execute("INSERT INTO agent_offers VALUES (?,?,?,?)", (conversation, slot_id, starts, ends))
        slots.append({"slot_id": slot_id, "time": _when(starts, zone)})
    result = {"service": profile["booking_service"], "minutes": profile["booking_minutes"], "slots": slots}
    if not slots:
        result["note"] = "No free times in the next 14 days. Offer a callback."
    elif note:
        result["note"] = note
    if slots:
        french = ctx["french"]
        times = [spoken_time(starts, zone, french) for starts, _ in picked[:3]]
        if french:
            intro = "Je n'ai rien de libre à ce moment-là. " if note else ""
            result["say"] = (f"{intro}Voici les prochains créneaux pour « {profile['booking_service']} » : "
                             + "; ".join(times) + ". Lequel vous convient ?")
        else:
            intro = "Nothing is free at that time. " if note else ""
            result["say"] = (f"{intro}Here are the next times for {profile['booking_service']}: "
                             + "; ".join(times) + ". Which one suits you?")
    return result, []


def book_appointment(lunex, connection, ctx, args):
    business, profile, conversation = ctx["business"], ctx["profile"], ctx["conversation"]
    offer = connection.execute("SELECT starts,ends FROM agent_offers WHERE conversation=? AND slot_id=?",
                               (conversation, str(args.get("slot_id", "")).strip())).fetchone()
    if not offer:
        offer = connection.execute(
            """SELECT o.starts,o.ends FROM agent_picks p JOIN agent_offers o
               ON o.conversation=p.conversation AND o.slot_id=p.slot_id WHERE p.conversation=?""",
            (conversation,)).fetchone()
    if not offer:
        return {"error": "Unknown slot id. Call check_availability and use one of its slot ids."}, []
    name = str(args.get("name") or "").strip()[:100]
    if not name or name.casefold() not in ctx["said"]:
        return {"error": "Ask the customer for their name before booking."}, []
    contact, problem = _contact(lunex, args.get("contact"), ctx["said"])
    if problem:
        return {"error": problem}, []
    starts, ends = offer["starts"], offer["ends"]
    if dict(lunex.public_slots(profile, lunex.now())).get(starts) != ends or lunex.overlaps(connection, business, starts, ends):
        return {"error": "That time was just taken. Call check_availability again."}, []
    proposal = lunex.new_id()
    connection.execute("DELETE FROM agent_proposals WHERE conversation=? AND appointment IS NULL", (conversation,))
    connection.execute("INSERT INTO agent_proposals VALUES (?,?,?,?,?,?,?,NULL)",
                       (proposal, conversation, starts, ends, name, contact, lunex.now()))
    card = {"id": proposal, "service": profile["booking_service"], "starts": starts, "ends": ends,
            "timezone": profile["timezone"], "name": name, "french": ctx["french"]}
    when = spoken_time(starts, ZoneInfo(profile["timezone"]), ctx["french"])
    say = (f"C'est noté, {name} : {profile['booking_service']} {when}. Appuyez sur « Confirmer le rendez-vous » "
           "ci-dessous pour réserver." if ctx["french"] else
           f"Got it, {name}: {profile['booking_service']} on {when}. Press Confirm booking below to book it.")
    return ({"status": "awaiting_customer_confirmation", "time": _when(starts, ZoneInfo(profile["timezone"])),
             "say": say}, [{"proposal": card}])


def _once(lunex, connection, conversation, action):
    return connection.execute("INSERT OR IGNORE INTO agent_actions VALUES (?,?,?)",
                              (conversation, action, lunex.now())).rowcount == 1


def request_callback(lunex, connection, ctx, args):
    name = str(args.get("name") or "").strip()[:100]
    reason = str(args.get("reason") or "").strip()[:500]
    if not name or not reason:
        return {"error": "Ask for the customer's name and what they need."}, []
    contact, problem = _contact(lunex, args.get("contact"), ctx["said"])
    if problem:
        return {"error": problem}, []
    if not _once(lunex, connection, ctx["conversation"], "callback"):
        return {"status": "already_requested", "instruction": "A callback is already recorded for this chat."}, []
    request_id = lunex.new_id()
    connection.execute("INSERT INTO customer_requests (id,business,name,contact,details,created) VALUES (?,?,?,?,?,?)",
                       (request_id, ctx["business"], name, contact, f"Callback requested via AI receptionist: {reason}",
                        lunex.now()))
    lunex.link_intake_chat(connection, request_id, ctx["slug"], ctx["conversation"])
    say = (f"C'est transmis : l'équipe vous recontactera au {contact}." if ctx["french"] else
           f"Done. The team has your request and will contact you at {contact}.")
    return {"status": "recorded", "say": say}, [{"recorded": "callback"}]


def capture_lead(lunex, connection, ctx, args):
    name = str(args.get("name") or "").strip()[:100]
    service = str(args.get("service") or "").strip()[:150]
    notes = str(args.get("notes") or "").strip()[:900]
    if not name or not service:
        return {"error": "Ask for the customer's name and the service they want."}, []
    contact, problem = _contact(lunex, args.get("contact"), ctx["said"])
    if problem:
        return {"error": problem}, []
    if not _once(lunex, connection, ctx["conversation"], "lead"):
        return {"status": "already_saved"}, []
    connection.execute(
        """INSERT INTO leads VALUES (?,?,?,?,?,'new',?,?)
           ON CONFLICT(business,contact) DO UPDATE SET service=excluded.service,
           notes=leads.notes || char(10) || excluded.notes""",
        (lunex.new_id(), ctx["business"], name, contact, service,
         ("From AI receptionist chat. " + notes).strip(), lunex.now()))
    say = ("Merci, c'est noté. L'équipe reviendra vers vous rapidement." if ctx["french"] else
           "Thanks, noted. The team will follow up with you shortly.")
    return {"status": "saved", "say": say}, [{"recorded": "lead"}]


TOOLS = {"check_availability": check_availability, "book_appointment": book_appointment,
         "request_callback": request_callback, "capture_lead": capture_lead}


def run_tool(lunex, ctx, call):
    """Run one tool call in its own transaction. Returns (result for the model, events for the browser)."""
    handler = TOOLS.get(call["name"])
    if handler is None or call["name"] not in ctx["allowed"]:
        return {"error": "Unknown tool."}, []
    with lunex.db() as connection:
        connection.execute("BEGIN IMMEDIATE")
        return handler(lunex, connection, ctx, call["arguments"])


def offered_slots(lunex, ctx):
    """Slots offered earlier in this chat that are still free, so later turns can book them by id."""
    zone = ZoneInfo(ctx["profile"]["timezone"])
    with lunex.db() as connection:
        rows = connection.execute("SELECT slot_id,starts,ends FROM agent_offers WHERE conversation=? ORDER BY starts",
                                  (ctx["conversation"],)).fetchall()
        free = dict(lunex.public_slots(ctx["profile"], lunex.now()))
        return [{"slot_id": row["slot_id"], "time": _when(row["starts"], zone), "starts": row["starts"]} for row in rows
                if free.get(row["starts"]) == row["ends"]
                and not lunex.overlaps(connection, ctx["business"], row["starts"], row["ends"])][-MAX_OFFERS:]


CONTACT = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+|\+?\d[\d ().-]{6,}\d")
ORDINALS = {0: r"\b(?:first|1st|premier|première|1er)\b", 1: r"\b(?:second|2nd|deuxième|seconde|2e)\b",
            2: r"\b(?:third|3rd|troisième|3e)\b"}


def picked_slot(lunex, ctx, offered):
    """The offered slot the customer's message refers to (by time or by 'the first one'), if exactly one."""
    message = ctx["message"].casefold()
    zone = ZoneInfo(ctx["profile"]["timezone"])
    matches = []
    for item in offered:
        local = datetime.fromtimestamp(item["starts"], zone)
        hour = {f"{local:%H:%M}", f"{local.hour}:{local:%M}", f"{local.hour}h{local:%M}", f"{local.hour}h"}
        if local.minute == 0:
            hour |= {f"{local.hour} am", f"{local.hour}am"} if local.hour < 12 else {f"{local.hour - 12}pm", f"{local.hour - 12} pm"}
        if any(re.search(rf"(?<![\d:]){re.escape(text)}(?![\d])", message) for text in hour):
            matches.append(item)
    if len(matches) > 1:
        days = [item for item in matches if any(
            name in message for name in (datetime.fromtimestamp(item["starts"], zone).strftime("%A").casefold(),
                                         FR_DAYS[datetime.fromtimestamp(item["starts"], zone).weekday()],
                                         f" {datetime.fromtimestamp(item['starts'], zone).day} "))]
        matches = days
    if not matches:
        latest = offered[-3:] if len(offered) >= 3 else offered
        matches = [latest[index] for index, pattern in ORDINALS.items()
                   if index < len(latest) and re.search(pattern, message)]
    return matches[0] if len(matches) == 1 else None


def agent_reply(lunex, ctx, messages):
    """Run the tool loop. Yields browser events; the last text reply is returned via ctx['reply']."""
    tools = tools_for(ctx["facts"])
    ctx["allowed"] = {tool["function"]["name"] for tool in tools}
    offered = offered_slots(lunex, ctx)
    pick = picked_slot(lunex, ctx, offered) if offered and "book_appointment" in ctx["allowed"] else None
    if pick:
        with lunex.db() as connection:
            connection.execute("INSERT OR REPLACE INTO agent_picks VALUES (?,?)", (ctx["conversation"], pick["slot_id"]))
        if not CONTACT.search(ctx["message"]):
            # The customer chose a time: ask for the details directly instead of another model round.
            when = spoken_time(pick["starts"], ZoneInfo(ctx["profile"]["timezone"]), ctx["french"])
            ctx["reply"] = (f"Parfait, {when}. À quel nom, et avec quel e-mail ou téléphone ?" if ctx["french"] else
                            f"Great, {when}. What name and email or phone number should I put on the booking?")
            return
    if offered:
        listed = [{"slot_id": item["slot_id"], "time": item["time"]} for item in offered]
        note = ""
        with lunex.db() as connection:
            chosen = connection.execute("SELECT slot_id FROM agent_picks WHERE conversation=?",
                                        (ctx["conversation"],)).fetchone()
        if chosen:
            note = f" The customer already chose slot {chosen[0]}; once you have their name and contact, book it."
        messages[0] = {**messages[0], "content": messages[0]["content"] + "\nTimes already offered in this chat "
                       "(use these slot ids with book_appointment): " + json.dumps(listed, ensure_ascii=False) + note}
    for _ in range(MAX_ROUNDS):
        result = lunex.provider.complete(messages, tools)
        if not result["tool_calls"]:
            ctx["reply"] = result["content"].strip()
            return
        messages.append({"role": "assistant", "content": result["content"], "tool_calls": result["tool_calls"]})
        replies = []
        for call in result["tool_calls"]:
            output, events = run_tool(lunex, ctx, call)
            yield from events
            replies.append(output.pop("say", None))
            messages.append({"role": "tool", "tool_call_id": call["id"], "name": call["name"],
                             "content": json.dumps(output, ensure_ascii=False)})
        # When every tool succeeded with a ready reply, answer without another (slow) model round.
        if all(replies):
            ctx["reply"] = " ".join(replies)
            return
    ctx["reply"] = ""
