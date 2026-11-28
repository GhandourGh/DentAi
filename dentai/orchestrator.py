"""The main pipeline: Router -> (RAG) -> specialised agent -> Evaluator -> reply.

    from dentai.orchestrator import Receptionist
    bot = Receptionist()
    out = bot.chat("How much is a cleaning?")
    print(out["reply"]); print(bot.summary())
"""
import re

from dentai import guardrails
from dentai.agents import booking_agent, chat_agent, evaluator_agent, info_agent, router_agent, summary_agent, triage_agent
from dentai.agents.state import ConversationState, Turn
from dentai.llm import semantic_cache
from dentai.llm.router import LLMRouter

# "Can I speak to a human?" is a handoff request; "Am I talking to a real person?" is a question (Info answers it).
HUMAN_REQUEST = re.compile(
    r"\b(?:speak|talk|chat)\s+(?:to|with)\s+(?:a\s+|an\s+|the\s+|someone\s+from\s+)?(?:human|real person|person|staff|receptionist|someone|dentist)\b"
    r"|\b(?:call me back|human please|need a human|want a human|transfer me)\b", re.IGNORECASE)

GREETING = ("Hello, I'm DentAi, the AI assistant of DentAi Dental Clinic. I can answer questions, "
            "take booking requests and help with dental emergencies. How can I help you today?")


class Receptionist:
    def __init__(self):
        self.state = ConversationState()
        self.llm = LLMRouter()

    def chat(self, message: str) -> dict:
        s = self.state
        s.history.append(Turn("patient", message))
        trace = []

        blocked = guardrails.screen(message)
        if blocked and not router_agent.RED_FLAGS.search(message):   # symptoms always go to triage
            s.intents.append("blocked")
            s.history.append(Turn("assistant", blocked, "Guardrail"))
            return {"reply": blocked, "agent": "Guardrail", "intent": "other", "sources": [],
                    "trace": ["Guardrail: answered with a fixed safe reply, no LLM call"]}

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
        sources, choices, citations = [], None, []

        if intent == "emergency":
            res = triage_agent.handle(message, s, self.llm)
            agent, reply = "Triage", res["reply"]
            trace.append(f"Triage level: {res['level']}, human handoff: {res['handoff']}")
        elif intent == "booking":
            res = booking_agent.handle(message, s, self.llm)
            agent, reply, choices = "Booking", res["reply"], res.get("choices")
            trace.append(f"Booking slots: { {k: v for k, v in s.booking.items() if not k.startswith('_')} }")
        elif intent == "info":
            first_question = len(s.history) == 1
            hit = semantic_cache.lookup(message) if (first_question and self.llm.cache_enabled) else None
            if hit:
                agent, reply = "Info", hit["answer"]
                self.llm.log_cache_hit("Info", "info", f"semantic cache (distance {hit['distance']}, "
                                                       f"same as: '{hit['original']}')")
                trace.append(f"Semantic cache hit: '{hit['original']}' (distance {hit['distance']}), 0 LLM calls")
            else:
                res = info_agent.answer(message, s, self.llm)
                agent, reply, sources = "Info", res["reply"], res["sources"]
                citations = res.get("citations", [])
                if res.get("query") and res["query"] != message:
                    trace.append(f"Query rewritten: '{res['query']}'")
                trace.append(f"RAG: {len(sources)} chunks from {sorted({h['source'] for h in sources})}")
                passed = False
                if res["context"]:
                    verdict = evaluator_agent.evaluate(reply, res["context"], self.llm)
                    passed = verdict["passed"]
                    trace.append(f"Evaluator: passed={verdict['passed']} ({verdict.get('reason', '')})")
                    if not verdict["passed"]:
                        # Second try with the strong model, told exactly what the Evaluator found wrong
                        feedback = verdict.get("issue") or verdict.get("reason", "")
                        res = info_agent.answer(message, s, self.llm, escalate=True, feedback=feedback)
                        verdict = evaluator_agent.evaluate(res["reply"], res["context"], self.llm)
                        passed = verdict["passed"]
                        trace.append(f"Retried with strong model + reviewer feedback ('{feedback[:80]}'). "
                                     f"Evaluator: passed={verdict['passed']} ({verdict.get('reason', '')})")
                        reply = res["reply"] if verdict["passed"] else info_agent.IDK
                        citations = res.get("citations", []) if verdict["passed"] else []
                if passed and first_question and self.llm.cache_enabled and info_agent.IDK not in reply:
                    semantic_cache.store(message, reply)
        else:
            pending = s.booking.get("_awaiting", "") if not s.booking_done else ""
            question = booking_agent.QUESTIONS.get(pending, "")
            res = chat_agent.reply(message, s, self.llm, pending_question=question)
            agent, reply = "Chat", res["reply"]
            choices = booking_agent.choices_for(s) if pending else None
            trace.append(f"Chat agent ({res['model']})" + (f", booking still waiting for: {pending}" if pending else ""))

        # If we could not answer and offered a callback, staff must follow up
        if "staff to call you back" in reply or "don't have that information" in reply:
            s.handoff = True
            s.intents.append("callback offered")
        s.history.append(Turn("assistant", reply, agent))
        if citations:
            trace.append(f"Sources (chosen by code, not the model): {', '.join(citations)}")
        return {"reply": reply, "agent": agent, "intent": intent, "sources": sources, "trace": trace,
                "choices": choices, "citations": citations}

    def summary(self) -> str:
        return summary_agent.summarize(self.state, self.llm)

    def total_cost(self) -> float:
        return round(sum(r.cost_usd for r in self.llm.session_log), 6)
