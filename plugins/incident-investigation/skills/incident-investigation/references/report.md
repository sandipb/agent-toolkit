# Incident report

Write for the colleague taking over. They should understand impact, confidence, recovery and
remaining work without opening a dashboard. Explain unfamiliar components and measurements
where they first matter. Keep discovery history for the walkthrough.

## Check coverage

Check the evidence for scope, onset, duration, mechanism, trigger, response and recovery.
Within authorized investigation scope, pursue gaps that could change a decision. Otherwise
identify the gap and the next useful check. Distinguish evidence not supplied, not checked,
inconclusive and requested but unavailable. Missing input alone does not imply denied access.

Mark the report **Preliminary** when impact or recovery cannot yet be assessed. State the
limitation up front. An unknown trigger can remain unknown even in a completed report.

## Suggested reading order

Start with a dated title, affected service and environment, status as of a named time, relevant
alert or ticket and a linked contents list for longer reports. Use the team's time zone or
label UTC. Preserve timestamps in quoted evidence.

1. **Summary.** What happened, to whom, at what scale, and what is true now? Name the affected
   population and measurement window. Distinguish measured impact from reports or estimates.
   Give the best-supported explanation, its limits and the response.
2. **Timeline.** Order events by occurrence. Identify sources and approximate times. Distinguish
   onset from detection and recovery from the end of observation. Label what any duration
   measures. Include investigative discoveries only when they changed an operational decision.
3. **Cause and open questions.** Explain the observed failure, how it affected users and what
   initiated it. Separate evidence from inference at each uncertain link. For each material
   unknown, give evidence so far and the next check that could distinguish explanations or
   change a decision. Say when none is known.
4. **What was ruled out.** Pair each useful exclusion with decisive evidence and its scope.
   No errors in sampled logs does not exclude errors outside the sample.
5. **Evidence sources.** Link material claims to a compact source index. Group queries, filters,
   time ranges, calculations and caveats in supporting detail. Pin dashboard links to the
   incident window. Include sanitized extracts if evidence expires or readers lack access.
6. **Actions taken.** Describe interventions and observed outcomes, including recovery without
   intervention. Recovery after a change does not prove the change caused recovery.
7. **Follow-up.** Separate immediate checks from deferred work and proposed mitigations from
   validated fixes. Link to open questions rather than repeating them. Use agreed priorities,
   owners and tracking links only. Identify unassigned work or no outstanding actions.
8. **Background.** Add context about the wider system if helpful. Keep prerequisites in the
   main account.

Before handoff, check that links resolve, material claims are traceable and qualifications
appear beside the conclusions they limit. Integrate corrections rather than narrating edits.
