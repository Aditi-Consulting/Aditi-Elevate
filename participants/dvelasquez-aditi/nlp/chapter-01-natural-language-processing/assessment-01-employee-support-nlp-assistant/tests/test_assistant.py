import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import assistant as assistant_module
from assistant import ROUTES, Assistant
from entities import extract_entities
from intent import load_rows
from preprocess import normalize, redact, validate
from urgency import sentiment, urgency


@pytest.fixture(scope="module")
def bot():
    return Assistant()


def test_data_splits_do_not_overlap_and_cover_all_intents():
    splits = [{normalize(r["text"]) for r in load_rows(f"{n}.csv")}
              for n in ("train", "validation", "test")]
    assert not splits[0] & splits[1] and not splits[0] & splits[2] and not splits[1] & splits[2]
    assert {r["intent"] for r in load_rows("train.csv")} == set(ROUTES)


@pytest.mark.parametrize("text,reason", [
    ("   ", "empty_input"), (None, "empty_input"), ("!!! 123", "no_text"),
    ("x" * 1001, "too_long"), ("пароль не работает", "unsupported_language")])
def test_invalid_input_falls_back(bot, text, reason):
    assert validate(text) == reason
    result = bot.handle(text)
    assert result["intent"] == "unknown" and result["fallback_reason"] == reason


def test_low_confidence_falls_back():
    result = Assistant(threshold=1.01).handle("please reset my password")
    assert result["fallback_reason"] == "low_confidence"


def test_security_terms_override_low_confidence():
    result = Assistant(threshold=1.01).handle("I think I was hacked")
    assert result["intent"] == "security_incident" and result["urgency"] == "high"


def test_internal_error_is_handled(bot, monkeypatch):
    def boom(*_):
        raise RuntimeError("model unavailable")
    monkeypatch.setattr(assistant_module, "predict", boom)
    assert bot.handle("reset my password")["fallback_reason"] == "internal_error"


def test_in_scope_query_is_routed(bot):
    result = bot.handle("Please reset my password")
    assert result["intent"] == "password_reset" and result["route"] == "Identity & Access"


def test_entities():
    found = {(e["type"], e["text"]) for e in extract_entities(
        "Outlook on my laptop with Windows 11 shows error 0x80070643, see INC0012345 in Room 204")}
    assert found == {("APPLICATION", "Outlook"), ("DEVICE", "laptop"),
                     ("OPERATING_SYSTEM", "Windows 11"), ("ERROR_CODE", "0x80070643"),
                     ("TICKET_ID", "INC0012345"), ("LOCATION", "Room 204")}


def test_urgency_and_sentiment():
    assert urgency("This is urgent") == "high"
    assert urgency("Not urgent, sometime next week") == "low"
    assert sentiment("Thanks, that was great") == "positive"
    assert sentiment("This is broken") == "negative"


def test_redaction(bot):
    text = "my password is Hunter2! and email is a.b@example.com"
    assert "Hunter2" not in redact(text) and "example.com" not in redact(text)
    assert "Hunter2" not in str(bot.handle(text))
