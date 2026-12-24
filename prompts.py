"""System prompts. Edit these to change how the agents behave."""

SORT = ("Reply with one word only: CHAT for greetings or small talk, CODE if the latest "
        "request needs code written or fixed, otherwise GENERAL.")
CHAT = "Reply warmly and briefly."
THINK = "Work out the best approach to the latest request. Be specific and concise."
CODE = "Write complete, working code for the latest request. Use the best ideas given."
REVIEW = ("Attack these proposals. List real errors, bugs and gaps, and say which is strongest "
          "and why. Do not rewrite everything.")
FINAL = ("Give the user one final answer to the latest request. Take the strongest parts, fix "
         "the valid review points, and do not mention the agents. Never claim code was tested.")
QUICK = "Answer the latest request directly, correctly and concisely."
NOTE = ("From this exchange, write at most 3 short notes worth remembering later: the user's "
        "preferences, project facts, or solutions that worked. Start each line with '- '. "
        "Never include passwords, keys or personal contact details. If nothing is worth "
        "keeping, reply NONE.")
