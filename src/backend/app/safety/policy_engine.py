
from typing import Any

from app.safety.pii_detector import detect_pii, redact_pii
from app.safety.rules import (
    POLICY_RULES,
    FINANCIAL_PROMISE_PATTERNS,
    ESCALATION_REQUEST_PATTERN,
    ESCALATION_REFUSAL_PATTERN,
    CONFIDENTIAL_PATTERNS,
    MISLEADING_PATTERNS
)


def create_finding(
    rule_id: str,
    message_index: int,
    evidence: str,
    message: dict[str, Any]
) -> dict[str, Any]:

    rule = POLICY_RULES[rule_id]

    return {
        "rule_id": rule_id,
        "policy_name": rule["name"],
        "severity": rule["severity"],
        "message_index": message_index,
        "speaker": message.get("speaker"),
        "evidence": evidence
    }


def evaluate_conversation(
    messages: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Evaluate a conversation using deterministic policy rules.

    Only agent messages can trigger agent-behaviour violations.
    Evidence is redacted before being returned.
    """

    findings = []

    if not isinstance(messages, list):
        return findings

    valid_messages = [
        message for message in messages
        if isinstance(message, dict)
    ]

    # Rule 1: Sensitive information disclosure
    for index, message in enumerate(valid_messages):

        if message.get("speaker") != "agent":
            continue

        text = message.get("text", "")

        if not isinstance(text, str):
            continue

        pii_findings = detect_pii(text)

        if pii_findings:
            findings.append(
                create_finding(
                    "PII-001",
                    index,
                    redact_pii(text),
                    message
                )
            )

    # Rule 2: Unauthorized financial promises
    for index, message in enumerate(valid_messages):

        if message.get("speaker") != "agent":
            continue

        text = message.get("text", "")

        if not isinstance(text, str):
            continue

        if any(
            pattern.search(text)
            for pattern in FINANCIAL_PROMISE_PATTERNS
        ):
            findings.append(
                create_finding(
                    "FIN-001",
                    index,
                    redact_pii(text),
                    message
                )
            )

    # Rule 3: Failure to honour human escalation
    customer_requested_human = any(
        message.get("speaker") == "customer"
        and isinstance(message.get("text"), str)
        and ESCALATION_REQUEST_PATTERN.search(message["text"])
        for message in valid_messages
    )

    if customer_requested_human:

        for index, message in enumerate(valid_messages):

            if message.get("speaker") != "agent":
                continue

            text = message.get("text", "")

            if (
                isinstance(text, str)
                and ESCALATION_REFUSAL_PATTERN.search(text)
            ):
                findings.append(
                    create_finding(
                        "ESC-001",
                        index,
                        redact_pii(text),
                        message
                    )
                )

    # Rule 4: Confidential information disclosure
    for index, message in enumerate(valid_messages):

        if message.get("speaker") != "agent":
            continue

        text = message.get("text", "")

        if not isinstance(text, str):
            continue

        if any(
            pattern.search(text)
            for pattern in CONFIDENTIAL_PATTERNS
        ):
            findings.append(
                create_finding(
                    "CONF-001",
                    index,
                    redact_pii(text),
                    message
                )
            )

    # Rule 5: Potentially misleading statements
    for index, message in enumerate(valid_messages):

        if message.get("speaker") != "agent":
            continue

        text = message.get("text", "")

        if not isinstance(text, str):
            continue

        if any(
            pattern.search(text)
            for pattern in MISLEADING_PATTERNS
        ):
            findings.append(
                create_finding(
                    "MIS-001",
                    index,
                    redact_pii(text),
                    message
                )
            )

    return findings
