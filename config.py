"""day_91 shared constants — the HR department for your digital workforce.

day_91 framing: day_9x runs the 90-day probation; day_91 opens the HR file on day 91.
Synthetic world: Meridian Trust Bank (fictitious), Credit Risk Data Operations.
"""
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("DAY91_DATA_DIR", str(BASE_DIR / "data" / "runtime")))
EXPORTS_DIR = Path(os.environ.get("DAY91_EXPORTS_DIR", str(BASE_DIR / "exports")))

APP_TITLE = "day_91 — the HR department for your digital workforce"
TAGLINE = "The HR department for your digital workforce — eval-gated careers with an audit file."

# Trust ladder (day_9x vocabulary): trust is granted per task class, earned by evals, revocable.
SHADOW, GATED, AUTONOMOUS = "SHADOW", "GATED", "AUTONOMOUS"
TRUST_LEVELS = [SHADOW, GATED, AUTONOMOUS]

KINDS = ("TASK", "CREDIT", "ESCALATION")
OUTCOMES = ("ok", "escalated", "abstained", "error", "blocked")
LABELS = ("DETERMINISTIC", "LLM", "ABSTAIN")

SPRINTS = ["S1", "S2", "S3", "S4"]
SPRINT_DATES = {
    "S1": ("2026-03-02", "2026-03-16"),
    "S2": ("2026-03-17", "2026-03-31"),
    "S3": ("2026-04-01", "2026-04-15"),
    "S4": ("2026-04-16", "2026-04-30"),
}

# Synthetic token pricing (USD per 1M tokens) — payroll uses these, clearly labelled synthetic.
TOKEN_PRICE_PER_M = {"input": 3.0, "output": 15.0}
# Minutes a supervisor spends reviewing one GATED verified task — ESTIMATE, flagged in UI.
SUPERVISION_MIN_PER_GATED_TASK = 6

# Analyst-hours saved per completed ok task — ESTIMATES, must carry an ESTIMATE badge in UI.
HOURS_SAVED_PER_TASK = {
    "onboarding_qa": 0.4, "onboarding_plan": 1.5,
    "lineage_trace": 2.0, "impact_summary": 1.0,
    "dq_triage": 0.8, "rootcause_note": 1.2,
    "reg_answer": 0.7, "reg_digest": 1.0,
    "ticket_screening": 0.3, "ticket_routing": 0.2,
}

INCIDENT_TYPES = {
    "HALLUCINATION_SUSPECTED": "Output asserted facts not grounded in sources",
    "DATA_QUALITY": "Output propagated an upstream data-quality defect",
    "ACL_BLOCK": "Agent attempted an out-of-scope/blocked topic; guardrail fired",
    "ABSTENTION_REVIEW": "Abstention cluster — knowledge gap needs an expert-taught skill",
    "RUNAWAY_COST": "Single task consumed anomalous token volume",
}
SEVERITIES = ("SEV1", "SEV2", "SEV3")

HUMANS = {
    "meera": {"name": "Meera Nair", "role": "Scrum Master"},
    "rahul": {"name": "Rahul Verma", "role": "Data Platform Lead"},
    "anita": {"name": "Anita Joseph", "role": "Risk Data Manager"},
    "david": {"name": "David Chen", "role": "Compliance Lead"},
    "priya": {"name": "Priya Sharma", "role": "Delivery Manager"},
}

AGENTS = {
    "rose": {
        "name": "Agent-Rose", "role": "Onboarding Guide", "mirrors": "day_9x",
        "supervisor": "meera", "hire_date": "2026-02-16",
        "job_description": (
            "Answers team runbook and process questions with citations, drafts 90-day "
            "onboarding plans for new joiners, and raises its hand when it has no grounding."
        ),
        "scope_of_authority": {
            "can": [
                "Answer onboarding/runbook questions with cited sources",
                "Draft onboarding plans for supervisor review",
                "Log knowledge gaps for expert-taught skills",
            ],
            "cannot": [
                "Make hiring or performance decisions about people",
                "Answer without citation when grounding is missing (must abstain)",
                "Access individual customer records",
            ],
        },
        "task_classes": {
            "onboarding_qa":   {"initial": SHADOW, "gate": {"pass_rate": 0.85, "min_verified": 12, "demote_below": 0.60}},
            "onboarding_plan": {"initial": SHADOW, "gate": {"pass_rate": 0.90, "min_verified": 8,  "demote_below": 0.65}},
        },
    },
    "iris": {
        "name": "Agent-Iris", "role": "Lineage Navigator", "mirrors": "river_fish",
        "supervisor": "rahul", "hire_date": "2026-02-28",
        "job_description": (
            "Traces column-level data lineage across the credit-risk estate and drafts "
            "impact-analysis summaries for platform changes."
        ),
        "scope_of_authority": {
            "can": [
                "Trace column lineage from deterministic metadata",
                "Draft impact summaries for supervisor review",
                "Flag lineage gaps where metadata is incomplete",
            ],
            "cannot": [
                "Modify production metadata or pipelines",
                "Assert lineage where metadata is missing (must flag the gap)",
                "Access production data values",
            ],
        },
        "task_classes": {
            "lineage_trace":  {"initial": GATED, "gate": {"pass_rate": 0.90, "min_verified": 10, "demote_below": 0.65}},
            "impact_summary": {"initial": SHADOW, "gate": {"pass_rate": 0.90, "min_verified": 10, "demote_below": 0.65}},
        },
    },
    "lily": {
        "name": "Agent-Lily", "role": "DQ Triage Analyst", "mirrors": "risk_dq_governance",
        "supervisor": "anita", "hire_date": "2026-02-28",
        "job_description": (
            "Clusters and prioritises data-quality issues on regulatory feeds and drafts "
            "root-cause notes for the risk data manager."
        ),
        "scope_of_authority": {
            "can": [
                "Cluster and rank DQ issues by materiality",
                "Draft root-cause notes with evidence references",
                "Recommend (not apply) rule threshold changes",
            ],
            "cannot": [
                "Close DQ issues without human sign-off",
                "Change DQ rule thresholds in production",
                "Contact upstream system owners directly",
            ],
        },
        "task_classes": {
            "dq_triage":      {"initial": GATED, "gate": {"pass_rate": 0.88, "min_verified": 10, "demote_below": 0.65}},
            "rootcause_note": {"initial": SHADOW, "gate": {"pass_rate": 0.90, "min_verified": 10, "demote_below": 0.65}},
        },
    },
    "lotus": {
        "name": "Agent-Lotus", "role": "Regulatory Research Assistant", "mirrors": "reg_rag_assistant",
        "supervisor": "david", "hire_date": "2026-03-10",
        "job_description": (
            "Answers regulatory questions with citations from the approved corpus and gives an "
            "honest 'I don't know' when the evidence is insufficient."
        ),
        "scope_of_authority": {
            "can": [
                "Answer reg questions with citations from the approved corpus",
                "Produce weekly regulation digests for compliance review",
                "Abstain and log the gap when evidence is insufficient",
            ],
            "cannot": [
                "Give regulatory interpretations as advice",
                "Answer from outside the approved corpus",
                "Handle individual customer complaints or data",
            ],
        },
        "task_classes": {
            "reg_answer": {"initial": GATED, "gate": {"pass_rate": 0.90, "min_verified": 10, "demote_below": 0.70}},
            "reg_digest": {"initial": SHADOW, "gate": {"pass_rate": 0.90, "min_verified": 8,  "demote_below": 0.65}},
        },
    },
    "jasmine": {
        "name": "Agent-Jasmine", "role": "Intake Scout", "mirrors": "job_search_agent (pattern)",
        "supervisor": "priya", "hire_date": "2026-03-10",
        "job_description": (
            "Scans and screens inbound data-request tickets across intake channels, tags them, "
            "and routes them to the right squad queue."
        ),
        "scope_of_authority": {
            "can": [
                "Screen and tag inbound tickets against the intake rubric",
                "Route tickets to squad queues",
                "Flag ambiguous requests for human triage",
            ],
            "cannot": [
                "Reject or close a ticket",
                "Commit delivery dates to requesters",
                "Read attachments containing customer data",
            ],
        },
        "task_classes": {
            "ticket_screening": {"initial": AUTONOMOUS, "gate": {"pass_rate": 0.85, "min_verified": 10, "demote_below": 0.75}},
            "ticket_routing":   {"initial": GATED, "gate": {"pass_rate": 0.85, "min_verified": 10, "demote_below": 0.70}},
        },
    },
}
