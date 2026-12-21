from dataclasses import dataclass
from .schemas import Decision, Question, Requirement, Section


@dataclass(frozen=True)
class Rule:
    label: str
    weight: int
    critical: bool
    impacts: tuple[int, int, int, int]
    question: str


RULES = {
    "scope": Rule("Project scope", 3, True, (2, 2, 2, 2), "What should be included in the first release?"),
    "functionality": Rule("Core functionality", 3, True, (2, 2, 2, 1), "What actions must users be able to complete in the first release?"),
    "deadline": Rule("Delivery timeline", 2, True, (1, 2, 2, 2), "What is the target delivery date, and is it fixed?"),
    "ownership": Rule("Ownership", 1, False, (1, 1, 1, 2), "Who supplies the materials and approves the finished work?"),
    "acceptance": Rule("Acceptance criteria", 1, False, (2, 1, 1, 0), "What should we demonstrate for you to accept the work?"),
    "budget": Rule("Budget", 1, False, (1, 2, 1, 0), "What budget range should the first release fit within?"),
    "audience": Rule("Target users", 1, False, (2, 1, 0, 0), "Who will use the first release, and what are their main needs?"),
    "payment": Rule("Payment methods and provider", 2, True, (2, 2, 1, 2), "Which payment methods and provider should checkout support?"),
    "hosting": Rule("Hosting responsibility", 1, False, (1, 1, 1, 2), "Who will provide and maintain the hosting environment?"),
    "platform": Rule("Supported platforms", 2, True, (2, 2, 1, 1), "Which devices or operating systems must the first release support?"),
    "data": Rule("Data sources", 1, False, (2, 1, 1, 2), "What data should the application use, and who will provide access?"),
    "design": Rule("Design direction", 1, False, (1, 1, 1, 0), "Which examples show the look and feel you want?"),
    "quality": Rule("Quality constraints", 1, False, (1, 2, 1, 1), "How should we measure whether the stated quality expectations are met?"),
    "technology": Rule("Technology constraints", 1, False, (1, 2, 1, 2), "Which technology choices are mandatory for this release?"),
    "integration": Rule("External integrations", 1, False, (2, 1, 1, 2), "Which external systems must connect, and who can provide access?"),
}

BASE = {"scope", "functionality", "deadline", "ownership", "acceptance"}
TYPE_FIELDS = {
    "E-commerce website": {"budget", "audience", "hosting"},
    "Business website": {"budget", "audience", "hosting"},
    "Web application": {"budget", "audience", "hosting"},
    "Mobile application": {"budget", "audience", "platform"},
    "Internal tool": {"audience", "data"},
    "AI application": {"data", "audience"},
    "API/backend": {"hosting", "integration"},
}


def score(fields: list[Decision]) -> int:
    total = sum(field.weight for field in fields)
    return round(100 * sum(field.points for field in fields) / total) if total else 0


def decide(project_type: str, confirmed: list[Requirement], unclear: list[Requirement],
           exclusions: list[Requirement]):
    categories = {item.category for item in confirmed + unclear + exclusions}
    applicable = BASE | TYPE_FIELDS.get(project_type, set()) | categories
    if project_type == "E-commerce website":
        if any(word in item.claim.casefold() for item in confirmed + unclear
               for word in ("payment", "checkout")):
            applicable.add("payment")

    fields, questions = [], []
    for key, rule in RULES.items():
        if key not in applicable:
            continue
        open_items = [item for item in unclear if item.category == key]
        settled = [item for item in confirmed if item.category == key]
        if key == "payment":
            settled.extend(item for item in exclusions if item.category == key)
        state = "unclear" if open_items else "resolved" if settled else "missing"
        reason = {"unclear": "Source wording leaves this decision open.",
                  "missing": "No verified decision appears in the source.",
                  "resolved": "Supported by verified source evidence."}[state]
        fields.append(Decision(
            id=key, label=rule.label, state=state, reason=reason, weight=rule.weight,
            points=rule.weight if state == "resolved" else 0,
            critical=rule.critical and state != "resolved",
            requirement_ids=[item.id for item in open_items + settled]
        ))
        if state != "resolved":
            scope, cost, time, dependency = rule.impacts
            priority = 3 * scope + 2 * cost + 2 * time + dependency
            level = "High" if priority >= 12 else "Medium" if priority >= 8 else "Low"
            question = rule.question
            if key == "functionality" and open_items:
                snippets = "; ".join(dict.fromkeys(item.quote[:100] for item in open_items[:3]))
                question = f"Which of these should be included in the first release: {snippets.rstrip('.?!')}?"
            for item in open_items:
                item.impact = level
                item.question = question
            questions.append(Question(
                decision_id=key, text=question, priority=priority, level=level,
                impacts=list(rule.impacts), critical=rule.critical,
                reason=f"{rule.label} is {state}. Ratings reflect scope, cost, time and dependencies."
            ))
    questions.sort(key=lambda q: (not q.critical, -q.priority, q.decision_id))
    return fields, questions


def compose(source: str, project_type: str, confirmed: list[Requirement],
            exclusions: list[Requirement], fields: list[Decision], questions: list[Question]):
    pending = "To be confirmed."
    scopes = [item.claim for item in confirmed if item.category == "scope"]
    sections = [
        Section(title="Project title", text=scopes[0] if scopes else pending),
        Section(title="Project overview", text=project_type if scopes else pending),
    ]
    applicable = {field.id for field in fields}
    for title, keys in [
        ("Confirmed objectives and scope", {"scope"}),
        ("Functional requirements", {"functionality", "payment"}),
        ("Non-functional requirements", {"quality", "design"}),
        ("Target users", {"audience"}), ("Technology constraints", {"technology", "platform"}),
        ("Timeline", {"deadline"}), ("Budget", {"budget"}), ("Ownership", {"ownership", "hosting"}),
        ("Acceptance criteria", {"acceptance"}), ("Data and integrations", {"data", "integration"})
    ]:
        if keys & applicable:
            lines = [f"- {item.claim}" for item in confirmed if item.category in keys]
            if not lines or any(field.id in keys and field.state != "resolved" for field in fields):
                lines.append(pending)
            sections.append(Section(title=title, text="\n".join(lines)))
    sections.extend([
        Section(title="Confirmed exclusions", text="\n".join(f"- {item.claim}" for item in exclusions) or "None verified."),
        Section(title="Deliverables", text="\n".join(f"- {item.claim}" for item in confirmed if item.deliverable) or pending),
        Section(title="Unresolved decisions", text="\n".join(f"- {f.label} — {pending}" for f in fields if f.state != "resolved") or "None identified."),
        Section(title="Client clarification questions", text="\n".join(f"{i}. {q.text}" for i, q in enumerate(questions, 1)) or "None identified."),
        Section(title="Original client request", text=source),
    ])
    return sections
