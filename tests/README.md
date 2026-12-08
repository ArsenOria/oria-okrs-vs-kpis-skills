# Verification

From the repository root, use Python 3.9 or newer.

```sh
python3 -B -m unittest discover -s tests
python3 -B .github/scripts/validate_repo.py
```

The suite compares both CLI scripts to the two synthetic examples and exercises direction, rounding, reading freshness, source locators, guardrail boundaries and malformed input. The repository validator also runs four exact-output cases under the two `evals/cases` directories.

For the installed-skills check, use a fresh working folder with `service-desk.json` from the [examples folder](../examples/README.md). Open Claude Code with the marketplace installed or with this repo passed to `--plugin-dir`.

| Skill | Prompt | Expected CLI output | Live Claude run |
| --- | --- | --- | --- |
| OKR and KPI evidence audit | [Prompt](okr-kpi-audit/prompt.md) | [Expected](okr-kpi-audit/expected.md) | [Run record](okr-kpi-audit/runs.md) |
| OKR and KPI scorecard | [Prompt](okr-kpi-scorecard/prompt.md) | [Expected](okr-kpi-scorecard/expected.md) | [Run record](okr-kpi-scorecard/runs.md) |
