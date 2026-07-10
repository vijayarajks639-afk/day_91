"""day_91 ledger — the federation envelope: read, filter, validate and append activity events (day_91: day_9x runs the 90-day probation; day_91 opens the HR file on day 91)."""
from __future__ import annotations

import json
from pathlib import Path

import config
import roster

# Required keys of one ledger envelope — THE federation contract. A real agent joins
# the workforce by emitting exactly this envelope, one JSON object per line.
ENVELOPE_KEYS: tuple[str, ...] = (
    "ts", "sprint", "agent", "kind", "task_class", "ref", "summary",
    "tokens_in", "tokens_out", "outcome", "verified", "label",
)


def _default_ledger_path() -> Path:
    return config.DATA_DIR / "ledger.jsonl"


def load_ledger() -> list[dict]:
    """Ensure runtime data exists, then return all ledger events (one dict per jsonl line)."""
    roster.ensure_data()
    path = _default_ledger_path()
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def query(
    events: list[dict],
    agent: str | None = None,
    sprint: str | None = None,
    kind: str | None = None,
    task_class: str | None = None,
    outcome: str | None = None,
) -> list[dict]:
    """Filter events by any combination of fields; a filter left as None matches everything."""
    return [
        e for e in events
        if (agent is None or e.get("agent") == agent)
        and (sprint is None or e.get("sprint") == sprint)
        and (kind is None or e.get("kind") == kind)
        and (task_class is None or e.get("task_class") == task_class)
        and (outcome is None or e.get("outcome") == outcome)
    ]


def append(event: dict, path: Path | str | None = None) -> None:
    """Validate an envelope and append it as one JSON line (the federation entry point).

    Raises ValueError if any ENVELOPE_KEYS are missing, or if kind/outcome/label
    fall outside config.KINDS/OUTCOMES/LABELS.
    """
    missing = [k for k in ENVELOPE_KEYS if k not in event]
    if missing:
        raise ValueError(
            f"Ledger envelope missing required keys {missing}; required keys are {list(ENVELOPE_KEYS)}"
        )
    if event["kind"] not in config.KINDS:
        raise ValueError(f"Invalid kind {event['kind']!r}; must be one of {list(config.KINDS)}")
    if event["outcome"] not in config.OUTCOMES:
        raise ValueError(f"Invalid outcome {event['outcome']!r}; must be one of {list(config.OUTCOMES)}")
    if event["label"] not in config.LABELS:
        raise ValueError(f"Invalid label {event['label']!r}; must be one of {list(config.LABELS)}")
    # Field-type checks — external emitters (real agents) hit this same gate.
    if not isinstance(event["ts"], str):
        raise ValueError(f"'ts' must be an ISO string, got {type(event['ts']).__name__}")
    if not isinstance(event["verified"], bool):
        raise ValueError(f"'verified' must be a bool, got {type(event['verified']).__name__}")
    for k in ("tokens_in", "tokens_out"):
        if isinstance(event[k], bool) or not isinstance(event[k], int):
            raise ValueError(f"{k!r} must be an int, got {type(event[k]).__name__}")

    target = Path(path) if path is not None else _default_ledger_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")


def totals(events: list[dict]) -> dict:
    """Aggregate events: {"events": n, "tokens_in": n, "tokens_out": n, "by_agent": {agent: same trio}}."""
    result: dict = {"events": 0, "tokens_in": 0, "tokens_out": 0, "by_agent": {}}
    for e in events:
        tokens_in = int(e.get("tokens_in", 0))
        tokens_out = int(e.get("tokens_out", 0))
        result["events"] += 1
        result["tokens_in"] += tokens_in
        result["tokens_out"] += tokens_out
        bucket = result["by_agent"].setdefault(
            e.get("agent"), {"events": 0, "tokens_in": 0, "tokens_out": 0}
        )
        bucket["events"] += 1
        bucket["tokens_in"] += tokens_in
        bucket["tokens_out"] += tokens_out
    return result
