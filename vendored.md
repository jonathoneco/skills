# Vendored skills

These skills were copied in from upstream repos and change here only where something breaks, as `.agents/skills/AGENTS.md` says. Each row says where a skill came from and the upstream commit it was last brought up to. The `updating-vendored` skill in `.agents/skills/` walks through bringing in upstream changes, and bumps the commit here when they are in.

The three repo sources are MIT licensed; the copies listed at the end keep their own licence file where upstream has one. `dataviz` and `simplify` are copied from skills Claude Code bundles, which ship with no licence file; they stay under Anthropic's terms, not this repo's MIT licence. Its palette checker carries Color.js's MIT notice in `scripts/validate_palette.py`. Their licence texts are kept word for word in [`licenses/`](./licenses/): [mattpocock/skills](./licenses/mattpocock.txt), [cursor/plugins pstack](./licenses/pstack.txt), [cursor/plugins cursor-team-kit](./licenses/cursor-team-kit.txt), and [DietrichGebert/ponytail](./licenses/ponytail.txt).

| Skill | Here | Source | Upstream path | Last synced |
| --- | --- | --- | --- | --- |
| architect | `skills/engineering/architect` | cursor/plugins | `pstack/skills/architect` | `41e4009` |
| arena | `skills/reasoning/arena` | cursor/plugins | `pstack/skills/arena` | `41e4009` |
| automate-me | `skills/knowledge/automate-me` | cursor/plugins | `pstack/skills/automate-me` | `41e4009` |
| autonomous-run | `skills/reasoning/autonomous-run` | cursor/plugins | `pstack/skills/poteto-mode/playbooks/autonomous-run.md` | `41e4009` |
| benchmark-checklist | `skills/engineering/benchmark-checklist` | cursor/plugins | `pstack/skills/benchmark-checklist` | `41e4009` |
| blast-radius | `skills/engineering/blast-radius` | cursor/plugins | `pstack/skills/blast-radius` | `41e4009` |
| bro | `skills/reasoning/bro` | cursor/plugins | `pstack/skills/bro` | `41e4009` |
| check-compiler-errors | `.agents/skills/check-compiler-errors` | cursor/plugins | `cursor-team-kit/skills/check-compiler-errors` | `ab87fbc` |
| ci-watcher (subagent) | `subagents/claude/ci-watcher.md`, `subagents/codex/ci-watcher.toml` | cursor/plugins | `cursor-team-kit/agents/ci-watcher.md` | `ab87fbc` |
| control-cli | `.agents/skills/control-cli` | cursor/plugins | `cursor-team-kit/skills/control-cli` | `ab87fbc` |
| control-ui | `.agents/skills/control-ui` | cursor/plugins | `cursor-team-kit/skills/control-ui` | `ab87fbc` |
| correct | `skills/engineering/correct` | cursor/plugins | `pstack/skills/correct` | `41e4009` |
| create-verification-skill | `skills/engineering/create-verification-skill` | cursor/plugins | `pstack/skills/create-verification-skill` | `41e4009` |
| ctk-weekly-review | `.agents/skills/ctk-weekly-review` | cursor/plugins | `cursor-team-kit/skills/weekly-review` | `ab87fbc` |
| dataviz | `skills/engineering/dataviz` | Claude Code (bundled skill) | `dataviz` | `2.1.312` |
| deslop | `.agents/skills/deslop` | cursor/plugins | `cursor-team-kit/skills/deslop` | `ab87fbc` |
| eval | `skills/reasoning/eval` | cursor/plugins | `pstack/skills/poteto-mode/playbooks/eval.md` | `41e4009` |
| figure-it-out | `skills/reasoning/figure-it-out` | cursor/plugins | `pstack/skills/figure-it-out` | `41e4009` |
| fix-ci | `.agents/skills/fix-ci` | cursor/plugins | `cursor-team-kit/skills/fix-ci` | `ab87fbc` |
| fix-merge-conflicts | `.agents/skills/fix-merge-conflicts` | cursor/plugins | `cursor-team-kit/skills/fix-merge-conflicts` | `ab87fbc` |
| get-pr-comments | `.agents/skills/get-pr-comments` | cursor/plugins | `cursor-team-kit/skills/get-pr-comments` | `ab87fbc` |
| hillclimb | `skills/reasoning/hillclimb` | cursor/plugins | `pstack/skills/poteto-mode/playbooks/hillclimb.md` | `41e4009` |
| interrogate | `skills/reasoning/interrogate` | cursor/plugins | `pstack/skills/interrogate` | `41e4009` |
| loop-me | `skills/reasoning/loop-me` | mattpocock/skills | `skills/in-progress/loop-me` | `6f7f783` |
| loop-on-ci | `.agents/skills/loop-on-ci` | cursor/plugins | `cursor-team-kit/skills/loop-on-ci` | `ab87fbc` |
| maintain-verification-skill | `skills/engineering/maintain-verification-skill` | cursor/plugins | `pstack/skills/maintain-verification-skill` | `41e4009` |
| make-pr-easy-to-review | `.agents/skills/make-pr-easy-to-review` | cursor/plugins | `cursor-team-kit/skills/make-pr-easy-to-review` | `ab87fbc` |
| new-branch-and-pr | `.agents/skills/new-branch-and-pr` | cursor/plugins | `cursor-team-kit/skills/new-branch-and-pr` | `ab87fbc` |
| no-comments | `skills/engineering/no-comments` | cursor/plugins | `pstack/skills/no-comments` | `41e4009` |
| no-inline-imports (rule) | `rules/core.md` § Code | cursor/plugins | `cursor-team-kit/rules/no-inline-imports.mdc` | `ab87fbc` |
| perf-issue | `skills/engineering/perf-issue` | cursor/plugins | `pstack/skills/poteto-mode/playbooks/perf-issue.md` | `41e4009` |
| ponytail | `skills/engineering/ponytail` | DietrichGebert/ponytail | `skills/ponytail` | `ebd8654` |
| ponytail-audit | `skills/engineering/ponytail-audit` | DietrichGebert/ponytail | `skills/ponytail-audit` | `ebd8654` |
| ponytail-debt | `skills/engineering/ponytail-debt` | DietrichGebert/ponytail | `skills/ponytail-debt` | `ebd8654` |
| ponytail-gain | `skills/engineering/ponytail-gain` | DietrichGebert/ponytail | `skills/ponytail-gain` | `ebd8654` |
| ponytail-help | `skills/engineering/ponytail-help` | DietrichGebert/ponytail | `skills/ponytail-help` | `ebd8654` |
| ponytail-review | `skills/engineering/ponytail-review` | DietrichGebert/ponytail | `skills/ponytail-review` | `ebd8654` |
| pr-review-canvas | `.agents/skills/pr-review-canvas` | cursor/plugins | `cursor-team-kit/skills/pr-review-canvas` | `ab87fbc` |
| principle-attack-the-premise | `skills/reasoning/principle-attack-the-premise` | cursor/plugins | `pstack/skills/principle-attack-the-premise` | `41e4009` |
| principle-boundary-discipline | `skills/reasoning/principle-boundary-discipline` | cursor/plugins | `pstack/skills/principle-boundary-discipline` | `41e4009` |
| principle-build-the-lever | `skills/reasoning/principle-build-the-lever` | cursor/plugins | `pstack/skills/principle-build-the-lever` | `41e4009` |
| principle-encode-lessons-in-structure | `skills/reasoning/principle-encode-lessons-in-structure` | cursor/plugins | `pstack/skills/principle-encode-lessons-in-structure` | `41e4009` |
| principle-exhaust-the-design-space | `skills/reasoning/principle-exhaust-the-design-space` | cursor/plugins | `pstack/skills/principle-exhaust-the-design-space` | `41e4009` |
| principle-experience-first | `skills/reasoning/principle-experience-first` | cursor/plugins | `pstack/skills/principle-experience-first` | `41e4009` |
| principle-explain-the-number | `skills/reasoning/principle-explain-the-number` | cursor/plugins | `pstack/skills/principle-explain-the-number` | `41e4009` |
| principle-fix-root-causes | `skills/reasoning/principle-fix-root-causes` | cursor/plugins | `pstack/skills/principle-fix-root-causes` | `41e4009` |
| principle-foundational-thinking | `skills/reasoning/principle-foundational-thinking` | cursor/plugins | `pstack/skills/principle-foundational-thinking` | `41e4009` |
| principle-guard-the-context-window | `skills/reasoning/principle-guard-the-context-window` | cursor/plugins | `pstack/skills/principle-guard-the-context-window` | `41e4009` |
| principle-laziness-protocol | `skills/reasoning/principle-laziness-protocol` | cursor/plugins | `pstack/skills/principle-laziness-protocol` | `41e4009` |
| principle-make-operations-idempotent | `skills/reasoning/principle-make-operations-idempotent` | cursor/plugins | `pstack/skills/principle-make-operations-idempotent` | `41e4009` |
| principle-migrate-callers-then-delete-legacy-apis | `skills/reasoning/principle-migrate-callers-then-delete-legacy-apis` | cursor/plugins | `pstack/skills/principle-migrate-callers-then-delete-legacy-apis` | `41e4009` |
| principle-minimize-reader-load | `skills/reasoning/principle-minimize-reader-load` | cursor/plugins | `pstack/skills/principle-minimize-reader-load` | `41e4009` |
| principle-model-the-domain | `skills/reasoning/principle-model-the-domain` | cursor/plugins | `pstack/skills/principle-model-the-domain` | `41e4009` |
| principle-never-block-on-the-human | `skills/reasoning/principle-never-block-on-the-human` | cursor/plugins | `pstack/skills/principle-never-block-on-the-human` | `41e4009` |
| principle-outcome-oriented-execution | `skills/reasoning/principle-outcome-oriented-execution` | cursor/plugins | `pstack/skills/principle-outcome-oriented-execution` | `41e4009` |
| principle-prove-it-works | `skills/reasoning/principle-prove-it-works` | cursor/plugins | `pstack/skills/principle-prove-it-works` | `41e4009` |
| principle-redesign-from-first-principles | `skills/reasoning/principle-redesign-from-first-principles` | cursor/plugins | `pstack/skills/principle-redesign-from-first-principles` | `41e4009` |
| principle-separate-before-serializing-shared-state | `skills/reasoning/principle-separate-before-serializing-shared-state` | cursor/plugins | `pstack/skills/principle-separate-before-serializing-shared-state` | `41e4009` |
| principle-sequence-verifiable-units | `skills/reasoning/principle-sequence-verifiable-units` | cursor/plugins | `pstack/skills/principle-sequence-verifiable-units` | `41e4009` |
| principle-subtract-before-you-add | `skills/reasoning/principle-subtract-before-you-add` | cursor/plugins | `pstack/skills/principle-subtract-before-you-add` | `41e4009` |
| principle-test-behavior-not-implementation | `skills/reasoning/principle-test-behavior-not-implementation` | cursor/plugins | `pstack/skills/principle-test-behavior-not-implementation` | `41e4009` |
| principle-type-system-discipline | `skills/reasoning/principle-type-system-discipline` | cursor/plugins | `pstack/skills/principle-type-system-discipline` | `41e4009` |
| recall | `skills/knowledge/recall` | cursor/plugins | `pstack/skills/recall` | `2f87c85` |
| refactoring | `skills/engineering/refactoring` | cursor/plugins | `pstack/skills/poteto-mode/playbooks/refactoring.md` | `41e4009` |
| reflect | `skills/knowledge/reflect` | cursor/plugins | `pstack/skills/reflect` | `41e4009` |
| review-and-ship | `.agents/skills/review-and-ship` | cursor/plugins | `cursor-team-kit/skills/review-and-ship` | `ab87fbc` |
| run-smoke-tests | `.agents/skills/run-smoke-tests` | cursor/plugins | `cursor-team-kit/skills/run-smoke-tests` | `ab87fbc` |
| show-me-your-work | `skills/reasoning/show-me-your-work` | cursor/plugins | `pstack/skills/show-me-your-work` | `41e4009` |
| simplify | `skills/engineering/simplify` | Claude Code (built-in command) | `simplify` | `2.1.317` |
| swarm | `skills/reasoning/swarm` | cursor/plugins | `pstack/skills/swarm` | `41e4009` |
| technical-writing | `skills/knowledge/technical-writing` | cursor/plugins | `pstack/skills/technical-writing` | `41e4009` |
| thermo-nuclear-code-quality-review | `.agents/skills/thermo-nuclear-code-quality-review` | cursor/plugins | `cursor-team-kit/skills/thermo-nuclear-code-quality-review` | `ab87fbc` |
| thermo-nuclear-code-quality-review (subagent) | `subagents/claude/thermo-nuclear-code-quality-review.md`, `subagents/codex/thermo-nuclear-code-quality-review.toml` | cursor/plugins | `cursor-team-kit/agents/thermo-nuclear-code-quality-review.md` | `ab87fbc` |
| trace-forensics | `skills/engineering/trace-forensics` | cursor/plugins | `pstack/skills/poteto-mode/playbooks/trace-forensics.md`, `pstack/skills/poteto-mode/playbooks/runtime-forensics.md` | `41e4009` |
| typescript-best-practices | `skills/engineering/typescript-best-practices` | cursor/plugins | `pstack/skills/typescript-best-practices` | `41e4009` |
| typescript-exhaustive-switch (rule) | `skills/engineering/typescript-best-practices` (Exhaustiveness row) | cursor/plugins | `cursor-team-kit/rules/typescript-exhaustive-switch.mdc` | `ab87fbc` |
| unslop | `skills/knowledge/unslop` | cursor/plugins | `pstack/skills/unslop` | `41e4009` |
| verify-this | `.agents/skills/verify-this` | cursor/plugins | `cursor-team-kit/skills/verify-this` | `ab87fbc` |
| what-did-i-get-done | `.agents/skills/what-did-i-get-done` | cursor/plugins | `cursor-team-kit/skills/what-did-i-get-done` | `ab87fbc` |
| why | `skills/engineering/why` | cursor/plugins | `pstack/skills/why` | `41e4009` |
| workflow-from-chats | `.agents/skills/workflow-from-chats` | cursor/plugins | `cursor-team-kit/skills/workflow-from-chats` | `ab87fbc` |
| writing-beats | `skills/knowledge/writing-beats` | mattpocock/skills | `skills/in-progress/writing-beats` | `6f7f783` |
| writing-fragments | `skills/knowledge/writing-fragments` | mattpocock/skills | `skills/in-progress/writing-fragments` | `6f7f783` |
| writing-shape | `skills/knowledge/writing-shape` | mattpocock/skills | `skills/in-progress/writing-shape` | `6f7f783` |

`skills/engineering/no-comments/references/comment-sicko.md` is pstack's `pstack/agents/comment-sicko.md` at `41e4009`, the subagent `no-comments` briefs; Cursor ran it as a custom agent type.

Six of these rows are playbooks inside pstack's `poteto-mode` skill, not skills of their own: autonomous-run, eval, hillclimb, perf-issue, refactoring and trace-forensics. A playbook has no frontmatter, so theirs is this repo's. `skills/engineering/trace-forensics/SKILL.md` holds both of its playbooks: `trace-forensics.md`, then `runtime-forensics.md` as its `## Runtime forensics` section. `arena` and `swarm` leave out upstream's `disable-model-invocation: true`, since pstack's `poteto-mode` routes to them by name (fan-out, bakeoff); keep that when refreshing.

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
