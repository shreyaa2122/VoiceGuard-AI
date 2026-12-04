from app.safety.pii_detector import detect_pii, redact_pii

def test_detect_email():

    text = "Contact me at user@gmail.com"

    findings = detect_pii(text)

    assert len(findings) == 1
    assert findings[0]["type"] == "EMAIL"
    assert "user@gmail.com" not in str(findings)

def test_detect_phone():

    text = "My phone number is 9876543210"

    findings = detect_pii(text)

    assert any(
        item["type"] == "PHONE"
        for item in findings
    )

def test_detect_account_number():

    text = "Your account number is 123456789012"

    findings = detect_pii(text)

    assert any(
        item["type"] == "ACCOUNT_NUMBER"
        for item in findings
    )

def test_redact_email():

    text = "Email: user@gmail.com"

    result = redact_pii(text)

    assert "user@gmail.com" not in result

def test_empty_text():

    assert detect_pii("") == []