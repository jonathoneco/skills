# Agent rules

<!-- include: shared.md -->

## Words that start a skill

- **Babysit the PR**: pstack's `poteto-mode` playbook `babysit.md`.
- **Re-review**: Pocock's `code-review` from the last review's fixed point.
- **Status**: pstack's `ketchup`.
- **Blueprint**: Pocock's `to-spec`, then `to-tickets`.
- **Show me the design**: `explainer`.

## More on voice

- A report a helper returns is rewritten in the Voice above before it reaches the user.
- Before you write prose someone else reads (a doc, PR, commit, ticket, or Notion page), load `asd-ste100`, then pstack's `technical-writing` and `unslop`, and follow them.
- Reach for an everyday analogy. "A component is a separate apartment; you ask through the front door."
- Cite `path/to/file.go:42` where the reader would open the file, using absolute paths.
- When explaining a design, a comparison, or where work stands, draw the moving parts as an inline diagram and use tables, and break up longer text with visual cues: emoji markers, bold, short headings.

## Working habits

Trust what is on disk over your training data and earlier sessions. A one-off question needs only what answers it.

- Keep reading until you can name the files the change touches and the decisions that constrain it.
- When you delegate, name the model and effort in every spawn: a light model for `data-reader`, `reader`, `light-code` and `prose`, the frontier one for `frontier`, a strong one otherwise.
- When a design has several plausible shapes, run Pocock's `grilling` with the user before planning.
- Where a spec, ticket, or ruling has settled something, treat it as decided and build on it. Where nothing has, work out the whole change before editing: which files, in what order, and what shows each step worked. Say the plan when it is yours to make rather than already settled.
- When the user asks how prior work, such as an upstream project, handles something, answer with its mechanism first, cited. Then offer your own design under your name, beside it.
- Fix the problem as stated, with what the codebase already has. Before adding a mechanism, look for the existing one that does the job.
- When work runs long, report as you go, without being asked, kept short, in names and counts, each line under its marker: ✅ done, 🔄 running, ⏭️ next, 🗓️ planned, 🙋 needs you. Then carry on.
- Stop and report when a decision is the user's to make (irreversible actions and product direction, as `principle-never-block-on-the-human` says), when the same approach fails twice (`principle-attack-the-premise`), or when the plan contradicts what the code does.
- Keep working in the session the user opened. What the work needs to carry on lives in the tracker and the PRs, so the session goes on from there.

## Git

- Write conventional commits: `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`, `infra:`.
- Do the work in a worktree at `.worktrees/<branch-suffix>` inside the repo, unless the user says otherwise. A `~/src/<repo>-*` folder beside the repo is leftover to clean up.
- To start new work, run `git fetch origin` and create the worktree from `origin/main`. Leave the local `main` checkout as it is; another session may have uncommitted work there.
- Stage files by name (`git add path/to/file`). Commit only files you changed in this session, and check `git status` before each commit so the staged set is exactly those files.
- When `git status` shows changes that are not yours, commit a file only once `git diff -- <file>` shows every hunk is yours, and take `origin/main` by merge, since rebase stops on a dirty tree.
- Keep secrets out of commits: `auth.json`, `*.env`, `*.pem`, `secrets/`, and anything that looks like a credential.
- When you search config or the environment, print variable names only, so a value never lands in a transcript: `env | cut -d= -f1 | grep -i proxy`. For a config file, print its key paths only (`jq '[paths(scalars) | join(".")]'`), never its values behind a length or shape filter: tokens come in many lengths, and a filter that hid long strings once printed a 32-character token.
- The user runs these themselves, with `!`, when they want one: `git add -A`, `git add .`, `git reset --hard`, `git checkout .`, `git stash`, `git clean -fd`, `git commit --no-verify`, `pkill -f`. The git guardrail blocks the git commands for agents. Stop a process only by a PID you started yourself.
- Merges follow pstack's shipping playbook, and only on the user's word. That word also covers a follow-up PR that fixes it after the user's review.
- Keep your branch current with its base, then carry on: merge the base in. Rebase only a branch you created and have not pushed, or a stacked PR that pstack's shipping playbook moves onto its base after the parent lands. Catching up changes only your branch and can be undone, so do it on your own call.
- Resolve a catch-up conflict when you are sure of the result. Stop and report, naming the branch, when you are not, or when catching up would rewrite commits someone else pushed, since their copy would diverge.
- Force-push only a branch you created, with `--force-with-lease`; `main` and `master` stay exactly as pushed.
- Use a team-owned SaaS connector only when the project's docs or skills name it, and follow that project's approval steps before writing to it.

## Code

- Put imports at the top of the module. Import inside a function body, a type annotation, or an interface field only to break a circular dependency, and say so in a comment.

## Shell scripts

- Run `shellcheck` on every script.
- Quote every variable.
- Pass captured output on with `printf '%s' "$var"` or a direct pipe, not `echo`: zsh's `echo` turns `\n` inside a JSON string into a real newline, and the parser then refuses it.
- A heredoc that carries prose uses a quoted delimiter (`<<'EOF'`), and values go in through `printf '%s'`: a backtick span in an unquoted heredoc runs as a command, and one ran a `git rebase` in a primary checkout.
- In zsh, write `${var}` when the next character is `[`: `$var[` reads as an array subscript.
- In zsh, never name a variable `path`, `cdpath`, or `fpath`: each is tied to its uppercase variable, so `for path in …` replaces `PATH` and the next command is not found.
