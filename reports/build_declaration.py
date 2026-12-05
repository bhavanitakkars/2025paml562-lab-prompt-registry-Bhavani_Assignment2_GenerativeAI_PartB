"""Builds reports/declaration.pdf (Part B declaration form)."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUT = Path(__file__).resolve().parent / "declaration.pdf"
ss = getSampleStyleSheet()
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9, leading=11.5, spaceAfter=4)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=14, spaceAfter=4)
H2G = ParagraphStyle("H2G", parent=ss["Heading2"], fontSize=11, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#8a8a8a"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=10.5, spaceBefore=8, spaceAfter=3,
                    textColor=colors.HexColor("#1f3864"), fontName="Helvetica-Bold")
T = ParagraphStyle("T", parent=B, fontSize=8.4, leading=10.4, spaceAfter=0)


def box(text, w):
    b = Table([[Paragraph(str(text), T)]], colWidths=[(w - 0.4) * cm])
    b.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#b0b0b8")),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return b


def grid(rows, widths, head=False, boxed=True):
    data = []
    for ri, r in enumerate(rows):
        row = []
        for ci, c in enumerate(r):
            if boxed and not (head and ri == 0) and ci > 0 and ci != "":
                row.append(box(c, widths[ci]))
            else:
                row.append(Paragraph(str(c), T))
        data.append(row)
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1 if head else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#9a9ab0")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if head:
        st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde6f3")))
    t.setStyle(TableStyle(st))
    return [t, Spacer(1, 6)]


s = [Paragraph("Part B (individual, 8 marks): declaration", H1),
     Paragraph("BITS Pilani WILP, PCAM ZG516 Applied Generative AI, Assignment 2. Versioned Prompt Registry with "
               "Schema-Validated Evaluation and Model Migration.", B)]

s.append(Paragraph("5. Declaration (fill in, print, sign)", H2G))
s += grid([
    ["<b>Name and student ID</b>", "Bhavani Takkars, 2025PAML562"],
    ["<b>My use case in one line</b>",
     "A four-prompt chain for software incident management: it extracts structured fields from an incident report, "
     "classifies severity and escalation, validates the assignment against business rules, and drafts a root cause "
     "analysis (RCA) report."],
    ["<b>Organisation and domain</b>", "Enterprise IT incident management (service desk / SRE), organisation anonymised."],
    ["<b>Repository link (or zip name)</b>", "<font color='#1155cc'><u>https://github.com/bhavanitakkars/Bhavani_Assignment2_GenerativeAI_PartB</u></font>"],
    ["<b>Data type</b>",
     "Synthetic. All 20 incident cases and identifiers are invented. The real workflow, schema and rule structure are "
     "kept; the rules are a simplified model, not an approved company policy."],
], [5.0, 12.4])

s.append(Paragraph("Models used (one from each family)", H2))
s += grid([
    ["Family", "Model name and size", "Provider and endpoint", "Quantisation", "Hardware"],
    ["Qwen", "Qwen2.5 7B (qwen2.5:7b, 7.6B)", "Ollama, self-hosted (http://localhost:11434)", "Q4_K_M",
     "Local Windows PC, 31.7 GB RAM, Intel Iris Xe (no discrete GPU)"],
    ["DeepSeek", "DeepSeek-R1 7B (deepseek-r1:7b, 7.6B)", "Ollama, self-hosted (http://localhost:11434)", "Q4_K_M", "Same PC"],
    ["gpt-oss-20b", "gpt-oss 20B (gpt-oss:20b, 20.9B)", "Ollama, self-hosted (http://localhost:11434)", "MXFP4", "Same PC"],
], [2.2, 3.8, 4.6, 2.2, 4.6], head=True)
s.append(Paragraph("All inference was local, so no API key was used and no key is stored anywhere. Settings: temperature 0, "
                   "seed 42, max_tokens 1500.", B))

s.append(Paragraph("Checklist (Yes or No)", H2))
s += grid([
    ["Item", "Yes / No"],
    ["4 or more prompts, 4,000 or more tokens in total, no prompt under 500 tokens, counts per prompt reported "
     "(total of the four v2 prompts: 4,560 tokens; tokenizer: Qwen2.5-0.5B-Instruct; smallest: 935)", "Yes"],
    ["At least one prompt has 2 or more versions and the difference was evaluated "
     "(incident_extractor v1.0.0 vs v2.0.0, six cases)", "Yes"],
    ["Pydantic v2 input and output schema for every prompt, plus at least 1 business-rule validator", "Yes"],
    ["Golden set of 20 or more cases (my count: 20), 4 or more edge or adversarial (my count: 5), provenance explained", "Yes"],
    ["3 or more models, one each from Qwen, DeepSeek and gpt-oss-20b, all open-weight", "Yes"],
    ["Migration plan or per-prompt model selection, with evidence (per-prompt selection with migration gates)", "Yes"],
    ["Evaluation runs with one command documented in the README, with fixed seeds or temperature", "Yes"],
    ["Data Handling Statement in the report; no PII or secrets in the repository; API key kept in an environment "
     "variable only (no API key used)", "Yes"],
    ["Report is 8 pages or fewer, PDF, using the required headings", "Yes"],
], [15.2, 2.2], head=True)

s.append(Paragraph("Data handling statement", H2))
s.append(Paragraph(
    "All data is synthetic. The 20 incident cases in data/golden_set.jsonl were written for this exercise; every incident "
    "identifier, service name, user count and timestamp is invented. No real customer, employee, account, credential or "
    "production incident log was used, and no data from my employer left the organisation. The workflow and the "
    "rule structure (severity levels, escalation, routing and compliance checks) follow real incident-management practice, "
    "but the rules are a simplified model, not an approved company policy. All models ran locally through Ollama, so no case "
    "text was sent to a hosted service and no API key was needed. The full statement is in data/DATA_STATEMENT.md and in the "
    "report (Anchor section).", B))

s.append(Paragraph("Declaration of AI-assistant use (rule 17)", H2))
s.append(Paragraph("State which tools you used, for which files, and what you wrote yourself. Prompts, business rules, golden set and analysis must be yours.", B))
s.append(Paragraph(
    "AI coding assistants were used for boilerplate: the registry loader, the evaluation metrics helpers, the formatting of "
    "the report and this declaration, the README reproduction section, and a small change to evaluate.py so that "
    "version-comparison runs no longer overwrite full-set result files. An AI assistant also reviewed the repository for "
    "consistency with the brief. What I did myself: I chose the use case and the business rules (for example P1 and P2 "
    "incidents must escalate, and affected users require a stated business impact), wrote the four prompts and their "
    "versions, curated the 20-case golden set and its labels, chose the three models, ran the evaluations, and wrote the "
    "analysis and reflection. "
    "<i>[Edit this paragraph so it lists exactly the tools and files that apply to your work.]</i>", B))

s.append(Spacer(1, 8))
s.append(Paragraph("I confirm that the prompts, business rules, golden set and analysis in my Part B submission are my own "
                   "work, that I have not copied a golden set from another student, and that the information above is true.", B))
s.append(Spacer(1, 26))
sig = Table([[Paragraph("", T), Paragraph("Bhavani Takkars, 2025PAML562", T), Paragraph("", T)],
             [Paragraph("Signature", T), Paragraph("Name and ID", T), Paragraph("Date", T)]],
            colWidths=[5.6 * cm, 6.2 * cm, 5.0 * cm], rowHeights=[0.9 * cm, 0.5 * cm])
sig.setStyle(TableStyle([("LINEABOVE", (0, 1), (-1, 1), 0.6, colors.black), ("VALIGN", (0, 0), (-1, 0), "BOTTOM")]))
s.append(sig)

SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.5 * cm,
                  bottomMargin=1.5 * cm, title="Part B declaration").build(s)
print("built", OUT)
