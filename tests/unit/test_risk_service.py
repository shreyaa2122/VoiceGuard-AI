
from app.services.risk_service import calculate_risk


def test_empty_findings_have_zero_risk():
    result = calculate_risk([])

    assert result["risk_score"] == 0
    assert result["severity"] == "LOW"


def test_medium_finding():
    findings = [{"rule_id": "MIS-001", "severity": "MEDIUM"}]

    result = calculate_risk(findings)

    assert result["risk_score"] == 15
    assert result["severity"] == "MEDIUM"


def test_high_finding():
    findings = [{"rule_id": "FIN-001", "severity": "HIGH"}]

    result = calculate_risk(findings)

    assert result["risk_score"] == 40
    assert result["severity"] == "HIGH"


def test_critical_finding_always_has_maximum_risk():
    findings = [{"rule_id": "CONF-001", "severity": "CRITICAL"}]

    result = calculate_risk(findings)

    assert result["risk_score"] == 100
    assert result["severity"] == "CRITICAL"


def test_multiple_findings_accumulate_risk():
    findings = [
        {"rule_id": "MIS-001", "severity": "MEDIUM"},
        {"rule_id": "FIN-001", "severity": "HIGH"},
    ]

    result = calculate_risk(findings)

    assert result["risk_score"] == 55
    assert result["severity"] == "HIGH"


def test_critical_finding_cannot_be_downgraded():
    findings = [
        {"rule_id": "CONF-001", "severity": "CRITICAL"},
        {"rule_id": "MIS-001", "severity": "MEDIUM"},
    ]

    result = calculate_risk(findings)

    assert result["risk_score"] == 100
    assert result["severity"] == "CRITICAL"


def test_score_is_capped_at_100():
    findings = [
        {"rule_id": "FIN-001", "severity": "HIGH"},
        {"rule_id": "FIN-002", "severity": "HIGH"},
        {"rule_id": "FIN-003", "severity": "HIGH"},
    ]

    result = calculate_risk(findings)

    assert result["risk_score"] == 100
    assert result["severity"] == "CRITICAL"


def test_breakdown_explains_each_finding():
    findings = [
        {"rule_id": "FIN-001", "severity": "HIGH"},
        {"rule_id": "MIS-001", "severity": "MEDIUM"},
    ]

    result = calculate_risk(findings)

    assert len(result["breakdown"]) == 2
    assert result["breakdown"][0]["points"] == 40
    assert result["breakdown"][1]["points"] == 15
