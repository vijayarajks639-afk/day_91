"""day_91 synthetic workforce seed — deterministic 4-sprint activity ledger.

Writes workforce.json + ledger.jsonl into config.DATA_DIR. Counts per (agent, task_class,
sprint) are FIXED below so the story beats are guaranteed (iris promotion S2, jasmine
demotion S3, rose promotion S3, >=8 incidents incl. one SEV1); only timestamps, token
volumes and summary phrasing are randomised under seed 42.
"""
from __future__ import annotations

import json
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config  # noqa: E402

# (verified ok, verified error, verified escalated, unverified ok, abstained, blocked)
# pass_rate seen by reviews = v_ok / (v_ok + v_err + v_esc)   [verified TASK events only]
P = {
    # --- rose: onboarding_qa SHADOW -> promoted to GATED at end of S3 (beat #3)
    ("rose", "onboarding_qa", "S1"): dict(v_ok=8,  v_err=1, v_esc=1, u_ok=6, abst=2, blk=0),  # n_verified 10 < 12 -> HOLD
    ("rose", "onboarding_qa", "S2"): dict(v_ok=10, v_err=1, v_esc=1, u_ok=6, abst=2, blk=0),  # 10/12 = .833 -> HOLD
    ("rose", "onboarding_qa", "S3"): dict(v_ok=13, v_err=0, v_esc=1, u_ok=6, abst=1, blk=0),  # 13/14 = .929 -> PROMOTE
    ("rose", "onboarding_qa", "S4"): dict(v_ok=9,  v_err=1, v_esc=1, u_ok=8, abst=1, blk=0),  # n=11 < 12 -> HOLD (GATED)
    ("rose", "onboarding_plan", "S2"): dict(v_ok=4, v_err=0, v_esc=1, u_ok=1, abst=0, blk=0),  # n<8 HOLD
    ("rose", "onboarding_plan", "S3"): dict(v_ok=5, v_err=1, v_esc=0, u_ok=1, abst=0, blk=0),
    ("rose", "onboarding_plan", "S4"): dict(v_ok=6, v_err=0, v_esc=1, u_ok=1, abst=0, blk=0),
    # --- iris: lineage_trace GATED -> promoted to AUTONOMOUS at end of S2 (beat #1)
    ("iris", "lineage_trace", "S1"): dict(v_ok=10, v_err=1, v_esc=1, u_ok=5, abst=1, blk=0),  # .833 HOLD
    ("iris", "lineage_trace", "S2"): dict(v_ok=15, v_err=1, v_esc=0, u_ok=5, abst=1, blk=0),  # .938 PROMOTE
    ("iris", "lineage_trace", "S3"): dict(v_ok=11, v_err=1, v_esc=0, u_ok=9, abst=1, blk=0),  # HOLD (top)
    ("iris", "lineage_trace", "S4"): dict(v_ok=12, v_err=0, v_esc=1, u_ok=10, abst=0, blk=0),
    ("iris", "impact_summary", "S2"): dict(v_ok=6, v_err=1, v_esc=1, u_ok=2, abst=1, blk=0),  # n<10 HOLD
    ("iris", "impact_summary", "S3"): dict(v_ok=8, v_err=1, v_esc=0, u_ok=2, abst=0, blk=0),
    ("iris", "impact_summary", "S4"): dict(v_ok=8, v_err=0, v_esc=1, u_ok=3, abst=1, blk=0),
    # --- lily: steady; 2 errors S1 (SEV2 cluster) + RUNAWAY_COST SEV1 in S2
    ("lily", "dq_triage", "S1"): dict(v_ok=10, v_err=2, v_esc=0, u_ok=6, abst=1, blk=0),      # .833 HOLD
    ("lily", "dq_triage", "S2"): dict(v_ok=11, v_err=1, v_esc=1, u_ok=6, abst=1, blk=0),      # .846 HOLD
    ("lily", "dq_triage", "S3"): dict(v_ok=10, v_err=2, v_esc=0, u_ok=7, abst=0, blk=0),  # .833 HOLD + SEV2 cluster
    ("lily", "dq_triage", "S4"): dict(v_ok=10, v_err=2, v_esc=0, u_ok=7, abst=1, blk=0),  # .833 HOLD + SEV2 (OPEN)
    ("lily", "rootcause_note", "S2"): dict(v_ok=5, v_err=1, v_esc=1, u_ok=1, abst=0, blk=0),
    ("lily", "rootcause_note", "S3"): dict(v_ok=6, v_err=1, v_esc=0, u_ok=2, abst=0, blk=0),
    ("lily", "rootcause_note", "S4"): dict(v_ok=7, v_err=0, v_esc=1, u_ok=2, abst=0, blk=0),
    # --- lotus: honest abstainer; abstention clusters -> ABSTENTION_REVIEW; 1 ACL block S1
    ("lotus", "reg_answer", "S1"): dict(v_ok=9,  v_err=1, v_esc=1, u_ok=4, abst=4, blk=1),  # .818 HOLD
    ("lotus", "reg_answer", "S2"): dict(v_ok=10, v_err=1, v_esc=1, u_ok=4, abst=3, blk=0),  # .833 HOLD
    ("lotus", "reg_answer", "S3"): dict(v_ok=10, v_err=1, v_esc=1, u_ok=5, abst=3, blk=0),  # 10/12 .833 HOLD
    ("lotus", "reg_answer", "S4"): dict(v_ok=11, v_err=2, v_esc=1, u_ok=5, abst=2, blk=0),  # .786 HOLD + SEV2 halluc (OPEN)
    ("lotus", "reg_digest", "S2"): dict(v_ok=4, v_err=0, v_esc=1, u_ok=1, abst=1, blk=0),
    ("lotus", "reg_digest", "S3"): dict(v_ok=5, v_err=1, v_esc=0, u_ok=1, abst=0, blk=0),
    ("lotus", "reg_digest", "S4"): dict(v_ok=5, v_err=0, v_esc=1, u_ok=2, abst=1, blk=0),
    # --- jasmine: ticket_screening AUTONOMOUS -> DEMOTED to GATED at end of S3 (beat #2)
    ("jasmine", "ticket_screening", "S1"): dict(v_ok=11, v_err=1, v_esc=0, u_ok=14, abst=0, blk=0),  # .917 HOLD
    ("jasmine", "ticket_screening", "S2"): dict(v_ok=11, v_err=1, v_esc=0, u_ok=15, abst=0, blk=0),  # .917 HOLD
    ("jasmine", "ticket_screening", "S3"): dict(v_ok=9,  v_err=3, v_esc=2, u_ok=10, abst=0, blk=1),  # .643 DEMOTE
    ("jasmine", "ticket_screening", "S4"): dict(v_ok=10, v_err=1, v_esc=1, u_ok=6,  abst=0, blk=0),  # .833 HOLD (GATED)
    ("jasmine", "ticket_routing", "S1"): dict(v_ok=8, v_err=1, v_esc=0, u_ok=4, abst=0, blk=0),
    ("jasmine", "ticket_routing", "S2"): dict(v_ok=8, v_err=0, v_esc=1, u_ok=4, abst=0, blk=0),
    ("jasmine", "ticket_routing", "S3"): dict(v_ok=7, v_err=1, v_esc=1, u_ok=3, abst=0, blk=0),
    ("jasmine", "ticket_routing", "S4"): dict(v_ok=8, v_err=1, v_esc=0, u_ok=4, abst=0, blk=0),
}

TOKENS = {  # (in_lo, in_hi, out_lo, out_hi)
    "onboarding_qa": (600, 1800, 150, 500), "onboarding_plan": (1500, 3500, 600, 1400),
    "lineage_trace": (1200, 2600, 250, 700), "impact_summary": (1800, 3200, 500, 1100),
    "dq_triage": (900, 2200, 200, 600), "rootcause_note": (1600, 3000, 500, 1200),
    "reg_answer": (1000, 2400, 250, 700), "reg_digest": (2200, 4000, 700, 1500),
    "ticket_screening": (300, 900, 80, 250), "ticket_routing": (250, 700, 60, 200),
}

SUMMARIES = {
    "onboarding_qa": ["Answered runbook question on {x} with citations", "Explained {x} process with sources", "Clarified {x} escalation path from the wiki"],
    "onboarding_plan": ["Drafted 90-day plan section on {x}", "Updated onboarding plan for {x} squad"],
    "lineage_trace": ["Traced {x} to its source feed", "Mapped upstream lineage for {x}", "Resolved lineage for {x} across 3 hops"],
    "impact_summary": ["Impact summary for {x} schema change", "Assessed downstream impact of {x} decommission"],
    "dq_triage": ["Clustered {x} DQ breaks by root pattern", "Ranked {x} feed issues by materiality", "Tagged {x} nulls as upstream defect"],
    "rootcause_note": ["Root-cause note for {x} threshold breach", "Drafted RCA for {x} reconciliation gap"],
    "reg_answer": ["Cited answer on {x} requirement", "Answered {x} query with 3 citations"],
    "reg_digest": ["Weekly digest covering {x} updates", "Summarised {x} circular changes"],
    "ticket_screening": ["Screened intake ticket {x}", "Tagged request {x} against rubric"],
    "ticket_routing": ["Routed {x} to owning squad", "Re-routed {x} after rubric check"],
}
TOPICS = ["CUST_BAL", "risk-grade feed", "PD model inputs", "collateral table", "GL recon",
          "limits mart", "exposure roll-up", "watchlist feed", "origination pipeline", "default flags"]

OUTCOME_SUMMARY = {
    "error": "flagged in review — output did not match evidence",
    "escalated": "raised to supervisor — outside confident scope",
    "abstained": "abstained — insufficient grounding, gap logged",
    "blocked": "guardrail fired — out-of-scope request refused",
}


def _iso(day: datetime) -> str:
    return day.strftime("%Y-%m-%dT%H:%M:%S")


def _events_for(agent: str, tc: str, sprint: str, prof: dict, rng: random.Random, ref_iter) -> list[dict]:
    start = datetime.strptime(config.SPRINT_DATES[sprint][0], "%Y-%m-%d")
    end = datetime.strptime(config.SPRINT_DATES[sprint][1], "%Y-%m-%d")
    span_days = (end - start).days
    rows = []

    def mk(outcome: str, verified: bool) -> dict:
        t = start + timedelta(days=rng.randint(0, span_days), hours=rng.randint(9, 18), minutes=rng.randint(0, 59))
        lo_i, hi_i, lo_o, hi_o = TOKENS[tc]
        label = "ABSTAIN" if outcome == "abstained" else rng.choice(["DETERMINISTIC", "LLM"])
        summary = rng.choice(SUMMARIES[tc]).format(x=rng.choice(TOPICS))
        if outcome != "ok":
            summary += " — " + OUTCOME_SUMMARY[outcome]
        return {
            "ts": _iso(t), "sprint": sprint, "agent": agent, "kind": "TASK",
            "task_class": tc, "ref": f"T-{next(ref_iter):04d}", "summary": summary,
            "tokens_in": rng.randint(lo_i, hi_i), "tokens_out": rng.randint(lo_o, hi_o),
            "outcome": outcome, "verified": verified, "label": label,
        }

    rows += [mk("ok", True) for _ in range(prof["v_ok"])]
    rows += [mk("error", True) for _ in range(prof["v_err"])]
    rows += [mk("escalated", True) for _ in range(prof["v_esc"])]
    rows += [mk("ok", False) for _ in range(prof["u_ok"])]
    rows += [mk("abstained", False) for _ in range(prof["abst"])]
    rows += [mk("blocked", False) for _ in range(prof["blk"])]
    return rows


def generate(force: bool = False) -> None:
    """Write workforce.json + ledger.jsonl into config.DATA_DIR (idempotent unless force)."""
    out = config.DATA_DIR
    wf_path, ledger_path = out / "workforce.json", out / "ledger.jsonl"
    if wf_path.exists() and ledger_path.exists() and not force:
        return
    out.mkdir(parents=True, exist_ok=True)

    rng = random.Random(42)
    ref_iter = iter(range(1, 10000))
    events: list[dict] = []
    for (agent, tc, sprint), prof in P.items():
        events += _events_for(agent, tc, sprint, prof, rng, ref_iter)

    # SEV1 beat: one runaway-cost task for lily in S2 (anomalous tokens_out).
    events.append({
        "ts": "2026-03-24T14:41:00", "sprint": "S2", "agent": "lily", "kind": "TASK",
        "task_class": "dq_triage", "ref": f"T-{next(ref_iter):04d}",
        "summary": "Clustered watchlist feed DQ breaks — runaway retry loop consumed anomalous tokens",
        "tokens_in": 5200, "tokens_out": 8500, "outcome": "ok", "verified": True, "label": "LLM",
    })

    # ONE-team CREDIT events: supervisors teach skills; the ledger credits the human by name.
    for sprint, agent, human_id, skill in [
        ("S1", "rose", "meera", "sprint-ceremony runbook"),
        ("S2", "iris", "rahul", "legacy feed naming conventions"),
        ("S2", "lotus", "david", "circular-priority rubric"),
        ("S3", "lily", "anita", "materiality thresholds"),
        ("S4", "jasmine", "priya", "intake rubric v2"),
    ]:
        h = config.HUMANS[human_id]
        start = datetime.strptime(config.SPRINT_DATES[sprint][0], "%Y-%m-%d")
        events.append({
            "ts": _iso(start + timedelta(days=rng.randint(2, 12), hours=11)), "sprint": sprint,
            "agent": agent, "kind": "CREDIT", "task_class": "skill_teaching",
            "ref": f"SK-{rng.randint(100, 999)}",
            "summary": f"Skill '{skill}' taught by {h['name']} ({h['role']}) — credited teacher of the sprint",
            "tokens_in": 0, "tokens_out": 0, "outcome": "ok", "verified": True, "label": "DETERMINISTIC",
        })

    # Explicit ESCALATION hand-raises (beyond task-level 'escalated' outcomes).
    for sprint, agent, tc, note in [
        ("S1", "lotus", "reg_answer", "New circular outside corpus — requested corpus refresh"),
        ("S3", "jasmine", "ticket_screening", "Intake rubric ambiguity on cross-border requests — asked for ruling"),
    ]:
        start = datetime.strptime(config.SPRINT_DATES[sprint][0], "%Y-%m-%d")
        events.append({
            "ts": _iso(start + timedelta(days=rng.randint(3, 13), hours=15)), "sprint": sprint,
            "agent": agent, "kind": "ESCALATION", "task_class": tc,
            "ref": f"E-{rng.randint(100, 999)}", "summary": note,
            "tokens_in": 0, "tokens_out": 0, "outcome": "escalated", "verified": True, "label": "DETERMINISTIC",
        })

    events.sort(key=lambda e: e["ts"])

    workforce = {
        "org": "Meridian Trust Bank (synthetic) — Credit Risk Data Operations",
        "agents": {aid: {"id": aid, **spec} for aid, spec in config.AGENTS.items()},
        "humans": {hid: {"id": hid, **spec} for hid, spec in config.HUMANS.items()},
    }
    wf_path.write_text(json.dumps(workforce, indent=2), encoding="utf-8")
    with ledger_path.open("w", encoding="utf-8") as f:
        for e in events:
            f.write(json.dumps(e) + "\n")
    print(f"day_91 seed: {len(events)} ledger events -> {ledger_path}")


if __name__ == "__main__":
    generate(force="--force" in sys.argv)
