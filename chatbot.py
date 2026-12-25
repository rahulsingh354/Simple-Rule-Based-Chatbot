"""Simple rule-based chatbot: clean text -> match patterns -> pick intent -> reply."""
import random
import re
from datetime import datetime

# intent: (regex patterns, possible replies)
INTENTS = {
    "greeting": ([r"\b(hi|hello|hey)\b", r"\bgood (morning|afternoon|evening)\b"],
                 ["Hello! How can I help you?", "Hi there!"]),
    "bot_name": ([r"\byour name\b", r"\bwho are you\b"],
                 ["I am RuleBot, a rule-based chatbot."]),
    "how_are_you": ([r"\bhow are you\b"], ["I am doing well, thanks for asking!"]),
    "help": ([r"\bhelp\b", r"\bwhat can you do\b"],
             ["I can greet you, remember your name, tell the time and date, and tell a joke."]),
    "time": ([r"\btime\b"], ["The time is {time}."]),
    "date": ([r"\bdate\b", r"\bwhat day\b"], ["Today is {date}."]),
    "joke": ([r"\bjoke\b"],
             ["Why do programmers prefer dark mode? Because light attracts bugs."]),
    "thanks": ([r"\b(thanks|thank you)\b"], ["You're welcome!"]),
    "goodbye": ([r"\b(bye|goodbye|exit|quit)\b"], ["Goodbye! Have a nice day."]),
}


def clean(text):
    """Lowercase, remove punctuation and extra spaces."""
    text = re.sub(r"[^a-z0-9\s]", "", text.lower())
    return " ".join(text.split())


def respond(message, memory):
    """Return (intent, reply). memory keeps the user's name between turns."""
    text = clean(message)
    if not text:
        return "empty", "Please type something."

    match = re.search(r"\bmy name is ([a-z]+)", text)
    if match:
        memory["name"] = match.group(1).title()
        return "set_name", f"Nice to meet you, {memory['name']}!"
    if re.search(r"\bmy name\b", text):
        name = memory.get("name")
        return "get_name", f"Your name is {name}." if name else "You haven't told me your name yet."

    # Score each intent by how many of its patterns match
    scores = {intent: sum(bool(re.search(p, text)) for p in patterns)
              for intent, (patterns, _) in INTENTS.items()}
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "fallback", "Sorry, I didn't understand. Type 'help' to see what I can do."

    now = datetime.now()
    reply = random.choice(INTENTS[best][1])
    return best, reply.format(time=now.strftime("%I:%M %p"), date=now.strftime("%A, %d %B %Y"))


def main():
    memory = {}
    print("RuleBot: Hello! Type 'bye' to exit.")
    while True:
        try:
            message = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        intent, reply = respond(message, memory)
        print("RuleBot:", reply)
        if intent == "goodbye":
            break


if __name__ == "__main__":
    main()
