"""Generate the release PDF from repo root using reportlab."""
from pathlib import Path
import json

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "output" / "pdf" / "BriefReady_ScopeForge_Round2.pdf"
TARGET.parent.mkdir(parents=True, exist_ok=True)
NAVY = colors.HexColor("#142538")
TEAL = colors.HexColor("#08776b")
MUTED = colors.HexColor("#455f73")
LINE = colors.HexColor("#dce7ee")
PALE = colors.HexColor("#edf7f5")
WIDTH, HEIGHT = 612, 792
PDF = canvas.Canvas(str(TARGET), pagesize=(WIDTH, HEIGHT))
PDF.setTitle("BriefReady - ScopeForge - Round 2")
PDF.setAuthor("Atchaya | ScopeForge")


def text(value, y, size=11, color=NAVY, bold=False, width=514, x=49):
    style = ParagraphStyle("body", fontName="Helvetica-Bold" if bold else "Helvetica",
                           fontSize=size, leading=size * 1.39, textColor=color, alignment=TA_LEFT)
    p = Paragraph(value, style)
    _, height = p.wrap(width, HEIGHT)
    p.drawOn(PDF, x, y - height)
    return y - height


def page(number, tag, heading=None):
    PDF.setFillColor(TEAL)
    PDF.rect(0, HEIGHT - 8, WIDTH, 8, fill=1, stroke=0)
    text("SCOPEFORGE  /  BRIEFREADY  /  ROUND 2", 753, 9, TEAL, True)
    text(tag, 713, 10, TEAL, True)
    if heading:
        text(heading, 691, 30, NAVY, True)
    PDF.setStrokeColor(LINE)
    PDF.line(49, 49, 563, 49)
    text("CODEWARRIORS INDIA 2026  /  ATCHAYA", 39, 8, MUTED, True)
    text(f"0{number} / 07", 39, 8, MUTED, True, 65, 518)


def block(y, heading, body):
    y = text(heading, y, 13, TEAL, True)
    return text(body, y - 4, 11, MUTED) - 18


def screenshot(name, y, label):
    image = ImageReader(str(ROOT / "docs" / "screenshots" / name))
    w, h = image.getSize()
    scale = min(514 / w, 242 / h)
    w, h = w * scale, h * scale
    x = (WIDTH - w) / 2
    PDF.setStrokeColor(LINE)
    PDF.roundRect(x - 1, y - h - 1, w + 2, h + 2, 5, fill=0, stroke=1)
    PDF.drawImage(image, x, y - h, w, h)
    return text(label, y - h - 8, 9, MUTED) - 20


page(1, "PRODUCT OVERVIEW")
text("BriefReady", 679, 51, NAVY, True)
text("Clarity before commitment.", 609, 22, TEAL, True)
text("An evidence-grounded project brief workspace for freelancers, software developers and small agencies.", 564, 15, MUTED)
text("CodeWarriors India 2026 | ScopeForge | Atchaya (solo participant)", 512, 10, TEAL, True)
PDF.setFillColor(PALE)
PDF.roundRect(49, 410, 514, 89, 10, fill=1, stroke=0)
text("FROM AN INFORMAL REQUEST TO A REVIEWABLE SCOPE", 479, 10, TEAL, True, 470, 65)
text("Paste the request, give consent, inspect confirmed claims and open decisions, then edit and copy the brief, checklist or client questions.", 456, 12, NAVY, False, 473, 65)
y = block(380, "The problem", "Informal client requests can mix definite scope, preferences and unanswered questions. BriefReady gives teams source evidence to review before they estimate or commit.")
y = block(y, "What Round 2 delivers", "A deployed review workspace, two configurable AI adapters, a clearly labelled manual review mode, and release configuration for a public frontend and API.")
block(y, "Release status", '<link href="https://scopeforgebridge.vercel.app">https://scopeforgebridge.vercel.app</link><br/><link href="https://github.com/Atchaya0/ScopeForge">https://github.com/Atchaya0/ScopeForge</link>')
PDF.showPage()

page(2, "APPLICATION SCREENSHOTS", "The review workspace")
y = screenshot("deployed-entry.png", 637, "Request workspace captured in Chromium.")
screenshot("deployed-evidence.png", y, "Live production review. Selecting the dashboard highlights its source evidence.")
PDF.showPage()

page(3, "APPLICATION SCREENSHOTS", "Actionable client review")
y = screenshot("deployed-checklist.png", 637, "The checklist contains only verified deliverables. Exclusions are shown separately.")
screenshot("deployed-questions.png", y, "Clarification questions are ranked by impact and can be reordered or copied.")
PDF.showPage()

page(4, "IMPLEMENTATION", "From evidence to decisions")
y = block(631, "Architecture", "React, TypeScript, Vite and Tailwind &rarr; FastAPI and Pydantic &rarr; Gemini or Groq extraction &rarr; unique source spans &rarr; semantic verification &rarr; Python decision rules and brief composer.")
y = block(y, "Evidence Lock", "The backend rejects missing and ambiguous source spans. A separate verification call checks the candidate meaning, category, polarity and conditions. Deterministic gates then control classification and confirmed deliverables.")
y = block(y, "Explainable readiness", "Readiness is 100 times resolved applicable weight divided by total applicable weight. A critical open decision changes the status to Needs clarification. Irrelevant fields are excluded by the applicability rules.")
y = block(y, "Risk-ranked questions", "Priority is 3 x scope impact + 2 x cost impact + 2 x time impact + dependency impact. Impacts range from 0 to 2. Critical questions come first. Users can reorder and copy the results.")
y = block(y, "Completed product workflow", "Consent, input validation, ambiguity review, exclusions, decision breakdown, source highlighting, checklist progress, editable sections, restore, copy, retry and reset are implemented.")
block(y, "Privacy", "API keys stay on the server. The application keeps source and drafts in memory. An external AI provider receives source text only after consent, subject to its handling policy.")
PDF.showPage()

def evaluation_line(run_name):
    result = json.loads((ROOT / "evaluation" / "results" / run_name / "report.json").read_text(encoding="utf-8"))
    metric = result["metrics"]["strict_jaccard"]
    span = result["metrics"]["span_overlap"]
    return (
        f"AI coverage {result['live_ai_cases']}/{result['dataset_size']}. "
        f"Strict precision {metric['precision']:.1%}, recall {metric['recall']:.1%}, F1 {metric['f1']:.1%}. "
        f"Span precision {span['precision']:.1%}, recall {span['recall']:.1%}, F1 {span['f1']:.1%}. "
        f"Exact quotes {result['totals']['exact_quotes']}/{result['totals']['predicted']} "
        f"({result['quote_validity']:.1%}); median AI latency {result['median_latency_ms']/1000:.2f}s."
    )


page(5, "VERIFICATION", "Measured release evidence")
y = block(637, "Local verification", "51 Python tests passed. Eight Playwright tests and the production build passed before the final backend-only evidence refinements. npm audit and pip-audit reported no known vulnerabilities in the preceding release.")
y = block(y, "Original 30-case benchmark", "V3 strict precision 66.7%, recall 51.2%, F1 57.9%; exact quote validity 66/66. V4 completed 12/30 in AI mode.")
y = block(y, "Extended 30-case benchmark (tuned)", evaluation_line("extended-tuned"))
y = block(y, "Fresh 15-case benchmark", evaluation_line("extended-fresh"))
y = block(y, "Method and limitations", "Fresh annotations preceded output. Two category errors were identified among 27 supported confirmations. One case timed out. Subsequent sentence-boundary and conditional-prefix fixes were informed by test output. The tuned run had one unsafe conditional confirmation among 58; its cause was corrected and regression tested. Both runs retain all reference labels in recall denominators. Prompt tuning is disclosed. The 90% precision and 80% recall targets remain aspirational.")
block(y, "Public workflow", "The Vercel frontend completed a live analysis in 5.74 seconds on revision 60555dd. Final Render revision ea5e2d4 passed a targeted conditional-scope AI check; a subsequent signed-out browser request hit a real rate limit and entered labelled manual review in 1.93 seconds. ChatGPT and Codex assisted with planning, coding, testing and documentation.")
PDF.showPage()

page(6, "ACCURACY REFINEMENT", "Improved extraction coverage")
y = block(637, "Original 30-case rerun (tuned)", evaluation_line("accuracy-tuned-groq"))
y = block(y, "New 12-case validation (Groq-first chain)", evaluation_line("accuracy-fresh-groq"))
y = block(y, "Same 12-case validation (Gemini)", evaluation_line("accuracy-fresh-gemini"))
y = block(y, "Final new eight-case validation", evaluation_line("accuracy-evidence-focus"))
y = block(y, "What changed", "More explicit atomicity instructions, exact-value suggestions verified independently, category correction, bounded verification retry, stronger GPT-OSS reasoning, focused evidence spans and a subjective suffix check. Prior test cases informed tuning. Final safety refinement passed regression tests.")
block(y, "Interpretation", "Strict recall exceeds 80% on both new sets using the chain; strict precision remains below 90%. Both thresholds are met by the separately disclosed span matcher on the 12-case run. Availability and category errors remain limitations. Gemini handled 50 of 52 successful model calls in the tuned rerun because Groq was rate-limited.")
PDF.showPage()

page(7, "CHANGES AND NEXT ROUND", "From review to agreement")
y = block(637, "Changes from Round 1", "The proposed wireframes became a public application. The design gained a second semantic pass, two interchangeable providers, explicit recovery paths, stronger coverage instructions and bounded failover. The scoring formulas and original no-storage scope were retained.")
y = block(y, "Limitations", "Semantic review requires human oversight, especially on nuanced wording and repeated quotes. Readiness and risk scores are heuristics. User trials are pending.")
y = block(y, "Round 3 roadmap", "Capture client answers with approval provenance. Compare source versions for scope changes. Link approved requirements to deliverables and measurable acceptance criteria.")
block(y, "User validation", "A short, consent-based comparison protocol for manual brief writing and BriefReady was prepared. Participants could not be recruited before the deadline; results remain pending.")
PDF.showPage()
PDF.save()
print(TARGET)
