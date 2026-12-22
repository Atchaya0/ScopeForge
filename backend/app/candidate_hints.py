"""Lexical suggestions for explicit decision values missed by extraction.

Suggestions have exact source spans and pass through the same semantic review
as model candidates. They are never treated as confirmed on their own.
"""
import re

from .evidence import CORRECTION, INJECTION, clause
from .schemas import Candidate


PATTERNS = (
    ("platform", re.compile(r"\b(?:iOS|Android|Windows|macOS|Linux|ChromeOS|iPadOS)\b", re.I)),
    ("technology", re.compile(r"\b(?:React|Angular|Vue|Svelte|Python|TypeScript|JavaScript|"
                              r"PostgreSQL|SQLite|MySQL|MongoDB|Django|FastAPI|Flutter|"
                              r"Ruby on Rails|Kotlin|Swift|Rust|Java|JSON|XML)\b", re.I)),
    ("budget", re.compile(r"(?:[$€£₹]\s*\d[\d,.]*(?:\s*(?:k|million|lakh|crore))?"
                          r"|\b\d[\d,.]*\s*(?:USD|EUR|GBP|INR|rupees|dollars)\b)", re.I)),
    ("deadline", re.compile(
        r"\b(?:\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)"
        r"\s+\d{4}|(?:January|February|March|April|May|June|July|August|September|October|November|December)"
        r"\s+\d{1,2},?\s+\d{4}|\d{4}-\d{2}-\d{2})\b", re.I)),
)


def augment_candidates(source: str, candidates: list[Candidate]) -> list[Candidate]:
    suggestions = list(candidates)
    ids = {item.id for item in candidates}
    for category, pattern in PATTERNS:
        for match in pattern.finditer(source):
            if len(suggestions) >= 35:
                return suggestions
            start, end = match.span()
            quote = match.group()
            context = clause(source, start, end)
            if INJECTION.search(context) or source.count(quote) != 1:
                continue
            if category == "technology" and CORRECTION.search(source):
                continue
            if any(item.category == category and item.start < end and start < item.end
                   for item in suggestions):
                continue
            if category == "budget" and not re.search(
                r"\b(?:budget|spend|cost|afford|funding|cap|maximum)\b", context, re.I
            ):
                continue
            if category == "deadline" and not re.search(
                r"\b(?:by|deadline|delivery|deliver|launch|complete|finish|go live)\b", context, re.I
            ):
                continue
            # A range, exclusion, optional condition or alternative requires semantic
            # interpretation of the full clause. Avoid adding a misleading value.
            if re.search(r"\b(?:between|no|without|not|if|maybe|unless|instead|or|optional)\b", context, re.I):
                continue
            candidate_id = f"hint-{category}-{start}"
            if candidate_id in ids:
                continue
            ids.add(candidate_id)
            suggestions.append(Candidate(
                id=candidate_id, category=category, claim=quote, quote=quote,
                start=start, end=end, polarity="positive", condition="",
                proposed_status="confirmed", reason="Explicit value suggested for semantic review."
            ))
    return suggestions
