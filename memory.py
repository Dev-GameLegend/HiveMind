"""Local memory. Everything stays in the hivemind_data folder next to this file.

chats/*.md     full conversations you can open and read
notes.jsonl    short notes the agents wrote for themselves
settings.json  how long to keep things
"""
import json
import re
import time
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).parent / "hivemind_data"
CHATS = DATA / "chats"
NOTES = DATA / "notes.jsonl"
SETTINGS = DATA / "settings.json"
KEEP_OPTIONS = {"Permanent": 0, "3 months": 3, "6 months": 6, "9 months": 9, "12 months": 12}
COMMON = {"this", "that", "with", "from", "have", "what", "when", "user", "please",
          "want", "make", "your", "will", "would", "should", "about", "there"}


def hide_keys(text):
    """Don't write API keys to disk."""
    return re.sub(r"sk-[A-Za-z0-9_-]{16,}", "[key hidden]", text)


def load_keep():
    try:
        keep = json.loads(SETTINGS.read_text(encoding="utf-8"))["keep"]
        return keep if keep in KEEP_OPTIONS else "Permanent"
    except (OSError, ValueError, KeyError, TypeError):
        return "Permanent"


def save_keep(keep):
    DATA.mkdir(exist_ok=True)
    SETTINGS.write_text(json.dumps({"keep": keep}), encoding="utf-8")


def new_chat_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f") + ".md"


def save_chat(name, question, answer):
    CHATS.mkdir(parents=True, exist_ok=True)
    with open(CHATS / name, "a", encoding="utf-8") as f:
        f.write(f"## You\n\n{hide_keys(question)}\n\n## Hivemind\n\n{hide_keys(answer)}\n\n")


def load_notes():
    notes = []
    if NOTES.exists():
        for line in NOTES.read_text(encoding="utf-8").splitlines():
            try:
                notes.append(json.loads(line))
            except ValueError:
                pass  # skip a damaged line
    return notes


def save_notes(reply):
    """Save the lines of the agent's reply that start with '- '."""
    known = {n["text"].lower() for n in load_notes()}
    DATA.mkdir(exist_ok=True)
    with open(NOTES, "a", encoding="utf-8") as f:
        for line in reply.splitlines()[:5]:
            text = hide_keys(line.strip()[2:].strip())[:300]
            if line.strip().startswith("- ") and text and text.lower() not in known:
                f.write(json.dumps({"time": time.time(), "text": text}) + "\n")


def words(text):
    return set(re.findall(r"\w{3,}", text.lower())) - COMMON


def search(question, limit=5):
    """Return the notes that share the most words with the question."""
    wanted = words(question)
    scored = [(len(wanted & words(n["text"])), n["time"], n["text"]) for n in load_notes()]
    return [text for score, _, text in sorted(scored, reverse=True)[:limit] if score]


def cleanup(keep):
    """Delete chats and notes older than the chosen time."""
    months = KEEP_OPTIONS[keep]
    if not months:
        return
    limit = time.time() - months * 30 * 86400
    for chat in CHATS.glob("*.md"):
        if chat.stat().st_mtime < limit:  # time of the last message
            chat.unlink()
    if NOTES.exists():
        kept = [json.dumps(n) + "\n" for n in load_notes() if n["time"] >= limit]
        NOTES.write_text("".join(kept), encoding="utf-8")
