"""Input validation, text normalisation and redaction of sensitive values."""
import re

MAX_CHARS = 1000

_SECRET = re.compile(r"(?i)\b(password|passcode|pin)(\s*(?:is|:|=)\s*)(\S+)")
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")


def validate(text):
    """Return None if the query can be processed, otherwise the reason it cannot."""
    if not isinstance(text, str) or not text.strip():
        return "empty_input"
    if len(text) > MAX_CHARS:
        return "too_long"
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return "no_text"
    if sum(c.isascii() for c in letters) / len(letters) < 0.7:
        return "unsupported_language"
    return None


def redact(text):
    """Mask stated passwords/PINs and email addresses before text is echoed or logged."""
    text = _SECRET.sub(lambda m: f"{m.group(1)}{m.group(2)}[REDACTED]", text)
    return _EMAIL.sub("[EMAIL]", text)


def normalize(text):
    """Lower-case, unify apostrophes and collapse whitespace."""
    return " ".join(text.replace("\u2019", "'").lower().split())
