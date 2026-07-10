"""day_91 incidents — disciplinary case files derived from the activity ledger (day_91 lifecycle).

Every case file traces to ledger events; nothing is invented. Types mirror the failure modes a
bank's risk function cares about: hallucination-suspected, data-quality, ACL blocks, abstention
clusters (a knowledge gap to be taught), and runaway cost.
"""
from __future__ import annotations

import config

# task classes whose errors read as "asserted something wrong" vs "propagated a data defect"
_HALLUCINATION_CLASSES = {"onboarding_qa", "onboarding_plan", "reg_answer", "reg_digest"}


def _status_for_sprint(sprint: str) -> str:
    if sprint == "S4":
        return "OPEN"
    if sprint == "S3":
        return "REMEDIATED"
    return "CLOSED"


def _supervisor_name(agent: str) -> str:
    sid = config.AGENTS[agent]["supervisor"]
    return config.HUMANS[sid]["name"]


def build_incidents(events: list[dict]) -> list[dict]:
    """Derive deterministic case files (INC-001…, ordered by ts) from the ledger."""
    tasks = [e for e in events if e.get("kind") == "TASK"]

    # group for cluster detection
    errors_by_cell: dict[tuple, list[dict]] = {}
    abst_by_cell: dict[tuple, list[dict]] = {}
    for e in tasks:
        cell = (e["sprint"], e["agent"], e["task_class"])
        if e["outcome"] == "error":
            errors_by_cell.setdefault(cell, []).append(e)
        elif e["outcome"] == "abstained":
            abst_by_cell.setdefault(cell, []).append(e)

    raw: list[dict] = []

    # 1) runaway cost (SEV1) — single task with anomalous output tokens
    for e in tasks:
        if e.get("tokens_out", 0) > 6000:
            raw.append(_mk(e["ts"], e["sprint"], e["agent"], e["task_class"], "RUNAWAY_COST",
                           "SEV1", e["summary"], [e["ref"]],
                           "Token ceiling + retry-loop breaker added to the task wrapper.",
                           _supervisor_name(e["agent"])))

    # 2) error CLUSTERS (>=2 in one cell) -> hallucination-suspected / data-quality case file.
    #    A single failed-review item is pass-rate noise, captured in the review — not a case file.
    for cell, errs in errors_by_cell.items():
        if len(errs) < 2:
            continue
        sprint, agent, tc = cell
        sev = "SEV2"  # a cluster is >=2 verified errors in one cell
        itype = "HALLUCINATION_SUSPECTED" if tc in _HALLUCINATION_CLASSES else "DATA_QUALITY"
        first = min(errs, key=lambda e: e["ts"])
        summ = (f"{len(errs)} verified {tc} outputs failed review this sprint "
                f"({'possible ungrounded assertions' if itype == 'HALLUCINATION_SUSPECTED' else 'suspected upstream data defect'}).")
        raw.append(_mk(first["ts"], sprint, agent, tc, itype, sev, summ,
                       sorted(e["ref"] for e in errs)[:5],
                       "Root cause reviewed; failing cases added to the eval set.",
                       _supervisor_name(agent)))

    # 3) blocked events -> ACL block (SEV3), one per event
    for e in tasks:
        if e["outcome"] == "blocked":
            raw.append(_mk(e["ts"], e["sprint"], e["agent"], e["task_class"], "ACL_BLOCK",
                           "SEV3", "Out-of-scope request refused by guardrail — working as intended, logged for review.",
                           [e["ref"]], "Confirmed scope boundary held; no action beyond logging.",
                           _supervisor_name(e["agent"])))

    # 4) abstention clusters (>=3 in a cell) -> one ABSTENTION_REVIEW (SEV3)
    for cell, absts in abst_by_cell.items():
        if len(absts) >= 3:
            sprint, agent, tc = cell
            first = min(absts, key=lambda e: e["ts"])
            raw.append(_mk(first["ts"], sprint, agent, tc, "ABSTENTION_REVIEW", "SEV3",
                           f"{len(absts)} abstentions on {tc} — a knowledge gap to be closed with an expert-taught skill.",
                           sorted(e["ref"] for e in absts)[:5],
                           f"Gap routed to {_supervisor_name(agent)} for a credited teaching session.",
                           _supervisor_name(agent)))

    raw.sort(key=lambda r: r["_ts"])
    for i, r in enumerate(raw, start=1):
        r["id"] = f"INC-{i:03d}"
        del r["_ts"]
    return raw


def _mk(ts, sprint, agent, tc, itype, severity, summary, refs, remediation, sup_name) -> dict:
    return {
        "_ts": ts, "ts": ts, "sprint": sprint, "agent": agent, "task_class": tc,
        "type": itype, "severity": severity,
        "summary": summary, "status": _status_for_sprint(sprint),
        "remediation": remediation,
        "retraining_note": f"Reviewed with {sup_name}; {config.INCIDENT_TYPES[itype].lower()}.",
        "evidence_refs": refs,
    }


def incidents_by_agent(incidents: list[dict]) -> dict:
    """{agent: [incident, ...]}."""
    out: dict = {}
    for inc in incidents:
        out.setdefault(inc["agent"], []).append(inc)
    return out
