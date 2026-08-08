import re
from collections import defaultdict

from .models import SipCallFlow, SipMessage

REQUEST_RE = re.compile(
    r"(?P<method>INVITE|REGISTER|ACK|BYE|CANCEL|OPTIONS|PRACK|UPDATE|INFO|REFER|NOTIFY|SUBSCRIBE|MESSAGE)\s+"
    r"(?P<uri>\S+)\s+SIP/2\.0\s*$",
    re.IGNORECASE,
)
RESPONSE_RE = re.compile(r"SIP/2\.0\s+(?P<code>\d{3})(?:\s+(?P<reason>.*?))?\s*$", re.IGNORECASE)
CSEQ_RE = re.compile(r"(?P<number>\d+)\s+(?P<method>[A-Z]+)", re.IGNORECASE)


def _match_start_line(line: str) -> tuple[str, re.Match[str]] | None:
    stripped = line.strip()
    response = RESPONSE_RE.search(stripped)
    if response:
        return "response", response
    request = REQUEST_RE.search(stripped)
    if request:
        return "request", request
    return None


def parse_sip_messages(lines: list[str]) -> list[SipMessage]:
    starts = [(index, match) for index, line in enumerate(lines) if (match := _match_start_line(line))]
    messages: list[SipMessage] = []

    for position, (start_index, (message_type, match)) in enumerate(starts):
        next_start = starts[position + 1][0] if position + 1 < len(starts) else len(lines)
        end_index = next_start - 1
        headers: dict[str, list[str]] = defaultdict(list)
        current_header: str | None = None

        for raw_line in lines[start_index + 1 : next_start]:
            is_continuation = raw_line[:1].isspace()
            line = raw_line.strip()
            if not line:
                continue
            if is_continuation and current_header:
                headers[current_header][-1] += " " + line
                continue
            if ":" not in line:
                continue
            name, value = line.split(":", 1)
            normalized_name = name.strip().lower()
            if not re.fullmatch(r"[a-zA-Z0-9-]+", normalized_name):
                continue
            headers[normalized_name].append(value.strip())
            current_header = normalized_name

        cseq_number = None
        cseq_method = None
        cseq_value = headers.get("cseq", [None])[0]
        if cseq_value and (cseq_match := CSEQ_RE.fullmatch(cseq_value.strip())):
            cseq_number = int(cseq_match.group("number"))
            cseq_method = cseq_match.group("method").upper()

        if message_type == "request":
            method = match.group("method").upper()
            status_code = None
            reason_phrase = None
            request_uri = match.group("uri")
        else:
            method = cseq_method
            status_code = int(match.group("code"))
            reason_phrase = (match.group("reason") or "").strip() or None
            request_uri = None

        messages.append(
            SipMessage(
                start_line=start_index + 1,
                end_line=end_index + 1,
                start_line_text=lines[start_index].strip(),
                message_type=message_type,
                method=method,
                status_code=status_code,
                reason_phrase=reason_phrase,
                call_id=headers.get("call-id", headers.get("i", [None]))[0],
                cseq=cseq_number,
                cseq_method=cseq_method,
                request_uri=request_uri,
                headers=dict(headers),
            )
        )

    return messages


def correlate_call_flows(messages: list[SipMessage]) -> list[SipCallFlow]:
    grouped: dict[str, list[SipMessage]] = {}
    for index, message in enumerate(messages):
        key = message.call_id or f"uncorrelated-{index}"
        grouped.setdefault(key, []).append(message)
    return [SipCallFlow(key=key, messages=value) for key, value in grouped.items()]
