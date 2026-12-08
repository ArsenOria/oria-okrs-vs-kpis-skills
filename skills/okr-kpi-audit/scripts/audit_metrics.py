"""Audit the usability of the declared key results and KPIs."""

from metrics import command, display_observation, display_source, evaluate_kpi, evaluate_kr, literal


def render(card):
    key_results = [(record, evaluate_kr(record, card)) for record in card.key_results]
    kpis = [(record, evaluate_kpi(record, card)) for record in card.kpis]
    usable = sum(not result.issues for _, result in [*key_results, *kpis])
    total = len(key_results) + len(kpis)
    lines = ["# OKR and KPI evidence audit", "", f"As of {card.as_of}",
             f"Objective `{card.objective.id}`: {literal(card.objective.title)}",
             f"Objective period: {card.objective.start} to {card.objective.end} (inclusive)", "",
             f"**{usable} usable · {total - usable} unavailable**", ""]
    for title, items in (("Key results", key_results), ("KPIs", kpis)):
        lines.extend([f"## {title}", ""])
        if not items:
            lines.extend(["No records supplied.", ""])
            continue
        lines.extend(["| Record | Unit | Evidence status | Supplied observation | Reading source | Findings |",
                      "| --- | --- | --- | --- | --- | --- |"])
        for record, result in items:
            observed = record.observed
            status = "Unavailable" if result.issues else "Usable"
            findings = "; ".join(result.issues) if result.issues else "—"
            lines.append(f"| `{record.id}` {literal(record.metric)} | {literal(record.unit)} | {status} | "
                         f"{display_observation(observed)} | {display_source(observed.source if observed else None)} | {findings} |")
        lines.append("")
    lines.append("Rows record only supplied measurements. Review the source records before sharing.")
    return "\n".join(lines)


if __name__ == "__main__":
    command(__doc__, render)
