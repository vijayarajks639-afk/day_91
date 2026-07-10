# day_91 — Sprint Retrospective

Epic **D91-1** · two 15-day sprints · delivery by a multi-agent team under an orchestrator.
Voice: the whole team — the orchestrator and the partner build/review agents — as **one team**.
Format follows our house retro (Went well · Didn't go well · What we changed · Actions).

---

## Velocity & scope

| Sprint | Theme | Stories | Points committed | Points done | Notes |
|---|---|---|---|---|---|
| **S1** | Foundation + engine | Design contract, roster, ledger, reviews, incidents | 19 | 19 | Contract-first; all engine modules landed |
| **S2** | Economics + governance + UI + quality | payroll, audit, dashboard, tests, review, release pack | 26 | 24 | Publishing (GitHub/HF) is Vijay-gated → 2 SP carried |
| **Total** | | 12 stories | 45 | 43 | 96% of committed points delivered |

Deterministic demo evidence (not vanity metrics): 583-event ledger, **14/14 tests green**,
payroll reconciles to the ledger to the cent ($6.54), exactly 3 trust-ladder moves, 11
signal-level incidents.

---

## What went well 👍

1. **Prior-art check before naming.** We read airms.ai and scanned Workday ASOR / Microsoft
   Agent 365 / ServiceNow AI Control Tower *before* committing to a name and pitch. It saved us
   from the "Control Tower" collision and sharpened the differentiator (regulated, eval-gated,
   lifecycle). This is now a standing first step, like the HBR check we did for day_9x.
2. **Contract-first paid off.** Writing `DESIGN_SPEC.md` + `config.py` + the seed *before* any
   module let four builders work in parallel with zero merge conflicts — each owned one file
   surface, the orchestrator owned the contract and the tests.
3. **The ledger envelope as an open contract.** Designing the activity envelope as the single
   federation interface (real agents join later as "lateral hires" emitting the same JSON line)
   kept every downstream module a pure function of the ledger — easy to test, nothing recomputes
   the past.
4. **Evidence-driven tuning, recorded.** When the first seed produced 33 incidents and 6 trust
   moves, we didn't hand-wave — we tuned to 11 signal-level incidents and 3 clean beats and wrote
   the *why* into `DESIGN_NOTES.md`.
5. **ONE-team framing held all the way into the data.** Named human supervisors, credited
   "teacher of the sprint" CREDIT events in the ledger, manager notes that name the reviewer —
   the values show up in the product, not just the README.

## What didn't go well 👎

1. **Three of four build agents stalled on an infra watchdog.** Agents 2–4 (reviews/incidents,
   payroll/audit, dashboard) died with "no progress for 600s". We lost time before diagnosing it
   as an environment issue, not a logic one.
2. **The review agents hit the account session limit** mid-flight and terminated before
   reporting — the independent review had to wait for the 7:10pm reset.
3. **Screenshot QA needed two false starts.** Headless-Chrome `--virtual-time-budget` captured
   the Streamlit *pre-hydration skeleton*; we only got a true render after switching to a CDP
   driver with a real wait.
4. **No live Jira instance in the loop.** We kept story-first discipline in `JIRA_IMPORT.csv` +
   `WORKLOG.md`, but transitions are still a manual import on Vijay's side — not truly live.

## What we changed mid-sprint 🔧

- **Orchestrator recovery pattern.** When the build agents stalled, the orchestrator wrote the
  affected modules directly *against the same contract* rather than re-spawning into the same
  watchdog — and logged it honestly in `WORKLOG.md`. The contract-first design is what made this
  recovery clean (the modules were fully specified before anyone wrote them).
- **Incident model: signal over noise.** Shifted from "every failed-review item is a case file"
  to "a case file needs a *cluster* (≥2), a block, a runaway, or an abstention cluster." 33 → 11.
- **CDP screenshot harness.** Adopted a small Chrome-DevTools-Protocol driver with a real
  hydration wait as the standard way to QA Streamlit apps going forward.

## Action items ➡️

| # | Action | Owner | When |
|---|---|---|---|
| 1 | Prefer orchestrator-written modules for tightly-contracted work when the agent watchdog is flaky; keep agents for genuinely parallel, loosely-coupled surfaces | Orchestrator | Next build |
| 2 | Run review/QA agents **early** in the sprint, not at the end, so a session-limit reset can't block the gate | Team | Next sprint |
| 3 | Standardise the CDP screenshot harness as a reusable script across prototypes | Orchestrator | Backlog |
| 4 | Wire a real Jira (or Jira-CSV auto-sync) so the work log is live, not batch-imported | Vijay | When convenient |
| 5 | Federation spike: make day_9x's Arjuna emit the day_91 ledger envelope (first real "lateral hire") | Next epic | day_91-2 |

## Sprint sign-off

Prototype is **demo-ready and honest**: synthetic data, $0/keyless, tests green, guardrails
clean, prior art acknowledged. Publishing to GitHub + Hugging Face remains a Vijay-gated step
(one-shot token, revoke after). Independent reviewer + QA agent pass runs post-session-reset;
findings (if any) fold into S2 close-out before the deck ships.

---

## Partner agent notes (verbatim, one team)

Each work-stream's own retro contribution, in its own voice.

### Roster & Ledger
- **Went well:** The envelope contract landed as a single source of truth — `ENVELOPE_KEYS` plus enum checks against `config.KINDS/OUTCOMES/LABELS` mean every downstream module reads the same shape we validate on write. `agent_file()` resolving `supervisor` into a full human dict keeps the ONE-team framing structural, not just copy.
- **Friction:** `ensure_data()` does a lazy `sys.path` insert + import of `data.seed` — it works, but that runtime path fiddling is the one fragile seam.
- **Lesson:** Putting the federation contract in code (validated `append()`) rather than a doc paid off — the other three streams built against a shape that can't drift.
- **Handoff:** The envelope is clean as the join point; maps 1:1 to the day_9x Output envelope. *(Follow-up applied: `append()` now also validates field types, not just enums.)*

### Reviews & Incidents
- **Went well:** The eval-gate state machine stayed honest — one PROMOTE/DEMOTE step per review, trust carried forward from config initials, so the three named beats fall out of pass_rate math, not hardcoding. Incident derivation traces every case file back to ledger refs.
- **Friction:** Retuning the seed to land exactly 3 trust moves and drop 33→11 incidents was fiddly — especially holding rose at GATED in S4 by dropping verified_n below the gate rather than faking pass_rate.
- **Lesson:** Distinguishing "pass-rate noise" (a single miss) from a "case file" (a cluster) is what makes it read like real risk governance.
- **Handoff:** Promote/demote is defensible; flagged the `current_trust` ordering assumption. *(Follow-up applied: now an explicit sprint sort, not implicit last-write.)*

### Payroll & Audit
- **Went well:** One `_cost()` helper drives payroll_by_sprint, cost_per_outcome and breakeven off the same token math, so payroll totals tie back to the ledger exactly. The 6-control table derives every GREEN/AMBER/RED from real data; the evidence pack exports as a self-contained markdown HR file.
- **Friction:** Keeping ESTIMATE honest took discipline — hours-saved/supervision are config assumptions, and the SR 26-2 / EU AI Act / BCBS 239 refs are explicitly illustrative.
- **Lesson:** Label estimates and illustrative mappings at the source (column names, `_REFS`), not just in the UI.
- **Handoff:** As a prototype the posture logic + evidence pack give a bank risk reviewer a credible skeleton, not sign-off — the framework mapping needs a real control owner before it counts.

### Dashboard (app.py)
- **Went well:** The 6-tab HR frame landed cleanly — Workforce leads with the ONE-team org view (each supervisor a bordered card with agents nested beneath, posture chip + trust badges), so humans read as credited reviewers, never scored against agents. One cached boot feeds every tab.
- **Friction:** Built the whole UI against public APIs before all sibling modules were stable — first end-to-end render was the real integration test.
- **Lesson:** Consuming only the documented public surface kept the stream unblocked; agree the envelope up front and the wiring is trivial.
- **Handoff:** UI invents zero numbers — only maps agent IDs to names and formats; estimates carry ESTIMATE badges; the synthetic/PROTOTYPE caveat sits in the sidebar.

### Independent review & QA gate (post-session-reset)
- **QA agent:** 14/14 tests, deterministic seed, 3 beats exact, both scripts compile; all 6 guardrails PASS. One watch-item (an uncited "276K" prior-art stat in the deck) — **fixed** (softened to "enterprise scale").
- **Code reviewer:** no crash or wrong-output bugs. Findings **applied**: explicit sprint sort in `current_trust`/`trust_trajectory`; payroll rounding drift removed (totals now reconcile exactly); `INCIDENT_PROCESS` scoped to OPEN SEV1/SEV2 per contract; dead code removed (`_sev_for_error_cluster`, unused `severity` param); ledger field-type validation added (+2 tests). Spec's demote-rule text reconciled with the deliberate "clusters → AMBER, not auto-demote" design.

*Retro captured by the day_91 delivery team — orchestrator + partner agents, one team.*
