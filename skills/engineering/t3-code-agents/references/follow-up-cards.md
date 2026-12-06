# Tracking a thread's follow-up on a Kanban card

Use when a thread's result needs your follow-up later: read its final answer, prove its PR.

1. Create a Kanban card assigned to you, with the thread link in its body, and `initial_status: "blocked"`.
2. Park it at once with `kanban_schedule`. The reason holds `SCHEDULED_UNTIL=<check time>`, the thread, and what ends the wait. The check time lets the hourly `kanban sweep` wake the card if the thread never settles (the facts file's § T3 Code agents, **Kanban sweep**, says where it runs).
3. `kanban_unblock` the card when the thread settles.
4. When you replace the thread (another model, a restart), comment the new link on the card.
5. If you act on the thread's result in chat before the card wakes, comment on the card that the work is done, so the waking worker only completes it. `kanban_complete` from chat fails with "unknown id, stale run, or already terminal", because no run holds the card.

Why this shape:

- A card created `ready` gets a worker dispatched before the agent has finished.
- A card left in Blocked reads to the user as waiting on them (a "⏸ blocked" alert). Scheduled is the column for waiting on a time or an outside event.
- `kind: "dependency"` with no open parent card only records `needs_input`.

If a blocked alert does reach the user, say in the same turn that the wait is deliberate and what ends it.
