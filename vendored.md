# Vendored skills

These skills were copied in from upstream repos and change here only where something breaks, as `.agents/skills/AGENTS.md` says. Each row says where a skill came from and the upstream commit it was last brought up to. The `updating-vendored` skill in `.agents/skills/` walks through bringing in upstream changes, and bumps the commit here when they are in.

The three repo sources are MIT licensed; the copies listed at the end keep their own licence file where upstream has one. `dataviz` and `simplify` are copied from skills Claude Code bundles, which ship with no licence file; they stay under Anthropic's terms, not this repo's MIT licence. Its palette checker carries Color.js's MIT notice in `scripts/validate_palette.py`. Their licence texts are kept word for word in [`licenses/`](./licenses/): [mattpocock/skills](./licenses/mattpocock.txt), [cursor/plugins pstack](./licenses/pstack.txt), [cursor/plugins cursor-team-kit](./licenses/cursor-team-kit.txt), and [DietrichGebert/ponytail](./licenses/ponytail.txt).

| Skill | Here | Source | Upstream path | Last synced |
| --- | --- | --- | --- | --- |
| automate-me | `skills/knowledge/automate-me` | cursor/plugins | `pstack/skills/automate-me` | `41e4009` |
| autonomous-run | `skills/reasoning/autonomous-run` | cursor/plugins | `pstack/skills/poteto-mode/playbooks/autonomous-run.md` | `41e4009` |
| check-compiler-errors | `.agents/skills/check-compiler-errors` | cursor/plugins | `cursor-team-kit/skills/check-compiler-errors` | `ab87fbc` |
| ci-watcher (subagent) | `subagents/claude/ci-watcher.md`, `subagents/codex/ci-watcher.toml` | cursor/plugins | `cursor-team-kit/agents/ci-watcher.md` | `ab87fbc` |
| control-cli | `.agents/skills/control-cli` | cursor/plugins | `cursor-team-kit/skills/control-cli` | `ab87fbc` |
| control-ui | `.agents/skills/control-ui` | cursor/plugins | `cursor-team-kit/skills/control-ui` | `ab87fbc` |
| ctk-weekly-review | `.agents/skills/ctk-weekly-review` | cursor/plugins | `cursor-team-kit/skills/weekly-review` | `ab87fbc` |
| dataviz | `skills/engineering/dataviz` | Claude Code (bundled skill) | `dataviz` | `2.1.312` |
| deslop | `.agents/skills/deslop` | cursor/plugins | `cursor-team-kit/skills/deslop` | `ab87fbc` |
| fix-ci | `.agents/skills/fix-ci` | cursor/plugins | `cursor-team-kit/skills/fix-ci` | `ab87fbc` |
| fix-merge-conflicts | `.agents/skills/fix-merge-conflicts` | cursor/plugins | `cursor-team-kit/skills/fix-merge-conflicts` | `ab87fbc` |
| get-pr-comments | `.agents/skills/get-pr-comments` | cursor/plugins | `cursor-team-kit/skills/get-pr-comments` | `ab87fbc` |
| loop-me | `skills/reasoning/loop-me` | mattpocock/skills | `skills/in-progress/loop-me` | `6f7f783` |
| loop-on-ci | `.agents/skills/loop-on-ci` | cursor/plugins | `cursor-team-kit/skills/loop-on-ci` | `ab87fbc` |
| make-pr-easy-to-review | `.agents/skills/make-pr-easy-to-review` | cursor/plugins | `cursor-team-kit/skills/make-pr-easy-to-review` | `ab87fbc` |
| new-branch-and-pr | `.agents/skills/new-branch-and-pr` | cursor/plugins | `cursor-team-kit/skills/new-branch-and-pr` | `ab87fbc` |
| no-inline-imports (rule) | `rules/core.md` § Code | cursor/plugins | `cursor-team-kit/rules/no-inline-imports.mdc` | `ab87fbc` |
| ponytail | `skills/engineering/ponytail` | DietrichGebert/ponytail | `skills/ponytail` | `ebd8654` |
| ponytail-audit | `skills/engineering/ponytail-audit` | DietrichGebert/ponytail | `skills/ponytail-audit` | `ebd8654` |
| ponytail-debt | `skills/engineering/ponytail-debt` | DietrichGebert/ponytail | `skills/ponytail-debt` | `ebd8654` |
| ponytail-gain | `skills/engineering/ponytail-gain` | DietrichGebert/ponytail | `skills/ponytail-gain` | `ebd8654` |
| ponytail-help | `skills/engineering/ponytail-help` | DietrichGebert/ponytail | `skills/ponytail-help` | `ebd8654` |
| ponytail-review | `skills/engineering/ponytail-review` | DietrichGebert/ponytail | `skills/ponytail-review` | `ebd8654` |
| pr-review-canvas | `.agents/skills/pr-review-canvas` | cursor/plugins | `cursor-team-kit/skills/pr-review-canvas` | `ab87fbc` |
| recall | `skills/knowledge/recall` | cursor/plugins | `pstack/skills/recall` | `2f87c85` |
| reflect | `skills/knowledge/reflect` | cursor/plugins | `pstack/skills/reflect` | `41e4009` |
| review-and-ship | `.agents/skills/review-and-ship` | cursor/plugins | `cursor-team-kit/skills/review-and-ship` | `ab87fbc` |
| run-smoke-tests | `.agents/skills/run-smoke-tests` | cursor/plugins | `cursor-team-kit/skills/run-smoke-tests` | `ab87fbc` |
| simplify | `skills/engineering/simplify` | Claude Code (built-in command) | `simplify` | `2.1.317` |
| thermo-nuclear-code-quality-review | `.agents/skills/thermo-nuclear-code-quality-review` | cursor/plugins | `cursor-team-kit/skills/thermo-nuclear-code-quality-review` | `ab87fbc` |
| thermo-nuclear-code-quality-review (subagent) | `subagents/claude/thermo-nuclear-code-quality-review.md`, `subagents/codex/thermo-nuclear-code-quality-review.toml` | cursor/plugins | `cursor-team-kit/agents/thermo-nuclear-code-quality-review.md` | `ab87fbc` |
| typescript-exhaustive-switch (rule) | `.agents/skills/typescript-best-practices` (Exhaustiveness row) | cursor/plugins | `cursor-team-kit/rules/typescript-exhaustive-switch.mdc` | `ab87fbc` |
| verify-this | `.agents/skills/verify-this` | cursor/plugins | `cursor-team-kit/skills/verify-this` | `ab87fbc` |
| what-did-i-get-done | `.agents/skills/what-did-i-get-done` | cursor/plugins | `cursor-team-kit/skills/what-did-i-get-done` | `ab87fbc` |
| workflow-from-chats | `.agents/skills/workflow-from-chats` | cursor/plugins | `cursor-team-kit/skills/workflow-from-chats` | `ab87fbc` |
| writing-beats | `skills/knowledge/writing-beats` | mattpocock/skills | `skills/in-progress/writing-beats` | `6f7f783` |
| writing-fragments | `skills/knowledge/writing-fragments` | mattpocock/skills | `skills/in-progress/writing-fragments` | `6f7f783` |
| writing-shape | `skills/knowledge/writing-shape` | mattpocock/skills | `skills/in-progress/writing-shape` | `6f7f783` |

pstack's other skills and playbooks come from its plugin, as `rules/personal.md` says. A pstack row stays here only while its copy holds an edit of this repo's beyond names and paths: `automate-me` authors through Pocock's `writing-for-agents`, `autonomous-run` turns some mid-run fixes into proposals, `recall` reads this repo's `transcripts.md`, and `reflect` lands an approved edit by its repo's rule. `autonomous-run` is a playbook inside pstack's `poteto-mode` skill, not a skill of its own, so its frontmatter is this repo's.

The cursor-team-kit rows come from Cursor's `cursor-team-kit` plugin, not pstack, so their licence is `licenses/cursor-team-kit.txt`. Each skill's frontmatter adds `license` and `metadata` naming that origin. They stay in the private source repo, so the published copy carries their rows without their folders; an update in the published copy skips a row whose folder is missing. Upstream's `weekly-review` is `ctk-weekly-review` here, since the user has a `weekly-review` of their own. These are the changes to upstream's text, each where it breaks outside Cursor; keep them when refreshing:

- `pr-review-canvas` opens its page in a browser, or gives the user the URL, in place of Cursor's in-app browser.
- `workflow-from-chats` reads "recent agent chats" for "recent Cursor chats" in its description, and its Scope adds a line that points at the `recall` skill's `transcripts.md`.
- `ci-watcher`'s `model: fast` is Claude Code's `model: haiku` and Codex's `model_reasoning_effort = "low"`; its `is_background: true` is Claude Code's `background: true`, and Codex has no such field.
- `thermo-nuclear-code-quality-review` (subagent) names Claude Code's `Agent` tool and its `general-purpose` and `Explore` agents, or Codex's `spawn_agent` and its `worker` and `explorer` agents, for Cursor's `Task` tool and its `shell` and `explore` types, and drops "in the cursor-team-kit plugin".
- Each subagent is one file per harness, in the format that harness reads: a Markdown file with frontmatter for Claude Code, a TOML file with `developer_instructions` for Codex. `subagents/AGENTS.md` says how they load.
- The two `.mdc` rules are not copied. `rules/core.md` § Code's imports line states `no-inline-imports` in this repo's words; `typescript-best-practices`' Exhaustiveness row already states `typescript-exhaustive-switch`.

`skills/knowledge/recall/transcripts.md` is this repo's own: upstream's `SKILL.md` names Cursor's transcript path, and ours points at this file instead. Keep it when refreshing.

## Third-party skills kept as copies

These are upstream's text, copied in rather than pinned in `skills-lock.json`, and refreshed by hand. `notion-cli` keeps two local notes in its `ntn api` section (close stdin on every `-d` call, and send `position` with a block insert); keep them when refreshing. `guided-review` has no `guided-plan` pointer and no Identity section, and proposes its install rather than running it; keep these fixes when refreshing.

| Skill | Upstream |
|---|---|
| notion-cli | makenotion/skills |
| asd-ste100 | plannotator/write-better, `skills/<name>/` at `8f0ed39`; MIT (`LICENSE`) |
| guided-review | plannotator/guides, `skills/guided-review/` at `3fc8c84`; no licence file |

## Third-party code inside the user's skills

`posthog-replay-watch`'s `scripts/vendor/rrweb.min.js` and `scripts/vendor/rrweb.min.css` are `dist/rrweb.min.js` and `dist/rrweb.min.css` from npm `rrweb@2.0.0-alpha.4` (rrweb-io/rrweb), byte for byte. rrweb is MIT licensed; its licence text is kept word for word in [`licenses/rrweb.txt`](./licenses/rrweb.txt). To refresh, swap both files for one release's pair and update the version here.
