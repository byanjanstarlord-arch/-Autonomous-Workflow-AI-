# PS2 Workflow Orchestrator

Hackathon demo for Problem Statement 2: `Agentic AI for Autonomous Enterprise Workflows`.

This build uses only Django plus plain HTML, CSS, and JavaScript. It shows a full onboarding workflow with five agents, automatic recovery, audit logging, and SQLite persistence.

## What It Does

Input:

`Onboard new employee: John, Software Engineer`

The system then:

- creates an onboarding plan
- assigns tasks
- generates a demo company email, employee ID, badge, checklist, and welcome email preview
- tracks progress in the dashboard
- detects a failure
- fixes it automatically with a recovery agent
- shows an impact strip and one-click demo launchers for the happy, recovery, and escalation paths

## Agents

- `Planner Agent` breaks onboarding into steps.
- `Data Agent` fetches employee context from a fake database.
- `Execution Agent` simulates task execution.
- `Validator Agent` checks whether the step completed.
- `Recovery Agent` retries or falls back when something fails.

## Run It

1. Open a terminal in this folder.
2. Run the server:

```bash
.\.venv\Scripts\python.exe manage.py runserver
```

3. Open `http://127.0.0.1:8000/`.

## Test It

Run:

```bash
.\.venv\Scripts\python.exe manage.py test
```

## API

- `POST /api/start-workflow/`
- `GET /api/scenarios/`
- `GET /api/demo/<scenario_id>/`

Example request:

```json
{
  "employee_name": "John",
  "role": "Software Engineer"
}
```

## Project Structure

```text
project/
├── orchestrator/
│   ├── agents/
│   ├── static/orchestrator/
│   ├── templates/orchestrator/
│   ├── models.py
│   ├── services.py
│   ├── tests.py
│   └── views.py
├── ps2_site/
└── db.sqlite3
```

## Architecture

```mermaid
flowchart LR
  U[Frontend HTML/CSS/JS] --> D[DRF-less Django Views]
  D --> P[Planner Agent]
  D --> X[Execution Agent]
  D --> V[Validator Agent]
  D --> R[Recovery Agent]
  D --> DA[Data Agent]
  D --> S[(SQLite)]
  X --> M[Mock Email / Mock Tools]
  R --> X
  V --> D
```

## Impact Model

- Without AI: onboarding takes about 2 days of manual follow-up.
- With this system: the full demo workflow completes in about 30 minutes of simulated time.
- Estimated reduction: `97%` time saved.
- Operational impact: fewer missed steps, faster task assignment, and a clear audit trail for every decision.

## Demo Scenarios

- `Happy Path` shows a clean run.
- `Recovery Path` shows automatic failure recovery.
- `Escalation Path` shows the human-review fallback.

## Notes

- The workflow is designed to run without external API keys.
- If you want to connect a real LLM later, the agent layer is already separated cleanly for that swap.
