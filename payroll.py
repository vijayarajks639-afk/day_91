"""day_91 payroll — token cost, cost-per-outcome, and breakeven for the digital workforce (day_91).

A new hire consumes value before creating it; so does an agent. hours_saved_est and
supervision_hours_est are ESTIMATES from config assumptions, not measurements — the dashboard
badges them as such.
"""
from __future__ import annotations

import pandas as pd

import config


def _cost(tokens_in: int, tokens_out: int) -> float:
    return round(
        tokens_in / 1e6 * config.TOKEN_PRICE_PER_M["input"]
        + tokens_out / 1e6 * config.TOKEN_PRICE_PER_M["output"],
        4,
    )


def _tasks(events: list[dict]) -> list[dict]:
    return [e for e in events if e.get("kind") == "TASK"]


def payroll_by_sprint(events: list[dict]) -> pd.DataFrame:
    """One row per (agent, sprint): tasks, tokens_in, tokens_out, cost_usd."""
    rows = []
    for e in _tasks(events):
        rows.append({
            "agent": e["agent"], "sprint": e["sprint"],
            "tokens_in": int(e["tokens_in"]), "tokens_out": int(e["tokens_out"]),
        })
    if not rows:
        return pd.DataFrame(columns=["agent", "sprint", "tasks", "tokens_in", "tokens_out", "cost_usd"])
    df = pd.DataFrame(rows)
    grouped = (
        df.groupby(["agent", "sprint"])
        .agg(tasks=("agent", "size"), tokens_in=("tokens_in", "sum"), tokens_out=("tokens_out", "sum"))
        .reset_index()
    )
    grouped["cost_usd"] = grouped.apply(lambda r: _cost(r["tokens_in"], r["tokens_out"]), axis=1)
    return grouped.sort_values(["agent", "sprint"]).reset_index(drop=True)


def cost_per_outcome(events: list[dict]) -> pd.DataFrame:
    """Per agent: tasks_ok, cost_usd (all their tasks), cost_per_ok_task.

    Aggregates raw tokens first, then costs once — same order as payroll_by_sprint, so the two
    'total cost' figures reconcile to the cent.
    """
    rows = []
    for e in _tasks(events):
        rows.append({
            "agent": e["agent"], "ok": 1 if e["outcome"] == "ok" else 0,
            "tokens_in": int(e["tokens_in"]), "tokens_out": int(e["tokens_out"]),
        })
    if not rows:
        return pd.DataFrame(columns=["agent", "tasks_ok", "cost_usd", "cost_per_ok_task"])
    df = pd.DataFrame(rows)
    out = df.groupby("agent").agg(
        tasks_ok=("ok", "sum"), tokens_in=("tokens_in", "sum"), tokens_out=("tokens_out", "sum")
    ).reset_index()
    out["cost_usd"] = out.apply(lambda r: _cost(r["tokens_in"], r["tokens_out"]), axis=1)
    out["cost_per_ok_task"] = (out["cost_usd"] / out["tasks_ok"].replace(0, pd.NA)).round(4)
    return out[["agent", "tasks_ok", "cost_usd", "cost_per_ok_task"]].sort_values("agent").reset_index(drop=True)


def breakeven(events: list[dict]) -> pd.DataFrame:
    """Per (agent, sprint): hours_saved_est, supervision_hours_est, net_hours (ESTIMATES)."""
    rows = []
    for e in _tasks(events):
        saved = config.HOURS_SAVED_PER_TASK.get(e["task_class"], 0.0) if e["outcome"] == "ok" else 0.0
        sup = config.SUPERVISION_MIN_PER_GATED_TASK / 60.0 if e.get("verified") else 0.0
        rows.append({"agent": e["agent"], "sprint": e["sprint"], "saved": saved, "sup": sup})
    if not rows:
        return pd.DataFrame(columns=["agent", "sprint", "hours_saved_est", "supervision_hours_est", "net_hours"])
    df = pd.DataFrame(rows)
    out = (
        df.groupby(["agent", "sprint"])
        .agg(hours_saved_est=("saved", "sum"), supervision_hours_est=("sup", "sum"))
        .reset_index()
    )
    out["hours_saved_est"] = out["hours_saved_est"].round(2)
    out["supervision_hours_est"] = out["supervision_hours_est"].round(2)
    out["net_hours"] = (out["hours_saved_est"] - out["supervision_hours_est"]).round(2)
    return out.sort_values(["agent", "sprint"]).reset_index(drop=True)
