"""The workflow: sort -> think -> code (if needed) -> review -> final answer."""
import re

import prompts
from config import CODERS, REVIEWERS, ROUTERS, THINKERS
from team import one, pair


def solve(settings, task):
    """Return the final answer, or None if no agent could answer."""
    # 1. Decide what kind of request this is
    kind = one(settings, ROUTERS, "sorting your request", prompts.SORT, task, visible=False)
    if kind is None:
        return None
    words = re.findall(r"[A-Z]+", kind.upper())
    is_code = "CODE" in words
    if "CHAT" in words and not is_code:  # small talk needs only one agent
        return one(settings, ROUTERS, "replying", prompts.CHAT, task, visible=False)

    # 2. Plan
    plans = pair(settings, THINKERS, "Thinking", prompts.THINK, task)
    work = f"{task}\n\nIDEAS FROM THE THINKERS:\n{plans}"

    # 3. Write code, only for coding requests
    finishers = THINKERS
    if is_code:
        code = pair(settings, CODERS, "Coding", prompts.CODE, work)
        work += f"\n\nSOLUTIONS FROM THE CODERS:\n{code}"
        finishers = CODERS

    # 4. Review
    review = pair(settings, REVIEWERS, "Reviewing", prompts.REVIEW, work)
    work += f"\n\nREVIEWS:\n{review}"

    # 5. Merge everything into one answer
    final = one(settings, finishers, "writing the final answer", prompts.FINAL, work,
                visible=False)
    return final or f"The final step failed. Here is the work so far:\n\n{work}"


def quick(settings, task):
    """One agent, one answer."""
    return one(settings, ROUTERS, "answering", prompts.QUICK, task, visible=False)


def learn(settings, question, answer):
    """Ask one agent what is worth remembering (costs one extra request)."""
    exchange = f"USER:\n{question[:4000]}\n\nANSWER:\n{answer[:4000]}"
    return one(settings, ROUTERS, "making notes", prompts.NOTE, exchange, visible=False)
