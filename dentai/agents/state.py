"""Conversation state shared by all agents (one per patient conversation)."""
from dataclasses import dataclass, field


@dataclass
class Turn:
    role: str      # "patient" or "assistant"
    text: str
    agent: str = ""


@dataclass
class ConversationState:
    history: list[Turn] = field(default_factory=list)
    patient_name: str = ""
    phone: str = ""
    booking: dict = field(default_factory=dict)   # treatment, date, time
    booking_done: bool = False
    urgency: str = "none"                        # none / non-urgent / urgent / life-threatening
    handoff: bool = False
    intents: list[str] = field(default_factory=list)
    events: list[str] = field(default_factory=list)   # things the code did, for the staff summary
    lang: str = "en"                             # conversation language, "en" or "fr" (see dentai/i18n.py)

    def earlier(self, message: str, last: int, limit: int = 400) -> str:
        """The turns BEFORE `message` (which prompts add separately, so it is not sent twice). Long turns, such as a
        booking confirmation, are shortened so the prompt cannot grow without limit."""
        turns = self.history
        if turns and turns[-1].role == "patient" and turns[-1].text == message:
            turns = turns[:-1]
        return "\n".join(f"{t.role}: {t.text if len(t.text) <= limit else t.text[:limit] + '…'}" for t in turns[-last:])

    def transcript(self, last: int = 12) -> str:
        return "\n".join(f"{t.role}: {t.text}" for t in self.history[-last:])
