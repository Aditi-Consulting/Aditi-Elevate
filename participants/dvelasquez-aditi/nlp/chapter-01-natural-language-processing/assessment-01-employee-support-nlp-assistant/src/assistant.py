"""End-to-end query handling: validate, classify, extract, prioritise, route or fall back."""
import logging

from entities import extract_entities
from intent import load_rows, predict, train_model
from preprocess import redact, validate
from urgency import sentiment, urgency

LOG = logging.getLogger(__name__)

ROUTES = {
    "password_reset": ("Identity & Access", "Use the self-service password portal; the service desk can unlock the account after identity verification."),
    "network_vpn": ("Network Operations", "Check your internet connection, restart the VPN client and note any error code."),
    "software_install": ("Desktop Engineering", "Check the software centre first; unlisted or licensed software needs manager approval."),
    "hardware_issue": ("Hardware Support", "Restart the device, check cables and power, and keep the asset tag handy."),
    "email_issue": ("Messaging Team", "Check webmail to see whether the problem is only in the desktop or mobile client."),
    "access_request": ("Access Management", "Access needs approval from the resource owner; say which role you need and why."),
    "security_incident": ("Security Operations", "Disconnect the affected device from the network, do not delete anything, and call the security team now."),
}

FALLBACK_MESSAGES = {
    "empty_input": "Please describe the problem you are having.",
    "too_long": "That message is too long. Please summarise it in a few sentences.",
    "no_text": "I could not find any words. Please describe the problem.",
    "unsupported_language": "I can only read English at the moment. A service desk agent will follow up.",
    "low_confidence": "I am not sure what you need, so I am sending this to a service desk agent. You can also rephrase with the application or device involved.",
    "internal_error": "Something went wrong on our side. A service desk agent will follow up.",
}

# Words that must reach a human quickly even when the classifier is unsure.
SECURITY_TERMS = ("phishing", "hacked", "malware", "ransomware", "stolen", "virus", "breach")


class Assistant:
    def __init__(self, threshold=None, model=None):
        self.model = model or train_model()
        self.threshold = select_threshold(self.model) if threshold is None else threshold

    def handle(self, query):
        """Always return a result dict; never raise for bad user input."""
        problem = validate(query)
        if problem:
            return self._fallback(problem, query)
        try:
            intent, confidence = predict(self.model, query)
            accepted = confidence >= self.threshold
            # Safety override: possible security incidents are never left in the generic queue.
            if not accepted and any(term in query.lower() for term in SECURITY_TERMS):
                intent, accepted = "security_incident", True
            if not accepted:
                return self._fallback("low_confidence", query, confidence)
            team, reply = ROUTES[intent]
            return self._result(query, intent, confidence, team, reply,
                                entities=extract_entities(redact(query)))
        except Exception:
            LOG.exception("Failed to process query")
            return self._fallback("internal_error", query)

    def _fallback(self, reason, query, confidence=0.0):
        text = query if isinstance(query, str) else ""
        return self._result(text, "unknown", confidence, "Service Desk (human triage)",
                            FALLBACK_MESSAGES[reason], extract_entities(redact(text)), reason)

    def _result(self, query, intent, confidence, team, reply, entities, reason=None):
        return {"query": redact(query), "intent": intent, "confidence": round(confidence, 3),
                "entities": entities, "urgency": urgency(query, intent),
                "sentiment": sentiment(query), "route": team, "response": reply,
                "fallback_reason": reason}


def threshold_score(model, rows, threshold):
    """Mean of correct-and-accepted rate (known intents) and rejection rate (unknown)."""
    results = [(r["intent"], *predict(model, r["text"])) for r in rows]
    known = [p == gold and c >= threshold for gold, p, c in results if gold != "unknown"]
    unknown = [c < threshold for gold, _, c in results if gold == "unknown"]
    return (sum(known) / len(known) + sum(unknown) / len(unknown)) / 2


def select_threshold(model, rows=None):
    """Pick the confidence threshold on validation data (never on the test set)."""
    rows = rows or load_rows("validation.csv")
    candidates = [i / 100 for i in range(20, 81)]
    scores = {t: threshold_score(model, rows, t) for t in candidates}
    best = [t for t in candidates if scores[t] == max(scores.values())]
    return best[len(best) // 2]  # middle of the best plateau
