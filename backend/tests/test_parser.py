from app.analyzers.sip.parser import correlate_call_flows, parse_sip_messages


def test_parses_and_correlates_messages_by_call_id() -> None:
    lines = """INVITE sip:100@lab.example SIP/2.0
Call-ID: call-one
CSeq: 7 INVITE

SIP/2.0 404 Not Found
Call-ID: call-one
CSeq: 7 INVITE

INVITE sip:200@lab.example SIP/2.0
Call-ID: call-two
CSeq: 3 INVITE""".splitlines()

    messages = parse_sip_messages(lines)
    flows = correlate_call_flows(messages)

    assert len(messages) == 3
    assert len(flows) == 2
    assert messages[0].request_uri == "sip:100@lab.example"
    assert messages[1].status_code == 404
    assert messages[1].cseq == 7
    assert messages[1].start_line == 5


def test_recognizes_timestamp_prefixed_sip_start_line() -> None:
    messages = parse_sip_messages(
        ["2026-01-01T10:00:00Z OUT INVITE sip:100@lab.example SIP/2.0", "Call-ID: timed"]
    )
    assert len(messages) == 1
    assert messages[0].start_line == 1
