# AI WhatsApp Commerce Agent

Simulate conversational shopping, check a local product catalog and confirm an order with an explicit customer action.

**Interactive case study · Python / FastAPI · Local NLP model · SQLite · Browser UI**

![Actual local API execution — completed workflow](docs/images/workflow.png)

## Business use case

A small online retailer receives product questions and purchase intent over chat. The agent can prepare a cart and require explicit confirmation.

This repository is an independent, runnable **portfolio demonstration**, not a production service or a customer deployment. It uses fictional data and never triggers an external action.

## Demo walkthrough

| Stage | Behavior |
| --- | --- |
| Understand message | Classify shopping intent |
| Validate stock | Check local product catalog |
| Confirm order | Record an offline order |

1. Launch the app and open [http://localhost:8000](http://localhost:8000).
2. Click **Load sample**, then **Run workflow**. Expected result: **Cart ready**.
3. Choose **Confirm simulated order**. The result changes to **Order recorded (simulated)**.
4. Export the result and inspect the persisted activity history.

![Actual local API execution — confirmed next action](docs/images/confirmed.png)

## How it works

```mermaid
flowchart LR
    A[Browser / REST request] --> B[Validate inputs]
    B --> C[Local intent classifier]
    B --> D[Domain guardrails]
    C --> D
    D --> E[Explainable result]
    E --> F[SQLite run record]
    F --> G[Explicit human action]
    G --> H[Updated record / export]
```

The tiny classifier distinguishes browse, buy, stock and status messages. Product and quantity are selected explicitly rather than hallucinated. A fixed synthetic catalog validates stock and prices; order confirmation records the demo order but does not deduct real stock, take payment or send a WhatsApp message. POST /api/runs is the simulated inbound-message endpoint, not a verified Meta webhook.

The model is a small multinomial Naive Bayes classifier trained at runtime on bundled example utterances. It runs offline without keys. Its score is **not calibrated** and should never be interpreted as a validated probability or proof of accuracy. The deterministically enforced business rules control actions.

## Run locally

Requires Python 3.11+.

```bash
git clone https://github.com/HardikPaghdar/ai-whatsapp-commerce-agent.git
cd ai-whatsapp-commerce-agent
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [the demo](http://localhost:8000) or [Swagger API docs](http://localhost:8000/docs). No API keys are needed. The default SQLite file is `demo.sqlite3`; set the optional `DEMO_DB` environment variable to another path. To reset local demo history, stop the server and delete the SQLite file.

```bash
docker build -t commerce-demo .
docker run --rm -p 127.0.0.1:8000:8000 commerce-demo
```

## REST API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /health | Readiness |
| GET | /api/config | Sample inputs and workflow |
| POST | /api/runs | Execute a workflow |
| GET | /api/runs | Latest 20 local results |
| POST | /api/runs/{id}/action | Perform a currently permitted action |
| GET | /api/runs/{id}/download | Export JSON |

```bash
curl -X POST http://localhost:8000/api/runs \
  -H 'Content-Type: application/json' \
  -d '{"message": "I want to buy and order two Bamboo bottles, add them to my cart please.", "product": "Bamboo bottle", "quantity": 2}'
```

Import the [Postman collection](docs/postman_collection.json) to exercise the complete flow.

## Verification

```bash
python -m unittest discover -s tests -v
```

The automated suite covers the positive workflow, allowed state transitions, duplicate-action protection, invalid and negative inputs, and domain-specific behavior. The README PNGs are visual reports drawn directly from real FastAPI responses for the bundled synthetic sample, including the confirmed state; they are not browser screenshots or invented UI mockups. Browser screenshot automation is also included below. The local validation environment lacked a working Chromium executable, so browser screenshots are not claimed as locally verified.

### Capture real browser screenshots

```bash
pip install playwright
python -m playwright install chromium
python scripts/capture_browser.py
```

The script starts a fresh local server, runs the sample, confirms an action, downloads the export, checks persistence and mobile width, and saves browser screenshots in `browser-screenshots/`. The CI workflow runs the same browser smoke test and uploads the files as an artifact.

## Repository structure

```text
app.py              HTTP API and SQLite persistence
engine.py           Domain rules and intent examples
common.py           Local classifier and validation
demo.json           Synthetic sample and UI configuration
static/             Responsive workflow UI
tests/              API and domain tests
docs/               Case study, Postman and real screenshots
.github/workflows/  Automated CI
```

## Limitations and next steps

This local demo does not implement authentication, production security, external integrations or a validated ML model. Do not enter real personal or business-sensitive data. See the [case study and production checklist](docs/case-study.md).

Built as part of [Hardik Paghdar's AI engineering portfolio](https://github.com/HardikPaghdar).
