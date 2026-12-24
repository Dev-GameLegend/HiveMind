# 🐝 Hivemind

A Streamlit chat app where six AI agents plan, write, review and merge one answer. It uses models on [OpenRouter](https://openrouter.ai).

## How it works

```
your question -> sort -> think (2) -> code (2, coding only) -> review (2) -> final answer
```

Small talk gets a single quick reply. If a model fails, the app tries `openrouter/free` or another agent.

## Quick start

You need Python 3.9+ and an OpenRouter API key.

```bash
git clone https://github.com/Dev-GameLegend/HiveMind.git
cd hivemind
pip install -r requirements.txt
streamlit run hivemind.py
```

Paste your key into the sidebar. It is not written to any file.

## Project layout

| File | What to change there |
|---|---|
| `hivemind.py` | Page, sidebar and chat |
| `config.py` | Models, teams, cooldowns |
| `prompts.py` | Agent instructions |
| `llm.py` | API calls, retries, backup model |
| `team.py` | Running agents and handling failures |
| `pipeline.py` | Order of the steps |

## Memory and quick mode

- **Quick mode:** one agent answers, using fewer requests.
- **Saved chats:** stored in `hivemind_data/chats` on your computer.
- **Learn from chats:** agents save short notes and reuse them. Uses one extra request per message.
- **Retention:** keep memory for 3, 6, 9 or 12 months, or permanently.

Saved notes and recent messages are sent to the model providers.

## Limits and known issues

- A general question uses at least 6 requests and a coding one at least 8, so free daily limits run out quickly.
- Free model IDs change often. Use **Check model IDs** in the sidebar. `z-ai/glm-5.3-flash:free` may not be available.
- A rate-limited model is not rested when the backup succeeds.
- When both agents of a pair fail, they may be tried again.
- A 404 is not remembered if the backup also fails.
- If the final step fails, the long work log is kept in the chat history.
- Your prompts are sent to third-party model providers. Don't enter private data.
  
## Authors

- Dev-GameLegend😊
- majumderswastik2020-dot😊
