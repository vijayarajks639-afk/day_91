"""Generate the day_91 interview/CXO deck (python-pptx). Brand-consistent with day_9x/catalogue.

Run: python generate_ppt.py  ->  day_91_Deck.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ---- committed palette (same spine as the LinkedIn banner / day_9x) ----
PAPER  = RGBColor(0xEA, 0xEE, 0xF3)
CARD   = RGBColor(0xFF, 0xFF, 0xFF)
INK    = RGBColor(0x16, 0x1A, 0x22)
MUTED  = RGBColor(0x5A, 0x64, 0x74)
LINE   = RGBColor(0xD6, 0xDC, 0xE4)
INDIGO = RGBColor(0x54, 0x57, 0xD6)
SKY    = RGBColor(0x02, 0x84, 0xC7)
EMERALD= RGBColor(0x0F, 0x9D, 0x6B)
AMBER  = RGBColor(0xB4, 0x7A, 0x0A)

SERIF = "Georgia"
SANS  = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def _bg(slide, color=PAPER):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def box(slide, x, y, w, h, fill=None, line=None, line_w=1.0, shadow=False, round_=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE,
        x, y, w, h)
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    return shp


def text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space_after=6):
    """runs: list of paragraphs; each paragraph is list of (str, size, color, bold, font, italic)."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(0)
    tf.margin_top = tf.margin_bottom = Pt(0)
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.space_before = Pt(0)
        for (s, size, color, bold, font, italic) in para:
            r = p.add_run(); r.text = s
            r.font.size = Pt(size); r.font.color.rgb = color
            r.font.bold = bold; r.font.name = font; r.font.italic = italic
    return tb


def R(s, size=18, color=INK, bold=False, font=SANS, italic=False):
    return (s, size, color, bold, font, italic)


def accent_bar(slide, color=INDIGO):
    box(slide, 0, 0, Inches(0.18), SH, fill=color)


def kicker(slide, label, color=INDIGO):
    text(slide, Inches(0.6), Inches(0.42), Inches(11), Inches(0.4),
         [[R(label.upper(), 13, color, True, SANS)]])


def title(slide, t, y=Inches(0.8), size=32, color=INK, w=12.1):
    text(slide, Inches(0.6), y, Inches(w), Inches(1.3), [[R(t, size, color, True, SERIF)]])


def footer(slide, n):
    text(slide, Inches(0.6), Inches(7.05), Inches(8), Inches(0.3),
         [[R("day_91 — the HR department for your digital workforce   ·   synthetic-data prototype", 9, MUTED, False, SANS)]])
    text(slide, Inches(12.2), Inches(7.05), Inches(0.8), Inches(0.3),
         [[R(str(n), 9, MUTED, False, SANS)]], align=PP_ALIGN.RIGHT)


# ===================== 1 · TITLE =====================
s = prs.slides.add_slide(BLANK); _bg(s, INK)
box(s, 0, 0, Inches(0.25), SH, fill=INDIGO)
text(s, Inches(0.9), Inches(1.5), Inches(11.6), Inches(0.5),
     [[R("PROTOTYPE  ·  DAY_91  ·  REGULATED-BFSI", 14, RGBColor(0x9A,0xA6,0xF5), True, SANS)]])
text(s, Inches(0.9), Inches(2.1), Inches(11.6), Inches(2.0),
     [[R("day_91", 66, CARD, True, SERIF)],
      [R("The HR department for your digital workforce", 30, RGBColor(0xC9,0xD2,0xE0), False, SERIF, True)]])
text(s, Inches(0.9), Inches(4.5), Inches(11.6), Inches(1.2),
     [[R("the HR department for your digital workforce — eval-gated careers, ", 17, RGBColor(0xAE,0xB8,0xC8), False, SANS),
       R("with an audit file.", 17, EMERALD, True, SANS)]])
text(s, Inches(0.9), Inches(6.3), Inches(11.6), Inches(0.6),
     [[R("day_9x onboards the agent through a 90-day probation.  day_91 opens the HR file on day 91.", 14, RGBColor(0x8A,0x95,0xA8), False, SANS, True)]])

# ===================== 2 · THE PROBLEM =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, SKY)
kicker(s, "The problem", SKY)
title(s, "Enterprises are hiring a digital workforce. Who manages it?")
pts = [
    ("Agents are multiplying", "Every team is spinning up AI agents — but they arrive with no job description, no supervisor, and no review."),
    ("Trust is binary and blind", "\"Is the AI good yet?\" is the wrong question. Trust should be per-task, earned by evidence, and revocable."),
    ("Regulators are arriving", "Supervisory expectations for AI in banking are tightening. \"We deployed an agent\" now needs an evidence trail."),
    ("Onboarding ≠ managing", "Getting an agent started is solved. Managing its whole career — reviews, incidents, cost, audit — is not."),
]
y = Inches(1.9)
for h, b in pts:
    box(s, Inches(0.6), y, Inches(12.1), Inches(1.05), fill=CARD, line=LINE, round_=True)
    box(s, Inches(0.6), y, Inches(0.12), Inches(1.05), fill=SKY)
    text(s, Inches(0.95), y+Inches(0.13), Inches(11.6), Inches(0.8),
         [[R(h + "   ", 17, INK, True, SANS), R(b, 14, MUTED, False, SANS)]])
    y += Inches(1.18)
footer(s, 2)

# ===================== 3 · PRIOR ART =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, INDIGO)
kicker(s, "Prior art — we checked before we named it")
title(s, "The category is real and validated. We took the differentiated angle.")
cards = [
    ("Workday", "Agent System of Record", "Agents \"governed like employees\" alongside people & money.", INDIGO),
    ("Microsoft", "Agent 365", "Registry + Entra Agent ID; agents as digital employees, rolling out at enterprise scale.", SKY),
    ("ServiceNow", "AI Control Tower", "Discover · Observe · Govern · Secure · Measure across the estate.", EMERALD),
]
x = Inches(0.6); cw = Inches(3.9)
for vendor, prod, desc, col in cards:
    box(s, x, Inches(1.95), cw, Inches(2.2), fill=CARD, line=LINE, round_=True)
    box(s, x, Inches(1.95), cw, Inches(0.14), fill=col)
    text(s, x+Inches(0.25), Inches(2.25), cw-Inches(0.5), Inches(1.8),
         [[R(vendor, 20, INK, True, SERIF)],
          [R(prod, 14, col, True, SANS)],
          [R(desc, 13, MUTED, False, SANS)]], space_after=8)
    x += cw + Inches(0.2)
box(s, Inches(0.6), Inches(4.45), Inches(12.1), Inches(2.15), fill=RGBColor(0xEE,0xF0,0xFC), line=INDIGO, round_=True)
text(s, Inches(0.95), Inches(4.7), Inches(11.5), Inches(1.9),
     [[R("day_91's angle: the regulated-banking, eval-gated take.", 19, INDIGO, True, SANS)],
      [R("The big three prove the concept. None packages the ", 15, INK, False, SANS),
       R("agent lifecycle after onboarding", 15, INK, True, SANS),
       R(" — the probation-to-career arc — in the key a bank's risk function actually asks for: trust earned per task by evals, a disciplinary process, and a downloadable evidence pack.", 15, INK, False, SANS)],
      [R("(Not affiliated with airms.ai, which is an ISO 42001 consulting framework — a different thing that shares the acronym.)", 12, MUTED, False, SANS, True)]], space_after=10)
footer(s, 3)

# ===================== 4 · THE IDEA (lifecycle) =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, EMERALD)
kicker(s, "The idea", EMERALD)
title(s, "Onboarding → career. One thesis, two products.")
# two big stage boxes with arrow
box(s, Inches(0.8), Inches(2.3), Inches(5.2), Inches(2.4), fill=CARD, line=LINE, line_w=1.5, round_=True)
box(s, Inches(0.8), Inches(2.3), Inches(5.2), Inches(0.16), fill=SKY)
text(s, Inches(1.1), Inches(2.6), Inches(4.6), Inches(2.0),
     [[R("day_9x", 26, INK, True, SERIF), R("   (live)", 13, EMERALD, True, SANS)],
      [R("Days 0–90 · Probation", 14, SKY, True, SANS)],
      [R("Onboard the agent like a new hire: a trust ladder, cited answers, an eval-gated probation review.", 14, MUTED, False, SANS)]], space_after=8)
# arrow
ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.15), Inches(3.2), Inches(1.0), Inches(0.6))
ar.fill.solid(); ar.fill.fore_color.rgb = INDIGO; ar.line.fill.background(); ar.shadow.inherit = False
text(s, Inches(6.0), Inches(3.85), Inches(1.3), Inches(0.4),
     [[R("day 91", 12, INDIGO, True, SANS)]], align=PP_ALIGN.CENTER)
box(s, Inches(7.3), Inches(2.3), Inches(5.2), Inches(2.4), fill=INK, line=None, round_=True)
box(s, Inches(7.3), Inches(2.3), Inches(5.2), Inches(0.16), fill=EMERALD)
text(s, Inches(7.6), Inches(2.6), Inches(4.6), Inches(2.0),
     [[R("day_91", 26, CARD, True, SERIF), R("   (this prototype)", 13, RGBColor(0x9A,0xA6,0xF5), True, SANS)],
      [R("Day 91+ · Career", 14, RGBColor(0x6D,0xD8,0xAC), True, SANS)],
      [R("Manage the whole career: reviews, promotions, discipline, payroll, audit — for the whole workforce.", 14, RGBColor(0xC9,0xD2,0xE0), False, SANS)]], space_after=8)
text(s, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.2),
     [[R("Trust is earned per task class, by evals, and is revocable. Every agent has a named human supervisor. ", 16, INK, False, SANS),
       R("That lifecycle framing is the differentiator.", 16, EMERALD, True, SANS)]])
footer(s, 4)

# ===================== 5 · WHAT IT DOES (6 capabilities) =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, INDIGO)
kicker(s, "What it does")
title(s, "Six HR functions for a digital workforce")
caps = [
    ("Workforce", "The org, one team: supervisors with their agents, live posture chips.", INDIGO),
    ("Agent file", "Job description, scope of authority, the 'stays human' list, trust per task.", SKY),
    ("Reviews", "Sprint-end scorecards; promotion & demotion decided by evals, not vibes.", EMERALD),
    ("Incidents", "Disciplinary case files: hallucination-suspected, ACL blocks, runaway cost.", AMBER),
    ("Payroll", "Token cost per agent per sprint, cost-per-outcome, breakeven (estimates flagged).", SKY),
    ("Audit", "Control table (GREEN/AMBER/RED) + a downloadable evidence pack per agent.", INDIGO),
]
x0, y0, cw, ch = Inches(0.6), Inches(1.95), Inches(3.94), Inches(2.1)
for i, (h, b, col) in enumerate(caps):
    col_i, row_i = i % 3, i // 3
    x = x0 + col_i * (cw + Inches(0.16))
    y = y0 + row_i * (ch + Inches(0.2))
    box(s, x, y, cw, ch, fill=CARD, line=LINE, round_=True)
    box(s, x, y, Inches(0.12), ch, fill=col)
    text(s, x+Inches(0.3), y+Inches(0.22), cw-Inches(0.55), ch-Inches(0.4),
         [[R(h, 19, INK, True, SERIF)], [R(b, 13.5, MUTED, False, SANS)]], space_after=8)
footer(s, 5)

# ===================== 6 · TRUST MODEL =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, EMERALD)
kicker(s, "The trust model", EMERALD)
title(s, "A revocable trust ladder — per task class, gated by evals")
rungs = [("SHADOW", "Read-only. Every answer cited; abstains when ungrounded.", MUTED),
         ("GATED", "Can act — a human approves each output.", SKY),
         ("AUTONOMOUS", "Acts on its own, with a light audit sample.", EMERALD)]
x = Inches(0.8)
for i, (name, desc, col) in enumerate(rungs):
    y = Inches(4.3) - Inches(i*0.0)
    bx = Inches(0.8) + i*Inches(4.1)
    box(s, bx, Inches(2.0)+Inches(i*0.75), Inches(3.8), Inches(1.15), fill=CARD, line=col, line_w=2, round_=True)
    text(s, bx+Inches(0.25), Inches(2.1)+Inches(i*0.75), Inches(3.3), Inches(1.0),
         [[R(("① ② ③".split()[i]) + "  " + name, 18, col, True, SANS)],
          [R(desc, 13, MUTED, False, SANS)]], space_after=4)
text(s, Inches(0.8), Inches(4.8), Inches(11.7), Inches(2.0),
     [[R("Promotion is evidence, not vibes: ", 16, INK, True, SANS),
       R("each task class has a gate (pass-rate + minimum verified count). Clear it → step up. Fall below the demote line → step down and closer supervision returns.", 15, MUTED, False, SANS)],
      [R("Worked example (from the seeded demo):", 14, INK, True, SANS)],
      [R("Agent-Iris ⬆ promoted to Autonomous on lineage (S2)   ·   Agent-Rose ⬆ promoted to Gated on onboarding-Q&A (S3)   ·   Agent-Jasmine ⬇ demoted to Gated after a quality drop (S3)", 13.5, EMERALD, True, SANS)]], space_after=8)
footer(s, 6)

# ===================== 7 · GOVERNANCE & AUDIT =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, INDIGO)
kicker(s, "Governance & audit — the banking wedge")
title(s, "Six controls, a posture, and an evidence pack you can hand a regulator")
controls = ["Registered agent identity & role", "A named, accountable human supervisor",
            "Documented scope + 'stays human' boundaries", "Eval-gated trust changes with evidence",
            "Incidents captured, triaged, remediated", "Token cost metered; anomalies caught"]
y = Inches(1.95)
for i, c in enumerate(controls):
    box(s, Inches(0.6), y, Inches(7.3), Inches(0.62), fill=CARD, line=LINE, round_=True)
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.8), y+Inches(0.16), Inches(0.3), Inches(0.3))
    dot.fill.solid(); dot.fill.fore_color.rgb = EMERALD; dot.line.fill.background(); dot.shadow.inherit=False
    text(s, Inches(1.3), y+Inches(0.13), Inches(6.4), Inches(0.4), [[R(c, 14, INK, False, SANS)]])
    y += Inches(0.72)
box(s, Inches(8.2), Inches(1.95), Inches(4.5), Inches(4.35), fill=RGBColor(0xEE,0xF0,0xFC), line=INDIGO, round_=True)
text(s, Inches(8.5), Inches(2.2), Inches(3.9), Inches(4.0),
     [[R("Regulatory humility", 18, INDIGO, True, SERIF)],
      [R("Each control maps — illustratively — to SR 26-2, EU AI Act (Art. 9/14) and BCBS 239.", 14, INK, False, SANS)],
      [R("Every reference is labelled ", 13, MUTED, False, SANS), R("\"illustrative — not legal advice.\"", 13, INK, True, SANS)],
      [R("Output: a per-agent GREEN / AMBER / RED posture and a downloadable markdown evidence pack.", 14, INK, False, SANS)]], space_after=10)
footer(s, 7)

# ===================== 8 · ARCHITECTURE =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, SKY)
kicker(s, "How it works", SKY)
title(s, "A deterministic ledger feeds every view")
# top: config + seed -> runtime
def node(x, y, w, h, label, sub, fill, tcol):
    box(s, x, y, w, h, fill=fill, line=LINE, round_=True)
    text(s, x+Inches(0.15), y+Inches(0.12), w-Inches(0.3), h-Inches(0.2),
         [[R(label, 14, tcol, True, SANS)], [R(sub, 11, tcol, False, SANS)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after=2)
node(Inches(0.8), Inches(1.95), Inches(2.6), Inches(1.0), "config.py", "personas · gates · pricing", CARD, INK)
node(Inches(0.8), Inches(3.15), Inches(2.6), Inches(1.0), "data/seed.py", "deterministic · seed 42", CARD, INK)
node(Inches(3.9), Inches(2.55), Inches(2.7), Inches(1.0), "ledger.jsonl", "583 events · the contract", INK, CARD)
# fan-out modules
mods = [("roster", EMERALD), ("reviews", EMERALD), ("incidents", AMBER), ("payroll", SKY), ("audit", INDIGO)]
for i,(m,c) in enumerate(mods):
    node(Inches(7.1), Inches(1.55)+i*Inches(0.9), Inches(2.4), Inches(0.72), m+".py", "", CARD, c)
node(Inches(10.0), Inches(3.15), Inches(2.6), Inches(1.0), "app.py", "6-tab dashboard", INDIGO, CARD)
text(s, Inches(0.8), Inches(6.2), Inches(11.7), Inches(0.7),
     [[R("The ledger envelope is an open contract: a real agent later ", 14, INK, False, SANS),
       R("joins the workforce as a 'lateral hire'", 14, INK, True, SANS),
       R(" by emitting the same JSON line. Nothing recomputes the past — every view is a pure function of the ledger.", 14, INK, False, SANS)]])
footer(s, 8)

# ===================== 9 · HOW WE BUILT IT =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, INDIGO)
kicker(s, "How we built it — an AI delivery practice")
title(s, "Jira-governed, contract-first, multi-agent build")
steps = [
    ("1  Prior-art check", "Scanned Workday / Microsoft / ServiceNow before naming — chose a differentiated angle."),
    ("2  Jira first", "Epic + 12 stories, points, 2 sprints; a live work log (never batch-logged)."),
    ("3  Contract before code", "One design spec + config + deterministic seed = the single source of truth."),
    ("4  Parallel subagent team", "Four builders partitioned by file surface; orchestrator owned contract & tests."),
    ("5  Test & tune", "14 tests green; seed retuned for realism (3 clean trust moves; 33→11 incidents)."),
    ("6  Independent review", "Code-reviewer + quality-inspector passes: correctness + guardrails."),
]
x0, y0, cw, ch = Inches(0.6), Inches(1.95), Inches(3.94), Inches(2.15)
for i, (h, b) in enumerate(steps):
    col_i, row_i = i % 3, i // 3
    x = x0 + col_i*(cw+Inches(0.16)); y = y0 + row_i*(ch+Inches(0.2))
    box(s, x, y, cw, ch, fill=CARD, line=LINE, round_=True)
    text(s, x+Inches(0.25), y+Inches(0.2), cw-Inches(0.5), ch-Inches(0.4),
         [[R(h, 16, INDIGO, True, SANS)], [R(b, 13, MUTED, False, SANS)]], space_after=6)
text(s, Inches(0.6), Inches(6.55), Inches(12), Inches(0.4),
     [[R("Honest delivery note: 3 of 4 build agents stalled on an infra watchdog; the orchestrator completed those modules against the same contract — logged, not hidden.", 12, MUTED, False, SANS, True)]])
footer(s, 9)

# ===================== 10 · HONESTY & GUARDRAILS =====================
s = prs.slides.add_slide(BLANK); _bg(s); accent_bar(s, EMERALD)
kicker(s, "Honesty & guardrails", EMERALD)
title(s, "What this is — and what it isn't")
rows = [
    ("Synthetic only", "\"Meridian Trust Bank\" is fictitious; every number derives from a seeded ledger."),
    ("$0 / keyless", "No API calls, no keys — anyone can run it."),
    ("Prototype, not product", "An independent build exploring the category the big vendors validated."),
    ("One team", "Agents have named human supervisors; people are credited teachers, never compared."),
    ("Estimates labelled", "Breakeven hours are config assumptions, badged as ESTIMATE — not measurements."),
    ("Illustrative compliance", "Regulatory mappings are illustrative, not legal advice."),
]
y = Inches(1.95)
for h, b in rows:
    box(s, Inches(0.6), y, Inches(12.1), Inches(0.72), fill=CARD, line=LINE, round_=True)
    box(s, Inches(0.6), y, Inches(0.12), Inches(0.72), fill=EMERALD)
    text(s, Inches(0.95), y+Inches(0.16), Inches(11.5), Inches(0.5),
         [[R(h + "   —   ", 15, INK, True, SANS), R(b, 14, MUTED, False, SANS)]])
    y += Inches(0.78)
footer(s, 10)

# ===================== 11 · ROADMAP + CLOSE =====================
s = prs.slides.add_slide(BLANK); _bg(s, INK)
box(s, 0, 0, Inches(0.25), SH, fill=EMERALD)
text(s, Inches(0.9), Inches(0.7), Inches(11.5), Inches(0.4),
     [[R("ROADMAP & THE ONE IDEA", 13, RGBColor(0x6D,0xD8,0xAC), True, SANS)]])
text(s, Inches(0.9), Inches(1.2), Inches(11.5), Inches(1.0),
     [[R("From simulated workforce to real lateral hires", 30, CARD, True, SERIF)]])
road = [
    ("Now", "Simulated 5-agent workforce; full lifecycle; audit evidence packs.", SKY),
    ("Next", "Real agents (day_9x's Agent-Rose, the lineage & DQ agents) join via thin adapters emitting the ledger envelope.", INDIGO),
    ("Then", "SR-26-2 / EU-AI-Act evidence-pack export; cost-governance alerts; federation across repos.", EMERALD),
]
y = Inches(2.4)
for tag, b, col in road:
    box(s, Inches(0.9), y, Inches(11.5), Inches(0.82), fill=RGBColor(0x20,0x26,0x33), line=None, round_=True)
    box(s, Inches(0.9), y, Inches(0.12), Inches(0.82), fill=col)
    text(s, Inches(1.2), y+Inches(0.17), Inches(11.0), Inches(0.5),
         [[R(tag + "   ", 15, col, True, SANS), R(b, 14, RGBColor(0xC9,0xD2,0xE0), False, SANS)]])
    y += Inches(0.95)
text(s, Inches(0.9), Inches(5.75), Inches(11.6), Inches(1.4),
     [[R("The one idea:  ", 18, EMERALD, True, SANS),
       R("onboarding is solved; managing the career isn't. day_91 gives a digital workforce an HR file — eval-gated, supervised, and auditable — in the regulated-banking key.", 17, CARD, False, SANS)]])
footer(s, 11)

prs.save("day_91_Deck.pptx")
print("WROTE day_91_Deck.pptx —", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
