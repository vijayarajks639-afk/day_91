# day_91 — Design Spec (build contract)

**day_91 — the HR department for your digital workforce.** The HR department for a digital
agent workforce. day_91 story: day_9x onboards an agent through a 90-day probation; **day_91 opens
the HR file on day 91** — reviews, promotions, incidents, payroll, audit evidence, for the rest
of the agent's career.

Every module MUST follow this spec exactly — four agents build in parallel against it.

## World

Synthetic bank ("Meridian Trust Bank" — fictitious) Credit Risk Data Operations organisation.
**Synthetic data only. No real employers, no real people, no real metrics.** All numbers derive
from the seeded ledger. $0/keyless — no API keys anywhere in v0.1.

ONE-team values in ALL copy: agents have **named human supervisors**; humans are credited
reviewers/teachers; never human-vs-AI comparison; never "replacement" language.

## The digital workforce (5 agents — personas mirror Vijay's real prototypes)

| id | Name | Role (job description) | Mirrors | Supervisor (human) | Hire date (= day_9x graduation) |
|---|---|---|---|---|---|
| `rose` | Agent-Rose | Onboarding Guide — answers team runbook/process questions, drafts onboarding plans | day_9x | Meera Nair, Scrum Master | 2026-02-16 |
| `iris` | Agent-Iris | Lineage Navigator — traces column-level data lineage, impact analysis | river_fish | Rahul Verma, Data Platform Lead | 2026-02-28 |
| `lily` | Agent-Lily | DQ Triage Analyst — clusters & prioritises data-quality issues, drafts root-cause notes | risk_dq_governance | Anita Joseph, Risk Data Manager | 2026-02-28 |
| `lotus` | Agent-Lotus | Regulatory Research Assistant — cited answers over the reg corpus, abstains when unsure | reg_rag_assistant | David Chen, Compliance Lead | 2026-03-10 |
| `jasmine` | Agent-Jasmine | Intake Scout — scans/screens inbound data-request tickets across sources, routes them | job_search_agent (pattern) | Priya Sharma, Delivery Manager | 2026-03-10 |

Humans (synthetic): the 5 supervisors above. Each agent has exactly one supervisor.

## Task classes, gates, trust (day_9x vocabulary)

Trust levels: `SHADOW` → `GATED` → `AUTONOMOUS` (constants in config.py). Trust is **per task
class**, promotion/demotion decided **only by evals** (never vibes).

Each agent has 2 task classes; each class has a gate: `{"pass_rate": float, "min_verified": int,
"demote_below": float}`. Defined in `config.AGENTS[id]["task_classes"]`. Initial trust per class
also defined there.

**Seed-guaranteed story beats (tests assert these):**
- `iris/lineage_trace`: GATED → **PROMOTED** to AUTONOMOUS at end of S2 (pass_rate crosses 0.90 gate).
- `jasmine/ticket_screening`: AUTONOMOUS → **DEMOTED** to GATED at end of S3 (pass_rate collapse + SEV2 incident cluster).
- `rose/onboarding_qa`: SHADOW → **PROMOTED** to GATED at end of S3.
- ≥ 8 incidents across the workforce, incl. ≥1 SEV1, spread over types.

## Sprints

`config.SPRINTS = ["S1","S2","S3","S4"]`, 15-day sprints starting 2026-03-02 (S1) through
2026-04-27+ (S4 ends 2026-05-08). `config.SPRINT_DATES = {"S1": ("2026-03-02","2026-03-16"), ...}`.
Reviews happen at each sprint end.

## Data flow (functional — nothing mutates the seeded ledger)

```
data/seed.py  --writes-->  data/runtime/workforce.json + data/runtime/ledger.jsonl
ledger.load_ledger() --> events (list[dict])
reviews.build_reviews(events, workforce)   --> review records + trust trajectory (derived)
incidents.build_incidents(events)          --> case files (derived)
payroll.*(events)                          --> DataFrames (derived)
audit.*(workforce, reviews, incidents, events) --> control tables + evidence packs
app.py --> consumes ONLY the public APIs above
```

## Ledger envelope (THE federation contract)

One JSON object per line in `data/runtime/ledger.jsonl`:

```json
{"ts": "2026-03-04T10:22:00", "sprint": "S1", "agent": "iris", "kind": "TASK",
 "task_class": "lineage_trace", "ref": "T-0123",
 "summary": "Traced CUST_BAL.origination_amt to source",
 "tokens_in": 1840, "tokens_out": 420,
 "outcome": "ok", "verified": true, "label": "DETERMINISTIC"}
```

- `kind` ∈ {"TASK", "CREDIT", "ESCALATION"} (seed writes only these; REVIEW/PROMOTION/DEMOTION
  are *derived* by reviews.py, not stored).
- `outcome` ∈ {"ok", "escalated", "abstained", "error", "blocked"}.
- `verified`: bool — whether a human supervisor spot-checked this output.
- `label` ∈ {"DETERMINISTIC", "LLM", "ABSTAIN"} (day_9x provenance vocabulary).
- `ledger.ENVELOPE_KEYS` lists required keys; `ledger.append()` validates against them.
- Future federation: a real agent joins by emitting this envelope (day_9x Output envelope maps
  1:1: abstained→outcome "abstained", acl_blocked→"blocked", escalation→"escalated").

## Module contracts (exact public signatures)

### config.py (orchestrator-owned — already written, DO NOT MODIFY)
Constants: `BASE_DIR`, `DATA_DIR` (env `DAY91_DATA_DIR` override), `SHADOW/GATED/AUTONOMOUS`,
`TRUST_LEVELS`, `OUTCOMES`, `LABELS`, `KINDS`, `SPRINTS`, `SPRINT_DATES`, `AGENTS`, `HUMANS`,
`INCIDENT_TYPES`, `SEVERITIES`, `TOKEN_PRICE_PER_M`, `SUPERVISION_MIN_PER_GATED_TASK`,
`HOURS_SAVED_PER_TASK` (estimates dict, flagged), `APP_TITLE`, `TAGLINE`.

### data/seed.py (orchestrator-owned — already written, DO NOT MODIFY)
`generate(force: bool = False) -> None` — writes workforce.json + ledger.jsonl into
`config.DATA_DIR` (creates dir). Deterministic (`random.seed(42)`). Idempotent unless force.

### roster.py  (Agent 1)
```python
def ensure_data() -> None                    # calls seed.generate() if runtime files missing
def load_workforce() -> dict                 # {"agents": {id: {...}}, "humans": {id: {...}}}
def agent_file(agent_id: str) -> dict        # full HR file incl. job description, scope_of_authority (list[str]), supervisor dict, hire_date, task_classes with gates & initial trust
def scope_of_authority(agent_id: str) -> dict  # {"can": [...], "cannot": [...]} — the "stays human" list per agent
```

### ledger.py  (Agent 1)
```python
ENVELOPE_KEYS: tuple[str, ...]
def load_ledger() -> list[dict]              # ensure_data() then read jsonl
def query(events, agent=None, sprint=None, kind=None, task_class=None, outcome=None) -> list[dict]
def append(event: dict, path=None) -> None   # validate keys/enums, append one line (federation entry point)
def totals(events) -> dict                   # {"events": n, "tokens_in": n, "tokens_out": n, "by_agent": {...}}
```

### reviews.py  (Agent 2)
```python
def build_reviews(events: list[dict], workforce: dict) -> list[dict]
# one record per (sprint, agent, task_class):
# {"sprint","agent","task_class","verified_n","pass_rate","gate":{...},
#  "decision": "PROMOTE"|"HOLD"|"DEMOTE","from_level","to_level",
#  "evidence_refs": [ledger refs sampled],"manager_note": str}
# Rules: PROMOTE if pass_rate >= gate.pass_rate AND verified_n >= gate.min_verified and not top level.
#        DEMOTE if pass_rate < gate.demote_below, and not bottom level.
#        (Design decision — see DESIGN_NOTES.md: incident CLUSTERS do NOT auto-demote; they
#         surface on the audit posture as AMBER instead. Rationale: a high-output agent that is
#         above its demote line but has an error cluster reads as "watch, don't demote" — the
#         lily story. Auto-demoting on clusters would over-punish and muddy the eval signal.)
#        Trust carries forward sprint to sprint from initial trust.
# manager_note: deterministic template mentioning the supervisor by name (ONE-team voice).
def trust_trajectory(reviews: list[dict], workforce: dict) -> dict   # {agent: {task_class: [(sprint, level), ...]}}
def current_trust(reviews: list[dict], workforce: dict) -> dict      # {agent: {task_class: level}}
```

### incidents.py  (Agent 2)
```python
def build_incidents(events: list[dict]) -> list[dict]
# Derive deterministically from ledger: outcome "error" -> HALLUCINATION_SUSPECTED or DATA_QUALITY
# (by task_class), "blocked" -> ACL_BLOCK, "abstained" clusters (>=3/sprint/class) -> ABSTENTION_REVIEW,
# tokens_out > 6000 on a single task -> RUNAWAY_COST.
# Record: {"id":"INC-001","ts","sprint","agent","task_class","type","severity","summary",
#          "status": "OPEN"|"REMEDIATED"|"CLOSED","remediation","retraining_note","evidence_refs"}
# Severity: SEV1 rare (RUNAWAY_COST or repeated error same day), SEV2 clusters, SEV3 singles.
# Older sprints CLOSED, latest sprint some OPEN.
def incidents_by_agent(incidents) -> dict
```

### payroll.py  (Agent 3)
```python
import pandas as pd
def payroll_by_sprint(events) -> pd.DataFrame   # columns: agent, sprint, tasks, tokens_in, tokens_out, cost_usd
def cost_per_outcome(events) -> pd.DataFrame    # agent, tasks_ok, cost_usd, cost_per_ok_task
def breakeven(events) -> pd.DataFrame           # agent, sprint, hours_saved_est, supervision_hours_est, net_hours
# cost = tokens/1e6 * TOKEN_PRICE_PER_M; hours_saved uses config.HOURS_SAVED_PER_TASK (ESTIMATE — label it);
# supervision_hours = GATED verified tasks * SUPERVISION_MIN_PER_GATED_TASK / 60.
```

### audit.py  (Agent 3)
```python
CONTROLS: list[dict]   # 6 controls: AGENT_IDENTITY, NAMED_SUPERVISOR, SCOPE_DOCUMENTED,
                       # EVAL_GATED_PROMOTION, INCIDENT_PROCESS, COST_METERING
                       # each: {"id","control","framework_refs": ["SR 26-2 (illustrative)","EU AI Act Art. 9/14 (illustrative)","BCBS 239 (illustrative)"]}
def control_table(agent_id, workforce, reviews, incidents, events) -> list[dict]
# per control: {"id","control","status": "GREEN"|"AMBER"|"RED","evidence": str, "framework_refs": [...]}
# Status derived from data (e.g., INCIDENT_PROCESS = AMBER if any OPEN SEV1/SEV2 for agent).
def overall_posture(workforce, reviews, incidents, events) -> dict   # {agent_id: "GREEN"|"AMBER"|"RED"} worst-of
def export_evidence_pack(agent_id, workforce, reviews, incidents, events, dest_dir=None) -> "Path"
# writes markdown evidence pack (HR file summary + trust trajectory + reviews + incidents + controls) to exports/, returns path
```

### app.py  (Agent 4)
Streamlit, wide layout, `APP_TITLE`/`TAGLINE` from config. `@st.cache_resource` boot that calls
`roster.ensure_data()` and loads everything once. Sidebar: day_91 story ("day_9x runs the
90-day probation; day_91 opens the HR file on day 91"), honest PROTOTYPE note, synthetic-data note,
prior-art one-liner ("category shipped by Workday ASOR / Microsoft Agent 365 / ServiceNow AI
Control Tower — day_91 is the regulated-banking, eval-gated take"). Tabs:
1. **Workforce** — org view: supervisors (humans) with their agents beneath (ONE team), posture
   chip per agent (from audit.overall_posture), headline metrics row (agents, humans, events,
   total cost, open incidents).
2. **Agent file** — selectbox → HR file: job description, scope of authority (can/cannot),
   supervisor, hire date, per-class trust NOW + trajectory table.
3. **Reviews** — sprint selector → review records; decisions colour-coded; manager notes;
   promotions/demotions called out.
4. **Incidents** — filterable table (agent/severity/status); case-file expander per incident.
5. **Payroll** — payroll_by_sprint pivot, cost_per_outcome, breakeven (ESTIMATE badges on
   estimated columns).
6. **Audit** — agent selector → control table with GREEN/AMBER/RED chips; download button for
   evidence pack (calls export_evidence_pack, offers file bytes).
Pure stdlib+streamlit+pandas. NO API keys. No external assets. Charts: st.dataframe /
st.bar_chart / st.line_chart only (no matplotlib).

### test_arms.py (orchestrator-owned, written after builds)
pytest asserting: seed determinism; envelope validation; the guaranteed story beats (iris
promotion S2, jasmine demotion S3, rose promotion S3); ≥8 incidents with ≥1 SEV1; payroll
totals reconcile with ledger totals; evidence pack file written; posture map covers all 5 agents.

## Code style
Python 3.11+, type hints on public functions, module docstring stating purpose + day_91 framing
in one line, no prints (except seed.py summary line), deterministic everywhere (seed 42), paths
via `pathlib` + `config.DATA_DIR`. Dependencies: streamlit, pandas, pytest ONLY.
