# Oria OKRs vs KPIs Claude Skills

The two skills under `skills/` read local JSON and print Markdown. Each has its own standard-library Python scripts and references. Keep both copies of `metrics.py` identical so each skill can be installed on its own.

Preserve supplied source locators, dates and evidence gaps. Keep comparisons exact and round only the displayed progress. Use synthetic data for checks, examples, and issues.

Edit `.github/readme-layout.json` for README changes and `.github/community.json` for community metadata. Keep hosted Oria product claims tied to its official documentation and check the preview scene against the synthetic CLI outputs.

Run the suite from the repository root.

```sh
python3 -B -m unittest discover -s tests
python3 -B .github/scripts/validate_repo.py
```

See the [verification guide](tests/README.md) for exact-output cases and live skill receipts.
