---
name: pstack-on-hermes
description: "Use when about to follow any pstack: skill on a Hermes bot."
---

# pstack on Hermes

pstack skills use Cursor names. Map each one with the tables below; drop a Cursor field that has no row, and say so. `<pstack>` is `<HERMES_HOME>/plugins/pstack`. A row marked _untested_ has not run yet.

Repo work (editing a repo, running its app, touching a PR) goes to a **T3 thread**, started as the `t3-code-agents` skill says. On a bot without that skill, no row below that names a T3 thread applies: do repo work the way the bot's own skills say, and give every other step that needs a T3 thread, cloud-agent steps included, the `Skipped in Hermes:` line from Cursor-only features. Reading, judgment and prose stay on the bot, in `delegate_task` children.

## Skills and subagents

| Cursor | Hermes |
| --- | --- |
| Run another pstack skill (`/<name>`, or its name in bold) | `skill_view("pstack:<name>")`; a playbook is `skill_view("pstack:poteto-mode", file_path="playbooks/<title>.md")`. Always use the `pstack:` name, since a bare name may load a different skill of that name, or nothing. Tell the user to type `/pstack:<name>` in this chat; a T3 thread takes the provider's form from Starting a pstack skill in a T3 thread. |
| The worker.md kickoff | The brief's first line, `Read <pstack>/skills/poteto-mode/worker.md before anything else.`, as an absolute path. A T3 thread reads its host's copy, under `~/.claude/plugins/cache/cursor-plugins/pstack/<version>/`. A path without the version folder does not resolve, so `ls` the cache for the version before writing it. |
| `poteto-agent`, `comment-sicko` | Hermes loads no plugin agents. After the worker.md line, the brief says `Read <pstack>/agents/<name>.md and act as it says.` _untested_ |
| `environment: "cloud"` | A T3 thread, as Cloud agents says. _untested_ |
| `cloud_base_branch: <b>` | `workspaceStrategy.baseRef: "origin/<b>"` in the `t3-code-agents` start script. _untested_ |
| `run_in_background: true` | Omit. A top-level `delegate_task` reports between turns, so end your turn. _untested_ |

## Starting a pstack skill in a T3 thread

pstack skills set `disable-model-invocation: true`, so a thread runs one only when its `message` begins with the provider's invocation:

| Thread provider | `message` begins with |
| --- | --- |
| Claude (`claudeAgent`) | `/pstack:poteto-mode <goal>` |
| Codex (`codex`) | `$pstack:poteto-mode <goal>` |

Codex ignores the `/` form: the thread runs without the skill and reports no error. Check a Codex load in the rollout, not in the model's answer, which a cheap model gets wrong. On the thread's host, run `grep -l 'Bundled skills live at' ~/.codex/sessions/<yyyy>/<mm>/<dd>/rollout-*.jsonl` for the day the thread started; the file whose line 1 `cwd` is the thread's worktree must match, and no match means the skill was not injected. Grep for a line of the skill's body, because the message itself names the skill and always matches.

When a thread reports the command is not installed, add `Read <pstack>/skills/<name>/SKILL.md and follow it.` to the brief, with `<pstack>` the host's cache path from the worker.md row (`~/.codex/plugins/cache/cursor-plugins/pstack/<version>/` for a Codex thread).

## Cloud agents

With the `t3-code-agents` skill, a cloud-agent step is not a skip: start a T3 thread as that skill says, with these changes. _untested_

- Set `repo`, and `machine` to a machine that carries pstack. The user's facts file, which `t3-code-agents` reads, says which do.
- Name in the `message` the branch or commit the worker checks out.
- Give each thread its own `title` and `requestId`, such as `<task> <n>` and `<message id>-<n>`: the start script hands back a same-title thread from the last 15 minutes instead of starting a new one.
- The brief names `/tmp/proof-<branch>/` for the thread's proof files (screenshots, video, logs) and asks the final message to list them. Copy them back with your report, as `t3-code-agents` says (Work that needs ssh).
- A brief for code work says to push each finished unit before the next: a replacement thread starts in a new worktree that holds only pushed commits.

## Models

| Cursor | Hermes |
| --- | --- |
| A pstack role or model slug, such as `claude-opus-5-5-xhigh[-fast]` or `opus high` | The `delegate_task` `option` whose description names that role after `pstack:`. The descriptions are already in context, so there is no `pstack-models.mdc` to read. A role no description names takes the option for the skill's default slug, such as `opus-5.5-xhigh`. Drop `-fast`. _untested_ |
| A `gemini-*` slug, `auto`, or `inherit-parent` | Omit `option`, so the child runs on the bot's model, and say so. _untested_ |
| A slug for a T3 thread | `model: { provider: "claudeAgent", model, options: { effort } }`, the id from `orchestrator_capabilities`. A Gemini seat, `auto`, or `inherit-parent` takes `claude-opus-5-5` at `xhigh`. _untested_ |

## setup-pstack

Follow its steps with these changes. _untested_

- Detect: the models are the option names in `delegation.backends.model_map.options` in `<HERMES_HOME>/config.yaml`, each with its `model` and `reasoning_effort`.
- Write: only the option descriptions, by moving a role's `pstack:` line from one option's description to another's. Every bot on the install shares these options, so the write waits for the user's yes. Then `hermes -p <bot> config set` writes it to each bot, and new sessions see it.

## Paths

| Cursor | Hermes |
| --- | --- |
| `.cursor/rules/*.mdc`, always-applied rules | In a repo, its `AGENTS.md`, which a T3 thread reads. _untested_ |
| `.cursor/skills/` | The repo's skill folder, such as `.agents/skills/`, written from a T3 thread. _untested_ |
| `~/.cursor/skills/`, `/create-skill` | `skill_manage`. It changes a live bot, so it waits for the user's yes. _untested_ |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `<pstack>/`, `<pstack>/plugin.json`. |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | `<pstack>/<path>` when that file exists. Give the user the URL when they need a link. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `session_search`. Sessions are per profile, so "this workspace" is this profile, narrowed by `query`. |
| `.cursor/worktrees/` | A T3 thread's `worktreePath` (`t3_thread_read`), on its host. _untested_ |

## Cursor-only features

Hermes has no Cursor Automations, Bugbot, Custom Modes, built-in PR tool, or Cursor-hosted agent (its dashboard, VM, or Cloud MCP). When a step needs one, write one line, `Skipped in Hermes: <step>. <reason>.`, and go on to the next step. When a later step needs what the skipped step made, leave a placeholder and name it in the line.

| Cursor | Hermes |
| --- | --- |
| A scheduled routine | A cron job, on the user's go: `cronjob_manage` with the schedule, the prompt, and `skills: ["pstack:<name>"]`. _untested_ |
| `/loop` | Only the user can type `/loop`, so give them the line. Unattended work gets a cron job; an event, such as CI, gets a background watcher with `notify: true`. _untested_ |
| A Custom Mode | The user starts each task with `/pstack:poteto-mode` in this chat; a T3 thread's `message` begins with the provider's invocation from Starting a pstack skill in a T3 thread. Write no line. |
| Bugbot | A T3 thread triages its PR comments as ordinary review threads. _untested_ |
| `/deslop`, `control-ui`, `control-cli` | A T3 thread loads these from its host's installed skills; where the host has none, skip with the line. |
| A built-in PR tool | A T3 thread runs the step's forge command, such as `gh pr create`. That is not a skip, so write no line. _untested_ |

Adapted from pstack's `docs/harness/claude-code.md` (MIT, Lauren Tan).
