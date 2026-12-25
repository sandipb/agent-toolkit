---
name: incident-investigation
description: >-
  Investigate operational incidents, write or review incident reports and postmortems, teach a
  diagnosis through an investigation walkthrough, or curate a personal or team investigation
  handbook. Use for service disruptions and unexplained production symptoms, not routine code debugging.
---

# Incident investigation

Follow local response procedures, access limits and data handling rules from the start.
Prioritize response and timely handoff over documentation. A request to write from existing
evidence does not authorize new access, interventions or publication.

Choose the work the user requested. Adapt the suggested outlines to the incident and audience.
Combine, extend or omit optional sections without hiding uncertainty.

- **Live incident:** Keep the evidence record below as the investigation develops. Use local
  tools and service references. If the problem narrows to a reproducible software defect,
  use the project's debugging workflow for that part.
- **Operational handoff:** Write or review one report. Follow the applicable organizational
  or project convention, including its terminology, required sections and order. Use
  [Incident report](references/report.md) for compatible evidence checks and, only when
  no local format applies, as the default outline. After a substantial investigation,
  offer a separate walkthrough unless already requested or declined. Never delay the report
  for it.
- **Learning from one case:** Read [Investigation walkthrough](references/walkthrough.md).
  Write a standalone teaching narrative independent of the report format, even if no report exists.
- **Learning across cases:** Read [Investigation handbook](references/handbook.md) when
  proposing or curating reusable lessons. Encourage a separate personal or team handbook
  where recurring lessons justify one. Don't create or update it without approval.

## During an investigation

Use current observations to frame the problem. The handbook is optional reading for humans
and a selective reference for agents. Don't preload past cases. If a specific question or
blind spot arises, consult only a relevant entry in a designated handbook. Check its scope
against today's evidence and look for a distinguishing observation before relying on it.
Past diagnoses do not establish the present cause. Required runbooks are separate.

For a multi-step investigation, start a brief evidence log before the first check when practical.
Use approved private session storage outside repositories, or keep it in session if unavailable.
Respect retention policy. Exclude secrets, personal data and unnecessary raw captures.
Skip the log for simple lookups. If a lookup grows into an investigation, mark earlier events
as reconstructed.

Record material checks, redirections, surprises and blockers, not a transcript:

- **Time and question:** What observation, reference or suggestion prompted the check?
- **Prediction:** Before checking, note which observable results would distinguish alternatives.
- **Test and result:** Source, time window, reproducible query or action, and relevant result.
  Distinguish empty results from failures and unavailable evidence.
- **Decision:** What did the result establish or leave open? Record the next check or stopping
  condition, including significant alternatives deferred or skipped and the documented reason.
- **Friction:** Record unexpected costs, constraints and workarounds when they matter.

For retrospective work, use available records. Never invent a prediction, rationale, check or
chronology. Label later interpretations. Keep reports and walkthroughs consistent on facts,
timestamps and confidence. Ask about the destination if saving was requested but ambiguous.
