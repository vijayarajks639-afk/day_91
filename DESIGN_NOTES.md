# day_91 — Design Notes (decisions & rationale)

Append-only record of non-obvious design calls, so the "why" survives.

## 2026-07-10 — Seed tuning & incident threshold

> Three named beats are correct, but the seed produces extra promotions and 33 incidents —
> too noisy, and the rose double-promotion is unrealistic. I'll tighten the seed to the
> intended 3 beats and make incidents fire only on clusters (a single failed review is
> pass-rate noise, not a case file). Fix the seed cells and the incident threshold.

**What changed**
- Seed cells retuned so exactly **3** trust-ladder moves occur, matching `DESIGN_SPEC.md`:
  - `iris/lineage_trace` GATED→AUTONOMOUS at end of S2 (promotion)
  - `rose/onboarding_qa` SHADOW→GATED at end of S3 (promotion)
  - `jasmine/ticket_screening` AUTONOMOUS→GATED at end of S3 (demotion)
  - Suppressed the accidental lily/lotus S3 promotions and the rose S4
    double-promotion (kept rose at GATED in S4 by dropping verified_n below the gate's
    `min_verified`, not by faking the pass rate).
- **Incident model:** a case file now fires only on a **cluster (≥2 errors in one
  sprint/agent/task-class)**, a guardrail block, a runaway-cost task, or an abstention cluster
  (≥3). A single failed-review item is treated as normal pass-rate noise, captured in the
  review — not escalated to a disciplinary case file. This dropped the incident count from 33
  to **11** (5×SEV3, 5×SEV2, 1×SEV1) while keeping all five incident types represented.

**Why it matters**
- Realism: a bank's risk function distinguishes a one-off miss (reflected in the score) from a
  pattern worth a case file. 33 incidents read as noise; 11 read as signal.
- Narrative honesty: gradual trust-earning (one ladder step per review) is the whole thesis;
  a two-sprint SHADOW→AUTONOMOUS jump would undercut it.
- lily now tells the "high-output-but-held-back-by-incidents" story; lotus the
  "safe abstainer held at GATED" story — richer than everyone marching to AUTONOMOUS.

## 2026-07-10 — Agent naming: Hindu deities → flowers

Renamed the 5 agents from Hindu-deity names (Arjuna/Matsya/Garuda/Saraswati/Hanuman) to a
neutral, globally-legible **flower** scheme with an `Agent-` prefix:

| Role | Old | New (id) |
|---|---|---|
| Onboarding Guide | Arjuna | Agent-Rose (`rose`) |
| Lineage Navigator | Matsya | Agent-Iris (`iris`) |
| DQ Triage Analyst | Garuda | Agent-Lily (`lily`) |
| Regulatory Research Assistant | Saraswati | Agent-Lotus (`lotus`) |
| Intake Scout | Hanuman | Agent-Jasmine (`jasmine`) |

**Why:** for a global interview panel, culturally-specific deity names need a beat of
explanation. Flowers are common, neutral, and IP-safe. Considered but rejected: **Star Wars**
(trademarked — a needless polish/IP risk on a public *governance* portfolio) and **colours**
(would collide with the GREEN/AMBER/RED posture system — "Agent-Amber" showing RED is
confusing). The `Agent-` prefix is a bonus: it visually separates the digital workforce from
the human supervisors (Meera Nair, Rahul Verma…), reinforcing the "you always know who's an AI"
transparency point. Human supervisor names unchanged. day_9x's own agent stays **Arjuna** (that
project is already published; only day_91 renamed). Mechanical rename across ~10 source files;
tests stayed 14/14, the 3 beats and posture mix unchanged.
