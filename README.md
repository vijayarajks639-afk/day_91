---
title: day_91
emoji: 🗂️
colorFrom: indigo
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# day_91 — the HR department for your digital workforce

> **The HR department for your digital workforce — eval-gated careers with an audit file.**

**Status: PROTOTYPE** · synthetic data only · $0 / keyless · Streamlit

## The day_91 story

[day_9x](https://huggingface.co/spaces/vijayarajks/day-9x) onboards an AI agent like a new
hire — a 90-day probation with a trust ladder and eval-gated promotion. **day_91 opens the HR
file on day 91**: the day probation ends and the agent's *career* begins. Performance reviews,
promotions and demotions, disciplinary case files, payroll, and an audit evidence pack — for a
whole digital workforce, not a single hire.

One thesis, two products: **onboarding (day_9x) → talent management (day_91).**

## What it shows

A simulated 5-agent workforce (personas mirror real prototypes I've built) inside a fictitious
bank's Credit Risk Data Operations org, across four 15-day sprints:

| Tab | What you see |
|---|---|
| **Workforce** | The org, ONE team: named human supervisors with their agents, posture chips |
| **Agent file** | Job description, scope of authority (incl. the "stays human" list), trust per task class |
| **Reviews** | Sprint-end scorecards — promotion/demotion decided by evals, never vibes |
| **Incidents** | Disciplinary case files: hallucination-suspected, ACL blocks, runaway cost… |
| **Payroll** | Token cost per agent per sprint, cost per outcome, breakeven (estimates flagged) |
| **Audit** | Control table per agent (GREEN/AMBER/RED) + downloadable evidence pack |

The **activity-ledger envelope is an open contract**: real agents can later join this workforce
as "lateral hires" by emitting the same JSONL envelope (see `DESIGN_SPEC.md`).

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py        # data self-seeds deterministically on first boot
pytest test_arms.py         # verify the seeded story beats
```

## Honesty notes

- **Everything is synthetic.** "Meridian Trust Bank" is fictitious; all metrics derive from a
  deterministic seeded ledger; estimate columns are labelled ESTIMATE.
- **Prior art, acknowledged:** this category shipped in 2025–26 — Workday Agent System of
  Record ("governed like employees"), Microsoft Agent 365 (agent registry + Entra Agent ID),
  ServiceNow AI Control Tower. day_91 is an independent prototype exploring the
  **regulated-banking, eval-gated** take: what a bank's risk function asks for next.
  (Not affiliated with airms.ai, an ISO 42001 consulting framework.)
- **Framework references are illustrative.** SR 26-2 / EU AI Act / BCBS 239 mentions show how
  evidence *could* map to supervisory expectations — this is a demo, not compliance advice.
- **ONE team.** Every agent has a named human supervisor; humans appear as credited teachers
  and reviewers. No human-vs-AI comparisons, ever.

## Architecture

```
config.py            personas, task classes, gates, pricing (single source of truth)
data/seed.py         deterministic 4-sprint ledger (583 events, story beats guaranteed)
roster.py            HR files, scope of authority
ledger.py            append-only activity ledger — THE federation contract
reviews.py           eval-gated sprint reviews -> promote / hold / demote
incidents.py         derived disciplinary case files
payroll.py           token cost, cost-per-outcome, breakeven (pandas)
audit.py             control table + posture + evidence-pack export
app.py               6-tab Streamlit HR dashboard
```

Built with a multi-agent delivery team (4 builders + reviewer + quality inspector) under Jira
sprint governance — see `WORKLOG.md` and `JIRA_IMPORT.csv`.
