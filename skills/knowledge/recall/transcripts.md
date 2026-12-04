# Where transcripts live

- **Claude Code:** `~/.claude/projects/<cwd with / and . as ->/<session>.jsonl`, one message per line. Claude Code deletes transcripts older than its `cleanupPeriodDays` setting (30 days by default), so a longer window has a gap unless another machine holds the rest: say where the search starts.
- **Codex:** `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` and `~/.codex/archived_sessions/`, every project together; keep the files whose first line's `"cwd"` is this project. A message the user typed is a `response_item` with role `user`, and so is a brief an orchestrating session sent a helper: tell them apart before counting the user's words.
- **This session:** the newest file in its project folder whose first user message matches this session's.
- **A Hermes bot:** its profile's `state.db`, searched with the `session_search` tool.
- **After a compaction:** the compaction summary is material too, since a message sent at the moment of compaction is recorded only there.

## Counting across transcripts

A count answers how often agents or the user do something. Each choice below changes the number.

- **Scope:** both harnesses, on every machine the user runs agents on. A count from one machine or one harness is an anecdote. Name the machines and harnesses the count covers, and any store you did not read, such as a bot's `state.db`.
- **Cutoff:** fix the window's start and end as timestamps before the first read, and filter on them, not on the time at the read. Sessions are still writing, so a scan that reads "now" grows while it runs, and two passes disagree. Say whether the filter is the file's modification time or each record's `timestamp`.
- **Script file:** write the scan as a script file that walks the folders itself, and run the file: `python3 -I scan.py`, or `ssh <host> 'python3 -I -' < scan.py` for another machine, one pass per machine. An inline loop in a background shell command has returned empty output with no error.
- **Brief:** when a helper counts, its brief names:
  - the record shape: in Claude Code, `message.content` blocks of type `tool_use` (the call, in `input`) and `tool_result`; in Codex, `response_item` records whose `payload.type` is `function_call`, `custom_tool_call` or `local_shell_call`, with results in `function_call_output` and `custom_tool_call_output`;
  - which records hold the user's words, and how to tell them from a helper's brief, as the Codex line above says;
  - the search terms, as regular expressions;
  - the exclusions, such as helper and `exec` sessions, or a host name that matches a search word.
- **Denominators:** report the files read per harness and machine, the sessions with a hit, the hits, and the first and last timestamps. A count from a regular expression is a floor: say so.
- **Skill use:** count loads, since every prompt carries the list of skill names. A load is a Skill tool call or a slash command in Claude Code, and in Codex a read of the skill's `SKILL.md` or the message Codex injects for `$skill`. One command that reads many `SKILL.md` files is a sweep, counted apart from loads.
- **Negatives:** count a zero again a second way, such as `find <folder> -name '*.jsonl' | wc -l`, before you report it. One scan reported no Codex files on two machines, and the recount found several hundred on each.
