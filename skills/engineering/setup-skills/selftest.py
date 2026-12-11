#!/usr/bin/env python3
"""Run setup.py against throwaway homes and check what it leaves. Prints `0 failures` when every check holds."""

import json
import os
import shutil
import subprocess
import sys
import tempfile

SETUP = os.path.join(os.path.dirname(os.path.realpath(__file__)), "setup.py")
ROOT = os.path.realpath(os.path.join(os.path.dirname(SETUP), "..", "..", ".."))
failures = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        failures.append(name)


def run(home, **env):
    clean = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CONFIG_DIR", "CODEX_HOME")}
    return subprocess.run([sys.executable, "-I", SETUP], env={**clean, "HOME": home, **env}, capture_output=True, text=True, check=True).stdout


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)


def read(path):
    return open(path).read()


def snapshot(home):
    out = {}
    for d, _, files in os.walk(home):
        for f in files:
            p = os.path.join(d, f)
            out[p] = os.readlink(p) if os.path.islink(p) else read(p)
        for f in os.listdir(d):
            p = os.path.join(d, f)
            if os.path.islink(p):
                out[p] = os.readlink(p)
    return out


# A fresh home: everything installed, and a second run changes nothing.
home = tempfile.mkdtemp()
run(home)
claude_md = read(os.path.join(home, ".claude", "CLAUDE.md"))
check("fresh: rules block holds core.md",
      all(line in claude_md for line in read(os.path.join(ROOT, "rules", "core.md")).splitlines() if not line.startswith("<!-- include:")))
check("fresh: rules block holds shared.md in place of its include line",
      read(os.path.join(ROOT, "rules", "shared.md")).strip() in claude_md and "<!-- include:" not in claude_md)
check("fresh: Codex rules match Claude's", read(os.path.join(home, ".codex", "AGENTS.md")) == claude_md)
check("fresh: a shared skill resolves in both tools", all(os.path.isfile(os.path.join(home, d, "skills", "explainer", "SKILL.md")) for d in (".agents", ".claude")))
check("fresh: no hooks are added to either tool",
      "hooks" not in json.load(open(os.path.join(home, ".claude", "settings.json"))) and not os.path.lexists(os.path.join(home, ".codex", "hooks.json")))
before = snapshot(home)
run(home)
check("rerun: nothing changes", snapshot(home) == before)

# A home the user has already set up: their files survive, and old installs converge.
home = tempfile.mkdtemp()
mine = os.path.join(home, ".claude", "skills", "diagrams")
os.makedirs(mine)
write(os.path.join(mine, "SKILL.md"), "my own diagrams\n")
gone = os.path.join(home, ".agents", "skills", "herdr-scratch")
os.makedirs(os.path.dirname(gone))
os.symlink(os.path.join(ROOT, "skills", "engineering", "herdr-scratch"), gone)
write(os.path.join(home, ".claude", "CLAUDE.md"), "# Mine\n\nAlways use tabs.\n")
old_hook = 'm="$HOME/src/skills/mode/hooks/mode.py"; [ ! -f "$m" ] || python3 -I "$m" prompt'
old_stop = 'm="$HOME/src/skills/mode/hooks/mode.py"; [ ! -f "$m" ] || python3 -I "$m" stop'
other_hook = {"hooks": [{"type": "command", "command": "echo mine"}]}
write(os.path.join(home, ".claude", "settings.json"), json.dumps({"model": "opus", "hooks": {
    "UserPromptSubmit": [other_hook, {"hooks": [{"type": "command", "command": old_hook}]}],
    "Stop": [{"hooks": [{"type": "command", "command": old_stop}]}]}}))
codex_mine = {"type": "command", "command": "echo codex-mine", "timeout": 7}
codex_mode = {"type": "command", "command": 'm="$HOME/src/skills/mode/hooks/mode.py"; [ ! -f "$m" ] || python3 -I "$m" --codex prompt', "timeout": 5}
write(os.path.join(home, ".codex", "hooks.json"), json.dumps({"hooks": {
    "UserPromptSubmit": [{"hooks": [codex_mine, codex_mode]}],
    "Stop": [{"hooks": [dict(codex_mode, command=codex_mode["command"].replace("prompt", "stop"))]}]}}))
write(os.path.join(home, ".codex", "config.toml"), 'model = "x"\n\n[features]\nweb_search = true\n\n[tui]\nx = 1\n')
out = run(home)
check("existing: the user's own skill folder is kept", read(os.path.join(mine, "SKILL.md")) == "my own diagrams\n" and "kept " + mine in out)
check("existing: a link to a skill that left the checkout is removed", not os.path.lexists(gone))
text = read(os.path.join(home, ".claude", "CLAUDE.md"))
check("existing: the user's rules stay above the block", text.startswith("# Mine\n\nAlways use tabs.\n\n<!-- from"))
settings = json.load(open(os.path.join(home, ".claude", "settings.json")))
prompt = settings["hooks"]["UserPromptSubmit"]
check("existing: the user's own hook and model are kept", other_hook in prompt and settings["model"] == "opus")
check("existing: an old mode hook is removed, and an event it alone held goes", prompt == [other_hook] and "Stop" not in settings["hooks"])
check("existing: Codex keeps the user's handler and loses the mode's, in the same group",
      json.load(open(os.path.join(home, ".codex", "hooks.json"))) == {"hooks": {"UserPromptSubmit": [{"hooks": [codex_mine]}]}})
toml = read(os.path.join(home, ".codex", "config.toml"))
check("existing: hooks go into the [features] table", "[features]\nhooks = true\nweb_search = true\n" in toml and toml.count("[features]") == 1)
write(os.path.join(home, ".claude", "CLAUDE.md"), text.replace("# Agent rules", "# Stale rules") + "\nMy footer.\n")
run(home)
text = read(os.path.join(home, ".claude", "CLAUDE.md"))
check("update: the block is rewritten in place", "# Stale rules" not in text and text.count("<!-- from") == 1 and text.endswith("My footer.\n"))

# Config folders moved by CLAUDE_CONFIG_DIR and CODEX_HOME, as in an agent sandbox run.
home = tempfile.mkdtemp()
claude_dir, codex_dir = os.path.join(home, "run", "claude"), os.path.join(home, "run", "codex")
run(home, CLAUDE_CONFIG_DIR=claude_dir, CODEX_HOME=codex_dir)
check("config dirs: Claude Code's rules, settings, and skills land in CLAUDE_CONFIG_DIR",
      all(os.path.exists(os.path.join(claude_dir, f)) for f in ("CLAUDE.md", "settings.json", "skills/explainer/SKILL.md"))
      and not os.path.exists(os.path.join(home, ".claude")))
check("config dirs: Codex's rules and config land in CODEX_HOME",
      all(os.path.exists(os.path.join(codex_dir, f)) for f in ("AGENTS.md", "config.toml"))
      and not os.path.exists(os.path.join(home, ".codex")))
sys.path.insert(0, os.path.dirname(SETUP))
import setup  # noqa: E402
stop_hook = {"command": 'm="$HOME/src/skills/mode/hooks/mode.py"; [ ! -f "$m" ] || python3 -I "$m" --codex stop', "timeout": 5, "type": "command"}
check("trust: the hash matches a pin Codex accepts for the same entry",
      setup.trust_hash("Stop", {"hooks": [stop_hook]}, stop_hook) == "sha256:11cff0242e17141334bb418496d552845ab48ee703ccc4bebb6b46fe64d61833")

# Pinned third-party skills a shared skill names: linked once `npx skills experimental_install` restores them.
check("third-party: the pinned skills shared skills name is herdr",
      sorted(setup.third_party(setup.shared_skills())) == ["herdr"])
restored = os.path.join(ROOT, ".agents", "skills", "herdr")
made = not os.path.exists(restored)
try:
    home = tempfile.mkdtemp()
    out = run(home)
    if made:
        check("third-party: a skill not restored yet is named with the command that adds it",
              "not installed: herdr" in out and "npx skills experimental_install" in out)
        write(os.path.join(restored, "SKILL.md"), "---\nname: herdr\n---\n")
        out = run(home)
    check("third-party: a restored skill is linked into both tools",
          all(os.path.isfile(os.path.join(home, d, "skills", "herdr", "SKILL.md")) for d in (".agents", ".claude")))
finally:
    if made:
        shutil.rmtree(restored, ignore_errors=True)

print(f"{len(failures)} failures")
sys.exit(1 if failures else 0)
