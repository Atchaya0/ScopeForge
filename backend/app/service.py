import asyncio
import re
from .decisions import compose, decide, score
from .candidate_hints import augment_candidates
from .evidence import EXTRACT, VERIFY, manual_flags, qualify, verify
from .providers import Provider, ProviderError
from .schemas import Analysis, Extraction, Verification


async def review_candidates(source, candidates, provider):
    payload = {
        "source": source,
        "required_ids": [item.id for item in candidates],
        "candidates": [item.model_dump(exclude={"reason", "proposed_status"}) for item in candidates],
    }
    for attempt in range(2):
        review = await provider.structured(VERIFY, payload, Verification)
        if len(review.verdicts) == len(candidates) and {v.id for v in review.verdicts} == set(payload["required_ids"]):
            return review
        # Model-generated IDs occasionally drift. Request the exact required list once
        # more, within the existing stage timeout. Never confirm unreviewed candidates.
        payload["feedback"] = "Previous response had missing, duplicate or changed IDs. Copy every required_id exactly."
    raise ProviderError("The verification response did not cover every candidate.")


async def analyse(source: str, provider: Provider | None) -> Analysis:
    mode = "manual"
    project_type = "Software project"
    warnings = []
    confirmed, unclear, exclusions = [], [], []
    if provider:
        try:
            extraction = await asyncio.wait_for(
                provider.structured(EXTRACT, {"source": source}, Extraction), timeout=27
            )
            candidates = qualify(source, extraction.candidates)
            if len(candidates) != len(extraction.candidates):
                warnings.append("Some candidates were discarded because their evidence could not be uniquely verified.")
            candidates = augment_candidates(source, candidates)
            if candidates:
                review = await asyncio.wait_for(review_candidates(source, candidates, provider), timeout=27)
                confirmed, unclear, exclusions = verify(source, candidates, review)
            project_type = extraction.project_type if confirmed or unclear or exclusions else project_type
            mode = "ai"
        except ProviderError as error:
            warnings.append(str(error) + " Manual review is active.")
        except asyncio.TimeoutError:
            warnings.append("AI analysis timed out. You can retry or continue with manual review.")
    else:
        warnings.append("No AI provider is configured. Manual review is active.")
    if mode == "manual":
        unclear = manual_flags(source)
        for pattern, kind in [(r"\be.commerce\b", "E-commerce website"), (r"\b(?:Android|iOS|mobile app)\b", "Mobile application"),
                              (r"\b(?:API|backend)\b", "API/backend"), (r"\b(?:website|landing page)\b", "Business website")]:
            if re.search(pattern, source, re.I):
                project_type = kind
                break
    fields, questions = decide(project_type, confirmed, unclear, exclusions)
    blockers = [field for field in fields if field.critical]
    return Analysis(
        project_type=project_type, confirmed=confirmed, unclear=unclear,
        missing=[field for field in fields if field.state == "missing"], exclusions=exclusions,
        deliverables=[item for item in confirmed if item.deliverable], readiness=score(fields),
        breakdown=fields, status="Needs clarification" if blockers else "Ready for review",
        critical_blockers=blockers, questions=questions,
        brief=compose(source, project_type, confirmed, exclusions, fields, questions),
        mode=mode, warnings=warnings
    )
