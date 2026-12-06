# WERKcrew AI

An AI coordination agent for small skilled-trade companies (renovation, finishing, installation). It takes in jobs, works out what is still unknown, plans site assessments, schedules crews across several jobs at once, prices plans deterministically, and stops to ask the owner whenever a decision is theirs.

**Live demo:** https://jabloniec8372-cpu.github.io/aboutMe/werkcrew/
Related: [werkcrew-demo](https://github.com/jabloniec8372-cpu/werkcrew-demo) (clickable demo + example company website) · [werkcrew-mobile](https://github.com/jabloniec8372-cpu/werkcrew-mobile) (Flutter field app)

## What makes it different

- **The LLM orchestrates; code decides.** The agent (Strands Agents SDK) chooses which tool to call next. Schedules, prices, worker and vehicle assignments are computed by deterministic modules, never by the model.
- **Human authority is explicit.** The agent pauses at owner decisions (human-in-the-loop interrupt/resume with persisted sessions) and resumes from durable state. Facts reported by workers are recorded as facts, not "approved".
- **One job waits, the others keep moving.** A job blocked on a human decision does not stop unrelated work; the multi-job dispatcher replans only what is affected.
- **No deception by construction.** A `NO_DECEPTION` layer (`werkcrew_ai.domain.decision_semantics`) validates and labels model output, so drafts are never presented as confirmed facts.
- **Durable, idempotent state.** SQLite with migrations, append-only event history, compare-and-swap updates and idempotent ingestion.

## Modules

| Module | What it does |
| --- | --- |
| M1 Intake | Normalises a job request, finds missing information and risks, decides whether a site visit is needed |
| M2 Field | Site-visit workflow and durable inbox for facts from the field app (e.g. "unavailable today") |
| M3 Planning | Plan A / Plan B candidates and feasibility against skills, availability and vehicles |
| M4 Agent | Strands agent orchestrating the tools, with a public activity timeline (no private model reasoning) |
| M5 Pricing | Deterministic pricing: materials, labour, overhead, risk reserve, margin, VAT |
| M6 Owner decision | Real interrupt/resume of the agent on an owner decision |
| M7 Dispatch | Persistent multi-job daily dispatch and recovery after changes |
| M8 Configuration | Versioned business configuration (catalogue, crews, vehicles) |

Architecture decisions are recorded as ADRs in [`docs/decisions`](docs/decisions/README.md); governance rules in [`docs/governance`](docs/governance/README.md). Most documentation is in Polish; see [`README.pl.md`](README.pl.md) for the full Polish setup guide.

## Model providers

The agent runs on **Amazon Bedrock** by default, or on **any OpenAI-compatible endpoint** (for example a local model router) by setting `WERKCREW_MODEL_PROVIDER=openai_compat`. Nothing about the agent loop, tools or validation changes with the provider. See [ADR-0015](docs/decisions/0015-model-provider-switch.md) and `.env.example`.

## Run locally

Python 3.11+.

```powershell
git clone https://github.com/jabloniec8372-cpu/werkcrew
cd werkcrew
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH = "$PWD\src"
# Option A: Amazon Bedrock
$env:WERKCREW_BEDROCK_MODEL_ID = "<model id or inference profile>"
$env:WERKCREW_AWS_REGION = "<region>"
# Option B: any OpenAI-compatible endpoint
# $env:WERKCREW_MODEL_PROVIDER = "openai_compat"
# $env:WERKCREW_OPENAI_BASE_URL = "http://localhost:3001/v1"
# $env:WERKCREW_OPENAI_API_KEY = "<key>"
python -m uvicorn werkcrew_ai.api.app:app --reload --port 8010
```

Open http://127.0.0.1:8010/demo/coordinator and select **Uruchom WERKcrew Agent** (Run WERKcrew Agent). The built-in screens use synthetic demo data (`DEMO_SYNTHETIC`).

## Tests

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m pytest
```

About 1,480 unit and integration tests cover the deterministic modules, the decision-semantics rules and the agent orchestration (with a fake model).

## License

All rights reserved. The code is public for viewing and evaluation; see [LICENSE](LICENSE). Want an agent like this for your business? Get in touch via https://jabloniec8372-cpu.github.io/aboutMe/
