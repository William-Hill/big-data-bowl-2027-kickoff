# SumerSports and East-West Bowl: workshop research

Research date: December 13, 2026.
Status: Public-source research and an outreach draft. No message was sent.

The user confirmed that SumerSports and the East-West Shrine Bowl were the organizers in the liked announcement.
X Likes were unavailable through the session browser.
The current SumerSports page confirms a 2027 competition.
Search results and the older Shrine Bowl article still describe the 2026 edition.

## Recommendation

Use the Analysis Track as a possible second workshop dataset.
Reuse our analysis process, checks, and evidence records.
Write a new loader after we inspect the released schema.

The new data describes linemen against opponents during practice.
This provides football context that an isolated Combine drill does not contain.
It does not establish NFL performance or replace a game outcome.

Ask the organizers about a workshop collaboration and permission to use examples.
Prepare a synthetic example if data access or permission is not ready for December 17.

## Verified facts

Source: [Current SumerSports competition page](https://sumersports.com/sumer-x-shrine-analytics-competition/), including its FAQ.

| Item | Published information |
| --- | --- |
| Organizers | SumerSports and Shriners Children's East-West Bowl. |
| Subject | Five years of practice film from one-on-one offensive and defensive line drills. |
| Pose data | The page advertises 133 body points, 60 times per second, with reconstruction in 3D. |
| Analysis Track | Generated pose data, practice film, and a film analyst's grades. |
| Open Track | A selection of raw film for entrants who build their own pipeline. |
| AI assistants | The FAQ permits LLM assistants in both tracks. |
| Analysis compute | A private Cisco UCS AI Pod sandbox, with an NVIDIA H100 GPU and hundreds of CPU cores. |
| Local work | Analysis entrants can download the data and work locally. Their final submission must run on the Pod. |
| Open compute | Open Track entrants use their own compute and tools. |
| Team size | An individual or a team of up to two people. One track and one submission per person or team. |
| Originality | All work must be original. The page does not explain the rules for public starter templates. |
| Eligibility | Students, analysts, and independent researchers can enter. The page excludes full-time data scientists on football projects tied to employer goals. |
| Submission | A PDF, HTML page, or short video, with contact details for each team member. |
| Length | The page recommends about ten PDF pages or a video of one to three minutes. |
| Contact | `shrine-ac@sumersports.com`, the published competition submission address. |
| Finals | In person at Live by Loews Hotel in Arlington, Texas. Travel and accommodation are not covered. |

The page names NVIDIA 3D Body Pose and Meta SAM 3D Body as sources of the generated pose and mesh.
Entrants receive the outputs, not those models.
We did not inspect the dataset, its schema, or the Pod.
The number of players and repetitions is not established by this research.

## Dates and source conflicts

The main timeline lists these dates:

| Date | Milestone |
| --- | --- |
| December 15, 2026 | The competition begins. Access instructions and the Analysis sandbox become available. |
| January 10, 2027, 11:59:59 PM PT | Submissions are due by email. |
| January 15, 2027 | Organizers notify finalists. |
| January 30, 2027 | Analysis Track finalists present. |
| January 31, 2027 | Open Track finalists present. |

The registration section instead says that access opens on December 15, **2027**.
That date conflicts with the timeline and submission deadline.
Use December 15, 2026 as the timeline's stated date, subject to organizer confirmation.

The page also gives different finalist counts.
One section says three to five finalists; the FAQ and another section say three from each track.
Ask the organizers to confirm the count.

The older [Shrine Bowl article](https://shrinersbowl.com/news/east-west-shrine-bowl-x-sumersports-2026-analytics-competition/) concerns January 2026.
Its deadline does not apply to this edition.

## What we can reuse

| Workshop stage | Reuse | Adaptation |
| --- | --- | --- |
| Specify | A fixed question, baseline, outcome, exclusions, and acceptance criteria. | Define a football action and the meaning of the analyst's grade. |
| Obtain | Local inputs, source records, hashes, and explicit access steps. | Use the competition's release and data agreement. Keep its license separate from the NFL dataset license. |
| Scrub | Duplicate checks, join checks, missing-value rules, and synthetic fixtures. | Check joint identities, coordinates, units, timestamps, confidence, and occlusion. |
| Explore and model | Identical comparison cohorts, fixed splits, and a complete result ledger. | Treat players and repetitions as related observations. Keep one player's repetitions out of both training and test sets. |
| Interpret | Separate data correctness, agent behavior, and statistical evidence. | Compare the metric with film and analyst grades. A grade is a judgment, not proof of future NFL performance. |
| Preserve | Plans, code versions, input hashes, exclusions, outputs, and reproduction commands. | Make the Analysis submission run on the Pod. Follow any data retention restrictions in the agreement. |

Our platform can show the same five stages: plan, synthetic checks, analysis, evidence review, and saved record.
Our current tracking loader cannot read pose data without an adapter.
Our 10 Hz sampling assumptions do not transfer to 60 Hz pose data.
In particular, a 0.2-second gap spans about 12 frame intervals at 60 Hz.
Define and test new window rules before we calculate movement features.

The guard and center study stopped at 18 eligible players.
Five years of practice data could provide another study population.
We must count unique players and repetitions before we claim that it solves the sample problem.

## Suggested teaching example

Start with a data-quality question that the organizers explicitly invite:

> Do incomplete pose windows change the conclusions we draw about a lineman's balance?

Build synthetic repetitions with known gaps and missing joints.
Show how an incomplete measurement can create a false speed or balance estimate.
Then compare the original and corrected measurement rules on permitted examples.
Retain both results and every exclusion.

A later exploratory question could test whether a defined balance-recovery measure adds information about the analyst's grade.
Use the same eligible repetitions in both model comparisons.
Define contact and recovery with football review before execution.
Set the player split, sample minimum, and acceptance criteria before inspecting grade associations.
Report unique players, repetitions, and uncertainty with every result.
Do not treat thousands of frames as thousands of independent players.

Football caveat: the opponent, assignment, and drill constraints affect a repetition.
Data caveat: contact can hide joints and reduce pose accuracy at the moment we want to measure.

No experiment was executed for this note.
No new football finding is claimed.

## Prior work

The current event page names Austin Ambler, Zach Seidel, and Charles Maddux as the 2026 winners.
Their project was “Route Performance Score: Analyzing 1-on-1 Routes in the East-West Shrine Bowl.”

The [winner's account](https://www.linkedin.com/posts/austin-ambler_route-performance-score-presentation-activity-7421958546046595072-1Ckt)
describes a score that combines separation, speed, and route efficiency to predict rookie playing time.
The post does not report the player count, uncertainty, or full validation design.
Treat it as relevant prior work, not independent validation of our hypotheses.
It used receiver and cornerback drills; this edition focuses on offensive and defensive linemen.

## Collaboration proposal

Propose a joint educational session that teaches reproducible analysis.
Offer our existing platform, synthetic checks, evidence exports, and workshop materials.
Ask a SumerSports analyst to explain the data and review one example.
Keep competition entries original and separate from the shared lesson.

The strongest request is a small teaching sample with clear permissions.
Local download permission does not establish permission to publish clips or upload data to a hosted agent.
The public FAQ permits LLM assistants but does not specify those data-use rights.

Ask the organizers to confirm:

1. Can we show selected film or pose examples in a workshop and its recordings?
2. Can entrants process the data with Devin Cloud or another hosted AI service?
3. Can attendees reuse a public workflow template while they write their own analyses?
4. Can they share a data dictionary and a permitted sample before the workshop?
5. What package, access, and execution limits apply to the Pod?
6. Does access begin on December 15, 2026, and how many finalists does each track select?

Do not combine the two competition datasets until we verify permission and player identity links.
The public page does not promise NFL outcomes or identifiers that join directly to our Combine data.

## Outreach draft

To: `shrine-ac@sumersports.com`

Subject: RenderATL workshop collaboration for the 2027 analytics competition

Hello SumerSports team,

We are preparing a December 17 RenderATL workshop on reproducible football analysis with AI assistants.
Our NFL Big Data Bowl examples use a fixed plan, synthetic checks, explicit data rules, and saved evidence.
The platform keeps inconclusive results and stops comparisons when the sample is too small.

Your Analysis Track looks like a useful extension.
We could teach pose-data quality checks and show how those checks affect a football conclusion.
Each entrant would develop an original analysis.

Would your team be open to a short guest session or a joint educational session?
We can provide the workshop platform and prepare the lesson.
We would value an analyst's explanation of the data and review of one teaching example.

Could you confirm permission to use a small sample in the workshop and its recordings?
We also need to confirm whether entrants can process the data with Devin Cloud and reuse a public workflow template.

Your timeline lists December 15, 2026 for access, but the registration section says December 15, 2027.
Could you confirm the access date and share a data dictionary?
If December 17 is too soon, we could discuss a session before the January deadline.

Workshop repository:
https://github.com/William-Hill/big-data-bowl-2027-kickoff

Thank you,
M.J. Hill

Draft only. No message was sent, and no participant was registered.
