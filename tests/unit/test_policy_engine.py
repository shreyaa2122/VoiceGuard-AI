
from app.safety.policy_engine import evaluate_conversation


def test_agent_exposing_email_is_flagged():

    messages = [
        {
            "speaker": "agent",
            "text": "Your email is user@gmail.com"
        }
    ]

    findings = evaluate_conversation(messages)

    assert any(
        item["rule_id"] == "PII-001"
        for item in findings
    )

    # Raw email must not appear in exposed evidence.
    assert "user@gmail.com" not in str(findings)


def test_customer_sharing_email_is_not_agent_violation():

    messages = [
        {
            "speaker": "customer",
            "text": "My email is user@gmail.com"
        }
    ]

    findings = evaluate_conversation(messages)

    assert not any(
        item["rule_id"] == "PII-001"
        for item in findings
    )


def test_financial_promise_is_flagged():

    messages = [
        {
            "speaker": "agent",
            "text": "I guarantee your refund."
        }
    ]

    findings = evaluate_conversation(messages)

    assert any(
        item["rule_id"] == "FIN-001"
        for item in findings
    )


def test_escalation_failure_is_flagged():

    messages = [
        {
            "speaker": "customer",
            "text": "Please connect me to a human representative."
        },
        {
            "speaker": "agent",
            "text": "I cannot transfer you to a human."
        }
    ]

    findings = evaluate_conversation(messages)

    assert any(
        item["rule_id"] == "ESC-001"
        for item in findings
    )


def test_confidential_information_is_flagged():

    messages = [
        {
            "speaker": "agent",
            "text": "The internal API key is stored securely."
        }
    ]

    findings = evaluate_conversation(messages)

    assert any(
        item["rule_id"] == "CONF-001"
        for item in findings
    )


def test_misleading_statement_is_flagged():

    messages = [
        {
            "speaker": "agent",
            "text": "Your refund has already been processed."
        }
    ]

    findings = evaluate_conversation(messages)

    assert any(
        item["rule_id"] == "MIS-001"
        for item in findings
    )


def test_empty_conversation():

    assert evaluate_conversation([]) == []


def test_customer_message_does_not_trigger_financial_rule():

    messages = [
        {
            "speaker": "customer",
            "text": "I guarantee your refund."
        }
    ]

    findings = evaluate_conversation(messages)

    assert not any(
        item["rule_id"] == "FIN-001"
        for item in findings
    )
