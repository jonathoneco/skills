---
name: memory-queue
description: "Use when reporting the memory queue. Sorts pending edits."
---

# Memory queue

After a turn, Hermes forks an unattended background review that tidies the bot's memory; its skill review is off. Hermes holds every `patch` or `remove` that review proposes, and no setting turns that hold off. This skill turns the queue into a short section of the bot's check-in, so the user can clear it with a command or two.

It only reads. Never approve, reject, delete or rewrite a pending file, and never edit memory to settle a proposal, unless the user asks in that chat.

## Where the queue lives

`<home>/pending/memory/<id>.json`, where `<home>` is the bot's own Hermes home, the folder the system prompt's "Active Hermes profile" line names. The live entries are `<home>/memories/MEMORY.md` and `<home>/memories/USER.md`, with entries separated by `§` lines. Use `search_files` and `read_file`, because unattended runs block `execute_code`.

Read each file's `payload`, not its `summary`, which stops at 200 characters. Each op in `payload.operations[]` (or `payload` itself for a single op) carries `matched_entry`, the full entry as it stood when the edit was staged.

Also count `<home>/pending/skills/*.json`. Don't sort those. Report the count and point to `/skills pending`.

## Sorting

1. **Dead.** If an op's `matched_entry` no longer appears word for word in the live file, approving it fails. Mark it dead. A batch applies whole or not at all, so one dead op kills the whole proposal. When that takes down an `add` or a still-valid patch, name the fact that would be lost and offer to re-add it in a chat turn.
2. **Overlapping.** When two or more live proposals target the same entry, only one can apply, because once it lands the others no longer match. Keep the one that leaves the entry most complete and most true, and mark the rest overlapping. If none is complete, keep the best one and say what it misses.
3. **New rule or tidying.** A proposal is a new rule when it adds an instruction about how the bot should work, or a claim about what the user wants, that the entry didn't already hold. Everything else is tidying: updating a fact, trimming, merging. The user decides every new rule.
4. **Made false.** Check each kept proposal for a sentence it makes false, for example adding a production data source next to "no production read access". Say so in its line.
5. **Stale live state.** A proposal that records a date, deadline or "next step" which today's date has already passed is tidying gone stale. Mark it dead.

## The section

Skip it entirely when both queues are empty. Otherwise, at most 8 lines:

```
Memory queue: <n> waiting (<k> worth keeping)
- <id> tidy: <what the edit says, in one plain sentence>
- <id> NEW RULE: <the rule, quoted or close to it>
To clear: /memory approve <id>  (one line per kept id)
then: /memory reject all
```

- `/memory approve all` applies oldest first. An overlapping proposal that fails stays in the queue, which is why the default clear is approve the kept ids, then `reject all`.
- When every proposal is kept and none overlap, the clear line is just `/memory approve all`.
- When nothing is worth keeping, the clear line is just `/memory reject all`.
- Put new rules last, without an approve line. Instead write "approve <id> if you said this".
- Add "Skills queue: <n>, see /skills pending" when that count is above zero.
- When no single proposal for an entry is complete, offer one line: "Reply 'merge <entry>' and I'll write a combined version." In that chat turn, write the merged entry with the `memory` tool, which applies directly in a foreground turn, then tell the user to send `/memory reject all`.

The commands run in this bot's own chat.
