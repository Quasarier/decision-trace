---
name: decision-trace
description: Reconstruct decisions, reversals, competing accounts and unresolved questions from meeting notes and decision records. Produce a dated register with exact source lines and a history of superseded choices.
---

Read the supplied notes and records as evidence. Identify the requested scope and cutoff. Keep stable IDs when updating a register. Use the date of the documented event, flag uncertain dates and distinguish planned effective dates from meeting dates. Preserve original sources. Use authorized local text or Markdown copies with stable line numbers.

Extract one event per claim using the schema in README.md and examples/events.json. Capture the shortest exact supporting lines including qualifications. Record an owner only when the source explicitly assigns responsibility for that decision. Speakers, attendees and people volunteering for follow-up are not necessarily owners. Keep proposals, votes, action items and unanswered questions separate from adopted decisions. Exclude unrelated chatter.

Link a reversal only with explicit evidence of replacement or withdrawal. Check scope carefully before linking. Later discussion alone cannot override a decision. If accounts conflict, record a dispute against the affected decision and surface the competing claims. Resolve only with explicit evidence. Preserve dissent and rationale in the summary or quoted text. Flag genuinely ambiguous sequences for human review outside the ledger.

Run python "<skill>/scripts/trace.py" "<events.json>" --output "<new-register.md>" using Python 3.11+. Source paths are relative to the ledger. Use --as-of YYYY-MM-DD for historical snapshots. For portable links keep the output beside the ledger or preserve their relative locations. For a quick preview omit --output.

Read back the register against every source. The helper checks quote fidelity and event transitions. Verify meaning, dates, owner assignments, completeness and authority yourself. Report current decisions first, identify what changed and why, then list conflicts and open questions with source citations. If an event cannot be supported, describe the evidence gap instead of guessing. Keep sensitive notes local unless publication is specifically authorized.
