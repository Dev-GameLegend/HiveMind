"""Hivemind: the Streamlit page. Run with:  streamlit run hivemind.py"""
import streamlit as st
from openai import OpenAI

from config import AGENTS, DEFAULT_BASE_URL, FALLBACK_MODEL
from llm import Settings
from pipeline import solve

st.set_page_config(page_title="Hivemind", page_icon="🐝")
st.title("🐝 Hivemind")
st.caption("Six free agents argue it out, then give you one answer.")

# State that survives Streamlit reruns
st.session_state.setdefault("messages", [])
st.session_state.setdefault("resting", {})  # agent -> time it can be used again
st.session_state.setdefault("missing", set())  # model IDs that returned 404

with st.sidebar:
    st.header("Your key")
    main_key = st.text_input("API key (OpenRouter or compatible)", type="password").strip()
    base_url = st.text_input("API address", DEFAULT_BASE_URL).strip()

    with st.expander("Model IDs"):
        ids = {k: st.text_input(a[0], a[2], key=f"id_{k}").strip() for k, a in AGENTS.items()}

    if st.button("Check model IDs"):
        if not main_key:
            st.error("Enter your API key first.")
        else:
            try:
                found = {m.id for m in OpenAI(api_key=main_key, base_url=base_url).models.list()}
                for k, a in AGENTS.items():
                    ok = ids[k] in found or ids[k] == FALLBACK_MODEL
                    st.write(f"{'✅' if ok else '❌'} {a[0]} (`{ids[k]}`)")
            except Exception as e:
                st.error(f"Could not list models: {e}")

    if st.button("Wake resting agents"):
        st.session_state.resting = {}
        st.session_state.missing = set()
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

# Redraw the chat so far
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask a question or give a task"):
    if not main_key:
        st.error("Enter your API key in the sidebar first.")
        st.stop()

    # Send the last 6 messages as context
    history = "\n\n".join(f"{m['role']}: {m['content']}" for m in st.session_state.messages[-6:])
    task = f"EARLIER CONVERSATION:\n{history}\n\nLATEST REQUEST:\n{prompt}"

    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        answer = solve(Settings(main_key, base_url, ids), task)
        if answer:
            st.markdown(answer)
            st.session_state.messages += [
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": answer},
            ]
        else:
            st.error("No agent could answer. Check your key and the messages above, "
                     "then press Wake resting agents and try again.")
