"""Rule-based entity extraction: gazetteers for names, regexes for codes and places."""
import re

APPLICATIONS = ["outlook", "teams", "zoom", "slack", "sharepoint", "salesforce", "jira",
                "confluence", "github", "okta", "sap", "workday", "gmail", "chrome", "docker",
                "python", "tableau", "power bi", "visual studio code", "visual studio",
                "intellij", "autocad", "adobe acrobat", "visio", "postman", "globalprotect",
                "anyconnect"]
DEVICES = ["laptop", "desktop", "workstation", "computer", "pc", "macbook", "thinkpad",
           "iphone", "ipad", "phone", "monitor", "keyboard", "mouse", "printer", "headset",
           "webcam", "charger", "docking station", "router"]
OPERATING_SYSTEMS = [r"windows(?:\s?(?:10|11))?", r"mac\s?os", "ubuntu", "linux", "ios",
                     "android"]
CITIES = ["austin", "london", "boston", "chicago", "bellevue", "bangalore", "hyderabad"]


def _words(terms, escape=True):
    # Longest first so "visual studio code" wins over "visual studio".
    parts = [re.escape(t) if escape else t for t in sorted(terms, key=len, reverse=True)]
    return r"\b(?:" + "|".join(parts) + r")\b"


PATTERNS = {
    "TICKET_ID": r"\b(?:INC|REQ|TKT)[-]?\d{4,}\b",
    "ERROR_CODE": r"\b0x[0-9A-F]{4,8}\b|(?<=\berror )(?:code )?\d{3,5}\b",
    "APPLICATION": _words(APPLICATIONS),
    # "Power BI Desktop" is a product name, not a desktop computer.
    "DEVICE": r"(?<!power bi )" + _words(DEVICES),
    "OPERATING_SYSTEM": _words(OPERATING_SYSTEMS, escape=False),
    "LOCATION": r"\b(?:room|floor|building)\s+\d+[A-Z]?\b|" + _words(CITIES),
}


def extract_entities(text):
    """Return [{"type", "text", "start", "end"}] sorted by position."""
    found = []
    for label, pattern in PATTERNS.items():
        for m in re.finditer(pattern, text, re.IGNORECASE):
            value = re.sub(r"(?i)^code ", "", m.group())
            found.append({"type": label, "text": value,
                          "start": m.end() - len(value), "end": m.end()})
    return sorted(found, key=lambda e: e["start"])
