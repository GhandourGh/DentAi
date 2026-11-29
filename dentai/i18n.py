"""Conversation language (English / French) and the fixed sentences the code says itself.

Why in code: the LLM agents are told which language to use, but many replies are fixed text (booking
questions, guardrails, handoff). A French patient who gets "May I have your full name, please?" after
writing in French feels they are talking to a broken form, not a receptionist.

The language is a property of the CONVERSATION, not of one message: "Claire Martin", "10h" or "ok"
carry no language, so they keep the language the patient was already using.
"""
import re

FRENCH_CUES = re.compile(
    r"\b(?:bonjour|bonsoir|salut|merci|combien|co[uû]te|vous|est-ce|rendez-vous|rdv|quel(?:le)?s?|je|j'ai|"
    r"voudrais|mon|ma|mes|les|des|pour|avec|dent|dents|ouvert|ouverts|prix|tarif|svp|oui|non|d[ée]tartrage|"
    r"samedi|dimanche|lundi|mardi|mercredi|jeudi|vendredi|demain|aujourd'hui|matin|soir|annuler|mal)\b",
    re.IGNORECASE)
ENGLISH_CUES = re.compile(
    r"\b(?:the|is|are|do|does|you|your|my|how|what|when|where|can|could|would|want|need|book|price|hi|hello|"
    r"thanks|please|tooth|teeth|have|open|much)\b", re.IGNORECASE)
ACCENTS = re.compile(r"[éèêàâçùûœ]")


def detect(message: str, previous: str = "en") -> str:
    """'fr' or 'en'; messages without clear cues keep the previous language."""
    fr = len(FRENCH_CUES.findall(message)) + (2 if ACCENTS.search(message) else 0)
    en = len(ENGLISH_CUES.findall(message))
    if fr > en and fr >= 1:
        return "fr"
    if en > fr and en >= 1:
        return "en"
    return previous


LANG_RULE = {"fr": "Réponds entièrement en français.", "en": "Reply in English."}

TEXT = {
    "ask_name": {"en": "May I have your full name, please?",
                 "fr": "Puis-je avoir votre nom complet, s'il vous plaît ?"},
    "ask_treatment": {"en": "What is the appointment for? For example a check-up, a cleaning, a filling or whitening.",
                      "fr": "C'est pour quel soin ? Par exemple un contrôle, un détartrage, un soin de carie ou un blanchiment."},
    "ask_date": {"en": "Which day would suit you?", "fr": "Quel jour vous conviendrait ?"},
    "ask_time": {"en": "What time would suit you?", "fr": "À quelle heure ?"},
    "ask_phone": {"en": "Last thing: what mobile number should we text your reminder to?",
                  "fr": "Dernière chose : à quel numéro de portable pouvons-nous envoyer votre rappel par SMS ?"},
    "bad_phone": {"en": "Sorry, that doesn't look like a phone number. Could you type it like 06 12 34 56 78?",
                  "fr": "Désolé, ce numéro ne semble pas valide. Pouvez-vous l'écrire comme ceci : 06 12 34 56 78 ?"},
    "thanks_name": {"en": "Thank you, {name}.", "fr": "Merci, {name}."},
    "noted_treatment": {"en": "A {treatment}, noted.", "fr": "C'est noté pour : {treatment}."},
    "noted_day": {"en": "{day}, noted.", "fr": "C'est noté pour le {day}."},
    "late": {"en": "Thank you for letting me know. If you're more than 15 minutes late, we may need to move your appointment to another time. I can't confirm it from here, so please call us on +33 1 23 45 67 89.",
             "fr": "Merci de me prévenir. Si vous avez plus de 15 minutes de retard, nous devrons peut-être déplacer votre rendez-vous. Je ne peux pas vous le confirmer ici, appelez-nous au +33 1 23 45 67 89."},
    "complaint": {"en": "I'm really sorry about that, it shouldn't happen. I've flagged it to the team so that someone calls you back as a priority. Could you leave your name and phone number?",
                  "fr": "Je suis vraiment désolé, cela n'aurait pas dû arriver. J'ai signalé votre demande à l'équipe pour qu'on vous rappelle en priorité. Pouvez-vous me laisser votre nom et votre numéro de téléphone ?"},
    "noted_time": {"en": "Noted, {time}.", "fr": "C'est noté pour {time}."},
    "free_times": {"en": "On {day} I have {slots} free. Which one suits you?",
                   "fr": "Le {day}, j'ai {slots} de libre. Lequel vous convient ?"},
    "free_times_pref": {"en": "In the {pref} on {day} I have {slots}. Which one suits you?",
                        "fr": "Le {day} {pref}, j'ai {slots}. Lequel vous convient ?"},
    "many_times": {"en": "On {day} I have {n} free times. Which one suits you?",
                   "fr": "Le {day}, j'ai {n} créneaux libres. Lequel vous convient ?"},
    "many_times_pref": {"en": "In the {pref} on {day} I have {n} free times. Which one suits you?",
                        "fr": "Le {day} {pref}, j'ai {n} créneaux libres. Lequel vous convient ?"},
    "closest_times": {"en": "The closest free times on {day} are: {slots}. You can also choose another free time.",
                      "fr": "Les créneaux libres les plus proches le {day} : {slots}. Vous pouvez aussi choisir un autre créneau libre."},
    "none_in_period": {"en": "I have nothing free in the {pref} on {day}.",
                       "fr": "Je n'ai rien de libre le {day} {pref}."},
    "past_time": {"en": "Sorry, {time} has already passed today.", "fr": "Désolé, {time} est déjà passé aujourd'hui."},
    "day_full": {"en": "I have no free times left on {day}. For example, I have {opts}. Which day would suit you?",
                 "fr": "Je n'ai plus de créneau libre le {day}. Par exemple, j'ai : {opts}. Quel jour vous conviendrait ?"},
    "taken": {"en": "Sorry, {time} is already taken.", "fr": "Désolé, {time} est déjà pris."},
    "bad_date": {"en": "Sorry, I didn't catch the day. Could you tell me a day like 'Thursday' or '03/12', or pick one below?",
                 "fr": "Pardon, je n'ai pas compris le jour. Pouvez-vous me donner un jour comme « jeudi » ou « 03/12 », ou en choisir un ci-dessous ?"},
    "past_date": {"en": "That date has already passed. Which day would suit you?",
                  "fr": "Cette date est déjà passée. Quel jour vous conviendrait ?"},
    "closed_day": {"en": "We're closed on {day}s. Which other day would suit you?",
                   "fr": "Nous sommes fermés le {day}. Quel autre jour vous conviendrait ?"},
    "outside_hours": {"en": "On {day}s we're open {open}–{close}.", "fr": "Le {day}, nous sommes ouverts de {open} à {close}."},
    "lunch": {"en": "We don't take appointments between 13:00 and 14:00 (lunch break).",
              "fr": "Nous ne prenons pas de rendez-vous entre 13h et 14h (pause déjeuner)."},
    "ask_ref_cancel": {"en": "Of course, I can cancel it. What is your booking reference? It looks like DA-1234.",
                       "fr": "Bien sûr, je peux l'annuler. Quelle est votre référence de réservation ? Elle ressemble à DA-1234."},
    "ask_ref_move": {"en": "Of course, I can move it. What is your booking reference? It looks like DA-1234.",
                     "fr": "Bien sûr, je peux le déplacer. Quelle est votre référence de réservation ? Elle ressemble à DA-1234."},
    "which_action": {"en": "I haven't changed anything. Would you like to move or cancel booking {ref}?",
                     "fr": "Je n'ai rien modifié. Souhaitez-vous déplacer ou annuler la réservation {ref} ?"},
    "not_cancelled": {"en": "Don't worry, I haven't cancelled anything. What can I do for you?",
                      "fr": "Rassurez-vous, je n'ai rien annulé. Que puis-je faire pour vous ?"},
    "ref_not_found": {"en": "I couldn't find booking {ref}. Could you check the reference? You can also call us on +33 1 23 45 67 89.",
                      "fr": "Je ne trouve pas la réservation {ref}. Pouvez-vous vérifier la référence ? Vous pouvez aussi nous appeler au +33 1 23 45 67 89."},
    "cancelled": {"en": "Done: your {treatment} appointment on {date} at {time} ({ref}) is cancelled. Thank you for letting us know.",
                  "fr": "C'est fait : votre rendez-vous ({treatment}) du {date} à {time} ({ref}) est annulé. Merci de nous avoir prévenus."},
    "moving": {"en": "I found your {treatment} appointment on {date} at {time} ({ref}). I'll keep it until we've found the new slot.",
               "fr": "J'ai trouvé votre rendez-vous ({treatment}) du {date} à {time} ({ref}). Je le garde jusqu'à ce qu'on ait trouvé le nouveau créneau."},
    "name_updated": {"en": "Thank you, {name}. I've put booking {ref} under your name.",
                     "fr": "Merci, {name}. J'ai mis la réservation {ref} à votre nom."},
    "moved": {"en": "Your old appointment ({ref}) has been cancelled.", "fr": "Votre ancien rendez-vous ({ref}) est annulé."},
    "handoff": {"en": "Of course. I've asked a member of our team to call you back as soon as possible. Could you leave your name and phone number?",
                "fr": "Bien sûr. J'ai demandé à un membre de l'équipe de vous rappeler dès que possible. Pouvez-vous me laisser votre nom et votre numéro de téléphone ?"},
    "injection": {"en": "I'm DentAi, the clinic's assistant, and I can only help with questions about the clinic, appointments and dental emergencies. How can I help you with that?",
                  "fr": "Je suis DentAi, l'assistant du cabinet, et je ne peux vous aider que pour des questions sur le cabinet, les rendez-vous et les urgences dentaires. Que puis-je faire pour vous ?"},
    "medical": {"en": "I can't give medical advice, diagnoses or medication doses; a dentist needs to examine you. Would you like me to book an appointment? If you have severe pain, swelling or bleeding, tell me and I'll treat it as urgent.",
                "fr": "Je ne peux pas donner d'avis médical, de diagnostic ni de posologie ; un dentiste doit vous examiner. Voulez-vous que je vous prenne un rendez-vous ? En cas de douleur forte, de gonflement ou de saignement, dites-le-moi et je le traiterai comme une urgence."},
    "identity": {"en": "I'm DentAi, the clinic's AI assistant, not a person. I can answer questions, book appointments and help with dental emergencies, and a member of our team can call you back whenever you like.",
                 "fr": "Je suis DentAi, l'assistant IA du cabinet, pas une personne. Je peux répondre à vos questions, prendre vos rendez-vous et vous aider en cas d'urgence dentaire, et un membre de l'équipe peut vous rappeler quand vous le souhaitez."},
    "contact_saved": {"en": "Thank you{name}. Our team will call you on {phone} as soon as possible.",
                      "fr": "Merci{name}. Notre équipe va vous rappeler au {phone} dès que possible."},
    "contact_name_only": {"en": "Thank you{name}. Could you also give me a phone number so our team can call you back?",
                          "fr": "Merci{name}. Pouvez-vous aussi me donner un numéro de téléphone pour que l'équipe vous rappelle ?"},
}

# Simple greetings, thanks and goodbyes: written here, so they need no model call. Several versions of each, so
# the same sentence is not repeated; anything else ("I love you", jokes, questions) still goes to the model.
SMALL_TALK_REPLIES = {
    "greeting": {"en": ["Hello! How can I help you today?", "Hi there! What can I do for you?",
                        "Hello again! Is there anything you'd like to know or book?"],
                 "fr": ["Bonjour ! Comment puis-je vous aider ?", "Bonjour ! Que puis-je faire pour vous ?",
                        "Rebonjour ! Souhaitez-vous un renseignement ou un rendez-vous ?"]},
    "thanks": {"en": ["You're welcome!", "My pleasure!", "Happy to help!"],
               "fr": ["Je vous en prie !", "Avec plaisir !", "Ravi d'avoir pu vous aider !"]},
    "bye": {"en": ["Goodbye, and have a lovely day!", "Take care, goodbye!", "Bye for now, have a great day!"],
            "fr": ["Au revoir et bonne journée !", "À bientôt, prenez soin de vous !", "Au revoir, excellente journée !"]},
    "bye_unfinished": {"en": ["Your appointment isn't booked yet, but you can come back anytime. Have a lovely day!"],
                       "fr": ["Votre rendez-vous n'est pas encore réservé, mais vous pouvez revenir quand vous voulez. Bonne journée !"]},
}

# What the app shows while DentAi works (never advice or facts)
STATUS = {
    "routing": {"en": "Reading your message…", "fr": "Je lis votre message…"},
    "searching": {"en": "Searching the clinic's documents…", "fr": "Je cherche dans les documents du cabinet…"},
    "writing": {"en": "Writing the answer…", "fr": "Je rédige la réponse…"},
    "checking": {"en": "Checking the answer against the documents…", "fr": "Je vérifie la réponse dans les documents…"},
    "correcting": {"en": "Correcting the answer…", "fr": "Je corrige la réponse…"},
    "booking": {"en": "Checking the calendar…", "fr": "Je consulte l'agenda…"},
    "triage": {"en": "Preparing your reply…", "fr": "Je prépare votre réponse…"},
    "busy": {"en": "The local model is answering another message. Yours is next in line…",
             "fr": "Le modèle local répond à un autre message. Le vôtre est le suivant…"},
    "chat": {"en": "Writing a reply…", "fr": "J'écris une réponse…"},
}
ERROR = {"en": "Sorry, something went wrong. Please try again, or call us on +33 1 23 45 67 89. "
               "In a life-threatening emergency, call 15 or 112.",
         "fr": "Désolé, une erreur est survenue. Réessayez ou appelez-nous au +33 1 23 45 67 89. "
               "En cas d'urgence vitale, appelez le 15 ou le 112."}

TREATMENT_FR = {"check-up": "contrôle", "cleaning": "détartrage", "filling": "soin de carie", "root canal": "dévitalisation",
                "extraction": "extraction", "whitening": "blanchiment", "crown": "couronne", "aligners": "aligneurs",
                "consultation": "consultation"}
DAY_FR = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MONTH_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
            "novembre", "décembre"]


def t(key: str, lang: str = "en", **kw) -> str:
    entry = TEXT[key]
    return entry.get(lang, entry["en"]).format(**kw)


def day(d, lang: str = "en") -> str:
    """'Tuesday 01 December' / 'mardi 1 décembre'."""
    if lang == "fr":
        return f"{DAY_FR[d.weekday()]} {d.day} {MONTH_FR[d.month - 1]}"
    return d.strftime("%A %d %B")


def treatment(name: str, lang: str = "en") -> str:
    return TREATMENT_FR.get(name, name) if lang == "fr" else name


def join(items: list[str], lang: str = "en") -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + (" ou " if lang == "fr" else " or ") + items[-1]
