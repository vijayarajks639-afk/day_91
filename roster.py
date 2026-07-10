"""day_91 roster — HR files for the digital workforce (day_91: day_9x runs the 90-day probation; day_91 opens the HR file on day 91)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import config


def _workforce_path() -> Path:
    return config.DATA_DIR / "workforce.json"


def _ledger_path() -> Path:
    return config.DATA_DIR / "ledger.jsonl"


def ensure_data() -> None:
    """Generate the runtime data via data.seed if workforce.json or ledger.jsonl is missing."""
    if _workforce_path().exists() and _ledger_path().exists():
        return
    base = str(config.BASE_DIR)
    if base not in sys.path:
        sys.path.insert(0, base)
    from data import seed  # lazy import — only needed when runtime files are missing

    seed.generate()


def load_workforce() -> dict:
    """Return the runtime workforce record: {"org": str, "agents": {id: {...}}, "humans": {id: {...}}}."""
    ensure_data()
    return json.loads(_workforce_path().read_text(encoding="utf-8"))


def agent_file(agent_id: str) -> dict:
    """Return the full HR file for one agent — job description, scope of authority,
    supervisor resolved to a human dict, hire date, and task classes with gates & initial trust."""
    workforce = load_workforce()
    agents = workforce["agents"]
    if agent_id not in agents:
        raise KeyError(f"Unknown agent id {agent_id!r}; known agents: {sorted(agents)}")
    record = dict(agents[agent_id])
    supervisor_id = record.get("supervisor")
    record["supervisor"] = workforce["humans"].get(supervisor_id, {"id": supervisor_id})
    return record


def scope_of_authority(agent_id: str) -> dict:
    """Return the agent's {"can": [...], "cannot": [...]} — the "stays human" list."""
    return agent_file(agent_id)["scope_of_authority"]
