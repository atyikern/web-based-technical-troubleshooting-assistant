from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
FIXTURES = Path(__file__).parent / "fixtures"


def test_health() -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_analyze_upload() -> None:
    content = (FIXTURES / "destination_not_found.log").read_bytes()
    response = client.post("/api/analyze", files={"file": ("call.log", content, "text/plain")})
    assert response.status_code == 200
    assert response.json()["analysis"]["rule_id"] == "SIP-DESTINATION-NOT-FOUND"


def test_rejects_empty_file() -> None:
    response = client.post("/api/analyze", files={"file": ("empty.log", b"", "text/plain")})
    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "EMPTY_FILE"


def test_rejects_binary_file() -> None:
    response = client.post("/api/analyze", files={"file": ("binary.log", b"abc\x00def", "text/plain")})
    assert response.status_code == 415
    assert response.json()["detail"]["code"] == "BINARY_FILE"


def test_rejects_non_sip_text() -> None:
    response = client.post(
        "/api/analyze", files={"file": ("notes.txt", b"ordinary synthetic text", "text/plain")}
    )
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "NO_SIP_MESSAGES"
