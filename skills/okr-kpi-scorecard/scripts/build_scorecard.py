"""Build a source-linked Markdown scorecard for one review slide."""

from metrics import (command, display_guardrail, display_number, display_observation, display_progress,
                     display_source, evaluate_kpi, evaluate_kr, literal)


def review_note(record, result):
    reading = record.observed
    candidate_date = f" Supplied candidate date: {reading.date}." if reading and reading.date else ""
    return f"- `{record.id}`: {'; '.join(result.issues)}.{candidate_date}"


def render(card):
    lines = ["# OKR and KPI scorecard", "", f"As of {card.as_of}",
             f"Objective `{card.objective.id}`: {literal(card.objective.title)}",
             f"Objective period: {card.objective.start} to {card.objective.end} (inclusive)", "",
             "## Key results", "",
             "| Record | Direction | Baseline → target | Usable reading | Progress | Status |",
             "| --- | --- | --- | --- | --- | --- |"]
    evidence = []
    exceptions = []
    for record in card.key_results:
        result = evaluate_kr(record, card)
        reading = record.observed
        shown_reading = display_observation(reading) if not result.issues else "—"
        lines.append(f"| `{record.id}` {literal(record.metric)} | {record.direction} | "
                     f"{display_number(record.baseline)} → {display_number(record.target)} {literal(record.unit)} | "
                     f"{shown_reading} | {display_progress(result.progress)} | {result.status} |")
        evidence.append(f"- `{record.id}` baseline: {display_source(record.baseline_source)}. "
                        f"Target: {display_source(record.target_source)}. Reading: "
                        f"{display_source(reading.source if reading else None)}.")
        if result.issues:
            exceptions.append(review_note(record, result))
    if not card.key_results:
        lines.append("| — | — | — | — | — | No key results supplied |")
    lines.extend(["", "## KPIs", "", "| Record | Guardrail | Usable reading | Status |", "| --- | --- | --- | --- |"])
    for record in card.kpis:
        result = evaluate_kpi(record, card)
        reading = record.observed
        shown_reading = display_observation(reading) if not result.issues else "—"
        lines.append(f"| `{record.id}` {literal(record.metric)} | {display_guardrail(record.guardrail)} {literal(record.unit)} | "
                     f"{shown_reading} | {result.status} |")
        evidence.append(f"- `{record.id}` guardrail: {display_source(record.guardrail.source)}. Reading: "
                        f"{display_source(reading.source if reading else None)}.")
        if result.issues:
            exceptions.append(review_note(record, result))
    if not card.kpis:
        lines.append("| — | — | — | No KPIs supplied |")
    lines.extend(["", "## Sources", "", *(evidence or ["No source references supplied."]), "",
                  "## Review notes", "", *(exceptions or ["No evidence gaps flagged."]), "",
                  "Progress shows observed movement toward the target, rounded to one decimal place. "
                  "KPI status compares the usable reading with its inclusive guardrail."])
    return "\n".join(lines)


if __name__ == "__main__":
    command(__doc__, render)
