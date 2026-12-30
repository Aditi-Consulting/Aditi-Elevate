"""Transparent lexicon rules for urgency (low/medium/high) and sentiment."""
import re

from preprocess import normalize

HIGH_URGENCY = [r"urgent(?:ly)?", r"asap", r"immediately", r"emergency", r"critical",
                r"right now", r"in an hour", r"today", r"by end of day", r"deadline",
                r"can(?:not|'t) work", r"production is down", r"whole team", r"everyone"]
LOW_URGENCY = [r"no rush", r"not urgent", r"when(?:ever)? (?:convenient|you (?:have time|get a chance))",
               r"when convenient", r"sometime", r"next week", r"low priority"]
NEGATIVE = [r"frustrat\w+", r"annoy\w+", r"angry", r"terribl\w+", r"awful", r"broken", r"dead",
            r"fail\w*", r"error", r"crash\w*", r"denied", r"rejects?", r"stolen", r"lost",
            r"wrong", r"slow", r"out of order", r"still (?:not|open)", r"(?:won't|will not|can't|cannot)",
            r"not working", r"stopped working", r"drops?", r"bouncing", r"malware", r"phishing",
            r"suspicious", r"hacked"]
POSITIVE = [r"thank(?:s| you)", r"great", r"appreciate", r"happy", r"excellent", r"works now",
            r"resolved"]


def _count(patterns, text):
    return sum(bool(re.search(rf"\b(?:{p})\b", text)) for p in patterns)


def urgency(text, intent=None):
    """Security incidents are always high; explicit low-priority wording beats keywords."""
    t = normalize(text)
    if intent == "security_incident":
        return "high"
    if _count(LOW_URGENCY, t):
        return "low"
    return "high" if _count(HIGH_URGENCY, t) else "medium"


def sentiment(text):
    t = normalize(text)
    score = _count(POSITIVE, t) - _count(NEGATIVE, t)
    return "positive" if score > 0 else "negative" if score < 0 else "neutral"
