# Finding why a T3 Code step failed on a host

Use when a T3 side job fails (a worktree branch rename, a thread title) or a thread stalls before its first turn. Every read here is read-only; run Python on the host as `ssh -F ~/.ssh/config <host> 'TZ=<time zone> python3 -I -' < script.py`, with the host and time zone from the facts file's **Troubleshooting**, since the login shell is zsh and inline `bash -c` quoting breaks easily.

## Where each record lives

| Record | Path or command | What it gives |
|---|---|---|
| T3 warnings and errors | `~/.t3/userdata/logs/boot-service.log` | A failed side job with its cause, such as `Text generation failed in generateBranchName: Timed out after 20 seconds`, with the thread id |
| T3 spans | `~/.t3/userdata/logs/server.trace.ndjson*` (NDJSON, rotated at 10 MB, about two days) | Every step of a launch, nested by `traceId`, with `startTimeUnixNano` and `durationMs`; filter by span `name` (`ThreadLaunchService.*`, `TextGeneration.*`, `runCodexJson.*`, `listEnabledMcpServers`) |
| T3's own code | `~/.t3/runtime/versions/<version>/t3` (one bundled file; `grep -a -n`) | How a step runs: the Codex flags, its timeout constant, the defaults it uses |
| Codex process logs | `~/.codex/logs_2.sqlite`, table `logs` (`ts`, `level`, `target`, `feedback_log_body`, `process_uuid` = `pid:<pid>:<uuid>`) | Per-process timeline; open it with `?mode=ro`. An `--ephemeral` `codex exec` writes no rows here |
| Worktree setup actions | `~/.t3/userdata/settings.json`, `projectSettingsOverrides.<projectId>.defaultProjectScripts` (project ids in `statev2.sqlite`, table `projection_projects`); each run's terminal output in `~/.t3/userdata/logs/terminals/terminal_*_c2V0dXAtc2V0dXA.log` (the suffix is base64 for `setup-setup`); spans `WorktreeSetupTracker.*` and `ProjectSetupScriptRunner.*` | What runs when T3 makes a worktree, its output, and how long it took |
| Model proxy | its logs, where the facts file's § T3 Code agents, **Troubleshooting**, says | One `selector.go` line (model, upstream account) and one `gin_logger.go` line (status, duration, client, path) per request, joined by the 8-hex request id |

The proxy's `gin_logger` line is written when the request ends, so subtract the duration for the start. The facts file's **Troubleshooting** gives the proxy log's time zone and each host's client address. Mask account emails in anything you keep or show.

## Steps

1. **Find the failing step and its span.** Grep `boot-service.log` for the warning, then print every span of that launch's `traceId` in start order. Done when you can name the step that ran out its budget and the child steps inside it, with durations.
2. **Read how T3 runs that step** in its bundled code: the command and flags, the stdin handling, the timeout. T3's branch name is a `codex exec` (`gpt-6-luna`, effort low, JSON output schema, hooks and plugins off, `--ephemeral`, prompt on stdin) after a `codex mcp list --json`, under a fixed 20-second budget that no setting changes.
3. **Run the same command by hand** with T3's flags, in the same kind of folder, and time it; then again under the service's environment (`/proc/$(systemctl --user show -p MainPID --value t3code.service)/environ`). A hand run as slow as T3's points at the command; a fast one points at what differs under T3.
4. **Line the failure up with the proxy log.** For the failure window, list every request from the host with its model. No request from the host means the process stalled before it called the model; a slow request means upstream latency, and the selector line names the account. Work out per-account latency (median, p90, share over the budget) before blaming one request.
5. **Catch a run live** when the logs leave the gap open: start a watcher with `systemd-run --user --unit=<name> --collect <script>` that samples the process (`pgrep -f`, `/proc/<pid>/stat`, `wchan`, open files under `/proc/<pid>/fd`, `ss -tnpH`) every half second for 40 seconds, then trigger the step with a throwaway launch (Sonnet at low effort, a message that says to reply `ok` and change nothing). The throwaway leaves a worktree; removing it waits for the user's yes.

## Known

- A launch that passes `workspaceStrategy.branch` skips the branch-name job entirely, which is why the start script names the branch.
- The proxy answers `GET /v1/models` in milliseconds while Codex logs `failed to refresh available models: request timed out`; that log line alone does not show the proxy is slow.
- A failed branch rename is a slow Codex start-up under T3, not a slow model or proxy: the one model request goes out late, or not at all, inside the 20-second budget, while the same command by hand finishes in 3.5 to 10 s. The cause is unknown; start a fresh dig from step 5.

## Finding an older thread

`t3_thread_list` leaves out settled threads unless you pass `settled: true`; for the full history, page through both, with `includeSubagents: true`.

## A run that waits on the user

What T3 Code's source (0.1.13, `apps/server/src`) and its replies show behind the skill's "When an agent waits for the user":

- `t3_thread_wait` replies `{ threadId, runId, status, timedOut }`, plus `resultRun` once `untilDelegatedWorkSettled` finds the result, and returns early only on a terminal run status: `completed`, `failed`, `cancelled`, `interrupted` or `rolled_back` (`isTerminalRunStatus` in `orchestration-v2/ThreadManagementService.ts`). A run with a pending question or approval is still active, so every call times out.
- The reply's `status` never shows the wait. The Claude and Codex adapters (`orchestration-v2/Adapters/`) set the request's own node and turn item to `waiting`, not the run; a run in `waiting` has ended its turn and waits for its checkpoint capture.
- Where the skill's two rules come from: `pendingRequestCount` is built in `threadDetail` (`mcp/OrchestratorMcpService.ts`), which only `t3_thread_read` returns; `t3_thread_list` items come from `listItemFromShell`, which has no such field. `t3_pending_request` filters `list` to `kind === "user_input"` and answers only those in `respond` (`list` and `readQuestion` in `mcp/toolkits/thread/handlers.ts`).
- T3 Code pushes nothing to Hermes: a bot hears of a wait only by calling, or through `t3-watch.py`.
