# day_91 — How we designed & built it (process flow)

A plain-language map of the process, so you can retell it in an interview. Read top to bottom.

## 1 · The end-to-end delivery flow

```
┌──────────────────────────────────────────────────────────────────────────┐
│  0. PRIOR-ART CHECK (before naming anything)                               │
│     Read airms.ai + scan the category:                                     │
│     Workday Agent System of Record · Microsoft Agent 365 · ServiceNow AI   │
│     Control Tower  →  category is real & validated; "Control Tower" name   │
│     collides → choose day_91 + the day_91 story (differentiated: regulated,  │
│     eval-gated, banking)                                                    │
└───────────────────────────────┬──────────────────────────────────────────┘
                                 ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  1. JIRA FIRST (story-first cadence)                                       │
│     Epic D91-1 + 12 user stories, story points, 2 sprints                 │
│     → JIRA_IMPORT.csv  +  live WORKLOG.md (never batch-logged)             │
└───────────────────────────────┬──────────────────────────────────────────┘
                                 ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  2. DESIGN THE CONTRACT (one source of truth before any parallel work)     │
│     DESIGN_SPEC.md  — exact module signatures + the ledger envelope        │
│     config.py       — 5 agent personas, task classes, trust gates, prices  │
│     data/seed.py    — deterministic 4-sprint synthetic ledger (seed=42)    │
│                       engineered so the 3 story beats are guaranteed        │
└───────────────────────────────┬──────────────────────────────────────────┘
                                 ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  3. PARALLEL BUILD (subagent team, partitioned by file surface)            │
│                                                                            │
│     agent-1        agent-2          agent-3         agent-4                │
│     roster.py      reviews.py       payroll.py      app.py                 │
│     ledger.py      incidents.py     audit.py        (dashboard)            │
│                                                                            │
│     Each agent reads ONLY the contract + its project data, writes ONLY     │
│     its files → no merge conflicts. Orchestrator owns the contract & tests.│
│                                                                            │
│     ⚠ Reality: 3 of 4 build agents stalled on an infra watchdog →          │
│       orchestrator took over and wrote those modules directly against the  │
│       same contract. (Recorded in WORKLOG.md — honest delivery log.)       │
└───────────────────────────────┬──────────────────────────────────────────┘
                                 ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  4. TEST & TUNE (evidence-driven)                                          │
│     test_arms.py (14 tests) → all green                                    │
│     Seed retuned twice for realism (see DESIGN_NOTES.md):                  │
│       • exactly 3 trust-ladder moves, not 6 (no unrealistic double-jump)   │
│       • incidents fire on CLUSTERS only → 33 noise → 11 signal             │
└───────────────────────────────┬──────────────────────────────────────────┘
                                 ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  5. INTEGRATION QA                                                         │
│     streamlit run → HTTP 200 · headless-Chrome screenshots of 3 tabs       │
│     · payroll reconciles to the ledger · secrets sweep clean               │
└───────────────────────────────┬──────────────────────────────────────────┘
                                 ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  6. INDEPENDENT REVIEW (two more subagents)                                │
│     Reviewer agent      → correctness / simplification findings            │
│     Quality-inspector   → guardrails: synthetic-only, no fabricated        │
│                           metrics, ONE-team copy, regulatory humility,     │
│                           secrets  → fixes applied                         │
└───────────────────────────────┬──────────────────────────────────────────┘
                                 ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  7. PACKAGE FOR PUBLISH (Vijay-gated)                                      │
│     README · Dockerfile (HF Space) · requirements · .gitignore             │
│     → GitHub repo + Hugging Face Space (one-shot token, revoke after)      │
└────────────────────────────────────────────────────────────────────────────┘
```

## 2 · How the product itself works (data flow at runtime)

```
                 config.py  (personas · task classes · trust gates · pricing)
                     │
                     ▼
              data/seed.py ──────────► data/runtime/
                     (deterministic)     ├── workforce.json   (agents + human supervisors)
                                         └── ledger.jsonl     (583 activity events)
                                                 │
        ┌────────────────────────────────────────┼───────────────────────────────┐
        ▼                     ▼                    ▼                ▼               ▼
     roster.py            reviews.py          incidents.py     payroll.py       audit.py
   HR files, scope    eval-gate → PROMOTE/   cluster → case    token cost,   controls +
   of authority       HOLD/DEMOTE per         files, severity  cost/outcome, posture +
        │              (sprint, task class)        │           breakeven      evidence pack
        └───────────────────┴─────────────────────┴───────────────┴───────────────┘
                                                 │
                                                 ▼
                                              app.py
                              6-tab Streamlit HR dashboard
              Workforce · Agent file · Reviews · Incidents · Payroll · Audit
```

## 3 · The one idea to remember

**Onboarding → career.** [day_9x] runs an agent's 90-day probation. **day_91 opens the HR file on
day 91** and manages the rest of the career — reviews, promotions, discipline, payroll, audit —
for a whole digital workforce. Trust is earned per task class, by evals, and is revocable. Every
agent has a **named human supervisor**. That lifecycle framing is the differentiator the big
vendors (Workday, Microsoft, ServiceNow) haven't packaged — and day_91 does it in the
regulated-banking key.
```
   day_9x  ──(day 0–90: probation, trust ladder)──►  day_91  ──(day 91+: career, HR file)──►
```
