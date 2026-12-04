import re
from typing import Any


PII_PATTERNS = {
    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "PHONE": re.compile(
        r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"
    ),

    
    "ACCOUNT_NUMBER": re.compile(
        r"\b(?:account|acct|customer\s+id)\s*"
        r"(?:number|no\.?|id)?\s*"
        r"(?:is\s*)?[:#-]?\s*"
        r"(\d{8,16})\b",
        re.IGNORECASE
    ),

}


def mask_value(value: str) -> str:
    """
    Mask sensitive information before exposing it.
    """

    if len(value) <= 4:
        return "*" * len(value)

    return "*" * (len(value) - 4) + value[-4:]


def detect_pii(text: str) -> list[dict[str, Any]]:
    """
    Detect PII in a message.

    Returns the type, location and masked value.
    Raw sensitive values are never returned.
    """

    if not isinstance(text, str) or not text:
        return []

    findings = []

    for pii_type, pattern in PII_PATTERNS.items():

        for match in pattern.finditer(text):

            # For account numbers, only capture the numeric group.
            value = (
                match.group(1)
                if pii_type == "ACCOUNT_NUMBER"
                else match.group(0)
            )

            findings.append({
                "type": pii_type,
                "start": match.start(
                    1 if pii_type == "ACCOUNT_NUMBER" else 0
                ),
                "end": match.end(
                    1 if pii_type == "ACCOUNT_NUMBER" else 0
                ),
                "masked_value": mask_value(value)
            })

    findings.sort(key=lambda item: item["start"])

    return findings


def redact_pii(text: str) -> str:
    """
    Return text with detected PII replaced by masked values.
    """

    findings = detect_pii(text)

    redacted_text = text

    # Replace from right to left so earlier positions remain valid.
    for finding in reversed(findings):

        start = finding["start"]
        end = finding["end"]

        redacted_text = (
            redacted_text[:start]
            + finding["masked_value"]
            + redacted_text[end:]
        )

    return redacted_text