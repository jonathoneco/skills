# Codex sandbox and heavy runs

Use when a run measures time or memory, runs a full typecheck, build or test suite, or runs on Codex and meets its sandbox.

## Heavy runs

No check guards a heavy run. The start script spreads threads by load, but it counts only T3 threads, not the user's own sessions outside T3, so a low count does not prove the machine is quiet.

## Measuring a run

- A host can lack `/usr/bin/time` (the facts file's § T3 Code agents, **Heavy runs**, names one). A thread told to use a missing tool stops instead of improvising.
- To measure wall time and peak memory, have the thread write a small Python wrapper: `subprocess`, plus `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss`.
- To cap memory, put the cap in the wrapper: poll the summed VmRSS of the process tree from `/proc` every 0.2 s, and `killpg` past the limit. `systemd-run` fails inside Codex (below), so no cgroup cap can be applied from inside a thread. Use the wrapper, not `ulimit -v`: the native TypeScript compiler (Go) reserves far more address space than it uses.
- A trace's per-file `checkSourceFile` spans charge shared type work to the file that triggers it first. Before you call a file a hot spot, have the thread check it alone and with its type swapped.
- Timings drift about 10% between sessions hours apart. Compare timings only within one session on one machine, and set `machine` to the first run's machine for a series.

## Codex sandbox

- **Writes outside the worktree** prompt for permission (SKILL.md's "When an agent waits for the user" covers the two first-run prompts).
- **Network and D-Bus.** Under `runtimeMode: "auto"`, T3 0.1.10 sends Codex a `workspaceWrite` sandbox with network off: DNS fails with `socket: operation not permitted`, and `systemd-run --user` fails on the blocked D-Bus. The start script launches at Full access, which lifts both. A thread that still shows them was started at a lower level.
- **Convex MCP.** The tool takes the selector its `status` tool returns, not a raw deployment name.

## Worktree setup

A repo's setup action installs its packages before the agent's first turn (the facts file's **Worktrees and setup actions** lists the user's). Ask a thread to install again only when it changes the lockfile or the checkout.
