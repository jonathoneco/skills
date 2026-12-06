# Registering a repo with T3

Use when the start script returns `no machine that answered has the project <repo>` and `~/src/<repo>` exists on the machine.

Register it with T3's own CLI: `ssh -F ~/.ssh/config <host> 'PATH=$HOME/.local/bin:$PATH T3CODE_HOME=$HOME/.t3 t3 project add --title <repo> "$HOME/src/<repo>"'`; the remote shell expands `$HOME`. The user expects this fix, not a trip to the app. The CLI has no list command: check what is registered with `t3_project_list`. Use the CLI, not `t3_project_create` through Executor: changing projects needs a full-access client, so that call fails with `capability_denied` even after the user approves its prompt.
