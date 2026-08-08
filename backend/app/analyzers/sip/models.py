from dataclasses import dataclass, field


@dataclass(frozen=True)
class SipMessage:
    start_line: int
    end_line: int
    start_line_text: str
    message_type: str
    method: str | None
    status_code: int | None
    reason_phrase: str | None
    call_id: str | None
    cseq: int | None
    cseq_method: str | None
    request_uri: str | None
    headers: dict[str, list[str]] = field(default_factory=dict)

    def header(self, name: str) -> str | None:
        values = self.headers.get(name.lower(), [])
        return values[0] if values else None

    @property
    def has_authorization(self) -> bool:
        return bool(self.header("authorization") or self.header("proxy-authorization"))


@dataclass(frozen=True)
class SipCallFlow:
    key: str
    messages: list[SipMessage]
