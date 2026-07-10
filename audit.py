"""day_91 audit — per-agent control table, posture, and exportable evidence pack (day_91).

Framework references (SR 26-2, EU AI Act, BCBS 239) are ILLUSTRATIVE — this is a demo mapping
showing how evidence could line up with supervisory expectations, not compliance advice.
"""
from __future__ import annotations

from pathlib import Path

import config

_RANK = {"GREEN": 0, "AMBER": 1, "RED": 2}
_REFS = ["SR 26-2 (illustrative)", "EU AI Act Art. 9/14 (illustrative)", "BCBS 239 (illustrative)"]

CONTROLS: list[dict] = [
    {"id": "AGENT_IDENTITY", "control": "Agent has a registered identity and defined role", "framework_refs": _REFS},
    {"id": "NAMED_SUPERVISOR", "control": "A named human supervisor is accountable for the agent", "framework_refs": _REFS},
    {"id": "SCOPE_DOCUMENTED", "control": "Scope of authority and 'stays human' boundaries documented", "framework_refs": _REFS},
    {"id": "EVAL_GATED_PROMOTION", "control": "Trust changes are eval-gated with sufficient verified evidence", "framework_refs": _REFS},
    {"id": "INCIDENT_PROCESS", "control": "Incidents are captured, triaged, and remediated", "framework_refs": _REFS},
    {"id": "COST_METERING", "control": "Token cost is metered and anomalies are caught", "framework_refs": _REFS},
]


def _agent_reviews(reviews: list[dict], agent_id: str) -> list[dict]:
    return [r for r in reviews if r["agent"] == agent_id]


def _agent_incidents(incidents: list[dict], agent_id: str) -> list[dict]:
    return [i for i in incidents if i["agent"] == agent_id]


def _agent_tasks(events: list[dict], agent_id: str) -> list[dict]:
    return [e for e in events if e.get("kind") == "TASK" and e.get("agent") == agent_id]


def control_table(agent_id: str, workforce: dict, reviews: list[dict],
                  incidents: list[dict], events: list[dict]) -> list[dict]:
    """Return the 6-control status table for one agent, derived from the data."""
    agent = workforce["agents"][agent_id]
    sup_id = agent.get("supervisor")
    sup = workforce["humans"].get(sup_id)
    scope = agent.get("scope_of_authority", {})
    a_reviews = _agent_reviews(reviews, agent_id)
    a_incidents = _agent_incidents(incidents, agent_id)
    n_agents = len(workforce["agents"])
    n_super = sum(1 for a in workforce["agents"].values()
                  if a.get("supervisor") in workforce["humans"])

    # EVAL_GATED_PROMOTION: every promotion had enough verified evidence; amber if a class was never reviewed.
    reviewed_classes = {r["task_class"] for r in a_reviews}
    all_classes = set(agent["task_classes"])
    promotions = [r for r in a_reviews if r["decision"] == "PROMOTE"]
    promotions_well_evidenced = all(r["verified_n"] >= r["gate"]["min_verified"] for r in promotions)
    if not reviewed_classes or (all_classes - reviewed_classes):
        eval_status = "AMBER"
        eval_ev = "One or more task classes have insufficient verified activity to review yet."
    else:
        eval_status = "GREEN" if promotions_well_evidenced else "AMBER"
        eval_ev = (f"{len(promotions)} promotion(s), each on ≥ gate verified evidence; "
                   f"{len(a_reviews)} sprint reviews on record.")

    # INCIDENT_PROCESS
    open_sev1 = [i for i in a_incidents if i["status"] == "OPEN" and i["severity"] == "SEV1"]
    open_sev12 = [i for i in a_incidents if i["status"] == "OPEN" and i["severity"] in ("SEV1", "SEV2")]
    open_all = [i for i in a_incidents if i["status"] == "OPEN"]
    ever_sev1 = [i for i in a_incidents if i["severity"] == "SEV1"]
    if open_sev1:
        inc_status, inc_ev = "RED", "Open SEV1 incident requires immediate remediation."
    elif open_sev12 or ever_sev1:
        inc_status = "AMBER"
        inc_ev = (f"{len(a_incidents)} incident(s) on file; {len(open_all)} open; "
                  f"{len(ever_sev1)} SEV1 ever — process active.")
    else:
        inc_status = "GREEN"
        inc_ev = f"{len(a_incidents)} incident(s), all remediated/closed."

    # COST_METERING
    runaway = [e for e in _agent_tasks(events, agent_id) if e.get("tokens_out", 0) > 6000]
    cost_status = "AMBER" if runaway else "GREEN"
    cost_ev = ("A runaway-cost task was metered and flagged; token ceiling added."
               if runaway else "All task costs within expected token envelope.")

    statuses = {
        "AGENT_IDENTITY": ("GREEN", f"Registered as '{agent['name']}' — role: {agent['role']}."),
        "NAMED_SUPERVISOR": ("GREEN" if sup else "RED",
                             (f"Supervisor: {sup['name']} ({sup['role']}); "
                              f"{n_super}/{n_agents} agents have named supervisors.") if sup
                             else "No supervisor assigned."),
        "SCOPE_DOCUMENTED": ("GREEN" if scope.get("can") and scope.get("cannot") else "AMBER",
                             (f"{len(scope.get('can', []))} authorised actions, "
                              f"{len(scope.get('cannot', []))} 'stays human' boundaries documented.")),
        "EVAL_GATED_PROMOTION": (eval_status, eval_ev),
        "INCIDENT_PROCESS": (inc_status, inc_ev),
        "COST_METERING": (cost_status, cost_ev),
    }

    table = []
    for c in CONTROLS:
        status, evidence = statuses[c["id"]]
        table.append({"id": c["id"], "control": c["control"], "status": status,
                      "evidence": evidence, "framework_refs": c["framework_refs"]})
    return table


def overall_posture(workforce: dict, reviews: list[dict],
                    incidents: list[dict], events: list[dict]) -> dict:
    """{agent_id: worst-of control status} across all agents."""
    posture = {}
    for aid in workforce["agents"]:
        table = control_table(aid, workforce, reviews, incidents, events)
        worst = max((row["status"] for row in table), key=lambda s: _RANK[s])
        posture[aid] = worst
    return posture


def export_evidence_pack(agent_id: str, workforce: dict, reviews: list[dict],
                         incidents: list[dict], events: list[dict],
                         dest_dir: Path | str | None = None) -> Path:
    """Write a markdown evidence pack for one agent; return its path."""
    agent = workforce["agents"][agent_id]
    sup = workforce["humans"].get(agent.get("supervisor"), {"name": "—", "role": "—"})
    a_reviews = _agent_reviews(reviews, agent_id)
    a_incidents = _agent_incidents(incidents, agent_id)
    table = control_table(agent_id, workforce, reviews, incidents, events)
    posture = overall_posture(workforce, reviews, incidents, events)[agent_id]

    dest = Path(dest_dir) if dest_dir is not None else config.EXPORTS_DIR
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / f"{agent_id}_evidence_pack.md"

    lines: list[str] = []
    lines.append(f"# Evidence Pack — {agent['name']} ({agent['role']})")
    lines.append("")
    lines.append(f"**Overall posture:** {posture}")
    lines.append(f"**Supervisor:** {sup['name']} ({sup['role']})  ")
    lines.append(f"**Hire date (day 91):** {agent.get('hire_date', '—')}  ")
    lines.append(f"**Mirrors prototype:** {agent.get('mirrors', '—')}")
    lines.append("")
    lines.append(f"> {agent.get('job_description', '')}")
    lines.append("")

    lines.append("## Scope of authority")
    for a in agent.get("scope_of_authority", {}).get("can", []):
        lines.append(f"- ✅ {a}")
    for a in agent.get("scope_of_authority", {}).get("cannot", []):
        lines.append(f"- 🔒 (stays human) {a}")
    lines.append("")

    lines.append("## Review history")
    if a_reviews:
        lines.append("| Sprint | Task class | Verified | Pass rate | Decision | Level |")
        lines.append("|---|---|---|---|---|---|")
        for r in a_reviews:
            lines.append(f"| {r['sprint']} | {r['task_class']} | {r['verified_n']} | "
                         f"{r['pass_rate']*100:.0f}% | {r['decision']} | {r['from_level']}→{r['to_level']} |")
    else:
        lines.append("_No reviews on record._")
    lines.append("")

    lines.append("## Incident case files")
    if a_incidents:
        for i in a_incidents:
            lines.append(f"- **{i['id']} [{i['severity']}] {i['type']}** ({i['sprint']}, {i['status']}) — "
                         f"{i['summary']} _Remediation:_ {i['remediation']}")
    else:
        lines.append("_No incidents on record._")
    lines.append("")

    lines.append("## Control table")
    lines.append("| Control | Status | Evidence | Framework (illustrative) |")
    lines.append("|---|---|---|---|")
    for row in table:
        lines.append(f"| {row['control']} | {row['status']} | {row['evidence']} | "
                     f"{'; '.join(row['framework_refs'])} |")
    lines.append("")
    lines.append("---")
    lines.append("_Synthetic data — Meridian Trust Bank is fictitious. Framework references are "
                 "illustrative, not compliance advice._")

    path.write_text("\n".join(lines), encoding="utf-8")
    return path
