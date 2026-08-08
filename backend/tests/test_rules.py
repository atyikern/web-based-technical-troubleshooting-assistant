from pathlib import Path

import pytest

from app.analyzers.sip import analyze_sip_log

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize(
    ("filename", "rule_id", "evidence_lines"),
    [
        ("authentication_failure.log", "SIP-AUTH-FAILURE", [9, 14]),
        ("destination_not_found.log", "SIP-DESTINATION-NOT-FOUND", [1, 10]),
        ("forbidden_route.log", "SIP-FORBIDDEN", [1, 5]),
        ("request_timeout.log", "SIP-REQUEST-TIMEOUT", [1, 5]),
        ("routing_loop.log", "SIP-ROUTING-LOOP", [1, 6]),
    ],
)
def test_detects_supported_rules(filename: str, rule_id: str, evidence_lines: list[int]) -> None:
    result = analyze_sip_log(filename, (FIXTURES / filename).read_text())

    assert result.status == "finding"
    assert result.analysis.rule_id == rule_id
    assert [item.line_start for item in result.analysis.evidence] == evidence_lines


def test_normal_authentication_challenge_is_not_a_failure() -> None:
    text = """REGISTER sip:lab.example SIP/2.0
Call-ID: normal-challenge
CSeq: 1 REGISTER

SIP/2.0 401 Unauthorized
Call-ID: normal-challenge
CSeq: 1 REGISTER

REGISTER sip:lab.example SIP/2.0
Call-ID: normal-challenge
CSeq: 2 REGISTER
Authorization: Digest response="synthetic"

SIP/2.0 200 OK
Call-ID: normal-challenge
CSeq: 2 REGISTER"""
    result = analyze_sip_log("normal.log", text)
    assert result.status == "no_supported_issue"
    assert "does not establish that the call succeeded" in result.analysis.technical_explanation


def test_later_success_prevents_false_failure() -> None:
    text = (FIXTURES / "destination_not_found.log").read_text() + """
SIP/2.0 200 OK
Call-ID: synthetic-route-404
CSeq: 1 INVITE
"""
    assert analyze_sip_log("recovered.log", text).status == "no_supported_issue"


def test_does_not_mix_evidence_between_calls() -> None:
    text = (FIXTURES / "successful_call.log").read_text() + (FIXTURES / "forbidden_route.log").read_text()
    result = analyze_sip_log("multiple.log", text)
    assert result.analysis.rule_id == "SIP-FORBIDDEN"
    assert all("15550000005" not in item.excerpt for item in result.analysis.evidence)
