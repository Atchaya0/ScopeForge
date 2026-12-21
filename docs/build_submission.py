"""Generate the release PDF from repo root using reportlab."""
from pathlib import Path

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
    text(f"0{number} / 04", 39, 8, MUTED, True, 65, 518)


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

page(3, "IMPLEMENTATION", "From evidence to decisions")
y = block(631, "Architecture", "React, TypeScript, Vite and Tailwind &rarr; FastAPI and Pydantic &rarr; Gemini or Groq extraction &rarr; unique source spans &rarr; semantic verification &rarr; Python decision rules and brief composer.")
y = block(y, "Evidence Lock", "The backend rejects missing and ambiguous source spans. A separate verification call checks the candidate meaning, category, polarity and conditions. Deterministic gates then control classification and confirmed deliverables.")
y = block(y, "Explainable readiness", "Readiness is 100 times resolved applicable weight divided by total applicable weight. A critical open decision changes the status to Needs clarification. Irrelevant fields are excluded by the applicability rules.")
y = block(y, "Risk-ranked questions", "Priority is 3 x scope impact + 2 x cost impact + 2 x time impact + dependency impact. Impacts range from 0 to 2. Critical questions come first. Users can reorder and copy the results.")
y = block(y, "Completed product workflow", "Consent, input validation, ambiguity review, exclusions, decision breakdown, source highlighting, checklist progress, editable sections, restore, copy, retry and reset are implemented.")
block(y, "Privacy", "API keys stay on the server. The application keeps source and drafts in memory. An external AI provider receives source text only after consent, subject to its handling policy.")
PDF.showPage()

page(4, "VERIFICATION AND NEXT ROUND", "Release evidence")
y = block(637, "Local verification", "39 Python tests passed. 8 Playwright tests passed across desktop Chromium and a mobile viewport. The Vite production build succeeded. Browser coverage used manual fallback and an isolated mocked provider. npm audit and pip-audit reported no known vulnerabilities.")
y = block(y, "Model evaluation", "Groq GPT-OSS 120B completed 30/30 cases in v3. Strict precision was 66.7%, recall 51.2%, F1 57.9% and exact quote validity 66/66. Median latency was 2.822 seconds. The subsequent v4 run completed 12/30 in AI mode. Prompts and rules were tuned on this dataset. V3 missed precision and recall targets. Review flagged disputed XML and vague accessibility as unsafe confirmations.")
y = block(y, "Changes from Round 1", "The proposed wireframes became a local application. The design gained a second semantic pass, two interchangeable providers, and an explicit recovery path. The scoring formulas and original no-storage scope were retained.")
y = block(y, "Limitations", "Semantic review requires human oversight, especially on nuanced wording and repeated quotes. Readiness and risk scores are heuristics. User trials are pending.")
y = block(y, "Round 3 roadmap", "Capture client answers with approval provenance. Compare source versions for scope changes. Link approved requirements to deliverables and measurable acceptance criteria.")
block(y, "Live test and disclosure", "The signed-out production test returned two deliverables, one exclusion and one optional item. See page 1 for links. ChatGPT and Codex assisted with planning, coding, testing and documentation.")
PDF.showPage()
PDF.save()
print(TARGET)
