# Incident investigation

The person taking over an incident needs the current status first. Someone learning to
investigate it benefits from seeing the symptoms before the diagnosis. This skill serves
both readers with separate documents. You can ask for either one without the other.

- [Incident report](references/report.md): What happened, who was affected, how sure are
  we and what still needs attention?
- [Investigation walkthrough](references/walkthrough.md): Which observations helped
  distinguish competing explanations, and what could you try next time?

See [the skill instructions](SKILL.md) for how to use the two together.

## Working with local conventions

If your team has an incident report format, it takes precedence. For example, a team that
uses a short status update followed by a detailed timeline gets one report in that format.
The skill's evidence checks still help distinguish a confirmed recovery from a temporary
drop in errors. The default outline is for teams without a prescribed format.

Local references explain the system. Response procedures govern what you can do to it.
If a symptom turns out to be a reproducible software defect, a debugging workflow can help
isolate it. None of these resources needs to adopt the walkthrough or depend on this skill.

## Why the walkthrough follows discovery order

Suppose three workers start using twice as much CPU while total traffic stays flat.
Would you inspect a recent code change or compare traffic across workers? What result
would change your choice?

A pause like this gives the reader a chance to practise choosing a test. Once you know
the outcome, it's easy to forget that several explanations fit the initial evidence.
A brief private log of predictions, checks and results helps preserve that distinction.
If the only source is a finished report, the walkthrough labels reconstruction and leaves
undocumented decisions unknown.

A failed query might reveal a gap in telemetry. A test deliberately skipped because it
would disrupt service can teach more about investigation under pressure than another
successful query. The walkthrough keeps these examples when they teach a useful skill.
The report needs them only when they affect a finding or an operational decision.

## Keeping a handbook without narrowing the search

When a lesson recurs, consider keeping a [personal or team handbook](references/handbook.md)
outside the skill. Write for the next person facing a question. For example, “Did work
get more expensive, or move between workers?” invites a comparison. “Check routing first”
assumes that yesterday's best test is still the right one.

An agent starts with current observations and consults a relevant entry when a specific
question arises. A counterexample or limit on the technique helps the reader decide
whether the analogy holds. Mandatory response procedures apply from the outset, regardless
of what the handbook says.

## Example requests

- “Use our incident template. Flag any claims the supplied evidence doesn't support.”
- “Turn these notes into a walkthrough. Pause before the decisive check so I can try it.”
- “Which lessons from these cases belong in our team handbook? Suggest entries for review.”
