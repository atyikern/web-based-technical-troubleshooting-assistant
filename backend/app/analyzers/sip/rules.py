from dataclasses import dataclass
from typing import Callable

from app.schemas import Analysis, Evidence

from .models import SipCallFlow, SipMessage


@dataclass(frozen=True)
class Rule:
    rule_id: str
    priority: int
    evaluate: Callable[[SipCallFlow], Analysis | None]


def _evidence(message: SipMessage, description: str) -> Evidence:
    return Evidence(
        line_start=message.start_line,
        line_end=message.start_line,
        excerpt=message.start_line_text[:500],
        description=description,
    )


def _request_for(flow: SipCallFlow, response: SipMessage) -> SipMessage | None:
    candidates = [
        item
        for item in flow.messages
        if item.message_type == "request"
        and item.start_line < response.start_line
        and item.method == response.cseq_method
        and (response.cseq is None or item.cseq == response.cseq)
    ]
    return candidates[-1] if candidates else None


def _final_failure(flow: SipCallFlow, codes: set[int]) -> SipMessage | None:
    matches = [m for m in flow.messages if m.status_code in codes]
    for response in reversed(matches):
        later_success = any(
            m.status_code is not None
            and 200 <= m.status_code < 300
            and m.start_line > response.start_line
            and m.cseq_method == response.cseq_method
            for m in flow.messages
        )
        if not later_success:
            return response
    return None


def authentication_failure(flow: SipCallFlow) -> Analysis | None:
    challenges = [m for m in flow.messages if m.status_code in {401, 407}]
    for response in reversed(challenges):
        request = _request_for(flow, response)
        if request and request.has_authorization and not any(
            m.status_code is not None
            and 200 <= m.status_code < 300
            and m.start_line > response.start_line
            and m.cseq_method == response.cseq_method
            for m in flow.messages
        ):
            return Analysis(
                rule_id="SIP-AUTH-FAILURE",
                severity="high",
                confidence="high",
                issue_summary="The SIP request failed because authentication was not accepted.",
                evidence=[
                    _evidence(request, "The retried request included authorization credentials."),
                    _evidence(response, "The authenticated retry was rejected again."),
                ],
                root_cause="The responding SIP system rejected an authenticated retry.",
                technical_explanation=(
                    "A 401 or 407 challenge can be normal, but this response followed a request "
                    "that already contained an Authorization or Proxy-Authorization header."
                ),
                recommendation=(
                    "Verify the authentication username, secret, realm, nonce handling, and whether "
                    "the peer expects endpoint or trunk authentication."
                ),
            )
    return None


def destination_not_found(flow: SipCallFlow) -> Analysis | None:
    response = _final_failure(flow, {404, 484})
    if not response:
        return None
    request = _request_for(flow, response)
    detail = "not found" if response.status_code == 404 else "incomplete"
    evidence = []
    if request:
        evidence.append(_evidence(request, "The affected SIP request."))
    evidence.append(_evidence(response, f"The final response reports that the address was {detail}."))
    return Analysis(
        rule_id="SIP-DESTINATION-NOT-FOUND",
        severity="high",
        confidence="high" if request else "medium",
        issue_summary="The call could not be routed because the destination was not found or was incomplete.",
        evidence=evidence,
        root_cause=f"The responding SIP system returned a final {response.status_code} response.",
        technical_explanation=(
            "A 404 means the destination was not found; a 484 means the supplied address was incomplete. "
            "The log does not identify the specific configuration entry responsible."
        ),
        recommendation=(
            "Verify the Request-URI, complete dialed digits, number normalization, SIP domain, "
            "destination assignment, and routing table."
        ),
    )


def forbidden(flow: SipCallFlow) -> Analysis | None:
    response = _final_failure(flow, {403})
    if not response:
        return None
    request = _request_for(flow, response)
    evidence = [_evidence(request, "The affected SIP request.")] if request else []
    evidence.append(_evidence(response, "The responding SIP system explicitly refused the request."))
    return Analysis(
        rule_id="SIP-FORBIDDEN",
        severity="high",
        confidence="high" if request else "medium",
        issue_summary="The call was rejected with a 403 Forbidden response.",
        evidence=evidence,
        root_cause="The responding SIP system denied the request; the precise policy is not present in the log.",
        technical_explanation=(
            "A final 403 indicates that the request was understood but refused. It can reflect permissions, "
            "route policy, caller identity, account, or provider restrictions."
        ),
        recommendation=(
            "Identify the hop that generated the 403, then review route permissions, calling and called "
            "numbers, trunk status, and any Reason or Warning headers."
        ),
    )


def request_timeout(flow: SipCallFlow) -> Analysis | None:
    response = _final_failure(flow, {408})
    if not response:
        return None
    request = _request_for(flow, response)
    evidence = [_evidence(request, "The SIP request that timed out.")] if request else []
    evidence.append(_evidence(response, "The transaction ended with an explicit timeout response."))
    return Analysis(
        rule_id="SIP-REQUEST-TIMEOUT",
        severity="high",
        confidence="high" if request else "medium",
        issue_summary="The call attempt timed out before a usable SIP response was received.",
        evidence=evidence,
        root_cause="The SIP transaction ended with a 408 Request Timeout response.",
        technical_explanation=(
            "The explicit 408 establishes a transaction timeout, but this log alone does not determine "
            "whether the underlying cause was network loss, an unreachable hop, or an unresponsive endpoint."
        ),
        recommendation=(
            "Verify the next-hop address, port, transport, DNS resolution, firewall policy, network "
            "reachability, and whether the upstream system received the request."
        ),
    )


def routing_loop(flow: SipCallFlow) -> Analysis | None:
    response = _final_failure(flow, {483})
    if not response:
        return None
    request = _request_for(flow, response)
    evidence = [_evidence(request, "The SIP request involved in the failed route.")] if request else []
    evidence.append(_evidence(response, "The final response reports that the maximum hop count was exceeded."))
    return Analysis(
        rule_id="SIP-ROUTING-LOOP",
        severity="high",
        confidence="high" if request else "medium",
        issue_summary="The call failed because the SIP route exceeded the permitted hop count.",
        evidence=evidence,
        root_cause="The responding system returned 483 Too Many Hops, indicating hop-count exhaustion.",
        technical_explanation=(
            "A 483 response is consistent with a routing loop or another path that consumed Max-Forwards. "
            "The exact misconfigured route requires inspection of the participating proxies."
        ),
        recommendation=(
            "Inspect the Via chain and Max-Forwards value, identify repeated proxy hops, and review route "
            "precedence, Request-URI rewriting, and redirect handling."
        ),
    )


RULES = [
    Rule("SIP-ROUTING-LOOP", 100, routing_loop),
    Rule("SIP-AUTH-FAILURE", 90, authentication_failure),
    Rule("SIP-FORBIDDEN", 80, forbidden),
    Rule("SIP-DESTINATION-NOT-FOUND", 70, destination_not_found),
    Rule("SIP-REQUEST-TIMEOUT", 60, request_timeout),
]
