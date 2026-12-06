---
name: t3-code
description: "Use when about to start, message or read a T3 Code conversation from a session, renew a sign-in or a pairing, change a T3 Code setting, add a host, a project or a setup action, or debug a conversation that hangs or a host the app cannot reach. T3 Code, the app and servers that run the user's Claude Code and Codex conversations on each of their machines."
---

# T3 Code

T3 Code runs each coding agent as a **conversation** on a **server**, one server per machine, and shows every conversation in the desktop and phone **app**. The app holds no conversations; it connects to the servers. This skill holds how the user's own install is run; Executor is in the `executor` skill.

## The user's facts

This skill names the user's machines by role. Their values are in the user's **facts file**, `facts/facts.md` at the root of the user's home repo; from this skill's folder it is `realpath <skill folder>/../../../facts/facts.md`.

1. Before the first T3 Code step of a session, read the facts file's § T3 Code whole. Its lines hold the user's machines, addresses and paths, and the choices the user made, such as the level a bot's sign-in gets. Done when you have read § T3 Code.
2. With no facts file, or no value on a line, ask the user for the value the step needs. Done when the user has given it.

When the facts file's **Product docs** names the user's T3 Code docs, read their index first, then the doc for the part you touch.

## What runs where

The facts file's **What runs where** table gives each machine's server, its address for the app and phone, and its address for Executor.

- Each Linux host runs the server as the user unit `t3code.service` on loopback port 3773, published on the tailnet at port 41100. The desktop app runs the laptop's server itself, on loopback port 3773.
- Executor's container cannot reach its own host's ports, so Executor reaches the T3 Code server on its own host through a Tailscale Service. For every other machine, the app address is also the Executor address.
- T3 Code's own installer owns the binary and the unit, and `t3 update` updates it in place.
- When the model gateway sets the providers' variables, the unit reads them from an env file through a systemd drop-in; the facts file's **Gateway env** names both.
- The same projects exist on every machine, each at `~/src/<repo>`. The app groups them by repository.
- A host can publish activity to T3 Connect for phone alerts (`t3 connect status` shows `publish-only`). App and tool traffic stays on the tailnet.
- To add a Linux host, or to update or back up a server, follow [references/hosts.md](references/hosts.md).

## Start, message and read a conversation

From a session, go through your own Executor toolkit if it holds the T3 connections (the facts file's § Executor, **Toolkits**, names which do); a session whose toolkit lacks them has no T3 route. The `t3-code-agents` skill's script chooses the machine and starts the conversation; use it as written.

- A conversation lives on the machine where it started. Every later call for it goes to that machine's connection.
- A call that starts a conversation in a project sets `workspaceStrategy` itself; the app's default does not apply to it on release 0.1.10. The script does this.
- An agent is done when two checks a minute apart agree: `completed`, no `pendingBackgroundTasks`, and the same `itemCount`. One `completed` can be the end of one turn.
- `t3_thread_read` cuts each item at 500 characters; the `t3-code-agents` skill's report step reads the rest. For the tool calls, read the provider's transcript on that host, under `~/.claude/projects/` or `~/.codex/sessions/`.
- On a host, `t3 thread list|start|send|show` does the same without Executor. `t3 thread start` takes no retry key, so check `t3 thread list` before you run it again.

## Sign-ins and pairings

On release 0.1.10 each one ends 30 days after it is made, with no refresh and no warning. `t3 auth session list` on a machine shows every client and its `expires` date. The facts file's **Sign-ins** gives the level the user chose for bots, the T3 connections, and when their sign-ins end.

- **A bot's sign-in** (Executor to one machine): when Executor has no T3 Code integration for the machine yet, add one first as a hosted MCP server at `<the Executor address>/mcp`, as the `executor` skill's `deployment.md` adds one. The `integration` and `name` you give `oauth.start` make the machine's `connection` in `t3.machines`, `<integration>.user.<name>`. Then make a one-time code with `t3 auth pairing create --json --ttl 30m --base-url <the Executor address>`, put the `credential` on the user's clipboard without printing it, and open the authorization link that `tools.executor.coreTools.oauth.start` returns. The user pastes the code and chooses the level the facts file gives. The approval page selects Auto by default.
- **The phone or the desktop app:** the same command with the app address; the `pairUrl` becomes a QR code for the phone, or `t3code://pair?pairingUrl=<url-encoded pairUrl>` opens the desktop app.
- The approval page names the client and the redirect host that receives the token. The user approves only a sign-in you started whose redirect host is Executor's. A token from `t3 auth session issue` is refused on `/mcp`.
- A pairing code is a credential. It goes to the clipboard or a QR image, and stays out of transcripts, files in a repo, and a command's arguments.

## Settings

| File, under `~/.t3/userdata/` | Holds | How a write is read |
|---|---|---|
| `settings.json`, on every machine | server settings: `defaultThreadEnvMode`, `worktreeCleanup`, and `projectSettingsOverrides.<projectId>` with a project's own values and its setup action (`defaultProjectScripts`) | the server watches the file |
| `client-settings.json`, where the desktop app runs | the app's own: `followUpBehavior`, `loadBalancingEnabled`, `loadBalancingWeights` by environment id | only when the app starts: quit the app, write, then open it |

- No command or tool sets these. Prefer the app's Settings page when the user is at it. When you write a file, copy it first, write the whole file through a temporary file and a rename, and read it back.
- A project's id differs on each machine. Read it from `projection_projects` in `~/.t3/userdata/statev2.sqlite`, opened read-only.

## Projects and setup actions

- Add a project on each machine with `t3 project add ~/src/<repo>`; clone the repo there first.
- T3 Code makes its worktrees under `~/.t3/worktrees/<repo>/`. A tool that asks before it trusts a folder, such as mise, needs that folder trusted ahead of time.
- A **setup action** runs in each new worktree before the agent starts, when its `async` is `false`. A repo whose new worktree lacks something an agent needs gets one, in `defaultProjectScripts`. The facts file's **Worktrees and setup actions** lists the user's.
- A setup action that stops at a prompt hangs the conversation at `preparing`, since nobody can answer it. Run the command by hand in a new worktree before you set it.

## When something is wrong

Start at the symptom runbook the facts file's **Product docs** names, when it names one. Failures this install's kind meets:

| The user sees | Cause | Fix |
|---|---|---|
| A new conversation stays at `preparing` | The setup shell waits at a prompt, such as mise's trust question | Read the newest log under `~/.t3/userdata/logs/terminals/` on that host; remove the prompt's cause, then stop the conversation with `t3_thread_interrupt` |
| The first turn fails with "OAuth session expired" | The service lacks the gateway variables | Restore the gateway env file and its drop-in, then `t3 service restart` |
| Executor's calls to the laptop fail with `connection_rejected` while it is awake | The laptop's Tailscale Serve root route to T3 Code is gone; the app does not recreate it | On a Mac, `/Applications/Tailscale.app/Contents/MacOS/Tailscale serve --bg --https=443 http://127.0.0.1:3773`, then check `tailscale serve status` |

Before any change to a server (`t3 update`, `t3 service restart`, a settings write), check that no conversation on it is working: a restart ends a running turn.
