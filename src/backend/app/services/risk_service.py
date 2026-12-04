
from typing import Any


# Points contributed by each finding.
SEVERITY_WEIGHTS = {
    "LOW": 5,
    "MEDIUM": 15,
    "HIGH": 40,
    "CRITICAL": 100,
}

def calculate_risk(findings: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Calculate an explainable risk score between 0 and 100.

    The score is the sum of finding weights, capped at 100.
    A CRITICAL finding always produces a score of 100.
    """
    if not isinstance(findings, list):
        findings = []

    breakdown = []
    total_score = 0
    highest_severity = "LOW"

    severity_rank = {
        "LOW": 1,
        "MEDIUM": 2,
        "HIGH": 3,
        "CRITICAL": 4,
    }

    for finding in findings:
        if not isinstance(finding, dict):
            continue

        severity = str(finding.get("severity", "")).upper()

        # Ignore unknown severity values rather than assigning arbitrary risk.
        if severity not in SEVERITY_WEIGHTS:
            continue

        points = SEVERITY_WEIGHTS[severity]
        total_score += points

        if severity_rank[severity] > severity_rank[highest_severity]:
            highest_severity = severity

        breakdown.append({
            "rule_id": finding.get("rule_id", "UNKNOWN"),
            "severity": severity,
            "points": points,
        })

    # A deterministic CRITICAL finding must never be downgraded.
    if highest_severity == "CRITICAL":
        total_score = 100

    risk_score = min(total_score, 100)

    # Overall severity considers both the accumulated score and
    # the highest individual finding.
    if highest_severity == "CRITICAL" or risk_score >= 80:
        overall_severity = "CRITICAL"
    elif highest_severity == "HIGH" or risk_score >= 30:
        overall_severity = "HIGH"
    elif highest_severity == "MEDIUM" or risk_score >= 10:
        overall_severity = "MEDIUM"
    else:
        overall_severity = "LOW"

    return {
        "risk_score": risk_score,
        "severity": overall_severity,
        "breakdown": breakdown,
    }
