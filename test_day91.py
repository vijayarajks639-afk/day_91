"""day_91 test suite — asserts the seeded story beats and module contracts hold (day_91)."""
from __future__ import annotations

import json

import pytest

import config
import roster
import ledger
import reviews
import incidents
import payroll
import audit


@pytest.fixture(scope="module")
def data():
    roster.ensure_data()
    events = ledger.load_ledger()
    wf = roster.load_workforce()
    revs = reviews.build_reviews(events, wf)
    incs = incidents.build_incidents(events)
    return {"events": events, "wf": wf, "reviews": revs, "incidents": incs}


# --- seed / determinism -----------------------------------------------------

def test_seed_is_deterministic():
    from data import seed
    seed.generate(force=True)
    a = [json.loads(l) for l in (config.DATA_DIR / "ledger.jsonl").read_text(encoding="utf-8").splitlines()]
    seed.generate(force=True)
    b = [json.loads(l) for l in (config.DATA_DIR / "ledger.jsonl").read_text(encoding="utf-8").splitlines()]
    assert a == b and len(a) > 0


def test_workforce_shape(data):
    wf = data["wf"]
    assert len(wf["agents"]) == 5
    assert len(wf["humans"]) == 5
    for a in wf["agents"].values():
        assert a["supervisor"] in wf["humans"]
        assert a["scope_of_authority"]["can"] and a["scope_of_authority"]["cannot"]


# --- ledger / federation contract -------------------------------------------

def test_envelope_validation_accepts_good_and_rejects_bad(tmp_path):
    good = {k: v for k, v in zip(ledger.ENVELOPE_KEYS,
            ["2026-03-02T10:00:00", "S1", "rose", "TASK", "onboarding_qa", "T-9999",
             "ok", 100, 20, "ok", True, "DETERMINISTIC"])}
    ledger.append(good, path=tmp_path / "l.jsonl")
    assert (tmp_path / "l.jsonl").exists()
    with pytest.raises(ValueError):
        ledger.append({**good, "outcome": "not_a_real_outcome"}, path=tmp_path / "l.jsonl")
    with pytest.raises(ValueError):
        ledger.append({"ts": "x"}, path=tmp_path / "l.jsonl")
    # field-type gate (external emitters hit this)
    with pytest.raises(ValueError):
        ledger.append({**good, "tokens_in": "100"}, path=tmp_path / "l.jsonl")
    with pytest.raises(ValueError):
        ledger.append({**good, "verified": "yes"}, path=tmp_path / "l.jsonl")


def test_totals_reconcile(data):
    tot = ledger.totals(data["events"])
    assert tot["events"] == len(data["events"])
    assert tot["tokens_in"] == sum(e["tokens_in"] for e in data["events"])


# --- reviews: the three named beats -----------------------------------------

def _decision(revs, agent, tc, sprint):
    for r in revs:
        if r["agent"] == agent and r["task_class"] == tc and r["sprint"] == sprint:
            return r
    return None


def test_beat_iris_promoted_s2(data):
    r = _decision(data["reviews"], "iris", "lineage_trace", "S2")
    assert r and r["decision"] == "PROMOTE" and r["to_level"] == config.AUTONOMOUS


def test_beat_jasmine_demoted_s3(data):
    r = _decision(data["reviews"], "jasmine", "ticket_screening", "S3")
    assert r and r["decision"] == "DEMOTE" and r["to_level"] == config.GATED


def test_beat_rose_promoted_s3(data):
    r = _decision(data["reviews"], "rose", "onboarding_qa", "S3")
    assert r and r["decision"] == "PROMOTE" and r["to_level"] == config.GATED


def test_exactly_three_trust_moves(data):
    moves = [r for r in data["reviews"] if r["decision"] != "HOLD"]
    assert len(moves) == 3, [f"{r['agent']}/{r['task_class']}@{r['sprint']}:{r['decision']}" for r in moves]


def test_current_trust_reflects_beats(data):
    ct = reviews.current_trust(data["reviews"], data["wf"])
    assert ct["iris"]["lineage_trace"] == config.AUTONOMOUS
    assert ct["jasmine"]["ticket_screening"] == config.GATED
    assert ct["rose"]["onboarding_qa"] == config.GATED


# --- incidents --------------------------------------------------------------

def test_incidents_signal_not_noise(data):
    incs = data["incidents"]
    assert len(incs) >= 8
    assert sum(1 for i in incs if i["severity"] == "SEV1") == 1
    assert {i["type"] for i in incs} == set(config.INCIDENT_TYPES)
    assert all(i["id"].startswith("INC-") for i in incs)
    assert {i["status"] for i in incs} <= {"OPEN", "REMEDIATED", "CLOSED"}


# --- payroll ----------------------------------------------------------------

def test_payroll_reconciles_with_ledger(data):
    pbs = payroll.payroll_by_sprint(data["events"])
    tasks = [e for e in data["events"] if e["kind"] == "TASK"]
    raw = sum(e["tokens_in"] for e in tasks) / 1e6 * config.TOKEN_PRICE_PER_M["input"] \
        + sum(e["tokens_out"] for e in tasks) / 1e6 * config.TOKEN_PRICE_PER_M["output"]
    assert round(pbs["cost_usd"].sum(), 2) == round(raw, 2)
    assert list(payroll.breakeven(data["events"]).columns) == \
        ["agent", "sprint", "hours_saved_est", "supervision_hours_est", "net_hours"]


# --- audit ------------------------------------------------------------------

def test_posture_covers_all_agents(data):
    post = audit.overall_posture(data["wf"], data["reviews"], data["incidents"], data["events"])
    assert set(post) == set(data["wf"]["agents"])
    assert all(v in ("GREEN", "AMBER", "RED") for v in post.values())


def test_evidence_pack_written(data, tmp_path):
    p = audit.export_evidence_pack("lily", data["wf"], data["reviews"],
                                   data["incidents"], data["events"], dest_dir=tmp_path)
    assert p.exists()
    text = p.read_text(encoding="utf-8")
    assert "Evidence Pack" in text and "illustrative" in text.lower()


def test_framework_refs_marked_illustrative(data):
    table = audit.control_table("iris", data["wf"], data["reviews"], data["incidents"], data["events"])
    for row in table:
        assert all("illustrative" in ref.lower() for ref in row["framework_refs"])
