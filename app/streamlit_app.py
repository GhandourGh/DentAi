"""DentAi chat UI.   Run:  streamlit run app/streamlit_app.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dentai import config  # noqa: E402
from dentai.llm import cache, semantic_cache  # noqa: E402
from dentai.orchestrator import GREETING, Receptionist  # noqa: E402

st.set_page_config(page_title="DentAi", page_icon="🦷", layout="wide")

if "bot" not in st.session_state:
    st.session_state.bot = Receptionist()
    st.session_state.messages = [{"role": "assistant", "content": GREETING, "meta": None}]
bot: Receptionist = st.session_state.bot

# ---------- Sidebar: models, cost, controls ----------
with st.sidebar:
    st.title("🦷 DentAi")
    st.caption("AI receptionist · DentAi Dental Clinic")
    if config.MOCK:
        st.warning("MOCK mode: no API key found, answers come from simple offline rules. Add GOOGLE_API_KEY to .env.")
    else:
        st.success(f"Live · cheap: {config.CHEAP_MODEL} · strong: {config.STRONG_MODEL}")
        if config.LOCAL_MODEL:
            from dentai.llm.providers import ollama_available
            up = ollama_available()
            st.caption(f"Local fallback: {config.LOCAL_MODEL} ({'ready' if up else 'not running: start Ollama'})")
    log = bot.llm.session_log
    if bot.llm.last_error:
        st.error(f"Gemini call failed, using fallback. Run `python scripts/check_key.py` for details.\n\n{bot.llm.last_error}")
    c1, c2 = st.columns(2)
    c1.metric("LLM calls", len(log))
    c2.metric("Cache hits", sum(r.cached for r in log))
    st.metric("Estimated cost (paid tier)", f"${bot.total_cost():.5f}",
              help="What these calls would cost on Gemini's paid tier. On the free tier you pay $0.")
    if st.button("📝 End conversation & show staff summary", use_container_width=True):
        st.session_state.summary = bot.summary()
    if st.button("🔄 New conversation", use_container_width=True):
        for k in ["bot", "messages", "summary"]:
            st.session_state.pop(k, None)
        st.rerun()
    if st.button("🧹 Clear cache", use_container_width=True):
        cache.clear()
        semantic_cache.clear()
    st.divider()
    st.caption("Try: “How much is a cleaning?” · “I want to book a filling next Thursday” · “My face is swollen and I have a fever”")
    st.caption("You are talking to an AI. You can ask for a human at any time.")

# ---------- Main: chat ----------
chat_col, info_col = st.columns([3, 2])
with chat_col:
    for m in st.session_state.messages:
        with st.chat_message(m["role"], avatar="🦷" if m["role"] == "assistant" else None):
            st.markdown(m["content"])
            if m.get("meta"):
                st.caption(m["meta"])

    # Clickable dates / free times offered by the Booking agent (only under the latest reply)
    picked = None
    choices = st.session_state.messages[-1].get("choices")
    if choices and choices.get("options"):
        title = ("📅 Pick a day" if choices["field"] == "date"
                 else f"🕒 Free times on {choices.get('label', 'that day')}")
        st.caption(title)
        per_row = 4 if choices["field"] == "date" else 6
        opts = choices["options"]
        for row in range(0, len(opts), per_row):
            cols = st.columns(per_row)
            for col, opt in zip(cols, opts[row:row + per_row]):
                if col.button(opt["label"], key=f"pick-{len(st.session_state.messages)}-{opt['value']}",
                              use_container_width=True):
                    picked = opt["value"]

    typed = st.chat_input("Type your message…")
    prompt = picked or typed
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt, "meta": None})
        with st.spinner("Thinking…"):
            out = bot.chat(prompt)
        meta = f"Agent: {out['agent']}" + (f" · intent: {out.get('intent')}" if out.get("intent") else "")
        st.session_state.messages.append({"role": "assistant", "content": out["reply"], "meta": meta,
                                          "trace": out["trace"], "sources": out.get("sources", []),
                                          "choices": out.get("choices")})
        st.rerun()

with info_col:
    last = next((m for m in reversed(st.session_state.messages) if m.get("trace")), None)
    st.subheader("🔍 Behind the scenes")
    if last:
        for t in last["trace"]:
            st.write("•", t)
        if last.get("sources"):
            with st.expander(f"Retrieved documents ({len(last['sources'])})"):
                for h in last["sources"]:
                    st.markdown(f"**{h['title']}** (`{h['source']}`) · vector distance {h['distance']} · BM25 {h['bm25']}")
                    st.text(h["text"][:400])
    else:
        st.caption("Send a message to see routing, retrieval and evaluation here.")

    st.subheader("💶 Model & cost log")
    if log:
        st.dataframe(pd.DataFrame([{
            "agent": r.agent, "task": r.task, "model": r.model, "tier": r.tier,
            "tokens in/out": f"{r.input_tokens}/{r.output_tokens}", "est. cost $": r.cost_usd,
            "cached": r.cached, "why": r.reason,
        } for r in log]), use_container_width=True, hide_index=True)

    if st.session_state.get("summary"):
        st.subheader("📋 Staff summary")
        st.markdown(st.session_state.summary)
