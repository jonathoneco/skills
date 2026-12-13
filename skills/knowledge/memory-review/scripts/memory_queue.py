#!/usr/bin/env python3
"""Pre-run step of a bot's weekly memory review: list this week's queued memory proposals.

Usage: memory_queue.py <bot home>   (the bot's HERMES_HOME)

Hermes's after-turn review stages every patch or remove it wants in <home>/pending/memory/.
This script drops the proposals that can no longer apply (a pinned entry changed since) and
the ones an earlier review already showed, then prints the rest for the review to sort.
A proposal is shown to one review only; the user can still `/memory approve <id>` it that week.
"""
import json, os, pathlib, sys

SEP = "\n§\n"
CAP = 24000  # characters printed; proposals past the cap wait for next week


def entries(home, target):
    f = home / "memories" / ("USER.md" if target == "user" else "MEMORY.md")
    text = f.read_text(encoding="utf-8") if f.exists() else ""
    return {e.strip() for e in text.split(SEP) if e.strip()}


def ops(payload):
    return payload.get("operations") or [payload]


def main():
    home = pathlib.Path(sys.argv[1])
    dry = "--dry-run" in sys.argv
    pending = home / "pending" / "memory"
    state = home / ".local" / "state" / "memory-review" / "shown.json"
    shown_before = set(json.loads(state.read_text())) if state.exists() else set()
    live = {"memory": entries(home, "memory"), "user": entries(home, "user")}

    records, dropped = [], {"dead": 0, "shown": 0}
    for p in sorted(pending.glob("*.json")) if pending.exists() else []:
        try:
            r = json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception:
            continue
        pl = r.get("payload") or {}
        target = pl.get("target", "memory")
        dead = any(o.get("action") in ("patch", "remove") and (o.get("matched_entry") or "").strip() not in live.get(target, set())
                   for o in ops(pl))
        if dead or r.get("id") in shown_before:
            dropped["dead" if dead else "shown"] += 1
            if not dry:
                p.unlink()
            continue
        records.append((r.get("created_at", 0), r, target))
    records.sort(key=lambda x: x[0])

    out, shown, size = [], [], 0
    for _, r, target in records:
        lines = [f"{r['id']} ({target})"]
        for o in ops(r.get("payload") or {}):
            a = o.get("action")
            if a == "patch":
                lines.append(f"  patch in {o.get('matched_entry', '').strip()[:80]!r}...: {o.get('old_text')!r} -> {o.get('content', o.get('new_text', ''))!r}")
            elif a == "remove":
                lines.append(f"  remove: {o.get('matched_entry', '').strip()!r}")
            else:
                lines.append(f"  {a}: {o.get('content', '')!r}")
        block = "\n".join(lines)
        if size + len(block) > CAP:
            break
        out.append(block)
        shown.append(r["id"])
        size += len(block)

    if not dry:
        state.parent.mkdir(parents=True, exist_ok=True)
        tmp = state.with_suffix(".tmp")
        tmp.write_text(json.dumps(shown))
        os.replace(tmp, state)

    waiting = len(records) - len(shown)
    print(f"Queued memory proposals: {len(shown)} to sort"
          + (f", {waiting} more next week" if waiting else "")
          + f". Dropped before this run: {dropped['dead']} that can no longer apply, {dropped['shown']} an earlier review saw.")
    if out:
        print("\n".join(out))


if __name__ == "__main__":
    main()
