# Investigation handbook

Write for people learning across incidents. Keep the handbook in a personal or organization
space chosen by the user, separate from this skill and individual reports. Keep sensitive
examples within their authorized audience. Don't copy organizational details into a personal
collection. A single useful entry is enough to start.

## Choose what belongs

Propose a lesson when it could change a future investigation. Explain why it might recur,
link to the step that taught it and suggest a home. Keep one-off observations in the walkthrough.
Put service facts in service documentation, mandatory actions in runbooks, reusable queries in
a query library and missing instrumentation in a proposed improvement. Don't file or persist
anything without approval.

## Teach a distinction

Index entries by questions readers might ask, not a list of past diagnoses. Give the cue,
a comparison or technique, why it helps, its limits and an example or counterexample.
Prefer a short explanation over a prescribed sequence.

### Example: Did work get more expensive, or move between workers?

A steady fleet request rate can hide a busy subset of workers. Compare request rates per
worker with CPU seconds per request over the same interval. If CPU rises with local traffic
while cost per request stays flat, redistribution could explain the increase. Higher cost
per request could instead reflect a different workload mix. At near-zero traffic, background
CPU can dominate the ratio. Compare similar workloads before attributing a regression.

## Revisit rather than accumulate

When asked to maintain the handbook, compare the proposed lesson with related entries.
Add a counterexample or narrow a claim when new evidence contradicts it. Keep the supporting
case links, scope and last verification date when known. Flag stale advice rather than
silently treating it as current. Never turn a recurring pattern into a required diagnosis.
