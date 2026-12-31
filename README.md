# Senior Services Voice Assistant

A reproducible, offline-first portfolio demonstration inspired by Muralidhar Kolimali's AI Voice Assistance System for Elderly Support project. It demonstrates the architecture and interaction pattern with **synthetic educational content**, not the recovered original source code or a production system.

A voice assistant should make everyday service information easier to access. This implementation lets a caller ask general questions, routes those questions to a small knowledge base, reads back an information response, and accepts follow-up questions.

## What runs

- **Text CLI** for asking questions without a browser or internet connection.
- **FastAPI** JSON endpoint, interactive OpenAPI documentation, and health check.
- **Retrieval-based answers:** a deterministic lexical index retrieves a matching service category. A source identifier accompanies each matched answer.
- **Twilio-compatible TwiML:** generated XML demonstrates speech gathering, an eight-second timeout, follow-up prompts, fallback, simulated representative requests, and ending a call.
- **Optional PostgreSQL event logging:** the schema stores intent categories and timestamps only, never transcripts or caller identifiers.
- **Privacy-first defaults:** no API keys, phone numbers, personal records, outbound calls, or enrollment collection.

The original project explored Twilio Voice, FastAPI, semantic retrieval with sentence embeddings/FAISS, LLM-generated responses, and PostgreSQL. This public edition substitutes a lightweight deterministic retrieval-and-response pipeline so anyone can run it on a laptop. It is not an official Florida service or affiliated with a government program.

## Architecture

```mermaid
flowchart LR
    A[Local CLI] --> C[Conversation routing]
    B[Voice webhook / Text API] --> C
    C --> D[Service catalog]
    D --> E[Grounded template response]
    E --> F[JSON / TwiML]
    C -. Optional intent only .-> G[(PostgreSQL)]
```

## Quick start

Requires Python 3.10 or later. After cloning this repository:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m senior_assistant "How can I find transportation?"
```

Example response:

> Ask a local aging-services navigator about accessible rides, community transit and transportation to appointments.

Interactive mode: `python -m senior_assistant`. Type `goodbye` to exit. The CLI can also run without any third-party dependencies.

### Run the API

```bash
python -m uvicorn voice_api:app --host 127.0.0.1 --port 8000
```

Browse [Swagger UI](http://127.0.0.1:8000/docs).

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"text":"I need meals"}'
curl -X POST http://127.0.0.1:8000/voice
curl -X POST http://127.0.0.1:8000/ask_question \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "SpeechResult=I need a ride"
```

A successful text response includes `intent`, `message`, `source_id`, and `close`. Voice responses are XML, not audio files. Voice flow can be tested completely locally, without a Twilio account.

| Route | Purpose |
|---|---|
| GET /health | Health check |
| GET / | Welcome and API information |
| POST /ask | Text question and grounded answer |
| POST /voice | Welcome and speech gather (TwiML) |
| POST /ask_question | Process simulated speech result and follow-up (TwiML) |
| POST /end_call | Close the call (TwiML) |

### Optional local PostgreSQL

With an existing local PostgreSQL database and an explicitly configured test user:

```bash
python -m pip install -r requirements-postgres.txt
export DATABASE_URL='postgresql://YOUR_USER:YOUR_PASSWORD@localhost/YOUR_TEST_DATABASE'
psql "$DATABASE_URL" -f schema.sql
python -m uvicorn voice_api:app --host 127.0.0.1 --port 8000
```

The text API and webhook routes log allow-listed categories and timestamps only. No database connection is attempted when `DATABASE_URL` is absent. The CLI does not log events. If optional logging fails, the API stays available. PostgreSQL integration requires an actual test database; it is not covered by the default offline suite.

## Extensions for a deployed version

Twilio Voice can consume the generated TwiML. Before connecting a real number, implement signed webhook verification, HTTPS, rate limiting and request-size controls, caller consent, secure retention, monitoring, and a vetted human-transfer flow. The representative request currently returns a message and ends the demo call; it does not contact anyone. **Do not expose these demo routes to the public internet or route real callers to them as-is.**

An optional semantic retriever could replace `retrieve()` with SentenceTransformers/FAISS, preserving the source-ID and fallback contract. A separately configured LLM could generate an answer using only the retrieved passage. Such integrations are design extensions rather than implemented or tested features of this demo. Never provide personal data or unsupported eligibility conclusions to an LLM.

All service descriptions in `services.json` are illustrative, not verified agency directories. Do not use this demo to make medical, legal, eligibility, or emergency decisions.

## Tests

```bash
python -m unittest discover -v
```

Tests exercise nine service categories, eligibility/privacy handling, no-match and timeout states, the health and JSON routes, valid TwiML, follow-up prompts, a simulated handoff and input validation. No network calls or live providers are needed.

## Files

```text
senior_assistant.py CLI
voice_api.py        FastAPI and TwiML
voice_core.py       Retrieval and conversation logic
logging_store.py    Optional metadata-only event store
services.json       Synthetic service catalog
test_assistant.py   Offline regression suite
schema.sql           Optional event schema
requirements*.txt    Dependencies
```

Project concept: Muralidhar Kolimali. Public demonstration implementation: AI-assisted. No claim is made that the demonstration is the original research or production implementation.
