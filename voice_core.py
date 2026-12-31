"""Deterministic retrieval and response routing, with no external service calls."""
from collections import Counter
from dataclasses import dataclass, asdict
import json
from pathlib import Path
import re
import math

DOCUMENTS = json.loads((Path(__file__).parent / "services.json").read_text())
DISCLAIMER = "This is a demonstration, not an official eligibility or enrollment service."
MENU = "Ask about housing, meals, transportation, wellness, insurance, work, caregiving, protection or legal resources."
WELCOME = f"Welcome to the senior-services assistant. {DISCLAIMER} {MENU} Please do not share personal information."

def tokens(text):
    return re.findall(r"[a-z]+", text.lower())

def retrieve(query):
    q = Counter(tokens(query))
    scores = []
    for doc in DOCUMENTS:
        d = Counter(tokens(doc["title"] + " " + doc["keywords"]))
        overlap = sum(q[word] * d[word] for word in q)
        score = overlap / (math.sqrt(sum(v*v for v in d.values())) or 1)
        if score:
            scores.append((score, doc["id"], doc))
    return max(scores, default=(0, "", None))[2]

@dataclass(frozen=True)
class Reply:
    intent: str
    message: str
    source_id: str | None = None
    close: bool = False

    def as_dict(self):
        return asdict(self)

def respond(question):
    question = (question or "").strip()
    words = set(tokens(question))
    if not question:
        return Reply("timeout", "I did not hear you. " + MENU)
    if words.intersection({"bye", "goodbye", "quit", "exit"}):
        return Reply("end", "Thank you for trying the senior-services demo. Goodbye.", close=True)
    if words.intersection({"representative", "operator", "human"}):
        return Reply("handoff", "A live representative would be requested in a deployed service. This demo does not transfer calls.", close=True)
    if words.intersection({"eligible", "eligibility", "apply", "enroll", "qualify"}):
        return Reply("eligibility", "This demo cannot determine eligibility or accept applications. Ask a qualified aging-services navigator about requirements. Please do not share personal details.")
    if re.search(r"\d{3,}|\b(?:ssn|password|social security|date of birth|credit card)\b|@", question, re.I):
        return Reply("privacy", "Please do not share personal information. This demo only answers general service questions.")
    doc = retrieve(question)
    if not doc:
        return Reply("fallback", "I could not match that question to the demo knowledge base. " + MENU)
    return Reply(doc["id"], doc["answer"], doc["id"])
