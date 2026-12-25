# Investigation walkthrough

Teach an engineer who knows the basics but not this service. Let the reader make a prediction
before seeing the result. Preserve discovery order, including useful mistakes. Link to the
incident report for operational detail without requiring it to follow the case.

Use a symptom-based title, date, systems involved and record quality. Identify portions
reconstructed afterwards. Add a linked table of contents covering sections and investigative
questions. Avoid spoilers in headings and navigation. When saving beside a report, suggest
`<report-stem>-walkthrough.md`.

## Open the case

- **What you'll practise.** Preview the diagnostic skills, without giving away the answer.
- **Starting point.** Recreate the initial symptom, available evidence, unknowns and constraints.
- **Understanding the problem.** Explain expected behavior and what the alert actually measures.
  Introduce deeper concepts where the reader needs them.
- **Initial possibilities.** Show only candidates supported by the early record. Explain what
  made each plausible and which checks could separate them at reasonable cost.

## Follow the evidence

Give this part the most space. Use one question heading per significant turn, not per command.
Explain why the question mattered, what different results would mean, and how to reproduce
the check. Show the decisive query or observation inline, with the baseline or comparison
that gives it meaning.

Explain what changed, how strongly the evidence supports it and what remains possible.
Show which finding opened a child question, redirected the investigation or justified stopping.
Give useful wrong turns the same care: why the signal looked convincing and what exposed its
limits. Credit contributions when their source teaches something. Don't guess at missing motives.

At a few genuine forks, pause before revealing the result. For example:

> **Pause and investigate.** Total requests are steady. Three of twelve replicas now use
> twice as much CPU. What would you compare before blaming a slower code path?

Then show the actual check. In an illustrative case, comparing requests per replica and CPU
per request could distinguish uneven routing from higher processing cost. Explain what could
confound that comparison, such as a change in request mix. Keep hypothetical exercises
distinct from actions actually taken.

## Resolve the case

- **Putting it together.** Connect independent observations, competing explanations and
  remaining uncertainty. State whether the cause was established, partly established or
  unknown. What would overturn the conclusion? Why was it reasonable to stop?
- **Complete investigation map.** For branching cases, link parent and child questions to
  narrative steps in a table or tree. Show supported, excluded, inconclusive, deferred and
  unpursued lines, with reasons where recorded. Keep hindsight alternatives separate.

## Learn from the case

- **Surprises and prior knowledge.** Pair assumptions with observations that challenged them.
  What could have revealed the mismatch sooner? Which prior knowledge saved time, where did
  it come from and how could a newcomer acquire it?
- **Obstacles and constraints.** Identify expected and unexpected barriers, their cost, any
  workaround and how to remove them or why they should stay. Preserve deliberate safeguards.
- **What could change.** Sketch a shorter route. Distinguish improvements available at the time
  from shortcuts that depend on knowing the outcome. Critique methods, not people.
- **Lessons.** Link each transferable habit to the step that taught it. Describe the cue,
  a useful move and when it can mislead. Separate service facts from investigation techniques.
- **Worth preserving.** For recurring lessons, use [the handbook guidance](handbook.md) to
  propose a destination. Leave one-off details in the case.
- **Further learning.** Tie training, exercises, missing telemetry and references to the
  steps they would have helped. Link existing resources and identify gaps explicitly.

Check the contents links, branch outcomes and consistency with the evidence. A reader should
be able to follow the case without the session, including when the investigation was unresolved.
