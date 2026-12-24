# AI Employee Onboarding Agent

Generate role-specific administrative onboarding plans and assign fictional team responsibilities after HR review.

**Interactive case study · Python / FastAPI · Local NLP model · SQLite · Browser UI**



![Actual Chromium screenshot — workflow result](docs/images/browser-workflow.png)

## Business use case

A fictional company needs consistent administrative checklists when a new employee joins. The demo coordinates People Operations, IT and managers after an HR review.

This repository is an independent, runnable **portfolio demonstration**, not a production service or a customer deployment. It uses fictional data and never triggers an external action.

## Demo walkthrough

| Stage | Behavior |
| --- | --- |
| Apply role template | Prepare standard tasks |
| Classify support request | Add relevant checklist items |
| Approve plan | Record local task assignments |

1. Launch the app and open [http://localhost:8000](http://localhost:8000).
2. Click **Load sample**, then **Run workflow**. Expected result: **Checklist ready**.
3. Choose **Approve onboarding plan**. The result changes to **Plan approved (demo)**.
4. Export the result and inspect the persisted activity history.



![Actual Chromium screenshot — confirmed action](docs/images/browser-confirmed.png)

[Mobile screenshot](docs/images/browser-mobile.png) · [API execution report](docs/images/workflow.png) · [Confirmed execution report](docs/images/confirmed.png)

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

Role and work mode are explicit user-selected template inputs. A small local classifier adds a relevant equipment, orientation or training request when sufficiently confident; otherwise the request is queued for manual review. HR approval is required before local assignments. This demo is not a hiring, candidate screening, employee performance, eligibility or access-control decision system. It never reads real identity documents, sends emails, creates accounts or connects to an HRIS.

The model is a small multinomial Naive Bayes classifier trained at runtime on bundled example utterances. It runs offline without keys. Its score is **not calibrated** and should never be interpreted as a validated probability or proof of accuracy. The deterministically enforced business rules control actions.

## Run locally

Requires Python 3.11+.

```bash
git clone https://github.com/HardikPaghdar/ai-employee-onboarding-agent.git
cd ai-employee-onboarding-agent
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [the demo](http://localhost:8000) or [Swagger API docs](http://localhost:8000/docs). No API keys are needed. The default SQLite file is `demo.sqlite3`; set the optional `DEMO_DB` environment variable to another path. To reset local demo history, stop the server and delete the SQLite file.

```bash
docker build -t onboarding-demo .
docker run --rm -p 127.0.0.1:8000:8000 onboarding-demo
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
  -d '{"alias": "DEMO-EMP-041", "role": "Engineering", "mode": "Hybrid", "packet": "Reviewed by HR", "notes": "Please coordinate laptop equipment setup and workstation hardware."}'
```

Import the [Postman collection](docs/postman_collection.json) to exercise the complete flow.

## Verification

```bash
python -m unittest discover -s tests -v
```

The automated suite covers the positive workflow, allowed state transitions, duplicate-action protection, invalid and negative inputs, and domain-specific behavior. The embedded screenshots were captured in the running application by Chromium in GitHub Actions. Both backend and browser tests passed in the [verified CI run](https://github.com/HardikPaghdar/ai-employee-onboarding-agent/actions/runs/51513951765). The two linked reports were rendered from actual local API responses.

### Capture screenshots locally

```bash
pip install playwright
python -m playwright install chromium
python scripts/capture_browser.py
```

The script exercises the sample, confirmation, download, history and mobile layout in Chromium. It writes screenshots to `browser-screenshots/`.

## Repository structure

```text
app.py              HTTP API and SQLite persistence
engine.py           Domain rules and intent examples
common.py           Local classifier and validation
demo.json           Synthetic sample and UI configuration
static/             Responsive workflow UI
tests/              API and domain tests
docs/               Case study, Postman and screenshots
scripts/            Browser smoke test and screenshot capture
examples/           Synthetic request fixtures
.github/workflows/  Automated CI
```

## Limitations and next steps

This local demo does not implement authentication, production security, external integrations or a validated ML model. Do not enter real personal or business-sensitive data. See the [case study and production checklist](docs/case-study.md).

Built as part of [Hardik Paghdar's AI engineering portfolio](https://github.com/HardikPaghdar).
