"""Validate a source-backed decision history and render a Markdown snapshot."""
import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

INITIAL = {"decision": "current", "proposal": "proposed", "question": "open",
           "replace": "current", "adopt": "current"}
TRANSITIONS = {
    "replace": ({"current", "disputed"}, "superseded"),
    "withdraw": ({"current", "disputed"}, "withdrawn"),
    "dispute": ({"current"}, "disputed"),
    "confirm": ({"disputed"}, "current"),
    "answer": ({"open"}, "answered"),
    "adopt": ({"proposed"}, "adopted"),
    "reject": ({"proposed"}, "rejected"),
}


def parse_date(value):
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD dates")
    return result


def check_source(event, root):
    path = (root / event["source"]).resolve()
    if (not path.is_relative_to(root) or Path(event["source"]).is_absolute()
            or path.suffix.lower() not in {".md", ".txt"}):
        raise ValueError("Expected a local .md or .txt source within the ledger folder")
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    start = event["line"]
    excerpt = event["quote"].split("\n")
    if type(start) is not int or start < 1 or lines[start-1:start-1+len(excerpt)] != excerpt:
        raise ValueError(f"Evidence mismatch for {event['id']}")
    return path, start, start + len(excerpt) - 1


def trace(events, root, cutoff=None):
    states = {}
    history = []
    seen = set()
    previous = date.min
    for event in events:
        if not isinstance(event, dict):
            raise ValueError("Expected event objects")
        for field in ("id", "date", "kind", "summary", "source", "quote"):
            if not isinstance(event.get(field), str) or not event[field].strip():
                raise ValueError(f"Missing or empty {field}")
        ident, kind = event["id"], event["kind"]
        if not re.fullmatch("[A-Za-z][A-Za-z0-9-]*", ident) or ident in seen:
            raise ValueError(f"Invalid or duplicate ID {ident}")
        seen.add(ident)
        day = parse_date(event["date"])
        if day < previous:
            raise ValueError("Put events in chronological order")
        previous = day
        if cutoff and day > cutoff:
            continue
        evidence = check_source(event, root)
        if "owner" in event:
            owner = event["owner"]
            if (INITIAL.get(kind) != "current" or not isinstance(owner, str)
                    or not owner.strip() or owner not in event["quote"]):
                raise ValueError(f"Unsupported owner for {ident}")
        if kind in TRANSITIONS:
            allowed, new_state = TRANSITIONS[kind]
            target = event.get("target")
            if not isinstance(target, str) or states.get(target) not in allowed:
                raise ValueError(f"Invalid {kind} target for {ident}")
            states[target] = new_state
        elif kind not in INITIAL or "target" in event:
            raise ValueError(f"Invalid event kind or unexpected target for {ident}")
        if kind in INITIAL:
            states[ident] = INITIAL[kind]
        history.append((event, evidence))
    return states, history


def escape(text):
    return re.sub(r"([\\*`_\[\]<>|&~])", r"\\\1", " ".join(text.split()))


def render(states, history, folder, cutoff):
    lines = ["# Decision register", ""]
    if cutoff:
        lines.extend([f"As of {cutoff}", ""])

    def citation(evidence):
        path, start, end = evidence
        link = quote(Path(os.path.relpath(path, folder)).as_posix())
        anchor = f"L{start}" if start == end else f"L{start}-L{end}"
        return f"[{escape(path.name)} {anchor}]({link}#{anchor})"

    for state, title in [("current", "Current decisions"), ("disputed", "Disputed decisions"),
                         ("open", "Open questions"), ("proposed", "Pending proposals")]:
        lines.extend([f"## {title}", ""])
        entries = []
        for event, evidence in history:
            ident = event["id"]
            if states.get(ident) != state:
                continue
            owner = ""
            if state in {"current", "disputed"}:
                owner = " · Owner " + escape(event.get("owner", "unspecified"))
            entries.append(f"- **{ident}** {escape(event['summary'])}{owner} · {citation(evidence)}")
            for follow, source in history:
                if follow.get("target") == ident:
                    entries.append(f"  - {follow['date']} · {escape(follow['summary'])} {citation(source)}")
        lines.extend(entries or ["None recorded."])
        lines.append("")
    lines.extend(["## History and evidence", ""])
    for event, evidence in history:
        ident = event["id"]
        action = event["kind"] + (" → " + event["target"] if "target" in event else "")
        status = " · " + states[ident] if ident in states else ""
        lines.extend([f"### {event['date']} · {ident} · {action}{status}", "",
                      f"{escape(event['summary'])} {citation(evidence)}", "",
                      "> " + escape(event["quote"]), ""])
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--as-of", type=parse_date)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        root = args.ledger.resolve().parent
        data = json.loads(args.ledger.read_text(encoding="utf-8-sig"))
        if not isinstance(data, list):
            raise ValueError("Expected a JSON array")
        states, history = trace(data, root, args.as_of)
        folder = args.output.resolve().parent if args.output else root
        report = render(states, history, folder, args.as_of)
        if args.output:
            with args.output.open("x", encoding="utf8", newline="\n") as stream:
                stream.write(report)
        else:
            sys.stdout.buffer.write(report.encode("utf8"))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))

