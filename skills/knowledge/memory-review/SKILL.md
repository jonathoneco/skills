---
name: memory-review
description: "Use when running a bot's weekly memory review: memory, USER.md, own skills and the week's queued memory proposals."
---

# Memory review

The weekly pass that keeps a bot's memory, USER.md and own skills true today, each fact in its one home with no duplicate. The cron prompt names the bot, the homes beyond memory and skills, and what the bot may change itself.

The lines above the prompt come from `scripts/memory_queue.py`: the memory proposals Hermes's after-turn review queued since the last review. Each is a batch of ops: a patch or remove pins one entry, an add pins none. Sort each op on its own. Proposals that can no longer apply are already gone, and each one reaches one review only.

1. Read memory, USER.md and your own skills in full. Done when you hold every entry.
2. Check each entry against the live source it names (a file, a config value, a command's output). Mark it current, stale, misplaced, duplicate or dead. Live state, dated logs and copies of repo facts count as misplaced. Done when every entry has one mark backed by one check.
3. Sort the queued proposals:
   - **Overlapping:** two or more edit one entry. Keep the one that leaves it most complete and true, or merge them into one step 5 edit.
   - **New rule:** adds an instruction about how you work, or a claim about what the user wants, that the entry did not hold. The user decides these; apply none.
   - **Tidying:** everything else. Keep it when step 2 agrees, it makes no other sentence false, and any date it records is still ahead.

   Done when every proposal is kept, merged, a new rule, or dropped with a reason.
4. Search the past 7 days of sessions (`session_search`, `after: 7d`) for lessons, standing rules from the user and changed facts. A ruling for one situation stays in session history; only a rule the user states as standing goes to memory or a skill. Done when each one is in its home or listed for step 5.
5. Act in one `memory` batch per target, and `skill_manage` for skills where the prompt lets you: patch stale, move misplaced to its home, merge duplicates, remove dead, apply kept tidying, add step 4 items. A move to a home you can't write goes in the report as a proposal, and the entry stays until that home holds it. A fact about a bot (its profile, skills, memory, routines, toolkit or sign-ins): when `hermes profile list` shows an `eggbot` profile, put those on one Kanban card assigned to `eggbot`, each fact inline with its source; otherwise list them in the report. Write declarative facts. When the memory tool refuses a write as over the limit, make room in the same batch and retry. Read back each changed target; done when each matches the change you meant.
6. Your final response is the report, under 15 lines: one line per change with its reason, each new rule as `<id>: <the rule> (if you said this, tell me to add it)`, each change you may not make yourself, the `eggbot` card's id when you made one, and each entry you could not verify. With nothing to change, one line saying so.

A fact you cannot verify stays, flagged in the report.
