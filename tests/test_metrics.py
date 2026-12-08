import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
AUDIT = REPO / "skills/okr-kpi-audit/scripts/audit_metrics.py"
CARD = REPO / "skills/okr-kpi-scorecard/scripts/build_scorecard.py"


class MetricsTest(unittest.TestCase):
    def run_cli(self, script, path):
        return subprocess.run([sys.executable, "-B", str(script), str(path)],
                              cwd=REPO, capture_output=True, check=False)

    def report(self, payload, script=CARD):
        with tempfile.TemporaryDirectory() as working:
            source = Path(working) / "input.json"
            source.write_text(json.dumps(payload), encoding="utf-8")
            result = self.run_cli(script, source)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return result.stdout.decode()

    def invalid(self, payload, message):
        with tempfile.TemporaryDirectory() as working:
            source = Path(working) / "input.json"
            source.write_text(payload if isinstance(payload, str) else json.dumps(payload), encoding="utf-8")
            for script in (AUDIT, CARD):
                with self.subTest(script=script.name):
                    result = self.run_cli(script, source)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(message, result.stderr.decode())
                    self.assertNotIn("Traceback", result.stderr.decode())

    def fixture(self):
        return json.loads((REPO / "examples/service-desk.json").read_text(encoding="utf-8"))

    def test_examples_are_exact_and_raw_answers_match(self):
        for script, suffix, skill in ((AUDIT, "audit", "okr-kpi-audit"), (CARD, "scorecard", "okr-kpi-scorecard")):
            for fixture in ("service-desk", "pickup-counter"):
                with self.subTest(script=script.name, fixture=fixture):
                    expected = REPO / "examples" / f"{fixture}-{suffix}.md"
                    result = self.run_cli(script, REPO / "examples" / f"{fixture}.json")
                    self.assertEqual(result.returncode, 0, result.stderr.decode())
                    self.assertEqual(result.stdout, expected.read_bytes())
                    if fixture == "service-desk":
                        proof = REPO / "examples" / f"real-run-{skill}.md"
                        self.assertIn(proof.read_bytes(), (result.stdout, result.stdout[:-1]))

    def test_portable_helpers_are_identical(self):
        self.assertEqual(AUDIT.with_name("metrics.py").read_bytes(), CARD.with_name("metrics.py").read_bytes())

    def test_decreasing_result_can_regress(self):
        payload = self.fixture()
        payload["key_results"][0]["observed"]["value"] = 13
        self.assertIn("-25.0% | Regressed from baseline", self.report(payload))

    def test_rounding_does_not_change_exact_status(self):
        payload = self.fixture()
        result = payload["key_results"][0]
        result.update(direction="increase", baseline=0, target=2000)
        result["observed"]["value"] = 1999
        self.assertIn("100.0% | Target pending", self.report(payload))

    def test_target_direction_and_equality_are_gaps(self):
        for target, reason in ((12, "Baseline and target are equal"), (13, "Target contradicts the declared direction")):
            payload = self.fixture()
            payload["key_results"][0]["target"] = target
            self.assertIn(reason, self.report(payload))
            self.assertIn(reason, self.report(payload, AUDIT))

    def test_out_of_period_and_future_are_distinct(self):
        payload = self.fixture()
        result = payload["key_results"][0]
        result["observed"]["date"] = "2026-12-10"
        result["max_age_days"] = 365
        payload["objective"]["end"] = "2026-12-09"
        report = self.report(payload)
        self.assertIn("Reading is after the as-of date; Reading is outside the objective period.", report)
        self.assertIn("Supplied candidate date: 2026-12-10.", report)
        self.assertNotIn("9 on 2026-12-10", report)
        self.assertIn("9 on 2026-12-10", self.report(payload, AUDIT))

    def test_key_result_window_and_age_inclusive(self):
        payload = self.fixture()
        payload["key_results"][0]["observed"]["date"] = "2026-12-02"
        payload["objective"]["start"] = "2026-12-02"
        self.assertIn("75.0% | Target pending", self.report(payload))

    def test_incomplete_measurement_hides_usable_percent(self):
        payload = self.fixture()
        payload["key_results"][0]["target_source"] = None
        payload["key_results"][0]["observed"]["date"] = None
        report = self.report(payload)
        self.assertIn("Target source missing; Reading date missing", report)
        self.assertNotIn("75.0%", report)

    def test_guardrails_are_inclusive_without_an_implicit_other_bound(self):
        payload = self.fixture()
        payload["kpis"][0]["observed"]["value"] = 5
        self.assertIn("5 on 2026-12-08 | Within guardrail", self.report(payload))
        payload["kpis"][0]["guardrail"].update(min=5, max=None)
        payload["kpis"][0]["observed"]["value"] = 500
        self.assertIn("500 on 2026-12-08 | Within guardrail", self.report(payload))
        payload["kpis"][0]["observed"]["value"] = 4
        self.assertIn("4 on 2026-12-08 | Below guardrail", self.report(payload))

    def test_bad_guardrails_are_gaps(self):
        for low, high, reason in ((None, None, "Guardrail bounds missing"), (6, 5, "Guardrail minimum exceeds maximum")):
            payload = self.fixture()
            payload["kpis"][0]["guardrail"].update(min=low, max=high)
            self.assertIn(reason, self.report(payload))

    def test_source_has_literal_markdown_escaping(self):
        payload = self.fixture()
        payload["kpis"][0]["observed"]["source"] = "Sheet | <Draft> **untrusted**"
        expected = r"Sheet \| &lt;Draft&gt; \*\*untrusted\*\*"
        self.assertIn(expected, self.report(payload))
        self.assertIn(expected, self.report(payload, AUDIT))

    def test_invalid_date_is_rejected(self):
        payload = self.fixture()
        payload["as_of"] = "2026-02-29"
        self.invalid(payload, "as_of must be a valid")

    def test_duplicate_ids_are_rejected(self):
        payload = self.fixture()
        payload["kpis"][0]["id"] = payload["key_results"][0]["id"]
        self.invalid(payload, "IDs must be unique")

    def test_boolean_and_nonfinite_values_are_rejected(self):
        payload = self.fixture()
        payload["kpis"][0]["observed"]["value"] = True
        self.invalid(payload, "finite JSON number")
        payload["kpis"][0]["observed"]["value"] = float("nan")
        self.invalid(payload, "nonfinite JSON number")

    def test_duplicate_json_keys_are_rejected(self):
        self.invalid('{"as_of": "2026-12-09", "as_of": "2026-12-08"}', "duplicate JSON key")


if __name__ == "__main__":
    unittest.main()
