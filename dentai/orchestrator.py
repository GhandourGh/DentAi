"""The main pipeline: Router -> (RAG) -> specialised agent -> Evaluator -> reply.

    from dentai.orchestrator import Receptionist
    bot = Receptionist()
    out = bot.chat("How much is a cleaning?")
    print(out["reply"]); print(bot.summary())
"""
import re
import time
import uuid
from typing import Callable

from dentai import guardrails, i18n
from dentai.agents import booking_agent, chat_agent, evaluator_agent, info_agent, router_agent, summary_agent, triage_agent
from dentai.agents.state import ConversationState, Turn
from dentai.llm import costs, providers, semantic_cache
from dentai.llm.router import LLMRouter

# "Can I speak to a human?" is a handoff request; "Am I talking to a real person?" is a question (Info answers it).
HUMAN_REQUEST = re.compile(
    r"\b(?:speak|talk|chat)\s+(?:to|with)\s+(?:a\s+|an\s+|the\s+|someone\s+from\s+)?(?:human|real person|person|staff|receptionist|someone|dentist)\b"
    r"|\b(?:call me back|human please|need a human|want a human|transfer me)\b", re.IGNORECASE)

# "Are you a robot?" always gets the same honest answer, decided by code: a 7B model answered
# "No, I'm not a robot" in our test. Telling people they talk to an AI must not depend on a model's mood.
IDENTITY = re.compile(
    r"\b(?:are you (?:a |an )?(?:robot|bot|ai|machine|human|real|person|chatbot)"
    r"|am i (?:talking|speaking|chatting) (?:to|with) (?:a |an )?(?:real person|human|person|bot|robot|machine|ai)"
    r"|is this (?:a |an )?(?:bot|robot|human|real person|ai)|who am i talking to"
    r"|(?:t'es|tu es|vous [êe]tes|[êe]tes[- ]vous) (?:un |une )?(?:robot|humain|ia|vraie personne|personne r[ée]elle))",
    re.IGNORECASE)
COMPLAINT = re.compile(
    r"\b(?:ridiculous|unacceptable|outrageous|disgusting|terrible service|worst|fed up|annoyed|furious|angry|"
    r"complain|complaint|still waiting|been waiting|nobody (?:called|answered)|no one (?:called|answered)|"
    r"inadmissible|scandaleux|j'attends depuis|personne ne)\b", re.IGNORECASE)
NAME_IN = re.compile(r"(?i:my name is|i am|i'm|this is|it's|je m'appelle|je suis|c'est)\s+([A-ZÀ-Ý][a-zà-ÿ'-]+(?:\s[A-ZÀ-Ý][a-zà-ÿ'-]+)?)")

GREETING = ("Hello, I'm DentAi, the AI assistant of DentAi Dental Clinic. I can answer questions, "
            "take booking requests and help with dental emergencies. How can I help you today?")


class Receptionist:
    def __init__(self):
        self.state = ConversationState()
        self.llm = LLMRouter()

    def chat(self, message: str, on_event: Callable[[str, str], None] | None = None) -> dict:
        """Answer one message. on_event("status", text) reports progress; on_event("text", reply so far) streams
        small talk only. Info, Booking and Triage replies are returned complete, after their checks."""
        t0, first = time.perf_counter(), []
        self.llm.request_id = uuid.uuid4().hex[:12]
        calls_before = len(self.llm.session_log)

        def relay(kind: str, value: str) -> None:
            if kind == "status" and value in i18n.STATUS:
                value = i18n.STATUS[value][self.state.lang]
            if kind == "text" and not first:
                first.append(time.perf_counter() - t0)
            if on_event:
                on_event(kind, value)

        self.llm.on_event = relay if on_event else None
        try:
            with providers.block_gemini(self.llm.local_only):     # Local mode: refused at the API call itself too
                out = self._chat(message)
        finally:
            self.llm.on_event = None
        total = time.perf_counter() - t0
        calls = self.llm.session_log[calls_before:]
        out.update(session_id=self.llm.session_id, request_id=self.llm.request_id)
        costs.log_request({
            "session_id": self.llm.session_id, "request_id": self.llm.request_id, "mode": self.llm.scope.split(":")[0],
            "agent": out["agent"], "agents": out["agents"], "intent": out.get("intent"),
            "llm_calls": sum(c.tier in ("local", "cheap", "strong") and not c.cached for c in calls),
            "queue_s": round(sum(c.queue_s for c in calls), 3),
            "first_text_s": round(first[0] if first else total, 3), "total_s": round(total, 3)})
        return out

    def _status(self, key: str) -> None:
        self.llm.emit("status", key)

    def _chat(self, message: str) -> dict:
        s = self.state
        message = triage_agent.straight(message)
        s.history.append(Turn("patient", message))
        s.lang = i18n.detect(message, s.lang)
        trace = [f"Language: {s.lang}"]
        agents: list[str] = []   # the agents that really ran for this message, in order

        def fixed(reply: str, agent: str, intent: str, note: str) -> dict:
            s.history.append(Turn("assistant", reply, agent))
            return {"reply": reply, "agent": agent, "intent": intent, "sources": [], "trace": trace + [note],
                    "choices": None, "citations": [], "agents": agents}

        # Who to call: DentAi cannot contact the team, so it never promises a call or asks for a number for one.
        # After an emergency, the approved instructions for that level are repeated instead.
        who = triage_agent.WHO_TO_CALL.get(s.urgency, {}).get(s.lang) or i18n.t("call_clinic", s.lang)

        blocked = guardrails.screen(message)
        urgent = router_agent.red_flag(message) or triage_agent.classify(router_agent.NOT_BODY.sub(" ", message)) != "non-urgent"
        if blocked and not urgent:   # "I can't swallow, what dose...?" goes to triage
            s.intents.append("blocked")
            key = "injection" if blocked == guardrails.INJECTION_REPLY else "medical"
            return fixed(i18n.t(key, s.lang), "Guardrail", "other", "Guardrail: fixed safe reply, no LLM call")

        # Symptoms come before every fixed reply below: "My face is swollen, call me back" used to skip triage.
        symptom = router_agent.has_symptom(message)
        identity, complaint, human = (bool(p.search(message)) for p in (IDENTITY, COMPLAINT, HUMAN_REQUEST))

        if identity and not symptom:
            s.intents.append("info")
            return fixed(i18n.t("identity", s.lang), "Info", "info", "Identity question: fixed honest AI disclosure")

        if complaint and not symptom:
            # An upset patient gets a sincere apology and who to call, not small talk
            s.handoff = True
            s.intents.append("complaint")
            s.events.append("complaint: told who to call")
            return fixed(i18n.t("complaint", s.lang, who=who), "Router", "handoff", "Complaint: apology + who to call")

        if human and not symptom:
            s.handoff = True
            s.intents.append("handoff")
            return fixed(i18n.t("handoff", s.lang, who=who), "Router", "handoff", "Asked for a person: told who to call")

        # After an emergency or a handoff, a name / phone number gets who to call again,
        # not the start of a booking (seen in test: "my name is Tom, 06 12..." got "what is the appointment for?")
        phone = guardrails.PHONE.search(message)
        name = NAME_IN.search(message)
        waiting_contact = s.handoff and not (s.booking.get("_awaiting") and not s.booking_done)
        contact = bool(waiting_contact and (phone or name))
        if contact and not symptom:
            if name:
                s.patient_name = name.group(1)
            elif phone:  # "Marie, 06 11 22 33 44": the words before the number are the name
                bare = booking_agent._looks_like_name(message[:phone.start()].strip(" ,;:-"))
                if bare:
                    s.patient_name = bare
            if phone:
                s.phone = phone.group(0)
            first = f", {s.patient_name.split()[0]}" if s.patient_name else ""
            s.intents.append("contact")
            return fixed(i18n.t("contact_noted", s.lang, name=first, who=who), "Triage" if s.urgency in
                         ("urgent", "life-threatening") else "Router", "contact", "Contact details given: told who to call")

        if router_agent.is_running_late(message, s):
            s.intents.append("info")
            out = fixed(i18n.t("late", s.lang), "Info", "info", "Running late: fixed reply from the late policy")
            return {**out, "citations": ["Cancellation policy"]}

        agents.append("Router")
        self._status("routing")
        symptom_first = symptom and bool(identity or complaint or human or contact or blocked)
        if symptom_first:
            r = {"intent": "emergency", "by": "safety rule (symptoms first)"}
        else:
            r = router_agent.route(message, s, self.llm)
        intent = r["intent"]
        s.intents.append(intent)
        trace.append(f"Router -> {intent} (by {r['by']})")
        sources, choices, citations, checked, appointment, triage_level = [], None, [], False, None, None

        in_emergency = s.urgency in ("urgent", "life-threatening")
        small_talk = router_agent.SMALL_TALK.fullmatch(message.lower().strip(" !.?"))
        no_new_symptom = triage_agent.classify(message) == "non-urgent" and not router_agent.red_flag(message)
        if in_emergency and not symptom_first and not small_talk and no_new_symptom and intent in ("info", "other", "emergency"):
            # Follow-up question during an emergency ("what do I do with the tooth?"): answer from the triage
            # script only, never from the general documents or the model's own medical knowledge.
            self._status("triage")
            res = triage_agent.follow_up(message, s, self.llm)
            agent, reply = "Triage", res["reply"]
            trace.append("Emergency follow-up: answered from the triage script only")
        elif intent == "emergency":
            self._status("triage")
            res = triage_agent.handle(message, s, self.llm)
            agent, reply = "Triage", res["reply"]
            if symptom_first and res["level"] == "non-urgent":     # mild: also answer what they asked
                if identity:
                    reply += " " + i18n.t("identity", s.lang)
                elif human or complaint:
                    s.handoff = True
                    reply += " " + i18n.t("call_clinic", s.lang)
            triage_level = res["level"]
            trace.append(f"Triage level: {res['level']}, human handoff: {s.handoff}")
        elif intent == "booking":
            self._status("booking")
            res = booking_agent.handle(message, s, self.llm)
            agent, reply, choices = "Booking", res["reply"], res.get("choices")
            appointment = res.get("appointment")
            trace.append(f"Booking slots: { {k: v for k, v in s.booking.items() if not k.startswith('_')} }")
        elif intent == "info":
            fact = info_agent.answer_fact(message, s)
            if fact:
                verdict = evaluator_agent.check_fact(fact["reply"], fact["context"])
                trace.append(f"Exact fact ({fact['kind']}): read from {[x['source'] for x in fact['sources']]}, 0 LLM calls")
                trace.append(f"Evaluator: passed={verdict['passed']} ({verdict['reason']})")
                checked = True
                if not verdict["passed"]:
                    fact = None      # never shown: the normal pipeline answers instead
            first_question = len(s.history) == 1
            use_cache = first_question and self.llm.cache_enabled and s.lang == "en"   # cache holds English answers
            scope = self.llm.scope
            source_version = semantic_cache.version() if use_cache and not fact else None
            hit = semantic_cache.lookup(message, scope, source_version=source_version) if source_version else None
            if fact:
                agent, reply, sources, citations = "Info", fact["reply"], fact["sources"], fact["citations"]
            elif hit:
                agent, reply = "Info", hit["answer"]
                self.llm.log_cache_hit("Info", "info", f"semantic cache (distance {hit['distance']}, "
                                                       f"same as: '{hit['original']}')")
                trace.append(f"Semantic cache hit: '{hit['original']}' (distance {hit['distance']}), 0 LLM calls")
            else:
                self._status("searching")
                res = info_agent.answer(message, s, self.llm)
                agent, reply, sources = "Info", res["reply"], res["sources"]
                citations = res.get("citations", [])
                if res.get("query") and res["query"] != message:
                    trace.append(f"Query rewritten: '{res['query']}'")
                trace.append(f"RAG: {len(sources)} chunks from {sorted({h['source'] for h in sources})}")
                passed = False
                if res["context"]:
                    checked = True
                    self._status("checking")
                    verdict = evaluator_agent.evaluate(reply, res["context"], self.llm)
                    passed = verdict["passed"]
                    trace.append(f"Evaluator: passed={verdict['passed']} ({verdict.get('reason', '')})")
                    if not verdict["passed"] and res["model"] == "mock":
                        reply, citations = info_agent.idk(s.lang), []     # offline rules would only repeat themselves
                    elif not verdict["passed"]:
                        # One second try, told exactly what the Evaluator found wrong: strong model in Gemini mode, the
                        # same local model in local mode. It reuses the first search (no new rewrite or retrieval).
                        self._status("correcting")
                        feedback = verdict.get("issue") or verdict.get("reason", "")
                        res = info_agent.answer(message, s, self.llm, escalate=True, feedback=feedback, prior=res)
                        verdict = evaluator_agent.evaluate(res["reply"], res["context"], self.llm)
                        passed = verdict["passed"]
                        trace.append(f"Retried once with {res['model']} + reviewer feedback ('{feedback[:80]}'). "
                                     f"Evaluator: passed={verdict['passed']} ({verdict.get('reason', '')})")
                        reply = res["reply"] if verdict["passed"] else info_agent.idk(s.lang)
                        citations = res.get("citations", []) if verdict["passed"] else []
                if passed and source_version and not info_agent.is_idk(reply):
                    semantic_cache.store_later(message, reply, scope, source_version=source_version)
        else:
            pending = s.booking.get("_awaiting", "") if not s.booking_done else ""
            question = booking_agent.question(pending, s.lang) if pending else ""
            self._status("chat")
            res = chat_agent.reply(message, s, self.llm, pending_question=question,
                                   stream=router_agent.may_stream(message, s))
            agent, reply = "Chat", res["reply"]
            choices = booking_agent.choices_for(s) if pending else None
            trace.append(f"Chat agent ({res['model']})" + (f", booking still waiting for: {pending}" if pending else ""))

        if agent == "Chat" and triage_agent.false_promise(reply) or agent == "Info" and triage_agent.CALL_PROMISE.search(reply):
            # A model promised something DentAi cannot do
            reply, citations = who, []
            trace.append("Reply replaced: it promised a call or a transfer DentAi cannot make")
        agents.append(agent)
        if checked:
            agents.append("Evaluator")
        # If we could not answer, staff must follow up
        if info_agent.is_idk(reply):
            s.handoff = True
            s.intents.append("unanswered question")
        s.history.append(Turn("assistant", reply, agent))
        if citations:
            trace.append(f"Sources (chosen by code, not the model): {', '.join(citations)}")
        return {"reply": reply, "agent": agent, "intent": intent, "sources": sources, "trace": trace,
                "choices": choices, "citations": citations, "agents": agents, "appointment": appointment,
                "triage_level": triage_level}

    def summary(self) -> str:
        self.llm.request_id = uuid.uuid4().hex[:12]
        with providers.block_gemini(self.llm.local_only):
            return summary_agent.summarize(self.state, self.llm)

    def total_cost(self) -> float:
        return round(sum(r.cost_usd for r in self.llm.session_log), 6)
