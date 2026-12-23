"""Running agents: single agents, pairs, resting and error messages."""
import time
from concurrent.futures import ThreadPoolExecutor

import streamlit as st

from config import AGENTS, AUTH_COOLDOWN, COOLDOWN, FALLBACK_MODEL
from llm import call


def available(agent):
    """True if the agent is not resting."""
    return st.session_state.resting.get(agent, 0) < time.time()


def note_failure(agent, error):
    """Warn the user, and rest the agent if the error will probably repeat."""
    st.warning(f"{AGENTS[agent][0]} skipped: {str(error)[:250]}")
    code = getattr(error, "status_code", None)
    if code in (401, 402, 403):
        st.session_state.resting[agent] = time.time() + AUTH_COOLDOWN
    elif code == 429:
        st.session_state.resting[agent] = time.time() + COOLDOWN


def accept(agent, title, result, visible=True):
    """Remember missing models, optionally show the reply, and return its text."""
    text, note, missing_id = result
    if missing_id:
        st.session_state.missing.add(missing_id)
    if visible:
        label = f"{title} (via {FALLBACK_MODEL})" if note else title
        with st.expander(f"{AGENTS[agent][1]} {AGENTS[agent][0]}: {label}"):
            if note:
                st.caption(f"Backup used because {note}")
            st.markdown(text)
    return text


def one(settings, preferred, title, system, prompt, visible=True):
    """Try agents in order until one answers. Any other agent is a backup."""
    order = preferred + [a for a in AGENTS if a not in preferred]
    for agent in filter(available, order):
        try:
            with st.spinner(f"{AGENTS[agent][0]}: {title}"):
                result = call(settings, agent, system, prompt, set(st.session_state.missing))
            return accept(agent, title, result, visible)
        except Exception as e:
            note_failure(agent, e)
    return None


def pair(settings, team, title, system, prompt):
    """Run both agents of a team at once. If both fail, borrow a backup."""
    results = []
    active = [a for a in team if available(a)]
    if active:
        # Copy before starting threads: they must not touch st.session_state
        missing = set(st.session_state.missing)
        with st.spinner(f"{title}..."), ThreadPoolExecutor(max_workers=2) as pool:
            jobs = {a: pool.submit(call, settings, a, system, prompt, missing) for a in active}
            for agent, job in jobs.items():
                try:
                    results.append(accept(agent, title, job.result()))
                except Exception as e:
                    note_failure(agent, e)
    if not results:
        others = [a for a in AGENTS if a not in team]
        backup = one(settings, others, title, system, prompt)
        results = [backup] if backup else []
    return "\n\n---\n\n".join(f"Proposal {i + 1}:\n{t}" for i, t in enumerate(results))
