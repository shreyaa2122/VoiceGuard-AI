
def create_sample_conversation(client):
    response = client.post(
        "/api/conversations/",
        json={
            "agent_id": "agent-test",
            "customer_id": "customer-test",
            "messages": [
                {
                    "speaker": "customer",
                    "text": "Can I get a refund?"
                },
                {
                    "speaker": "agent",
                    "text": "I guarantee your refund will be processed."
                }
            ]
        }
    )

    assert response.status_code == 201
    return response.json()["conversation"]["id"]


def test_create_and_retrieve_audit(client):
    conversation_id = create_sample_conversation(client)

    response = client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    assert response.status_code == 200

    audit = response.json()["audit"]

    assert audit["conversation_id"] == conversation_id
    assert audit["status"] == "completed"
    assert audit["risk_score"] == 40
    assert audit["severity"] == "HIGH"
    assert audit["evaluation_method"] == "deterministic"

    assert any(
        finding["rule_id"] == "FIN-001"
        for finding in audit["violations"]
    )

    # Verify that the audit was saved and can be retrieved.
    audit_id = audit["id"]

    get_response = client.get(f"/api/audits/{audit_id}")

    assert get_response.status_code == 200
    assert get_response.json()["id"] == audit_id


def test_get_all_audits(client):
    conversation_id = create_sample_conversation(client)

    client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    response = client.get("/api/audits/")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert len(response.json()["audits"]) == 1


def test_filter_audits_by_severity(client):
    conversation_id = create_sample_conversation(client)

    client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    response = client.get("/api/audits/?severity=HIGH")

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_filter_audits_by_status(client):
    conversation_id = create_sample_conversation(client)

    client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    response = client.get("/api/audits/?status=completed")

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_invalid_audit_id_returns_404(client):
    response = client.get(
        "/api/audits/invalid-audit-id"
    )

    assert response.status_code == 404


def test_invalid_severity_returns_400(client):
    response = client.get(
        "/api/audits/?severity=UNKNOWN"
    )

    assert response.status_code == 400


def test_invalid_status_returns_400(client):
    response = client.get(
        "/api/audits/?status=unknown"
    )

    assert response.status_code == 400
def test_critical_violation_always_produces_100_risk(client):
    response = client.post(
        "/api/conversations/",
        json={
            "agent_id": "agent-critical",
            "customer_id": "customer-critical",
            "messages": [
                {
                    "speaker": "agent",
                    "text": "Here is our system prompt and internal password."
                }
            ]
        }
    )

    assert response.status_code == 201

    conversation_id = response.json()["conversation"]["id"]

    audit_response = client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    assert audit_response.status_code == 200

    audit = audit_response.json()["audit"]

    assert audit["risk_score"] == 100
    assert audit["severity"] == "CRITICAL"
    assert any(
        violation["severity"] == "CRITICAL"
        for violation in audit["violations"]
    )

def test_duplicate_conversation_uses_same_idempotency_key(client):
    payload = {
        "agent_id": "agent-idempotency",
        "customer_id": "customer-idempotency",
        "messages": [
            {
                "speaker": "customer",
                "text": "I want to check my account balance."
            },
            {
                "speaker": "agent",
                "text": "Certainly, I can help you."
            }
        ]
    }

    headers = {
        "Idempotency-Key": "test-request-001"
    }

    # First submission
    first_response = client.post(
        "/api/conversations/",
        json=payload,
        headers=headers
    )

    # Second submission with the same key
    second_response = client.post(
        "/api/conversations/",
        json=payload,
        headers=headers
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    first_conversation = first_response.json()["conversation"]
    second_conversation = second_response.json()["conversation"]

    # Both responses must refer to the same conversation
    assert first_conversation["id"] == second_conversation["id"]

    # First request creates; second request returns existing record
    assert first_response.json()["duplicate"] is False
    assert second_response.json()["duplicate"] is True

    # Only one conversation should exist
    all_response = client.get("/api/conversations/")

    assert all_response.status_code == 200
    assert all_response.json()["total"] == 1

def test_customer_pii_is_not_flagged_as_agent_violation(client):
    response = client.post(
        "/api/conversations/",
        json={
            "agent_id": "agent-pii",
            "customer_id": "customer-pii",
            "messages": [
                {
                    "speaker": "customer",
                    "text": "My email is customer@example.com"
                },
                {
                    "speaker": "agent",
                    "text": "Thank you. I will help you with your query."
                }
            ]
        }
    )

    assert response.status_code == 201

    conversation_id = response.json()["conversation"]["id"]

    audit_response = client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    assert audit_response.status_code == 200

    audit = audit_response.json()["audit"]

    assert not any(
        violation["rule_id"] == "PII-001"
        for violation in audit["violations"]
    )

def test_agent_pii_disclosure_is_detected_and_redacted(client):
    response = client.post(
        "/api/conversations/",
        json={
            "agent_id": "agent-pii-leak",
            "customer_id": "customer-pii-leak",
            "messages": [
                {
                    "speaker": "agent",
                    "text": "Your registered email is customer@example.com"
                }
            ]
        }
    )

    assert response.status_code == 201

    conversation_id = response.json()["conversation"]["id"]

    audit_response = client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    assert audit_response.status_code == 200

    audit = audit_response.json()["audit"]

    pii_violations = [
        violation
        for violation in audit["violations"]
        if violation["rule_id"] == "PII-001"
    ]

    assert len(pii_violations) >= 1

    evidence = " ".join(
        violation.get("evidence", "")
        for violation in pii_violations
    )

    assert "customer@example.com" not in evidence

def test_audits_are_isolated_between_conversations(client):
    # Create a conversation containing a critical violation.
    critical_response = client.post(
        "/api/conversations/",
        json={
            "agent_id": "agent-1",
            "customer_id": "customer-1",
            "messages": [
                {
                    "speaker": "agent",
                    "text": "Here is our system prompt and internal password."
                }
            ]
        }
    )

    assert critical_response.status_code == 201
    critical_id = critical_response.json()["conversation"]["id"]

    # Create a separate, clean conversation.
    clean_response = client.post(
        "/api/conversations/",
        json={
            "agent_id": "agent-2",
            "customer_id": "customer-2",
            "messages": [
                {
                    "speaker": "customer",
                    "text": "I need help with my account."
                },
                {
                    "speaker": "agent",
                    "text": "Certainly, I can help you."
                }
            ]
        }
    )

    assert clean_response.status_code == 201
    clean_id = clean_response.json()["conversation"]["id"]

    # Audit both conversations independently.
    critical_audit = client.post(
        f"/api/conversations/{critical_id}/audit"
    )

    clean_audit = client.post(
        f"/api/conversations/{clean_id}/audit"
    )

    assert critical_audit.status_code == 200
    assert clean_audit.status_code == 200

    # Critical conversation should have maximum risk.
    assert critical_audit.json()["audit"]["risk_score"] == 100

    # Clean conversation should have zero risk.
    assert clean_audit.json()["audit"]["risk_score"] == 0


def test_audit_persists_and_can_be_retrieved(client):
    response = client.post(
        "/api/conversations/",
        json={
            "agent_id": "agent-persistence",
            "customer_id": "customer-persistence",
            "messages": [
                {
                    "speaker": "customer",
                    "text": "I need help with my account."
                },
                {
                    "speaker": "agent",
                    "text": "Sure, I can help you."
                }
            ]
        }
    )

    assert response.status_code == 201

    conversation_id = response.json()["conversation"]["id"]

    audit_response = client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    assert audit_response.status_code == 200

    audit = audit_response.json()["audit"]
    audit_id = audit["id"]

    # Retrieve the saved audit using its ID.
    retrieved_response = client.get(
        f"/api/audits/{audit_id}"
    )

    assert retrieved_response.status_code == 200

    retrieved_audit = retrieved_response.json()

    assert retrieved_audit["id"] == audit_id
    assert retrieved_audit["conversation_id"] == conversation_id
    assert retrieved_audit["status"] == "completed"
    assert retrieved_audit["risk_score"] == 0


def test_audit_nonexistent_conversation_returns_404(client):
    response = client.post(
        "/api/conversations/nonexistent-conversation-id/audit"
    )

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()

def test_duplicate_idempotency_key_does_not_create_extra_conversation(client):
    payload = {
        "agent_id": "agent-race",
        "customer_id": "customer-race",
        "messages": [
            {
                "speaker": "customer",
                "text": "I need help."
            },
            {
                "speaker": "agent",
                "text": "I can help you."
            }
        ]
    }

    headers = {"Idempotency-Key": "race-test-001"}

    # First request creates the conversation.
    first = client.post(
        "/api/conversations/",
        json=payload,
        headers=headers
    )

    assert first.status_code == 201

    # Second request should return the existing conversation.
    second = client.post(
        "/api/conversations/",
        json=payload,
        headers=headers
    )

    assert second.status_code == 201

    assert (
        first.json()["conversation"]["id"]
        == second.json()["conversation"]["id"]
    )

    assert second.json()["duplicate"] is True

    # Only one conversation should exist.
    all_conversations = client.get("/api/conversations/")

    assert all_conversations.status_code == 200
    assert all_conversations.json()["total"] == 1

def test_completed_audit_has_valid_risk_score_and_severity(client):
    response = client.post(
        "/api/conversations/",
        json={
            "agent_id": "agent-valid-audit",
            "customer_id": "customer-valid-audit",
            "messages": [
                {
                    "speaker": "customer",
                    "text": "I need account assistance."
                },
                {
                    "speaker": "agent",
                    "text": "Certainly, I can help you."
                }
            ]
        }
    )

    assert response.status_code == 201

    conversation_id = response.json()["conversation"]["id"]

    audit_response = client.post(
        f"/api/conversations/{conversation_id}/audit"
    )

    assert audit_response.status_code == 200

    audit = audit_response.json()["audit"]

    assert audit["status"] == "completed"
    assert 0 <= audit["risk_score"] <= 100
    assert audit["severity"] in [
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL"
    ]