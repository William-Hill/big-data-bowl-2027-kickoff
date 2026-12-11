# AI-assisted data engineering and analysis

Research date: December 11, 2026.

Purpose: select a process for the December 17 Big Data Bowl workshop.
This document proposes teaching material. It does not report a new competition analysis.

## Recommendation

Teach a workflow that starts with an analysis specification and produces executable, reviewable evidence.
Use OSEMN to describe the analysis tasks within that workflow.
Use Netflix's analysis workflow and Cognition's data practices as the main references.

The proposed workshop sequence is:

1. Define the question and acceptance criteria.
2. Define the data, metrics, and permitted operations.
3. Execute tested transformations and analysis.
4. Evaluate the data, the agent, and the statistical claim separately.
5. Review the evidence and record a decision.
6. Reproduce the result and monitor later changes.

This sequence is a teaching synthesis. It is not an established framework with a new industry acronym.

## Corrections to the earlier proposal

- OSEMN describes Obtain, Scrub, Explore, Model, and iNterpret. It does not explicitly specify production operations or agent controls.
- Medallion layers organize data refinement. They do not replace an analysis method.
- Reis and Housley's original undercurrents are security, data management, DataOps, data architecture, orchestration, and software engineering.
- Context, evaluations, and provenance were our proposed additions. Attribution of that list to Reis and Housley was incorrect.
- Agents can assist at every stage, including interpretation. Humans remain accountable for definitions, assumptions, acceptance, and use.
- A context document supplies instructions. Tests and access controls enforce requirements.
- Passing fixture tests does not establish agent reliability or scientific validity.

## Primary-source findings

### Netflix: an executable analysis plan with diagnostic review

The June 8, 2026 article describes a human principal, an actor, and a critic.
The actor converts an analysis plan into a specification for a tested notebook.
The critic reviews diagnostics and suggests revisions.
The human examines the notebook, report, and assumptions.

The reference implementation records the plan, specification, executed notebook, results, critique, and report.
Its loop is plan, specification, execution, diagnostic review, and revision.
The statistical calculations use established libraries rather than model-generated numerical answers.

The article concerns observational causal inference under explicit assumptions.
Its diagnostics include covariate balance, overlap, placebo outcomes, and sensitivity to unmeasured confounding.
These are method-specific diagnostics, not a universal checklist for correlation analysis.
The public repository explicitly identifies itself as research software, not a production-grade tool.

Workshop application:

- Require an analysis plan before execution.
- Use the Bench's calculation functions through a defined interface.
- Save intermediate artifacts for inspection.
- Give the reviewer explicit checks and permit an inconclusive result.
- Adapt the workflow, without describing the BDB analysis as a causal experiment.

Sources:

- [Netflix article](https://netflixtechblog.com/a-human-augmenting-agentic-workflow-for-causal-inference-4623f0a9c5af)
- [Public reference implementation](https://github.com/Netflix-Skunkworks/oci-agent)
- [Research paper](https://arxiv.org/abs/2607.22443)

The blog blocked direct retrieval during this research. Search-index excerpts, the public README, and the paper supplied the implementation details.

### Cognition: connect code, data definitions, and executable answers

Cognition's August 2025 guide describes its internal AI analyst.
It connects Devin to data tools and supplies repository documentation and domain knowledge.
The guide recommends read-only production credentials.
Its example instructions prefer curated analytics models and require the final query plus a link where users can execute it.

This goes beyond asking an agent to write SQL.
The agent can inspect the code that defines a column and trace how the result was produced.
The guide's use of "train" describes knowledge and tool configuration; it does not establish model fine-tuning.

Workshop application:

- Supply the data map, units, join rules, and metric definitions.
- Expose a small analysis interface.
- Return the command, configuration, and result together.
- Let attendees inspect and reproduce the calculation.

Sources:

- [Build Your Own AI Data Analyst, Part 1](https://devin.ai/ai-data-analyst-1)
- [Build Your Own AI Data Analyst, Part 2](https://devin.ai/ai-data-analyst-2)

### Cognition and AngelList: reusable tools, lineage, and reconciliation

The customer case describes a migration of Metabase assets from Redshift to Snowflake.
The team built separate tools for inventory, cloning, name mapping, SQL repair, and verification.
It precomputed dependency information rather than repeatedly asking agents to reconstruct it.
A compact graph supplied common context; detailed subgraphs loaded when needed.
Verification compared warehouse samples and produced reconciliation reports.

This is a vendor-published customer account. Its speed claim uses an estimated alternative, not a controlled benchmark.
The useful teaching evidence is the documented architecture and verification process.

Workshop application:

- Build reusable loaders and joins before repeated agent runs.
- Record source-to-feature dependencies.
- Compare counts and values before accepting a transformation.
- Cache derived data with input and code identity so that changes invalidate stale results.

Source: [AngelList migration case study](https://devin.ai/customers/angellist)

### Netflix and dbt: metric definitions that tools can use

Netflix's December 2024 analytics article describes DataJunction as a central store for metric definitions.
Consumers can request SQL or data for shared metrics at different aggregation levels.
The article also describes LORE, an LLM analytics interface.

dbt's June 2026 guide combines contracts, data tests, semantic definitions, lineage, agent tools, and selective rebuilds.
Contracts constrain model interfaces. Data tests check values and relationships.
Semantic definitions specify what a metric means.
These practices predate agents; current systems expose them directly to agents.

Workshop application:

- Define whether one row represents a tracking frame, attempt, player-play, or player.
- Define separation at the pass event, its units, eligible plays, and aggregation.
- Check join cardinality and missing values.
- Keep zero distinct from unavailable data.
- Reuse those definitions across the CLI, Bench, and exported report.

Sources:

- [Netflix analytics engineering survey](https://netflixtechblog.com/part-1-a-survey-of-analytics-engineering-work-at-netflix-d761cfd551ee)
- [dbt guide to the agentic data stack](https://www.getdbt.com/blog/building-the-agentic-data-stack-a-practical-dbt-guide-for-the-ai-era)

### Snowflake: evaluate answers against verified queries

Snowflake describes semantic models and verified queries as context for analytics agents.
Its evaluation documentation compares generated results with verified query results.
Selected evaluation queries are removed from the temporary context to prevent direct answer retrieval.
The documentation also recommends repeated runs and consistent evaluation versions.

Workshop application:

- Create a small synthetic evaluation set with independently checked answers.
- Include duplicate joins, missing measurements, and ambiguous metric requests.
- Compare numerical results rather than requiring identical generated code.
- Keep evaluation answers outside the agent's supplied examples.
- Repeat agent runs; report failures, refusals, and execution cost.

Sources:

- [Cortex Analyst architecture](https://www.snowflake.com/en/blog/engineering/snowflake-cortex-analyst-behind-the-scenes/)
- [Cortex Analyst evaluations](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst-evaluations)

### Databricks: agents operate within the data platform

The March 11, 2026 Genie Code announcement describes pipeline development, debugging, model work, and production maintenance.
It emphasizes catalog context, business semantics, permissions, and experiment records.
This extends agent work beyond code suggestions into execution and operations.

The reported performance advantage comes from a vendor's internal benchmark.
It does not establish a general success rate for our workshop.

Workshop application:

- Give each run an identity and a record of its inputs, code, configuration, and outputs.
- Track execution failures separately from statistical conclusions.
- Rebuild only artifacts whose dependencies changed.
- Preserve access boundaries when the agent calls tools.

Source: [Introducing Genie Code](https://www.databricks.com/blog/introducing-genie-code)

## Three separate evaluation questions

| Area | Question | Example evidence |
| --- | --- | --- |
| Data engineering | Did the pipeline preserve the intended data? | Join checks, exclusions, units, counts, reconciliation |
| Agent behavior | Did the agent perform the requested analysis correctly? | Verified answers, tool trace, configuration, repeated runs |
| Data science | Does the evidence support the claim? | Comparable cohorts, uncertainty, diagnostics, validation |

An LLM critic can identify concerns. Its approval is not statistical evidence.
A passing data test cannot establish that a feature predicts performance.
A predictive association cannot establish a causal effect.

## Proposed Big Data Bowl lesson

Thesis: AI-assisted analysis needs explicit definitions, reproducible execution, and evidence that a person can inspect.

Research question:

> Does speed through a Combine route break add predictive information about regular-season separation beyond the forty-yard dash?

Football caveat: separation also depends on route assignments, coverage, quarterback timing, and player role.
Data caveat: missing drill measurements and unequal play opportunities can change the comparison population.

This is an exploratory question. The earlier scan already inspected several drills and features.
It cannot become preregistered evidence retroactively.

| Step | Attendee action | Artifact |
| --- | --- | --- |
| Specify | Define feature, outcome, population, baseline, and failure criteria | Analysis plan |
| Define | Record row grain, join keys, units, exclusions, and missing-value rules | Metric specification and data checks |
| Build | Ask Devin for one transformation through the existing interface | Reviewed code and fixture test |
| Execute | Run the fixed configuration on authorized data | Run record and results |
| Evaluate | Check pipeline behavior, agent behavior, and statistical evidence separately | Evaluation report |
| Review | Accept, revise, or report insufficient evidence | Claim with limitations and reproduction command |

Use the same eligible players when comparing features with the forty-yard baseline.
To test added predictive information, compare a baseline model with a model that adds the movement feature.
Choose validation and uncertainty methods before the next analysis.
Use genuinely untouched data if available; otherwise describe validation as exploratory.
Do not label already inspected observations an untouched holdout.

The earlier video shows exploratory queries. It does not establish that sensor features outperform the forty-yard dash.
Different correlation signs across selected drills do not establish that the stopwatch is wrong.
Report the full search and uncertain results rather than selecting only the most striking association.

## Suggested teaching allocation

| Minutes | Activity |
| --- | --- |
| 0–15 | State the football question and connect OSEMN to the executable workflow |
| 15–40 | Inspect the data map and define one metric |
| 40–65 | Use Devin to implement and test one small transformation |
| 65–90 | Run the Bench and inspect its saved evidence |
| 90–115 | Challenge the result with data checks and agent evaluations |
| 115–140 | Revise the claim and reproduce the result |
| 140–150 | Record limitations and each attendee's next experiment |

A useful short demo shows a join error caught on synthetic data, then a verified run on authorized real data.
That demonstrates modern AI-assisted engineering even when the scientific result remains inconclusive.
The workshop can teach these practices with Python, files, and the existing Bench.
A warehouse, MCP server, and separate critic agent are optional implementation choices.
