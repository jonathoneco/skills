"""Digest one Herdr session snapshot: what each pane's agent was asked and last said, plus each worktree's branch and PR.

Run on the host that owns the session, with the snapshot beside it:
  ssh -F ~/.ssh/config <host> 'bash -lc "herdr --session <s> api snapshot"' > snap.json
  scp -F ~/.ssh/config herdr_collect.py snap.json <host>:/tmp/
  ssh -F ~/.ssh/config <host> 'bash -lc "cd /tmp && python3 -I herdr_collect.py snap.json <s>"' > digest.json
Pass the session name for any session but `default`: `herdr pane read` without `--session` reads the default
session's pane of the same id. Read-only: it reads transcripts, `herdr pane read`, git and `gh pr list`.

`last_at` is the timestamp of the agent's last message. Use it for "idle since", not the transcript's mtime:
a resume or a context-compaction summary touches the file days after the agent last spoke.
"""
import glob, json, os, subprocess, sys

snap = json.load(open(sys.argv[1]))['result']['snapshot']
session = sys.argv[2] if len(sys.argv) > 2 else 'default'
herdr = ['herdr'] + (['--session', session] if session != 'default' else [])
home = os.path.expanduser('~')
tabs = {t['tab_id']: t for t in snap['tabs']}
wss = {w['workspace_id']: w for w in snap['workspaces']}
agents = {a['pane_id']: a for a in snap['agents']}


def texts(content):
    if isinstance(content, str):
        return content
    return '\n'.join(c.get('text', '') for c in content or []
                     if isinstance(c, dict) and c.get('type') in ('text', 'input_text', 'output_text'))


def claude(sid):
    fs = glob.glob(f'{home}/.claude/projects/*/{sid}.jsonl')
    if not fs:
        return None
    f = max(fs, key=os.path.getmtime); first = last = last_at = None
    for line in open(f, errors='replace'):
        try: e = json.loads(line)
        except ValueError: continue
        m = e.get('message') or {}
        if e.get('type') == 'user' and not e.get('isMeta') and first is None:
            t = texts(m.get('content'))
            if t and not t.startswith('<'): first = t
        if e.get('type') == 'assistant':
            t = texts(m.get('content'))
            if t.strip(): last, last_at = t, e.get('timestamp')
    return dict(file=f, first=(first or '')[:400], last=(last or '')[-700:], last_at=last_at)


def codex(sid):
    fs = glob.glob(f'{home}/.codex/sessions/**/rollout-*{sid}*.jsonl', recursive=True)
    if not fs:
        return None
    f = fs[0]; first = last = last_at = None
    for line in open(f, errors='replace'):
        try: e = json.loads(line)
        except ValueError: continue
        p = e.get('payload') or {}
        if e.get('type') == 'event_msg' and p.get('type') == 'user_message' and first is None: first = p.get('message', '')
        if e.get('type') == 'event_msg' and p.get('type') == 'agent_message':
            last, last_at = p.get('message', ''), e.get('timestamp')
        if e.get('type') == 'response_item' and p.get('type') == 'message' and p.get('role') == 'assistant':
            t = texts(p.get('content'))
            if t: last, last_at = t, e.get('timestamp')
    return dict(file=f, first=(first or '')[:400], last=(last or '')[-700:], last_at=last_at)


panes = []
for p in snap['panes']:
    a = agents.get(p['pane_id'])
    r = dict(pane=p['pane_id'], ws=wss.get(p['workspace_id'], {}).get('label'),
             tab=tabs.get(p['tab_id'], {}).get('label'), status=p.get('agent_status'), cwd=p.get('foreground_cwd'))
    if a:
        sid = (a.get('agent_session') or {}).get('value')
        r.update(agent=a.get('agent'), name=a.get('name'), sid=sid)
        if sid:
            r['tx'] = (claude if a['agent'] == 'claude' else codex)(sid)
    if not r.get('tx'):  # bare shell, or an agent with no session id: read the screen
        r['screen'] = subprocess.run(herdr + ['pane', 'read', p['pane_id'], '--lines', '25'],
                                     capture_output=True, text=True, timeout=10).stdout[-1500:]
    panes.append(r)

worktrees = {}
for w in snap['workspaces']:
    wt = w.get('worktree')
    if not wt:
        continue
    path = wt['checkout_path']
    g = lambda *a: subprocess.run(['git', '-C', path, *a], capture_output=True, text=True).stdout.strip()
    br = g('branch', '--show-current')
    pr = subprocess.run(['gh', 'pr', 'list', '--head', br, '--state', 'all', '--json', 'number,state,title', '--limit', '3'],
                        cwd=path, capture_output=True, text=True).stdout.strip() if br not in ('', 'main', 'master') else ''
    worktrees[w['label']] = dict(path=path, branch=br, dirty=len(g('status', '--porcelain').splitlines()),
                                 last=g('log', '-1', '--format=%cr %s'), pr=pr)

print(json.dumps(dict(session=session, panes=panes, worktrees=worktrees), indent=1))
