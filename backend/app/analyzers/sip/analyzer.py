from app.schemas import Analysis, AnalysisMetadata, AnalysisResponse

from .parser import correlate_call_flows, parse_sip_messages
from .rules import RULES


def analyze_sip_log(filename: str, text: str) -> AnalysisResponse:
    lines = text.splitlines()
    messages = parse_sip_messages(lines)
    flows = correlate_call_flows(messages)
    candidates = []
    for flow in flows:
        for rule in RULES:
            if finding := rule.evaluate(flow):
                candidates.append((rule.priority, finding))

    metadata = AnalysisMetadata(
        filename=filename,
        lines_processed=len(lines),
        sip_messages_detected=len(messages),
        call_flows_detected=len(flows),
    )
    if candidates:
        _, finding = max(candidates, key=lambda candidate: candidate[0])
        return AnalysisResponse(status="finding", analysis=finding, metadata=metadata)

    return AnalysisResponse(
        status="no_supported_issue",
        analysis=Analysis(
            rule_id=None,
            severity=None,
            confidence=None,
            issue_summary="No supported SIP failure pattern was detected.",
            evidence=[],
            root_cause="Undetermined from the currently supported rule set.",
            technical_explanation=(
                "The log contained recognizable SIP messages but did not match any enabled V0.1 rule. "
                "This result does not establish that the call succeeded."
            ),
            recommendation=(
                "Review the complete SIP call flow and final response codes manually, and collect logs "
                "from adjacent SIP hops if the available trace is incomplete."
            ),
        ),
        metadata=metadata,
    )
