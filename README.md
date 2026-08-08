# SignalTrace — Technical Log Troubleshooting Assistant

SignalTrace V0.1 is a small, local web application that analyzes uploaded plain-text SIP and call
routing logs with deterministic rules. It returns an issue summary, exact line-linked evidence, a
bounded root cause, a technical explanation, and a recommendation.

## V0.1 scope

The analyzer detects five patterns:

1. Rejected authenticated retries (`401` or `407` after credentials are supplied)
2. Destination not found or incomplete (`404` or `484`)
3. Forbidden or policy rejection (`403`)
4. Request timeout (`408`)
5. Routing hop exhaustion (`483`)

A normal authentication challenge is not reported as a failure. A no-match response is reported as
**undetermined**, never as a successful call.

V0.1 has no authentication, database, object storage, job queue, Docker configuration, AI/LLM
integration, or production deployment. Uploaded content is read into memory for the request, analyzed,
and discarded; the application does not intentionally store uploaded logs.

## Architecture

```text
Browser → Next.js frontend → multipart upload → FastAPI API
                                               ├─ upload validation
                                               ├─ SIP parser and correlation
                                               └─ deterministic rules → JSON result
```

- `frontend/` contains the Next.js 15 and TypeScript interface.
- `backend/app/api/` contains the FastAPI upload endpoint.
- `backend/app/analyzers/sip/` contains SIP models, parsing, Call-ID/CSeq correlation, and rules.
- `backend/tests/fixtures/` contains synthetic rule fixtures.
- `sample-logs/synthetic/` contains safe files for trying the browser workflow.

The frontend and backend run as two local development processes. No background service is required.

## Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- npm 10 or newer

## Run locally

### 1. Start the backend

From the repository root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
uvicorn app.main:app --reload
```

The API runs at <http://localhost:8000>. Its health endpoint is <http://localhost:8000/health>, and
interactive API documentation is available at <http://localhost:8000/docs>.

### 2. Start the frontend

In a second terminal, from the repository root:

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```

Open <http://localhost:3000> and upload `sample-logs/synthetic/failed-route.log`.

## Run tests

After installing both sets of dependencies:

```bash
cd backend && .venv/bin/pytest
cd frontend && npm test
cd frontend && npm run lint
cd frontend && npm run build
```

## API

`POST /api/analyze` accepts one `file` field as `multipart/form-data`. Files must be non-empty UTF-8
`.log` or `.txt` files no larger than 5 MB. Binary content and text without recognizable SIP messages
are rejected. The response contains a primary finding or an explicit `no_supported_issue` result.

## Limitations

- Only UTF-8 plain-text `.log` and `.txt` files up to 5 MB are accepted.
- Only recognizable SIP messages and the five listed deterministic patterns are analyzed.
- The analyzer reports one highest-priority finding, even if several calls or patterns are present.
- Missing direction markers and timestamps are not inferred.
- Vendor-specific prose, SDP, RTP/media, DTMF, IVR, call-drop, forwarding, PCAP, and messaging analysis
  are outside V0.1.
- A SIP response can establish a peer's decision without revealing the internal configuration that led
  to it; recommendations therefore remain bounded by the uploaded evidence.
- No match means only that the enabled rules did not match. It does not prove call success.

All committed examples and test fixtures are synthetic. Do not commit real customer or production logs.
