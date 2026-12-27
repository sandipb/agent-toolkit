---
name: session-review
description: Reviews the current session and proposes documentation fixes and improvements to in-repo skills used.
disable-model-invocation: true
---

# Session Review

Review the conversation for useful knowledge and friction in skills used during the session. Save approved
changes to the right repo files.

## Step 1: Discover the Repo Documentation Map

Reuse current repository instructions already in context. Consult missing or stale
guidance, relevant nested rules, documentation indexes and skill ownership guides
as needed. If ownership or a destination is unclear, report the gap rather than
guessing where to write.

## Step 2: Scan the Conversation

Identify durable knowledge that would help future sessions: corrected facts, workflows, conventions, reference
details and tool behavior. Look for missing or outdated documentation and friction in skills used during the session.

Preserve relevant scope and conditions. If an observation conflicts with existing guidance and the discrepancy
remains unresolved, report it as a gap rather than a correction.

Exclude credentials, personal data, private endpoints and other sensitive values from findings and edits.
Use placeholders or describe the reusable pattern instead.

Identify used skills from the conversation and tool record. Resolve their installed paths to editable sources
using the repo's ownership guidance. Consider skill changes only when the editable source is inside this repo.
Read those source instructions and propose a focused change only when a session interaction shows how it would
improve the task.

Before proposing a documentation change, read its destination if it exists. Check only related files in the
documentation map for existing coverage.

## Step 3: Present Findings Before Writing

Group findings by category. Omit empty categories.

### Corrections
Facts found to be wrong in existing docs. Show old value -> new value and target file.

### Additions
New knowledge not yet in any doc. For each: proposed destination file (from the discovered doc map) and exact
text to add.

### Skill improvements
Changes to in-repo skills used during the session. For each: observed interaction, current instruction, target
skill file, and exact proposed edit. Include skill changes alongside documentation changes in the approval
request.

### Gaps (suggestions only)
Information that would be useful but isn't yet collected. Suggest what to find and where to store it. Do not
write these — just surface them.

Present all findings **before writing anything**. If there are no proposed edits, report gaps or no findings
without requesting approval and stop.

## Step 4: Apply Approved Edits

Ask the user to approve all, some or none of the proposed edits. Wait for explicit approval.
Apply only the approved edits. Leave all other findings unchanged.

## Writing Rules

- Only write to files in this repo
- Use the documentation map discovered from `AGENTS.md` / `CLAUDE.md` to determine the right destination — do
  not infer paths independently
- Prefer editing existing files over creating new ones
- Extend existing sections rather than duplicating content
- After writing, list every file changed and what was added/corrected
