"""day_91 — Streamlit HR dashboard for a digital workforce (day_91: onboarding ends, the career
begins). Synthetic data, $0/keyless. Consumes only the public module APIs."""
from __future__ import annotations

import pandas as pd
import streamlit as st

import config
import roster
import ledger
import reviews
import incidents
import payroll
import audit

st.set_page_config(page_title="day_91", page_icon="🗂️", layout="wide")

_POSTURE_CHIP = {"GREEN": "🟢", "AMBER": "🟠", "RED": "🔴"}
_TRUST_BADGE = {"SHADOW": "🌑 Shadow", "GATED": "🌓 Gated", "AUTONOMOUS": "🌕 Autonomous"}
_DECISION_MARK = {"PROMOTE": "⬆ PROMOTE", "DEMOTE": "⬇ DEMOTE", "HOLD": "⏸ HOLD"}


@st.cache_resource
def boot() -> dict:
    roster.ensure_data()
    wf = roster.load_workforce()
    events = ledger.load_ledger()
    revs = reviews.build_reviews(events, wf)
    incs = incidents.build_incidents(events)
    return {
        "wf": wf, "events": events, "reviews": revs, "incidents": incs,
        "trust": reviews.current_trust(revs, wf),
        "trajectory": reviews.trust_trajectory(revs, wf),
        "posture": audit.overall_posture(wf, revs, incs, events),
    }


def _sidebar() -> None:
    st.sidebar.title(config.APP_TITLE)
    st.sidebar.caption(config.TAGLINE)
    st.sidebar.markdown("### The day_91 story")
    st.sidebar.markdown(
        "**day_9x** onboards an agent through a 90-day probation — a trust ladder and an "
        "eval-gated review. **day_91 opens the HR file on day 91**: reviews, promotions, "
        "incidents, payroll and an audit trail for the whole workforce."
    )
    st.sidebar.markdown("### One team")
    st.sidebar.markdown(
        "Every agent has a **named human supervisor**. Humans appear as credited teachers and "
        "reviewers — never compared against the agents."
    )
    st.sidebar.info(
        "**PROTOTYPE — synthetic data only.** Meridian Trust Bank is fictitious; every number "
        "derives from a seeded ledger. **$0 / keyless** — no API calls."
    )
    st.sidebar.caption(
        "Category shipped by Workday Agent System of Record, Microsoft Agent 365, and "
        "ServiceNow AI Control Tower. day_91 is an independent prototype exploring the "
        "regulated-banking, eval-gated take."
    )


def _agent_name(wf: dict, aid: str) -> str:
    return wf["agents"][aid]["name"]


def _tab_workforce(d: dict) -> None:
    wf, events, incs, posture = d["wf"], d["events"], d["incidents"], d["posture"]
    st.subheader(wf["org"])
    pbs = payroll.payroll_by_sprint(events)
    open_inc = sum(1 for i in incs if i["status"] == "OPEN")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Agents", len(wf["agents"]))
    c2.metric("Human supervisors", len(wf["humans"]))
    c3.metric("Ledger events", len(events))
    c4.metric("Workforce cost", f"${pbs['cost_usd'].sum():.2f}")
    c5.metric("Open incidents", open_inc)

    st.markdown("#### Org — supervisors and their agents (one team)")
    # group agents under supervisor
    by_sup: dict[str, list[str]] = {}
    for aid, a in wf["agents"].items():
        by_sup.setdefault(a["supervisor"], []).append(aid)
    trust = d["trust"]
    for sid, human in wf["humans"].items():
        agent_ids = by_sup.get(sid, [])
        if not agent_ids:
            continue
        with st.container(border=True):
            st.markdown(f"**{human['name']}** — {human['role']}  ·  supervises {len(agent_ids)}")
            for aid in agent_ids:
                a = wf["agents"][aid]
                chip = _POSTURE_CHIP[posture[aid]]
                classes = "  ·  ".join(
                    f"{tc}: {_TRUST_BADGE[trust[aid][tc]]}" for tc in a["task_classes"]
                )
                st.markdown(f"- {chip} **{a['name']}** — {a['role']}  \n<span style='color:gray'>{classes}</span>",
                            unsafe_allow_html=True)


def _tab_agent_file(d: dict) -> None:
    wf, trust, traj = d["wf"], d["trust"], d["trajectory"]
    names = {wf["agents"][aid]["name"]: aid for aid in wf["agents"]}
    pick = st.selectbox("Agent", list(names), key="af_pick")
    aid = names[pick]
    a = roster.agent_file(aid)
    st.markdown(f"### {a['name']} — {a['role']}")
    st.caption(f"Mirrors prototype: {a.get('mirrors', '—')}  ·  Hire date (day 91): {a['hire_date']}")
    st.markdown(f"> {a['job_description']}")
    st.markdown(f"**Supervisor:** {a['supervisor']['name']} ({a['supervisor']['role']})")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Can ✅**")
        for x in a["scope_of_authority"]["can"]:
            st.markdown(f"- {x}")
    with col2:
        st.markdown("**Stays human 🔒**")
        for x in a["scope_of_authority"]["cannot"]:
            st.markdown(f"- {x}")

    st.markdown("#### Current trust & trajectory")
    for tc in a["task_classes"]:
        st.markdown(f"**{tc}** — now: {_TRUST_BADGE[trust[aid][tc]]}")
        steps = traj.get(aid, {}).get(tc, [])
        if steps:
            st.dataframe(
                pd.DataFrame(steps, columns=["sprint", "level"]),
                hide_index=True, use_container_width=False,
            )


def _tab_reviews(d: dict) -> None:
    revs = d["reviews"]
    sprint = st.selectbox("Sprint", config.SPRINTS, key="rev_sprint")
    rows = [r for r in revs if r["sprint"] == sprint]
    if not rows:
        st.info("No reviews this sprint.")
        return
    df = pd.DataFrame([{
        "agent": _agent_name(d["wf"], r["agent"]), "task class": r["task_class"],
        "verified": r["verified_n"], "pass rate": f"{r['pass_rate']*100:.0f}%",
        "decision": _DECISION_MARK[r["decision"]], "level": f"{r['from_level']}→{r['to_level']}",
    } for r in rows])
    st.dataframe(df, hide_index=True, use_container_width=True)
    for r in rows:
        if r["decision"] != "HOLD":
            with st.expander(f"{_DECISION_MARK[r['decision']]} — {_agent_name(d['wf'], r['agent'])} · {r['task_class']}"):
                st.write(r["manager_note"])
                st.caption("Evidence: " + ", ".join(r["evidence_refs"]))


def _tab_incidents(d: dict) -> None:
    incs = d["incidents"]
    wf = d["wf"]
    agents = sorted({_agent_name(wf, i["agent"]) for i in incs})
    f_agent = st.multiselect("Agent", agents, default=agents)
    f_sev = st.multiselect("Severity", list(config.SEVERITIES), default=list(config.SEVERITIES))
    f_status = st.multiselect("Status", ["OPEN", "REMEDIATED", "CLOSED"], default=["OPEN", "REMEDIATED", "CLOSED"])
    shown = [i for i in incs
             if _agent_name(wf, i["agent"]) in f_agent and i["severity"] in f_sev and i["status"] in f_status]
    st.caption(f"{len(shown)} incident(s)")
    df = pd.DataFrame([{
        "id": i["id"], "agent": _agent_name(wf, i["agent"]), "type": i["type"],
        "severity": i["severity"], "sprint": i["sprint"], "status": i["status"],
    } for i in shown])
    if not df.empty:
        st.dataframe(df, hide_index=True, use_container_width=True)
    for i in shown:
        with st.expander(f"{i['id']} · {i['severity']} · {i['type']} — {_agent_name(wf, i['agent'])} ({i['status']})"):
            st.write(i["summary"])
            st.markdown(f"**Remediation:** {i['remediation']}")
            st.markdown(f"**Retraining note:** {i['retraining_note']}")
            st.caption("Evidence: " + ", ".join(i["evidence_refs"]))


def _tab_payroll(d: dict) -> None:
    events = d["events"]
    wf = d["wf"]
    pbs = payroll.payroll_by_sprint(events)
    name_map = {aid: wf["agents"][aid]["name"] for aid in wf["agents"]}
    pbs_disp = pbs.assign(agent=pbs["agent"].map(name_map))
    st.markdown("#### Cost by agent × sprint (USD)")
    pivot = pbs_disp.pivot_table(index="agent", columns="sprint", values="cost_usd", aggfunc="sum", fill_value=0.0)
    st.dataframe(pivot.style.format("${:.2f}"), use_container_width=True)

    st.markdown("#### Cost by agent")
    st.bar_chart(pbs_disp.groupby("agent")["cost_usd"].sum())

    st.markdown("#### Cost per successful task")
    cpo = payroll.cost_per_outcome(events)
    cpo["agent"] = cpo["agent"].map(name_map)
    st.dataframe(cpo, hide_index=True, use_container_width=True)

    st.markdown("#### Breakeven (analyst-hours)")
    st.caption("⚠️ `hours_saved_est` and `supervision_hours_est` are ESTIMATES from config "
               "assumptions, not measurements.")
    be = payroll.breakeven(events)
    be["agent"] = be["agent"].map(name_map)
    st.dataframe(be, hide_index=True, use_container_width=True)


def _tab_audit(d: dict) -> None:
    wf, revs, incs, events = d["wf"], d["reviews"], d["incidents"], d["events"]
    names = {wf["agents"][aid]["name"]: aid for aid in wf["agents"]}
    pick = st.selectbox("Agent", list(names), key="audit_pick")
    aid = names[pick]
    posture = d["posture"][aid]
    st.markdown(f"### {pick} — overall posture: {_POSTURE_CHIP[posture]} {posture}")
    table = audit.control_table(aid, wf, revs, incs, events)
    for row in table:
        st.markdown(f"{_POSTURE_CHIP[row['status']]} **{row['control']}**  \n"
                    f"{row['evidence']}")
        st.caption("Illustrative mapping (not legal advice): " + " · ".join(row["framework_refs"]))
    st.divider()
    pack = audit.export_evidence_pack(aid, wf, revs, incs, events)
    st.download_button(
        "⬇ Download evidence pack (md)",
        data=pack.read_bytes(),
        file_name=f"{aid}_evidence_pack.md",
        mime="text/markdown",
    )


def main() -> None:
    d = boot()
    _sidebar()
    st.title("🗂️ day_91 — the HR department for your digital workforce")
    tabs = st.tabs(["Workforce", "Agent file", "Reviews", "Incidents", "Payroll", "Audit"])
    with tabs[0]:
        _tab_workforce(d)
    with tabs[1]:
        _tab_agent_file(d)
    with tabs[2]:
        _tab_reviews(d)
    with tabs[3]:
        _tab_incidents(d)
    with tabs[4]:
        _tab_payroll(d)
    with tabs[5]:
        _tab_audit(d)


if __name__ == "__main__":
    main()
