# decision-trace

[![Tests](https://github.com/Quasarier/decision-trace/actions/workflows/test.yml/badge.svg)](https://github.com/Quasarier/decision-trace/actions/workflows/test.yml)
![Agent Skills](https://img.shields.io/badge/Agent_Skills-SKILL.md-275D51)
![Codex](https://img.shields.io/badge/Codex-demo_passed-267054)
![Copilot](https://img.shields.io/badge/Copilot_CLI-demo_passed-267054)
![OpenCode](https://img.shields.io/badge/OpenCode-demo_passed-267054)
![MIT](https://img.shields.io/badge/license-MIT-5A4678)

Turn meeting notes and architecture decision records (ADRs) into a dated decision log. Trace owners, reversals, conflicting accounts and open questions to exact source lines. [View decision-trace on skills.sh](https://skills.sh/quasarier/agent-skills/decision-trace)

What did we agree to, who owns it, and what changed? This Codex skill turns meeting notes and decision records into a dated Markdown register. Each entry links back to the lines that support it.

## Example · How long do exports last?

On April 4, the team approved 30 days. On April 8, support reported seven days. A later decision record clarified that the shorter limit applied only to previews.

| Snapshot | Export retention | Beta access | Invitations |
| --- | --- | --- | --- |
| [April 8](examples/april-08.md) | Disputed | 20 teams | Email |
| [April 12](examples/register.md) | 30 days confirmed | Raise to 50 after hiring two support agents | Email decision withdrawn |

The public beta proposal was rejected. Whether partner accounts qualify remains open. Inspect the [four source documents](examples/sources) and [12 events](examples/events.json) to follow the evidence.

## Try it

Use Python 3.11+ with the standard library. From the repository root run

```sh
python scripts/trace.py examples/events.json
python scripts/trace.py examples/events.json --as-of 2026-04-08 --output examples/snapshot.md
```

The cutoff includes the specified day. Output paths must be new. Without an output path, the helper writes UTF-8 Markdown to stdout with links relative to the ledger folder. With an output path, links are relative to the report.

## Install

Run this from a project root with Git, Node.js 22+ and npm. It copies this skill into the project. Remove agent names you do not use. Review existing same-name folders before updating.

```sh
npx --yes skills@1.12.2 add Quasarier/agent-skills --skill decision-trace --agent codex claude-code github-copilot opencode --copy -y
```

For manual installation, copy the whole skill folder into the parent directory below. Start a new session in the project.

| Agent | Project directory | How to use |
| --- | --- | --- |
| Codex | `.agents/skills/` | Type `$` and choose the skill. |
| Claude Code | `.claude/skills/` | Enter `/decision-trace` followed by the task. |
| GitHub Copilot CLI | `.agents/skills/` | Check `copilot skill list` and request the skill by name. |
| OpenCode | `.agents/skills/` | Ask the agent to load the skill by name. |

## Demo

From the skill directory, ask “Which decision was disputed on April 8?”

**Sample result** · D2 has conflicting export retention periods of 7 and 30 days.

[View all six skills and compatibility details](https://github.com/Quasarier/agent-skills#compatibility)

## How the register works

The agent reads the notes, interprets claims and prepares an ordered JSON array. The helper validates quotations and transitions, then renders the history. For direct CLI use, follow the [sample ledger](examples/events.json).

Each event needs a unique id beginning with a letter, a YYYY-MM-DD date, kind, summary, source, line and quote. Use only ASCII letters, digits and hyphens in IDs. Source paths point to UTF-8 .md or .txt files within the ledger folder. Line numbers start at one. Copy complete consecutive lines exactly, separating them with JSON newline escapes. An optional owner on a new decision must appear verbatim in its quote.

| Kind | Target | Result |
| --- | --- | --- |
| decision, proposal, question | Omit | Create a current decision, pending proposal or open question |
| adopt, reject | Pending proposal ID | Close proposal and, for adoption, create a decision |
| replace, withdraw | Current or disputed decision ID | Retire the decision and, for replacement, create its successor |
| dispute | Current decision ID | Move it out of the current list pending clarification |
| confirm | Disputed decision ID | Restore it to current |
| answer | Open question ID | Close the question |

Use chronological order and place targets before follow-ups on the same day. A single dispute can summarize competing reports. Current means the latest recorded decision, including any conditions. Actual implementation requires separate evidence.

Keep dated source copies stable. Edited lines can invalidate earlier citations. A matching quote proves textual agreement only. Review ownership, dates, scope, authority and whether the source supports the summary. Reports embed excerpts, so share them with the same care as the notes.

## Development

Run `python -m unittest discover -s tests -v`. The tests exercise both snapshots, multiline evidence, invalid targets, altered sources and chronology. The included notes and names are fictional.

MIT licensed.
