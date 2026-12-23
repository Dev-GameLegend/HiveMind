"""Talking to the model API. No Streamlit calls here, because this runs in threads."""
import random
import time
from dataclasses import dataclass

from openai import OpenAI

from config import FALLBACK_MODEL, RETRY_CODES


@dataclass
class Settings:
    """What the user typed in the sidebar."""
    api_key: str
    base_url: str
    ids: dict  # agent key -> model ID


def call(settings, agent, system, prompt, missing):
    """Ask one agent, with a free backup model.

    `missing` is the set of model IDs already known to return 404.
    Returns (text, note, missing_id). `note` explains why the backup was used.
    """
    primary = settings.ids[agent]
    # The backup model only exists on OpenRouter
    can_fall_back = "openrouter.ai" in settings.base_url.lower() and primary != FALLBACK_MODEL
    models = [primary]
    note = missing_id = None
    if can_fall_back:
        if primary in missing:  # don't waste a request on a model that isn't there
            models = [FALLBACK_MODEL]
            note = f"`{primary}` was not found earlier"
        else:
            models.append(FALLBACK_MODEL)

    client = OpenAI(api_key=settings.api_key, base_url=settings.base_url,
                    timeout=120, max_retries=0)
    for model in models:
        for attempt in range(2):
            try:
                reply = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                    max_tokens=16000,
                )
                choice = reply.choices[0]
                text = choice.message.content
                if not text:
                    raise RuntimeError("Empty reply")
                if choice.finish_reason == "length":
                    text += "\n\n[This reply was cut off at the token limit.]"
                return text, note if model != primary else None, missing_id
            except Exception as e:
                code = getattr(e, "status_code", None)
                if code in RETRY_CODES and attempt == 0:  # server error: try once more
                    time.sleep(2 + random.uniform(0, 1.5))
                    continue
                # Key or payment problems, or no models left: give up
                if code in (401, 402, 403) or model == models[-1]:
                    raise
                note = f"`{model}` failed: {str(e)[:200]}"
                if code == 404:
                    missing_id = model
                break  # move on to the backup model
