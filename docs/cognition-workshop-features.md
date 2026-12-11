# Cognition features for the December 17 workshop

Checked against official sources on December 11, 2026.
Product availability in the workshop organization still requires an account check.

| Feature | Source and date | Workshop use | Status in this example |
| --- | --- | --- | --- |
| Repository Skills | [Skills documentation](https://docs.devin.ai/product-guides/skills); Knowledge migration announced September 18, 2026 | Save the analysis procedure beside the code and invoke it for each experiment | A local repository skill supplies the procedure |
| Devin Review 2.0 | [November 5 announcement](https://devin.ai/blog/devin-review-2) | Review loader changes and tests before acceptance | Documented; the hosted review product is not invoked by this example |
| OpenTelemetry | [CLI documentation](https://docs.devin.ai/cli/reference/otel); [December 2 changelog](https://docs.devin.ai/cli/changelog/stable) | Inspect tool activity and the new `skill_activated` event | Optional; no collector or account configuration is changed |
| Preflight checks | [September 30 release notes](https://docs.devin.ai/release-notes/2026) | Check data availability and scope before an automated task starts | The example implements local data checks; Cloud automation remains optional |
| Devin Bots | [November 17 announcement](https://devin.ai/blog/introducing-devin-bots) | Maintain a bounded backlog after the workshop | Optional extension; no Bot is created |
| Cloud GPUs | [December 2 announcement](https://devin.ai/blog/devin-gets-a-gpu) | Support later ML or graphics workloads | Not needed for this small linear-model experiment |
| Plugins and MCP | [Customize documentation](https://docs.devin.ai/product-guides/plugins) | Share skills and connect governed data tools | The example uses local files and the existing Bench |

## Suggested demonstration

1. Show the analysis plan and its prior-exposure statement.
2. Invoke the repository skill and inspect its requirements.
3. Run fixture tests, including a duplicate-join failure.
4. Run the fixed experiment in the Bench.
5. Inspect exclusions, the same-player comparison, and prediction errors.
6. Download the report and reproduce it from the command line.

An agent trace explains actions. Statistical diagnostics assess a scientific claim.
Neither replaces the other.

The older [AI Data Analyst guide](https://devin.ai/ai-data-analyst-2) remains useful for data definitions and reproducible query outputs.
Its Knowledge configuration instructions predate the migration to Skills.
Use the current Skills and Customize documentation for workshop setup.

## Features to emphasize

Teach Skills as a versioned analysis procedure.
Teach review as a check on code and assumptions.
Teach observable tool execution as evidence of what the agent did.
Present Bots and GPUs as optional follow-up capabilities.

The newest releases also cover security scans and game controllers.
Those features do not advance this workshop's data-analysis objective.
