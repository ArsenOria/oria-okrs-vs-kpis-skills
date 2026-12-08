"""Parse and evaluate the supplied OKR and KPI scorecard."""

import argparse
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from fractions import Fraction
import html
import json
from pathlib import Path
import re
from typing import Optional, Tuple


MARKDOWN = re.compile(r"([\\`*_{}\[\]()!#+.\-|~])")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
MISSING = "Unavailable"


@dataclass(frozen=True)
class Objective:
    id: str
    title: str
    start: date
    end: date


@dataclass(frozen=True)
class Observation:
    value: Optional[Decimal]
    date: Optional[date]
    source: Optional[str]


@dataclass(frozen=True)
class KeyResult:
    id: str
    metric: str
    unit: str
    direction: str
    baseline: Optional[Decimal]
    target: Optional[Decimal]
    baseline_source: Optional[str]
    target_source: Optional[str]
    max_age_days: int
    observed: Optional[Observation]


@dataclass(frozen=True)
class Guardrail:
    min: Optional[Decimal]
    max: Optional[Decimal]
    source: Optional[str]


@dataclass(frozen=True)
class KPI:
    id: str
    metric: str
    unit: str
    guardrail: Guardrail
    max_age_days: int
    observed: Optional[Observation]


@dataclass(frozen=True)
class Scorecard:
    as_of: date
    objective: Objective
    key_results: Tuple[KeyResult, ...]
    kpis: Tuple[KPI, ...]


@dataclass(frozen=True)
class Result:
    status: str
    issues: Tuple[str, ...]
    progress: Optional[Fraction] = None


def literal(value):
    """Render a supplied label without activating HTML or Markdown syntax."""
    return MARKDOWN.sub(r"\\\1", html.escape(value, quote=False))


def object_fields(value, label, fields):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError(f"{label} must have these fields: {', '.join(fields)}")
    return value


def line(value, label, nullable=False):
    if value is None and nullable:
        return None
    if isinstance(value, str) and value.isprintable() and value.strip():
        return value.strip()
    raise ValueError(f"{label} must be a nonempty, printable, single-line string")


def identifier(value, label):
    if isinstance(value, str) and IDENTIFIER.fullmatch(value):
        return value
    raise ValueError(f"{label} must be an identifier of 1–48 ASCII letters, digits, hyphens or underscores")


def day(value, label, nullable=False):
    if value is None and nullable:
        return None
    if isinstance(value, str) and DATE.fullmatch(value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise ValueError(f"{label} must be a valid YYYY-MM-DD date")


def number(value, label):
    if value is None:
        return None
    if type(value) is int:
        value = Decimal(value)
    if not isinstance(value, Decimal) or not value.is_finite():
        raise ValueError(f"{label} must be a finite JSON number or null")
    _, digits, exponent = value.as_tuple()
    if len(digits) > 100 or not -100 <= exponent <= 100:
        raise ValueError(f"{label} exceeds the supported 100 decimal digits or exponent range −100 to 100")
    return value


def age_days(value, label):
    if type(value) is int and value >= 0:
        return value
    raise ValueError(f"{label} must be a nonnegative integer")


def read_observation(value, label):
    if value is None:
        return None
    row = object_fields(value, label, ("value", "date", "source"))
    return Observation(number(row["value"], f"{label} value"), day(row["date"], f"{label} date", nullable=True),
                       line(row["source"], f"{label} source", nullable=True))


def read_kr(value, label):
    fields = ("id", "metric", "unit", "direction", "baseline", "target", "baseline_source",
              "target_source", "max_age_days", "observed")
    row = object_fields(value, label, fields)
    if row["direction"] not in ("increase", "decrease"):
        raise ValueError(f"{label} direction must be increase or decrease")
    return KeyResult(
        identifier(row["id"], f"{label} id"), line(row["metric"], f"{label} metric"),
        line(row["unit"], f"{label} unit"), row["direction"],
        number(row["baseline"], f"{label} baseline"), number(row["target"], f"{label} target"),
        line(row["baseline_source"], f"{label} baseline_source", nullable=True),
        line(row["target_source"], f"{label} target_source", nullable=True),
        age_days(row["max_age_days"], f"{label} max_age_days"), read_observation(row["observed"], f"{label} observed"),
    )


def read_kpi(value, label):
    row = object_fields(value, label, ("id", "metric", "unit", "guardrail", "max_age_days", "observed"))
    guard = object_fields(row["guardrail"], f"{label} guardrail", ("min", "max", "source"))
    return KPI(
        identifier(row["id"], f"{label} id"), line(row["metric"], f"{label} metric"),
        line(row["unit"], f"{label} unit"),
        Guardrail(number(guard["min"], f"{label} guardrail min"), number(guard["max"], f"{label} guardrail max"),
                  line(guard["source"], f"{label} guardrail source", nullable=True)),
        age_days(row["max_age_days"], f"{label} max_age_days"), read_observation(row["observed"], f"{label} observed"),
    )


def read_objective(value):
    row = object_fields(value, "objective", ("id", "title", "start", "end"))
    start = day(row["start"], "objective start")
    end = day(row["end"], "objective end")
    if end < start:
        raise ValueError("objective end must be on or after its start")
    return Objective(identifier(row["id"], "objective id"), line(row["title"], "objective title"), start, end)


def rows(value, label, reader):
    if not isinstance(value, list):
        raise ValueError(f"{label} must be an array")
    return tuple(reader(item, f"{label} row {index}") for index, item in enumerate(value, 1))


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("input contains a duplicate JSON key")
        result[key] = value
    return result


def nonstandard_constant(_):
    raise ValueError("input contains a nonfinite JSON number")


def read_json(path):
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raise ValueError("input must be a readable UTF-8 file") from None
    try:
        return json.loads(raw, object_pairs_hook=unique_fields, parse_float=Decimal, parse_constant=nonstandard_constant)
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid JSON at line {error.lineno}, column {error.colno}") from None
    except RecursionError:
        raise ValueError("input JSON is nested too deeply") from None
    except ArithmeticError:
        raise ValueError("input contains a number with unsupported precision") from None


def load(path):
    row = object_fields(read_json(path), "scorecard", ("as_of", "objective", "key_results", "kpis"))
    objective = read_objective(row["objective"])
    key_results = rows(row["key_results"], "key_results", read_kr)
    kpis = rows(row["kpis"], "kpis", read_kpi)
    ids = [record.id for record in (*key_results, *kpis)]
    if len(ids) != len(set(ids)) or objective.id in ids:
        raise ValueError("objective and metric IDs must be unique across the scorecard")
    return Scorecard(day(row["as_of"], "as_of"), objective, key_results, kpis)


def observation_issues(observed, as_of, max_age_days, objective=None):
    if observed is None:
        return ["Reading missing"]
    issues = []
    if observed.value is None:
        issues.append("Reading value missing")
    if observed.source is None:
        issues.append("Reading source missing")
    if observed.date is None:
        issues.append("Reading date missing")
        return issues
    if observed.date > as_of:
        issues.append("Reading is after the as-of date")
    elif (as_of - observed.date).days > max_age_days:
        issues.append(f"Reading is stale (older than {max_age_days} days)")
    if objective and not objective.start <= observed.date <= objective.end:
        issues.append("Reading is outside the objective period")
    return issues


def evaluate_kr(record, card):
    issues = []
    for field in ("baseline", "target", "baseline_source", "target_source"):
        if getattr(record, field) is None:
            issues.append(field.replace("_", " ").capitalize() + " missing")
    if record.baseline is not None and record.target is not None:
        if record.baseline == record.target:
            issues.append("Baseline and target are equal")
        elif (record.target > record.baseline) != (record.direction == "increase"):
            issues.append("Target contradicts the declared direction")
    issues.extend(observation_issues(record.observed, card.as_of, record.max_age_days, card.objective))
    if issues:
        return Result(MISSING, tuple(issues))
    baseline, target, reading = map(Fraction, (record.baseline, record.target, record.observed.value))
    progress = (reading - baseline) * 100 / (target - baseline)
    if progress >= 100:
        status = "Target reached"
    elif progress < 0:
        status = "Regressed from baseline"
    else:
        status = "Target pending"
    return Result(status, (), progress)


def evaluate_kpi(record, card):
    guard = record.guardrail
    issues = []
    if guard.min is None and guard.max is None:
        issues.append("Guardrail bounds missing")
    elif guard.min is not None and guard.max is not None and guard.min > guard.max:
        issues.append("Guardrail minimum exceeds maximum")
    if guard.source is None:
        issues.append("Guardrail source missing")
    issues.extend(observation_issues(record.observed, card.as_of, record.max_age_days))
    if issues:
        return Result(MISSING, tuple(issues))
    value = record.observed.value
    if guard.min is not None and value < guard.min:
        status = "Below guardrail"
    elif guard.max is not None and value > guard.max:
        status = "Above guardrail"
    else:
        status = "Within guardrail"
    return Result(status, ())


def display_number(value):
    if value is None:
        return "—"
    text = format(value, "f")
    if value == 0:
        return "0"
    return text.rstrip("0").rstrip(".") if "." in text else text


def display_progress(value):
    if value is None:
        return "—"
    tenths = abs(value * 10)
    rounded = (2 * tenths.numerator + tenths.denominator) // (2 * tenths.denominator)
    whole, digit = divmod(rounded, 10)
    sign = "-" if value < 0 and rounded else ""
    return f"{sign}{whole}.{digit}%"


def display_guardrail(guard):
    if guard.min is not None and guard.max is not None:
        return f"{display_number(guard.min)} to {display_number(guard.max)}"
    if guard.min is not None:
        return f"≥ {display_number(guard.min)}"
    if guard.max is not None:
        return f"≤ {display_number(guard.max)}"
    return "—"


def display_source(source):
    return literal(source) if source is not None else "—"


def display_observation(reading):
    if reading is None:
        return "—"
    value = display_number(reading.value)
    timing = reading.date.isoformat() if reading.date is not None else "date missing"
    return f"{value} on {timing}"


def command(description, render):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input", help="Path to the supplied OKR and KPI JSON")
    args = parser.parse_args()
    try:
        card = load(args.input)
    except ValueError as error:
        parser.exit(2, f"Error: {error}\n")
    print(render(card))
