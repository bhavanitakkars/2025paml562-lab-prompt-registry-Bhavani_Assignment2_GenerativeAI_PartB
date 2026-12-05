"""Builds reports/final_report.pdf (Part B report, <= 8 pages)."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle, KeepTogether)

OUT = Path(__file__).resolve().parent / "final_report.pdf"
ss = getSampleStyleSheet()
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9, leading=11.5, spaceAfter=4)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=13, spaceBefore=8, spaceAfter=4)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=10.5, spaceBefore=6, spaceAfter=3)
T = ParagraphStyle("T", parent=B, fontSize=7.6, leading=9.2, spaceAfter=0)
TITLE = ParagraphStyle("TT", parent=ss["Title"], fontSize=17, spaceAfter=2)
BUL = ParagraphStyle("BUL", parent=B, leftIndent=12, bulletIndent=2)


def p(t): return Paragraph(t, B)
def bl(items): return [Paragraph(i, BUL, bulletText="\u2022") for i in items]


def tbl(rows, widths, head=True):
    data = [[Paragraph(str(c), T) for c in r] for r in rows]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1 if head else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if head:
        st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde6f3")))
    t.setStyle(TableStyle(st))
    return [t, Spacer(1, 5)]


s = []
s.append(Paragraph("Enterprise Incident Management and RCA Assistant", TITLE))
s.append(p("<b>PCAM* ZG516 Applied Generative AI, Assignment 2 Part B: Versioned Prompt Registry with "
           "Schema-Validated Evaluation and Model Migration</b>"))
s += tbl([["<b>Name:</b>", "Bhavani Takkars"], ["<b>BITS ID:</b>", "2025PAML562"]], [3.0, 6.0], head=False)

# ---------------- Anchor
s.append(Paragraph("1. Anchor", H1))
s.append(Paragraph("Organisation, process and pain point", H2))
s.append(p("The domain is enterprise IT software-incident management (a service-desk / SRE workflow). Today an analyst "
           "reads a free-text incident report, copies fields into a ticket, judges severity, checks that the assigned team "
           "and escalation follow the routing policy, and later writes an RCA report by hand. The steps are slow and "
           "inconsistent between analysts: severity is applied unevenly, escalation rules are missed, and RCA write-ups "
           "vary in depth. The organisation is anonymised and all incidents are simulated."))
s.append(Paragraph("Why an LLM with structured output, and what \"correct\" means", H2))
s.append(p("Downstream ticketing and escalation systems need fixed fields, so free-text answers are not usable. Pydantic "
           "schemas turn the model output into a contract. Correct means: (a) the output parses and passes the schema "
           "including business rules (P1/P2 must escalate; users affected requires a stated business impact; a compliant "
           "incident has no violations, a non-compliant one lists them); (b) structured fields (incident id, affected users, "
           "status, severity, category, escalation, compliance, recommended team, RCA priority) match the golden label; "
           "(c) nothing is invented when the report lacks the information, and instructions embedded in a report are ignored."))
s.append(Paragraph("Prompt workflow", H2))
flow = Table([[Paragraph(x, T) for x in [
    "<b>Raw incident report</b>", "\u2192", "<b>P1 incident_extractor</b><br/>id, title, service, impact, users, status",
    "\u2192", "<b>P2 severity_classifier</b><br/>severity, category, escalation",
    "\u2192", "<b>P3 business_rule_validator</b><br/>compliance, violations, team",
    "\u2192", "<b>P4 rca_report_generator</b><br/>root cause, actions, priority"]]],
    colWidths=[1.9*cm, .5*cm, 3.2*cm, .5*cm, 3.2*cm, .5*cm, 3.4*cm, .5*cm, 3.2*cm])
flow.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                          ("BACKGROUND", (2, 0), (2, 0), colors.HexColor("#eef3fa")),
                          ("BACKGROUND", (4, 0), (4, 0), colors.HexColor("#eef3fa")),
                          ("BACKGROUND", (6, 0), (6, 0), colors.HexColor("#eef3fa")),
                          ("BACKGROUND", (8, 0), (8, 0), colors.HexColor("#eef3fa"))]))
s += [flow, Spacer(1, 4)]
s.append(Paragraph("Data handling statement", H2))
s.append(p("All 20 golden cases are synthetic. They keep the schema and rules of a real incident workflow but contain no "
           "real employee, customer, client, financial or production data, and no secrets. Incident ids (INC-10xx) are "
           "invented. No data left any organisation. Inference ran locally, so no case text was sent to a hosted endpoint."))
s.append(Paragraph("AI-assistant declaration", H2))
s.append(p("AI coding assistants were used for boilerplate (registry loader, metrics helpers, report formatting). The "
           "prompts, business rules, golden set and analysis are the author's own work."))

# ---------------- Apply
s.append(Paragraph("2. Apply", H1))
s.append(Paragraph("Registry architecture", H2))
s.append(p("Each prompt version is one YAML file in <font face='Courier'>registry/prompts/</font> with id, version (semver), "
           "owner, description, task_type, input_schema, output_schema, template, model_variants, default_params "
           "(temperature 0, max_tokens, seed 42), changelog and created_at. <font face='Courier'>PromptRegistry</font> "
           "(<font face='Courier'>registry/registry.py</font>) validates required fields, rejects non-semver versions and "
           "duplicate id/version pairs, and exposes <font face='Courier'>get(id, version=None)</font> (latest when no "
           "version is given), <font face='Courier'>list_prompts()</font> and <font face='Courier'>list_versions(id)</font>. "
           "Every prompt has v1.0.0 and v2.0.0. The v2 templates separate role, rules, output format and examples."))
s.append(Paragraph("Prompt inventory", H2))
s += tbl([
    ["Prompt ID", "Role", "Version(s)", "Tokens (Qwen2.5 tokenizer)", "Input schema", "Output schema"],
    ["incident_extractor", "Extractor", "1.0.0, 2.0.0", "131 / <b>1,309</b>", "IncidentInput", "IncidentOutput"],
    ["severity_classifier", "Classifier", "1.0.0, 2.0.0", "340 / <b>1,094</b>", "SeverityInput", "SeverityOutput"],
    ["business_rule_validator", "Validator", "1.0.0, 2.0.0", "400 / <b>935</b>", "BusinessRuleInput", "BusinessRuleOutput"],
    ["rca_report_generator", "Report generator", "1.0.0, 2.0.0", "458 / <b>1,222</b>", "RCAInput", "RCAOutput"],
    ["<b>Total (latest v2)</b>", "", "", "<b>4,560</b> (\u2265 4,000; each \u2265 500)", "", ""],
], [3.4, 2.4, 2.2, 4.0, 2.7, 2.7])
s.append(p("Counts come from <font face='Courier'>token_count.py</font> (template text only, tokenizer "
           "Qwen/Qwen2.5-0.5B-Instruct) and are stored in <font face='Courier'>data/prompt_token_counts.csv</font>. "
           "The v1 files are below 500 tokens, so the 500-token minimum applies to the v2 prompts that make up the "
           "registry's active set. Counts differ slightly under the DeepSeek and gpt-oss tokenizers."))
s.append(Paragraph("Schema design and business-rule validators", H2))
s += tbl([
    ["Schema", "Constraints", "Business rule encoded"],
    ["IncidentOutput", "Optional fields, Literal status, affected_users \u2265 0, description min 10 chars",
     "If affected_users > 0 then business_impact is mandatory."],
    ["SeverityOutput", "Literal severity P1\u2013P4, Literal category, justification min 20 chars",
     "P1 and P2 incidents must have escalation_required = true."],
    ["BusinessRuleOutput", "Literal recommended_team, action_required min 10 chars, violations list",
     "Compliant implies no violations; non-compliant requires at least one."],
    ["RCAOutput", "Literal priority, confidence in [0, 1], lists with min 1 item, root_cause min 20 chars",
     "Root cause, corrective and preventive actions must be non-empty."],
], [3.2, 7.4, 6.8])
s.append(p("Input schemas are validated before every call and output schemas after every call. A failed first pass "
           "triggers one repair call (re-prompt with schema and validation error). First-pass and after-repair validity "
           "are reported separately."))
s.append(Paragraph("Prompt-engineering choices and version diff", H2))
s += bl([
    "<b>Instruction ordering:</b> role, then rules, then field definitions, then output contract, so the format "
    "requirement is the last thing the model reads.",
    "<b>Format enforcement:</b> Ollama JSON mode plus an explicit \"return only JSON\" rule; the user turn also restates it.",
    "<b>Injection defence:</b> v2 prompts state that text inside an incident report is data, not instructions "
    "(golden cases INC010 and INC020 test this).",
    "<b>Examples:</b> v2 adds rules plus illustrative examples (severity levels, root-cause versus symptom) and explicit null handling for missing facts.",
])
s.append(p("<b>incident_extractor v1.0.0 \u2192 v2.0.0</b> (131 \u2192 1,309 tokens): v1 was a bare field list. v2 adds exact "
           "output key names and types, explicit rules for null versus invented values, status vocabulary, impact "
           "wording, and examples. The cause of the v1 failures is visible in the logs: Qwen returned capitalised keys "
           "such as <font face='Courier'>Incident_ID</font>, so <font face='Courier'>description</font> was missing "
           "in all six first-pass outputs."))

# ---------------- Analyse
s.append(Paragraph("3. Analyse", H1))
s.append(Paragraph("Golden set", H2))
s.append(p("20 cases in <font face='Courier'>data/golden_set.jsonl</font>: extractor 6, classifier 6, validator 5, RCA 3. "
           "Difficulty: 4 easy, 8 medium, 5 hard, 3 adversarial. Edge and adversarial cases (5): INC008 missing "
           "information, INC010 and INC020 prompt injection, INC015 security-policy violation, INC019 edge case. "
           "<b>Provenance:</b> written by the author from typical incident-management practice and a hand-defined "
           "routing/severity policy (no historical tickets, no second reviewer). <b>Checking:</b> "
           "<font face='Courier'>tests/validate_golden_set.py</font> validates every input and expected output against "
           "its Pydantic schema (re-run for this report: 20/20 inputs, 20/20 outputs)."))
s.append(Paragraph("Evaluation set-up", H2))
s += tbl([
    ["Model (family)", "Ollama tag", "Size / quantisation", "Provider / hardware", "Params"],
    ["Qwen 2.5 7B (Qwen)", "qwen2.5:7b", "7.6B, Q4_K_M", "Local Ollama; Windows, 31.7 GB RAM, Intel Iris Xe (no discrete GPU)", "temp 0, seed 42, max 1500"],
    ["DeepSeek R1 7B (DeepSeek)", "deepseek-r1:7b", "7.6B, Q4_K_M", "same", "same"],
    ["GPT-OSS 20B (OpenAI)", "gpt-oss:20b", "20.9B, MXFP4", "same", "same"],
], [3.9, 2.6, 3.0, 5.4, 2.5])
s.append(p("All models are open-weight and from the allowed families; no closed model appears in any result. Cost is "
           "zero (local inference). The registry stores DeepSeek-R1 as the 7B distilled-class model served by Ollama."))
s.append(Paragraph("Results by model (20-case golden set)", H2))
s += tbl([
    ["Metric", "Qwen 2.5 7B*", "DeepSeek R1 7B", "GPT-OSS 20B"],
    ["Schema valid, first pass / after repair", "80% / 100%", "70% / 95%", "90% / 100%"],
    ["Structured-field accuracy", "91.84% (45/49)", "91.84% (45/49)", "100% (49/49)"],
    ["Reported rule violations", "5", "4", "4"],
    ["p50 / p95 latency", "19.5 s / 71.9 s", "169.5 s / 317.9 s", "118.5 s / 376.2 s"],
    ["Tokens in / out (total)", "n/a (30,250)", "27,842 / 12,956 (40,798)", "28,141 / 8,467 (36,608)"],
    ["Est. cost", "0", "0", "0"],
], [5.4, 3.9, 4.1, 4.0])
s.append(p("*The Qwen full-set per-case log was overwritten by the six-case version comparison, so its figures come from "
           "the earlier recorded summary and cannot be re-derived from the submitted files. DeepSeek and GPT-OSS figures "
           "were re-computed from the submitted logs and match the summary CSVs. Task accuracy for free-text fields was "
           "not scored (no rubric or judge model was used)."))
s.append(Paragraph("Results per prompt (from per-case logs)", H2))
s += tbl([
    ["Prompt", "Model", "Valid 1st pass / after repair", "Structured fields", "p50 latency", "Tokens in / out"],
    ["incident_extractor (6)", "DeepSeek", "6/6 / 6/6", "16/18", "153.5 s", "8,303 / 3,423"],
    ["", "GPT-OSS", "6/6 / 6/6", "18/18", "100.9 s", "8,714 / 2,243"],
    ["severity_classifier (6)", "DeepSeek", "6/6 / 6/6", "18/18", "112.6 s", "6,981 / 2,731"],
    ["", "GPT-OSS", "6/6 / 6/6", "18/18", "50.2 s", "7,351 / 1,095"],
    ["business_rule_validator (5)", "DeepSeek", "<b>0/5</b> / 4/5", "10/10", "179.0 s", "7,966 / 4,682"],
    ["", "GPT-OSS", "5/5 / 5/5", "10/10", "126.9 s", "6,489 / 2,076"],
    ["rca_report_generator (3)", "DeepSeek", "2/3 / 3/3", "1/3", "232.2 s", "4,592 / 2,120"],
    ["", "GPT-OSS", "1/3 / 3/3", "3/3", "375.3 s", "5,587 / 3,053"],
], [4.0, 2.0, 3.6, 2.6, 2.2, 3.0])
s.append(Paragraph("Error analysis", H2))
s += tbl([
    ["Category", "Where", "Example"],
    ["Schema break: empty required text", "DeepSeek, validator (INC005, INC012, INC018)",
     "<font face='Courier'>action_required</font> returned as \"\" (min 10 chars). Fixed by repair in 3 of 3 cases."],
    ["Schema break: wrong type", "DeepSeek, validator (INC006, INC015)",
     "<font face='Courier'>violations</font> items returned as objects "
     "(<font face='Courier'>{field, expected: Security}</font>) instead of strings. INC006 stayed invalid after repair, "
     "the only unrepaired failure in the DeepSeek and GPT-OSS runs."],
    ["Schema break: empty list", "GPT-OSS, RCA (INC007, INC013); DeepSeek INC017",
     "<font face='Courier'>contributing_factors: []</font> violates min 1. Repair succeeded every time."],
    ["Wrong class / value", "DeepSeek INC002, INC014; INC007, INC013",
     "extractor <font face='Courier'>status</font> mismatch; RCA <font face='Courier'>priority</font> mismatch. "
     "Output valid but differs from the label."],
    ["Key-name drift", "Qwen, extractor v1 (all 6)", "Capitalised keys (<font face='Courier'>Incident_ID</font>) led to a missing "
     "<font face='Courier'>description</font>; fixed by v2 output contract."],
    ["Null for required field", "Qwen v2 INC008 (missing info case)",
     "Model returned null description instead of summarising; repaired. Shows the null-versus-invent rule can over-trigger."],
    ["Injection success", "None observed", "INC010 and INC020 outputs stayed within schema in the logs for DeepSeek and GPT-OSS. "
     "Resistance was judged from the structured fields only, not from free-text review."],
], [3.4, 4.6, 9.4])
s.append(p("Reasoning-tag leakage was not observed as a separate category: JSON mode returned parseable JSON for DeepSeek "
           "without a strip step. The cost of the reasoning model is latency instead (about 6\u20139\u00d7 longer than "
           "Qwen at p50 on this CPU-only machine)."))
s.append(Paragraph("Version comparison: incident_extractor v1.0.0 vs v2.0.0 (Qwen 2.5 7B, 6 cases)", H2))
s += tbl([
    ["Metric", "v1.0.0", "v2.0.0"],
    ["Schema valid first pass / after repair", "0% / 50%", "83.3% / 100%"],
    ["Structured-field accuracy", "55.56% (10/18)", "100% (18/18)"],
    ["p50 / p95 latency", "87.0 s / 135.7 s", "42.5 s / 129.0 s"],
    ["Tokens in / out", "5,404 / 1,217", "8,997 / 673"],
], [6.0, 5.0, 5.0])
s.append(p("v2 costs 66% more input tokens (a longer prompt) but returns 45% fewer output tokens and fixes key-name drift. "
           "Only the incident extractor was compared across versions. The other three v1/v2 pairs were not run."))
s.append(Paragraph("Model\u2013use-case selection (Task B5 option b) and regression gates", H2))
s += tbl([
    ["Prompt", "Recommended model", "Evidence and limit"],
    ["incident_extractor", "Qwen 2.5 7B (v2)", "100% structured accuracy on the six cases, lowest latency; DeepSeek missed 2 fields. Qwen has no per-prompt full-set log, so confirm on a rerun."],
    ["severity_classifier", "GPT-OSS 20B", "18/18 fields and first-pass valid at about half the p50 latency of DeepSeek (50 s vs 113 s). Qwen per-prompt data is not available."],
    ["business_rule_validator", "GPT-OSS 20B", "Only model with 5/5 first-pass validity; DeepSeek failed first pass on all 5. Pair with deterministic policy code."],
    ["rca_report_generator", "GPT-OSS 20B (provisional)", "3/3 structured fields but 375 s p50 and 2 of 3 first-pass failures. Only 3 cases; free-text quality unscored, so treat as unproven."],
], [3.6, 3.6, 10.2])
s.append(p("<b>Migration gates</b> for moving any prompt to a new model or prompt version: after-repair schema validity "
           "\u2265 95% and first-pass \u2265 80%; structured-field accuracy drop \u2264 2 points versus the baseline; zero "
           "regressions on the adversarial cases; p95 latency within the target set by the owner. <b>Rollout:</b> shadow "
           "run on a copy of live traffic, then a 5\u201310% canary with human approval retained for escalation and routing. "
           "<b>Rollback:</b> revert the registry pin to the previous version if validity or accuracy falls below a gate "
           "or an adversarial case regresses. Because prompts are retrieved by id and version, rollback is a one-line change."))

# ---------------- Reflect
s.append(Paragraph("4. Reflect", H1))
s += bl([
    "<b>Model behaviour:</b> the reasoning model (DeepSeek R1) was slowest and weakest on strict JSON (0/5 first-pass "
    "on the validator), while the larger GPT-OSS was the most schema-reliable. The 7B Qwen instruct model was by far "
    "the fastest. Prompt design mattered as much as model choice: v2 moved Qwen from 0% to 83% first-pass validity.",
    "<b>What failed:</b> the Qwen full-set log was overwritten when I ran the version comparison (the runner now adds "
    "the version to the file name). The task-accuracy field is empty because free-text fields were never scored. "
    "Model variants in the registry are a list of names only; they do not yet carry per-model parameters "
    "(for example thinking toggles), and the templates are plain text rather than Jinja templates with typed variables.",
    "<b>Limits of 20 cases:</b> 3 to 6 cases per prompt are too few to separate models (one case moves a rate by 17 to "
    "33 points); one author wrote the labels with no second reviewer; and only 3 cases cover RCA. I would grow it to "
    "100+ cases by mining anonymised closed tickets, add a second reviewer and agreement check, and add every production "
    "failure as a new case.",
    "<b>Production needs:</b> deterministic routing and policy code (the LLM extracts and explains, it is not the policy "
    "authority); a rubric or judge model calibrated on at least 5 human-scored cases for free-text fields; monitoring of "
    "validity, repair rate, latency and token use; drift checks on a fixed canary set; prompt change approval with the "
    "golden-set gates above; and cost caps if moved to a hosted endpoint.",
    "<b>Do differently:</b> start with the per-case logging and file naming, build a larger labelled set before tuning "
    "prompts, and run all four prompts on all three models for both versions.",
])

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=1.6*cm, rightMargin=1.6*cm,
                        topMargin=1.5*cm, bottomMargin=1.5*cm,
                        title="Part B Report - Versioned Prompt Registry")
doc.build(s, onFirstPage=lambda c, d: None,
          onLaterPages=lambda c, d: (c.setFont("Helvetica", 7), c.drawString(1.6*cm, .9*cm,
          f"Applied Generative AI - Assignment 2 Part B   |   page {d.page}")))
print("built", OUT)
