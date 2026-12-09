# Taking stock of Herdr work

Use when the user asks what runs in their Herdr sessions, or before they move that work to T3 threads. The deliverable is a list where every open thread of work has a home outside Herdr. All of it is read-only: change no pane, send no keys, close nothing.

## Steps

1. **Sessions.** On each host the facts file's **Herdr hosts** lists: `ssh -F ~/.ssh/config <host> 'bash -lc "herdr session list"'`. For a stopped session, read `~/.config/herdr/sessions/<name>/session.json` to see what it saved (often one shell in `~`, so nothing to keep). Done when each session on each host has a state.
2. **Snapshot** each running session: `herdr --session <name> api snapshot`, saved to a file. `.result.snapshot` holds `workspaces` (label, `worktree.checkout_path`), `tabs` (labels), `panes` (`agent_status`, `foreground_cwd`) and `agents` (`name`, `agent`, `agent_session.value`).
3. **Digest** each snapshot on its own host with [`scripts/herdr_collect.py`](../scripts/herdr_collect.py), passing the session name (its header shows the scp and ssh lines). It maps each agent's session id to its transcript and returns the opening brief, the last message and `last_at`, the time of that message. It reads the screen of any pane with no transcript, and gets each worktree's branch, dirty count and PR. Done when every pane has a brief and a last word, or a screen. For a pane whose decisions matter (a review round, a plan waiting on calls), read its last few messages in full: the 700-character tail cuts off the questions.
   - When an effort keeps a queue or ledger (its tracker issue, or a handoff in the user's wiki's `raw/<topic>/`), read it too. It lists items the panes never mention, and the panes' last messages are newer than it. The inventory merges both and names its last date.
4. **Cross-check the trackers.** List T3 threads on every machine (`t3_thread_list`, `allProjects: true`, paged), and the trackers the facts file's **Herdr hosts** names. Mark each effort that none of them holds: those live only in the pane.
5. **Look for vanished panes.** An effort's tracker item or handoff (the Efforts rules in the user's wiki's `AGENTS.md`) names its panes and agent names. Compare those names with `herdr agent list` and flag every one that is gone, together with any handoff file it left. Herdr has no record of a closed pane, so that record is the only witness.
6. **Check merged branches before you call a workspace safe to close.** After a squash merge, `git cherry` and `rev-list origin/main..HEAD` list every branch commit as missing. Compare the files the branch touched instead: `git diff HEAD origin/main -- $(git diff --name-only $(git merge-base HEAD origin/main) HEAD)`. When it is empty, the workspace can close and nothing is lost. A worktree whose work is uncommitted and whose branch is not on GitHub is the only copy: say so wherever its effort is filed.
7. **Write and report** (shape below), then ask the user which efforts stay in Herdr (they may keep some live efforts there on purpose) and which they have handed to a person. Those leave the list.

## Report shape

- First sentence: how many efforts there are, where they are, and whether anything outside Herdr holds them.
- An inline diagram of hosts → sessions → pane counts.
- One table row per effort: owner pane, PR states, and where it stands.
- **Left open by each agent**: one line per question an agent's last message asks, oldest first with its age, as context for the pickup.
- **Could get lost**: vanished panes, uncommitted work that exists only in a worktree, uncommitted files in a shared main checkout, rows a build left on a dev deployment, and workspaces that are safe to close.
- Write the full inventory to the user's wiki as `raw/t3-code/<date>-herdr-inventory.md` (`rules/core.md` § Knowledge placement); the raw snapshots and digests stay in scratch. Give the path.

## Pitfalls

- `herdr agent list` prints one JSON line, so `grep` on it matches every agent. Filter `.result.agents[].name` with `jq` or Python.
- A Codex pane can carry no `agent_session`. The script falls back to `herdr pane read`.
- Date a pane's last word by `last_at`, not by the transcript's mtime. A resume or a compaction summary touches the file days after the agent last spoke, so mtime makes an old question look fresh.
- A tab label is not the effort. One workspace (named for its main effort) can hold tabs for other efforts; group panes by their opening brief.
- Keep directory listings bounded (`ls -t | head`).
- A Plannotator Inbox thread is stored on the machine whose session made it, and a pane's `http://localhost:<port>/#thread=…` link names it (`plannotator inbox status --json` on each host gives its port). The hosts' Inboxes are linked (`plannotator inbox link --list`), so the user sees every host's threads in any window; still say which host stores an open question when you file it.
- Find a session's transcript by its session id, not by grepping for the brief's path: a brief pasted inline holds no path, so the search finds nothing and a live session looks lost.
