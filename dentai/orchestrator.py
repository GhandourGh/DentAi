"""The main pipeline: Router -> (RAG) -> specialised agent -> Evaluator -> reply.

    from dentai.orchestrator import Receptionist
    bot = Receptionist()
    out = bot.chat("How much is a cleaning?")
    print(out["reply"]); print(bot.summary())
"""
import re

from dentai.agents import booking_agent, evaluator_agent, info_agent, router_agent, summary_agent, triage_agent
from dentai.agents.state import ConversationState, Turn
from dentai.llm.router import LLMRouter

# "Can I speak to a human?" is a handoff request; "Am I talking to a real person?" is a question (Info answers it).
HUMAN_REQUEST = re.compile(
    r"\b(?:speak|talk|chat)\s+(?:to|with)\s+(?:a\s+|an\s+|the\s+|someone\s+from\s+)?(?:human|real person|person|staff|receptionist|someone|dentist)\b"
    r"|\b(?:call me back|human please|need a human|want a human|transfer me)\b", re.IGNORECASE)

GREETING = ("Hello, I'm DentAi, the AI assistant of DentAi Dental Clinic. I can answer questions, "
            "take booking requests and help with dental emergencies. How can I help you today?")
OTHER_REPLY = ("I can help with questions about our clinic, prices and treatments, booking appointments, "
               "or dental emergencies. You can also ask to speak to a human at any time.")


class Receptionist:
    def __init__(self):
        self.state = ConversationState()
        self.llm = LLMRouter()

    def chat(self, message: str) -> dict:
        s = self.state
        s.history.append(Turn("patient", message))
        trace = []

        if HUMAN_REQUEST.search(message):
            s.handoff = True
            s.intents.append("handoff")
            out = {"reply": "Of course. I've asked a member of our staff to call you back as soon as possible. "
                            "Could you leave your name and phone number?", "agent": "Router", "trace": ["handoff requested"]}
            s.history.append(Turn("assistant", out["reply"], "Router"))
            return out

        r = router_agent.route(message, s, self.llm)
        intent = r["intent"]
        s.intents.append(intent)
        trace.append(f"Router -> {intent} (by {r['by']})")
        sources = []

        if intent == "emergency":
            res = triage_agent.handle(message, s, self.llm)
            agent, reply = "Triage", res["reply"]
            trace.append(f"Triage level: {res['level']}, human handoff: {res['handoff']}")
        elif intent == "booking":
            res = booking_agent.handle(message, s, self.llm)
            agent, reply = "Booking", res["reply"]
            trace.append(f"Booking slots: { {k: v for k, v in s.booking.items() if not k.startswith('_')} }")
        elif intent == "info":
            res = info_agent.answer(message, s, self.llm)
            agent, reply, sources = "Info", res["reply"], res["sources"]
            trace.append(f"RAG: {len(sources)} chunks from {sorted({h['source'] for h in sources})}")
            if res["context"]:
                verdict = evaluator_agent.evaluate(reply, res["context"], self.llm)
                trace.append(f"Evaluator: passed={verdict['passed']} ({verdict.get('reason', '')})")
                if not verdict["passed"]:
                    # Second try with the strong model, then check again
                    res = info_agent.answer(message, s, self.llm, escalate=True)
                    verdict = evaluator_agent.evaluate(res["reply"], res["context"], self.llm)
                    trace.append(f"Escalated to strong model. Evaluator: passed={verdict['passed']}")
                    reply = res["reply"] if verdict["passed"] else info_agent.IDK
        else:
            agent, reply = "Router", OTHER_REPLY

        # If we could not answer and offered a callback, staff must follow up
        if "staff to call you back" in reply or "don't have that information" in reply:
            s.handoff = True
            s.intents.append("callback offered")
        s.history.append(Turn("assistant", reply, agent))
        return {"reply": reply, "agent": agent, "intent": intent, "sources": sources, "trace": trace}

    def summary(self) -> str:
        return summary_agent.summarize(self.state, self.llm)

    def total_cost(self) -> float:
        return round(sum(r.cost_usd for r in self.llm.session_log), 6)
