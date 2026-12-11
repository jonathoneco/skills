#!/usr/bin/env python3
"""Install this checkout's shared skills and rules for Claude Code and Codex.

Run it as `python3 -I <checkout>/skills/engineering/setup-skills/setup.py`. Every step converges:
a second run changes nothing, and a run after `git pull` brings the install up to date. Anything
the user made themselves (a skill folder, a link into another checkout, text outside the rules
block) is left as it is and reported.
"""

import hashlib
import json
import os
import re
import sys

ROOT = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HOME = os.path.expanduser("~")
# Both tools move their config folder when these are set, so the install follows them.
CLAUDE = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(HOME, ".claude")
CODEX = os.environ.get("CODEX_HOME") or os.path.join(HOME, ".codex")
SHARED = ("engineering", "knowledge", "reasoning")

BEGIN = "<!-- from jonathoneco/skills · rerun /setup-skills to update · edit outside this block -->"
END = "<!-- end jonathoneco/skills -->"

# A handler that runs this path is a working-mode hook from an earlier install; setup removes it.
RETIRED_HOOK = "/mode/hooks/mode.py"

report = []


def note(line):
    report.append(line)


def shared_skills():
    """Name -> folder for every shared skill in the checkout."""
    found = {}
    for cat in SHARED:
        base = os.path.join(ROOT, "skills", cat)
        for name in sorted(os.listdir(base)):
            if os.path.isfile(os.path.join(base, name, "SKILL.md")):
                found[name] = os.path.join(base, name)
    return found


NAMED = re.compile(r"`([a-z0-9][a-z0-9-]*)` skill")


def third_party(skills):
    """The pinned third-party skills a shared skill names, each at the folder `npx skills experimental_install`
    restores it to in the checkout."""
    pinned = json.load(open(os.path.join(ROOT, "skills-lock.json")))["skills"]
    named = set()
    for folder in skills.values():
        for dirpath, _, files in os.walk(folder):
            for f in files:
                if f.endswith(".md"):
                    named.update(NAMED.findall(open(os.path.join(dirpath, f)).read()))
    return {name: os.path.join(ROOT, ".agents", "skills", name) for name in sorted(named & pinned.keys())}


def frontmatter(path):
    text = open(path).read()
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return dict(re.findall(r"^([\w-]+):\s*(.*)$", m.group(1), re.M)) if m else {}


def name_only(skills):
    """Skills Codex keeps from firing on their own that Claude Code would otherwise auto-load."""
    out = []
    for name, folder in skills.items():
        yaml = os.path.join(folder, "agents", "openai.yaml")
        codex_quiet = os.path.isfile(yaml) and re.search(r"allow_implicit_invocation:\s*false", open(yaml).read())
        typed_only = frontmatter(os.path.join(folder, "SKILL.md")).get("disable-model-invocation") == "true"
        if codex_quiet and not typed_only:
            out.append(name)
    return out


def ours(link):
    return os.path.islink(link) and os.path.realpath(link).startswith(ROOT + os.sep)


def link_skills(skills):
    for target in (os.path.join(HOME, ".agents", "skills"), os.path.join(CLAUDE, "skills")):
        os.makedirs(target, exist_ok=True)
        added = 0
        for name in sorted(os.listdir(target)):
            link = os.path.join(target, name)
            if ours(link) and not os.path.exists(link):  # a skill renamed or removed upstream
                os.remove(link)
                note(f"removed {link}: its skill is gone from the checkout")
        for name, folder in skills.items():
            link = os.path.join(target, name)
            if os.path.lexists(link):
                if ours(link):
                    if os.path.realpath(link) != folder:
                        os.remove(link)
                        os.symlink(folder, link)
                        added += 1
                    continue
                note(f"kept {link}: it is yours, not a link into {ROOT}")
                continue
            os.symlink(folder, link)
            added += 1
        note(f"{target}: {added} skill links added or moved, {len(skills)} skills to link")


def rules_text():
    """rules/core.md, with each `<!-- include: <file> -->` line replaced by that file from rules/."""
    rules = os.path.join(ROOT, "rules")
    core = open(os.path.join(rules, "core.md")).read()

    def include(match):
        return open(os.path.join(rules, match.group(1))).read().rstrip("\n")

    return re.sub(r"^<!-- include: (\S+) -->$", include, core, flags=re.M).strip()


def write_rules():
    block = f"{BEGIN}\n{rules_text()}\n{END}"
    for path in (os.path.join(CLAUDE, "CLAUDE.md"), os.path.join(CODEX, "AGENTS.md")):
        if os.path.islink(path):
            note(f"kept {path}: it is a link, so the rules come from where it points")
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        text = open(path).read() if os.path.exists(path) else ""
        pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
        if pattern.search(text):
            new = pattern.sub(lambda _: block, text, count=1)
        else:
            new = (text.rstrip() + "\n\n" if text.strip() else "") + block + "\n"
        if new != text:
            open(path, "w").write(new)
            note(f"{path}: rules block written")
        else:
            note(f"{path}: rules block already current")


def drop_retired_hooks(data):
    """Remove each working-mode handler, whichever checkout it ran, then any group and event that removal empties."""
    hooks = data.get("hooks")
    if not isinstance(hooks, dict):
        return
    for event in list(hooks):
        groups = []
        for group in hooks[event]:
            handlers = group.get("hooks", [])
            kept = [h for h in handlers if RETIRED_HOOK not in h.get("command", "")]
            if len(kept) == len(handlers):
                groups.append(group)
            elif kept:
                groups.append({**group, "hooks": kept})
        if groups != hooks[event]:
            if groups:
                hooks[event] = groups
            else:
                del hooks[event]


def update_json(path, change):
    if os.path.islink(path):
        note(f"kept {path}: it is a link, so its settings come from where it points")
        return
    before = open(path).read() if os.path.exists(path) else ""
    data = json.loads(before) if before.strip() else {}
    change(data)
    if data == (json.loads(before) if before.strip() else {}):
        note(f"{path}: already current")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(json.dumps(data, indent=2) + "\n")
    note(f"{path}: updated")


def claude_settings(quiet):
    def change(data):
        drop_retired_hooks(data)
        overrides = data.setdefault("skillOverrides", {})
        for name in quiet:
            overrides[name] = "name-only"
    update_json(os.path.join(CLAUDE, "settings.json"), change)


def event_key(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def trust_hash(event, group, hook):
    """Codex's hook_hash: the key-sorted, compact JSON of the normalized entry."""
    handler = {"type": hook["type"], "command": hook["command"], "timeout": hook["timeout"], "async": False}
    identity = {"event_name": event_key(event), "hooks": [handler]}
    if "matcher" in group:
        identity["matcher"] = group["matcher"]
    return "sha256:" + hashlib.sha256(json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def codex_settings():
    hooks_path = os.path.join(CODEX, "hooks.json")
    if os.path.lexists(hooks_path):
        update_json(hooks_path, drop_retired_hooks)
    path = os.path.join(CODEX, "config.toml")
    before = open(path).read() if os.path.exists(path) else ""
    text = before
    section = re.search(r"^\[features\]\n(.*?)(?=^\[|\Z)", text, re.M | re.S)
    if section and re.search(r"^hooks\s*=", section.group(1), re.M):
        if not re.search(r"^hooks\s*=\s*true", section.group(1), re.M):
            note(f"kept {path}: [features] sets hooks to something other than true; set `hooks = true` so Codex runs hooks")
    elif section:
        text = text[: section.start(1)] + "hooks = true\n" + text[section.start(1):]
    else:
        text = (text.rstrip() + "\n\n" if text.strip() else "") + "[features]\nhooks = true\n"
    if text != before:
        os.makedirs(CODEX, exist_ok=True)
        open(path, "w").write(text)
        note(f"{path}: hooks on")
    else:
        note(f"{path}: already current")


def main():
    skills = shared_skills()
    pinned = third_party(skills)
    fetched = {name: folder for name, folder in pinned.items() if os.path.isfile(os.path.join(folder, "SKILL.md"))}
    link_skills({**skills, **fetched})
    missing = sorted(pinned.keys() - fetched.keys())
    if missing:
        note(f"not installed: {', '.join(missing)}, which shared skills name; run `npx skills experimental_install` in {ROOT}, then run this again")
    write_rules()
    quiet = name_only(skills)
    claude_settings(quiet)
    codex_settings()
    print("\n".join(report))
    print(f"name-only in Claude Code: {', '.join(quiet)}")


if __name__ == "__main__":
    sys.exit(main())
