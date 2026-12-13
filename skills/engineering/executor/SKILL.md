---
name: executor
description: "Use when about to make the first Executor call of a session, when a connection is missing, blocked, or paused, or before changing Executor's setup. Executor's toolkits, clients, connections, deployment, and policies."
---

# Executor

Executor fronts the user's connections. Each Hermes bot has exactly one toolkit of its own and one `executor-<toolkit>` entry; a local session has its own configured MCP servers. Their `execute` tool runs TypeScript against the selected toolkit's connections.

Before writing any `execute` code, load the `executor-calls` skill: it holds how to call, find a missing path, read `{ ok }` results, and resume a paused call.

## The user's facts

This skill names the user's things by role: the Executor URL, the host Executor runs on, a bot's toolkit. Their values, and the user's own rules for their connections, are in the user's **facts file**, `facts/facts.md` at the root of the user's home repo. From this skill's folder it is `realpath <skill folder>/../../../facts/facts.md`.

1. Before the first Executor call of a session, read the facts file's § Executor, every line down to the next `##` heading, its subsections included. Every rule there binds every call, a call to a path that `tools.search` found included: the paths, the routes it names, and the writes that wait for the user's word. Each other role sits on a labelled line, such as **Toolkits** or **Clients**, and may link a longer record. Done when you have read to the next `##` heading and can name the writes there that wait for the user's word, if any.
2. With no facts file, or no value on the line a step needs, ask the user for that value. Done when the user has given it.

## Files

The facts file may hold a longer record for each file below, under the same headings: when you open a file, read the record's matching section too.

- [deployment.md](deployment.md): when a tool is missing or blocked, a call pauses, a connection is rejected, a client needs an Executor entry, or before adding a connection, setting a policy, or upgrading Executor. Deployment, toolkits, clients, the CLI, and the admin procedures.
- [connections.md](connections.md): when you need one connection's auth, policy, notes, or identity, before reconnecting a connection, or before approving an API's reads one by one. Tool addresses, read-only approvals, and each provider's quirks.
- [references/execute-recipes.md](references/execute-recipes.md): recipes inside `execute`: Gmail bodies, Granola meetings, Notion page edits and HTML blocks, batched Linear work, parallel calls.

## New apps and APIs become connections

A new API or app, whether it takes a key (a judgment model, a SaaS API) or an OAuth sign-in (Google Drive), becomes an Executor connection, built from the vendor's OpenAPI spec or Google's Discovery document when one exists. Toolkit policies then scope who may call it, and both `execute` and no-model scripts (the CLI's script key, below) reach it. It replaces a key in a bot's `.env`, a vendor SDK, a community MCP server or plugin, and the harness's own hosted connector for that app. The facts file's **New connections** names who adds it and how the request reaches them. When that is you, add it as [deployment.md](deployment.md) § Adding a connection says; otherwise hand it over as that line says, and the work that needs it waits.

## An empty toolkit

When the `executor-calls` skill's search finds no connection at all, probe the toolkit in one `execute` with the nouns the facts file's **Empty toolkit** gives. Every probe empty means the toolkit is empty: hand it to the bot **Empty toolkit** names, and the work that needs it waits.

## Scripts with no model: the CLI with the script key

A script with no model calls a tool through the Executor CLI:

    executor call --base-url <executorUrl> tools <integration> user <connection> <op...> @<input.json> > <result.json>

- `<executorUrl>` is the facts file's `executorUrl`.
- Read the key from `~/.config/executor/script-api-key` (inside Hermes, the bot's own home) and pass it as `EXECUTOR_API_KEY` only in the child process's environment.
- Always pass `--base-url`, so a saved CLI profile cannot take priority.
- Pass the input as `@<file>` and send stdout to a file. On a pipe, CLI 1.6.10 stops after the first 65,536 bytes and still exits 0.
- Keep the key out of output, command lines, logs and files.
- When the facts file's **Scripts with no model** names a script of the user's that already does this, copy it.

`executor call` runs under the user's account-level policies, not a toolkit's rows, so a write a bot's toolkit approves can pause there with nothing on stdout. A call the toolkit's rules should decide goes through the toolkit with the same key: write the `execute` code to a `.ts` file and run `python3 -I scripts/executor-toolkit-exec <toolkit> <file.ts>` from this skill's folder. Done when it prints the call's result. Exit 2 means the call paused, and the pause ends with the script: a write that waits for the user's approval goes through your client's `execute`, where the `executor-calls` skill's paused-call steps apply.
