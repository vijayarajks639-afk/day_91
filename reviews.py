"""day_91 reviews — eval-gated performance reviews (day_91: probation ends at day_9x, the career
begins here). Promotion and demotion on the trust ladder are decided by evals, never by vibes."""
from __future__ import annotations

import config

_LADDER = config.TRUST_LEVELS  # [SHADOW, GATED, AUTONOMOUS]


def _step(level: str, direction: int) -> str:
    i = _LADDER.index(level)
    j = min(max(i + direction, 0), len(_LADDER) - 1)
    return _LADDER[j]


def _verified_tasks(events: list[dict], agent: str, tc: str, sprint: str) -> list[dict]:
    return [
        e for e in events
        if e.get("kind") == "TASK" and e.get("verified") is True
        and e.get("agent") == agent and e.get("task_class") == tc and e.get("sprint") == sprint
    ]


def _supervisor(workforce: dict, agent: str) -> dict:
    sid = workforce["agents"][agent].get("supervisor")
    return workforce["humans"].get(sid, {"name": sid, "role": "Supervisor"})


def _note(decision: str, sup: dict, ok: int, n: int, tc: str, to_level: str) -> str:
    who = f"{sup['name']} ({sup['role']})"
    if decision == "PROMOTE":
        return (f"Reviewed with {who}: {ok}/{n} verified {tc} outputs correct — "
                f"promoted to {to_level}; audit sampling continues.")
    if decision == "DEMOTE":
        return (f"Reviewed with {who}: {ok}/{n} verified {tc} outputs correct — "
                f"trust stepped back to {to_level} and closer supervision restored while quality recovers.")
    return (f"Reviewed with {who}: {ok}/{n} verified {tc} outputs correct — held at current level; "
            f"criteria for the next step shared with the team.")


def build_reviews(events: list[dict], workforce: dict) -> list[dict]:
    """One review record per (sprint, agent, task_class) that has verified TASK activity that sprint.

    Trust carries forward from each agent's configured initial level, applying one PROMOTE/DEMOTE
    step at a time. PROMOTE when pass_rate >= gate and verified_n >= min_verified (and not top).
    DEMOTE when pass_rate < demote_below (and not bottom). Otherwise HOLD.
    """
    agents = workforce["agents"]
    reviews: list[dict] = []
    # running trust per (agent, task_class), seeded from config initial levels
    trust: dict[tuple[str, str], str] = {}
    for aid, spec in agents.items():
        for tc, meta in spec["task_classes"].items():
            trust[(aid, tc)] = meta["initial"]

    for sprint in config.SPRINTS:
        for aid, spec in agents.items():
            sup = _supervisor(workforce, aid)
            for tc, meta in spec["task_classes"].items():
                vt = _verified_tasks(events, aid, tc, sprint)
                if not vt:
                    continue
                n = len(vt)
                ok = sum(1 for e in vt if e.get("outcome") == "ok")
                pass_rate = ok / n
                gate = meta["gate"]
                level = trust[(aid, tc)]
                decision, to_level = "HOLD", level
                if pass_rate >= gate["pass_rate"] and n >= gate["min_verified"] and level != _LADDER[-1]:
                    decision, to_level = "PROMOTE", _step(level, +1)
                elif pass_rate < gate["demote_below"] and level != _LADDER[0]:
                    decision, to_level = "DEMOTE", _step(level, -1)
                trust[(aid, tc)] = to_level
                reviews.append({
                    "sprint": sprint, "agent": aid, "task_class": tc,
                    "verified_n": n, "pass_rate": round(pass_rate, 4), "gate": dict(gate),
                    "decision": decision, "from_level": level, "to_level": to_level,
                    "evidence_refs": sorted(e["ref"] for e in vt)[:5],
                    "manager_note": _note(decision, sup, ok, n, tc, to_level),
                })
    return reviews


def trust_trajectory(reviews: list[dict], workforce: dict) -> dict:
    """{agent: {task_class: [(sprint, level_after_review), ...]}} in sprint order."""
    order = {s: i for i, s in enumerate(config.SPRINTS)}
    traj: dict = {}
    for r in sorted(reviews, key=lambda x: order.get(x["sprint"], 0)):
        traj.setdefault(r["agent"], {}).setdefault(r["task_class"], []).append((r["sprint"], r["to_level"]))
    return traj


def current_trust(reviews: list[dict], workforce: dict) -> dict:
    """{agent: {task_class: latest_level}} — falls back to configured initial where no review exists."""
    result: dict = {}
    for aid, spec in workforce["agents"].items():
        result[aid] = {tc: meta["initial"] for tc, meta in spec["task_classes"].items()}
    # Sort by sprint explicitly so "latest wins" never depends on input ordering.
    order = {s: i for i, s in enumerate(config.SPRINTS)}
    for r in sorted(reviews, key=lambda x: order.get(x["sprint"], 0)):
        result.setdefault(r["agent"], {})[r["task_class"]] = r["to_level"]
    return result
