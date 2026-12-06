# T3 Code hosts

Adding a Linux host, and updating or backing up a server. Addresses, units and the gateway drop-in are in [SKILL.md](../SKILL.md#what-runs-where) and the facts file's § T3 Code.

## Add a Linux host

Run T3 Code as the user, never as root: root gets its own install and T3 Connect identity, and no Chrome sandbox.

1. Install `t3` with `curl -fsSL https://t3.codes/install.sh | sh`, at the version the other hosts run (`t3 --version`; set `T3CODE_VERSION` to pin it). Install Claude Code and Codex on the host too, with the model gateway's client setup the facts file's **A new Linux host** names: a thread runs with its host's own binaries, sign-ins and files.
2. Run `t3 service install`, `sudo loginctl enable-linger "$(id -un)"` so the service outlives SSH logout, and `t3 service protect` so it survives memory pressure. Then copy the gateway env file (mode 0600) and its drop-in from the host the facts file's **A new Linux host** names, at the paths its **Gateway env** gives, and run `systemctl --user daemon-reload` and `t3 service restart`.
3. Publish it on port 41100, as the other Linux hosts are, with `t3 pair --tailscale --tailscale-serve-port 41100`. That leaves 443 free for the host's other routes.
4. Clone the projects and add each one ([SKILL.md](../SKILL.md#projects-and-setup-actions)). When previews fail or render without text, run `sudo t3 browser setup`.

Done when `t3 service status`, after you log out and back in, shows the service installed with memory protection on, `https://<host>.<tailnet>.ts.net:41100` answers, and **Settings → Providers**, with this machine selected, shows Claude and Codex ready. When a provider your shell finds is missing there, set its **Binary path**: the service's `PATH` is not your shell's.

## Updates and backups

- Before a major update, stop the service and copy `~/.t3/userdata` whole; T3 Code exports no conversations. Back up `~/.t3/service.env`, `~/.t3/worktrees/`, the project checkouts and the provider homes on their own, since `userdata` holds none of them. Never copy one host's T3 home onto another live host: it carries the environment's identity.
- Run `t3 doctor --dry-run` before `t3 doctor --fix`. A repair can rewrite the whole database for over an hour, so first check for free space of twice what `userdata` holds.
