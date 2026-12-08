<p align="center">
  <a href="https://www.oria.one/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Oria" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Oria - OKRs vs KPIs Claude Skills</h1>

<p align="center">Check OKR progress, monitor KPI guardrails, and build a source-linked scorecard with two open-source Claude skills from <a href="https://www.oria.one/">Oria</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-oria-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.oria.one/"><img alt="Oria" src="https://img.shields.io/badge/Oria-1e54cc"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="A fictional service desk scorecard shows 75% progress on first response and a reopen rate above its limit. A missing source and a stale reading leave two measurements unavailable. The Oria slide is illustrative."></p>

| Capability | Without <a href="https://www.oria.one/">Oria</a> | With <a href="https://www.oria.one/">Oria</a> |
| --- | :---: | :---: |
| Audit supplied key-result and KPI readings for evidence gaps | ✅ | ✅ |
| Build a Markdown scorecard with source locators | ✅ | ✅ |
| Preview a designed deck through the Oria connector for Claude or ChatGPT | ❌ | ✅ |
| Export an editable PowerPoint file through the Oria connector | ❌ | ✅ |
| Redesign one slide at a time with the Oria desktop PowerPoint add-in | ❌ | ✅ |

Use the local skills to check the readings and assemble a Markdown scorecard. Give the reviewed scorecard to Oria to design and export a slide. [Connect Oria](https://www.oria.one/resources/install-oria-in-claude-and-chatgpt)

**Without the skill.** Record the objective and measurement period, Key Result baselines and targets, and ongoing KPI guardrails. Check the date, source and freshness of each reading before calculating progress or reporting status.

**Subscription.** The local scripts are free under MIT. Oria Starter is $19 a month with 60 tokens, Professional is $59 with 200 tokens, and Team is $399 with 1,200 shared tokens for up to 50 accounts. Prices exclude VAT. The 7-day Starter and Professional trial requires a payment method. [Billing and usage](https://www.oria.one/docs/billing/overview)

**Connected source.** The Claude skills read local JSON and print Markdown. Install the Oria connector or PowerPoint add-in separately to design a slide from the reviewed content.

## Overview

Objectives and Key Results (OKRs) pair a goal with measurable outcomes. In this toolkit, record a Key Result with an objective period, baseline and target. Record an ongoing key performance indicator (KPI) with a guardrail for a current reading. One measure can serve both roles. The tools check the shape, dates and references of the declared records. [Google’s OKR Playbook](https://www.whatmatters.com/resources/google-okr-playbook) · [GOV.UK Service Manual](https://www.gov.uk/service-manual/measuring-success/how-to-set-performance-metrics-for-your-service)

## Quick start

### Audit the service desk readings and build the scorecard

Run both scripts from the repository root with Python 3.9 or newer.

```sh
python3 -B skills/okr-kpi-audit/scripts/audit_metrics.py examples/service-desk.json
python3 -B skills/okr-kpi-scorecard/scripts/build_scorecard.py examples/service-desk.json
```

The [evidence audit](examples/service-desk-audit.md) finds two usable records and two unavailable ones. The [scorecard](examples/service-desk-scorecard.md) shows 75.0% progress on first response time and a 6% reopen rate against a 5% maximum.

### Run the installed audit

After installing the plugin, copy the [service desk JSON](examples/service-desk.json) into a working folder and open Claude Code there. Run the [evidence audit prompt](tests/okr-kpi-audit/prompt.md) or the [scorecard prompt](tests/okr-kpi-scorecard/prompt.md). [Run records](tests/README.md)

## Install

### Install from an extracted copy

Download or clone this repository. Add the extracted folder as a marketplace and install the plugin. Both example prompts were verified in Claude Code 2.1.316 using an isolated local plugin load.

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install oria-okrs-vs-kpis@oria-okrs-vs-kpis
```

### Install from GitHub

Enter these commands at the Claude Code prompt to install both skills from this repository.

```text
/plugin marketplace add ArsenOria/oria-okrs-vs-kpis-skills
/plugin install oria-okrs-vs-kpis@oria-okrs-vs-kpis
```

**Portable skill package.** For a client that accepts individual skills, zip one folder under `skills/` with the repository's LICENSE and NOTICE. Keep each `SKILL.md`, `scripts/`, and `references/` together. The commands require Python 3.9 or newer.

<details>
<summary>Update the skills</summary>

Refresh the marketplace after downloading changes and rerun the quick start to check that the examples match the installed version.

```sh
claude plugin marketplace update oria-okrs-vs-kpis
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [OKR and KPI evidence audit](skills/okr-kpi-audit/SKILL.md) | Which readings are ready to use in this OKR and KPI review? | Markdown evidence report with usable records, supplied observations, source locators and missing or stale data. |
| [OKR and KPI scorecard](skills/okr-kpi-scorecard/SKILL.md) | Build a scorecard from the sourced readings and keep the gaps visible. | Markdown with Key Result progress, KPI guardrail status, source locators and review notes. |

## What to export

| Task | Report or file |
| --- | --- |
| Check evidence for a metrics review | [Evidence audit Markdown](examples/service-desk-audit.md) |
| Prepare a slide brief from the usable readings | [Scorecard Markdown](examples/service-desk-scorecard.md) |

Supply the objective window and review date, together with baselines, targets, guardrails and dated readings. Use source locators with enough detail to find the original records.

## On your own or with <a href="https://www.oria.one/">Oria</a>

**Local files.** Use the [metrics input format](skills/okr-kpi-audit/references/metrics-input.md). The [service desk example](examples/service-desk.json) illustrates missing and stale readings. The [pickup counter example](examples/pickup-counter.json) shows progress above target and an inclusive guardrail.

**Oria connector.** Install the official Oria connector in Claude or ChatGPT and give it the reviewed Markdown scorecard. Review the design before requesting editable PowerPoint export. To redesign an existing slide, open it in a supported desktop PowerPoint build with the Oria add-in. [Workflow by surface](connector/README.md)

### Connect <a href="https://www.oria.one/">Oria</a>

1. Install the official connector for your chat client or install the PowerPoint add-in. [Oria setup](https://www.oria.one/resources/install-oria-in-claude-and-chatgpt)
2. Provide the reviewed scorecard. Check the values, evidence gaps and recorded dates in the preview.
3. Export through the connector for an editable PowerPoint file, or insert through the add-in. PowerPoint for the web inserts the selected design as a picture. [Connection FAQ](https://www.oria.one/docs/connect/faq)

## Trust

The bundled scripts read one JSON file locally. The examples and preview use fictional measurements. Review the evidence and intended recipients before sharing a scorecard through a hosted connector. [Oria security documentation](https://www.oria.one/docs/security/overview)

See the [security policy](.github/SECURITY.md).

## Limits

The audit checks recorded data and source locators. A human reviewer verifies what a locator actually supports and whether a measure represents an outcome. Progress describes observed change as of the stated date. A missing, unsourced, future, stale or out-of-period reading leaves the evaluation unavailable.

## FAQ

<details>
<summary>What is the difference between an OKR and a KPI?</summary>

An OKR pairs an objective with measurable Key Results. In this toolkit a Key Result tracks outcome movement during an explicit objective period, and a KPI tracks a reading against an ongoing guardrail. Teams can also set targets for KPIs. [Google’s OKR Playbook](https://www.whatmatters.com/resources/google-okr-playbook) · [GOV.UK Service Manual](https://www.gov.uk/service-manual/measuring-success/how-to-set-performance-metrics-for-your-service)

</details>

<details>
<summary>How is progress calculated for a lower-is-better result?</summary>

Divide the change from baseline by the distance from baseline to target. A response time of 9 hours on a move from 12 to 8 hours is 75.0% toward target. Values beyond target or behind baseline stay visible.

</details>

<details>
<summary>Why can 100.0% display as Target pending?</summary>

The display rounds progress to one decimal place. The status uses the exact reading and target, so 99.95% may display as 100.0% while the exact reading still falls short.

</details>

<details>
<summary>What happens when a KPI reading is stale?</summary>

The scorecard marks it unavailable and retains its date and source as review context. For a fresh reading, the minimum and maximum guardrails are inclusive. [Worked scorecard](examples/service-desk-scorecard.md)

</details>

<details>
<summary>Can I make an editable slide from the scorecard?</summary>

Provide the reviewed scorecard to the official Oria connector in Claude or ChatGPT. Review the design and request editable PowerPoint export. The PowerPoint web add-in inserts the chosen design as a picture. [Connection FAQ](https://www.oria.one/docs/connect/faq)

</details>

## Sponsor <a href="https://www.oria.one/">Oria</a>

Use or share the skills under MIT, or open an issue with synthetic inputs if you find a validation or documentation problem.

## Contributing

Include synthetic metrics, the audit or scorecard you expected, and the observed output. Run the [unit and exact-output tests](tests/README.md) before opening a pull request.

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://www.oria.one/">Oria</a> repositories

- [Oria CAGR Calculator Claude Skills](https://github.com/ArsenOria/oria-cagr-calculator-skills) — Calculate annualized growth from explicit dates and values.
- [Oria One Pager Examples Claude Skills](https://github.com/ArsenOria/oria-one-pager-skills) — Build a concise decision brief and review its evidence and blockers.
- [Oria Consulting Slides Claude Skills](https://github.com/ArsenOria/oria-consulting-slides-skills) — Review the headline and source coverage of a draft consulting slide.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://www.oria.one/">Oria</a> · <a href="https://www.oria.one/docs">Help Center</a></p>
