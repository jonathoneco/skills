#!/usr/bin/env python3
"""Watch one T3 Code thread and print an EVENT line for each change.

A bot runs this as a background process, so a status change, a new agent
message, or a wait on the user reaches the chat without polling by hand. A new
agent message is printed whole, on the lines after its EVENT line. With
--until-key it prints one KEY line and exits, with the last message after
it when the thread settles.

Usage: python3 -I t3-watch.py <machine> <title substring> [--until-key] [--every 20] [--hours 6] [--toolkit <slug>]
<machine> is a machine's `name` or `short` from `t3.machines` in the user's facts file,
facts/facts.md at the root of the home repo that holds this skill's real folder; the
same file's `executorUrl` is the server --toolkit reads.
Reads through the Executor CLI (`executor call <integration> user <connection> ...`),
or with --toolkit through the bot's own Executor MCP server
(`mcp_servers.executor-<slug>`), signed in with the token Hermes keeps in
$HERMES_HOME/mcp-tokens/executor-<slug>.json.
"""
import json, os, pathlib, re, subprocess, sys, tempfile, time, urllib.error, urllib.request

FACTS = pathlib.Path(__file__).resolve().parents[4] / "facts" / "facts.md"
if not FACTS.is_file():
    sys.exit(f"t3-watch: no facts file at {FACTS}: this skill's folder must sit in a home repo's .agents/skills/")
blocks = re.findall(r"^```json\n(.*?)^```", FACTS.read_text(), re.M | re.S)
if len(blocks) > 1:
    sys.exit(f"t3-watch: {FACTS} holds {len(blocks)} json blocks; keep only the one under ## Fields scripts read")
facts = json.loads(blocks[0]) if blocks else {}

args = [a for a in sys.argv[1:]]
every, hours, toolkit = 20, 6.0, None
if "--every" in args:
    i = args.index("--every"); every = int(args[i + 1]); del args[i:i + 2]
if "--hours" in args:
    i = args.index("--hours"); hours = float(args[i + 1]); del args[i:i + 2]
if "--toolkit" in args:
    i = args.index("--toolkit"); toolkit = args[i + 1]; del args[i:i + 2]
    token_path = os.path.join(os.environ.get("HERMES_HOME", os.path.expanduser("~/.hermes")), "mcp-tokens", f"executor-{toolkit}.json")
    if not os.path.exists(token_path):
        sys.exit(f"no {token_path}: --toolkit takes the <slug> of your mcp_servers entry executor-<slug>")
until_key = "--until-key" in args
if until_key:
    args.remove("--until-key")
machine, title = args[0], args[1]
# --until-key: print nothing routine, and exit on the first key event (the
# thread leaving "running", or a wait on the user). Hermes caps watch-pattern
# notifications per process, so the bot runs this with notify_on_complete and
# starts it again after each key event.
found = next((m for m in facts.get("t3", {}).get("machines", []) if machine in (m.get("name"), m.get("short"))), None)
if not found:
    sys.exit(f"t3-watch: no machine {machine!r}; pass a name or short from t3.machines in {FACTS}, or add the machine there")
integration, owner, connection = found["connection"].split(".")
executor_url = facts.get("executorUrl", "").rstrip("/")
if toolkit and not executor_url:
    sys.exit(f"--toolkit needs executorUrl in the json block of {FACTS}")


mcp = {"session": None}


def mcp_post(msg):
    # Read fresh on every request: Hermes swaps in a refreshed token when the bot
    # itself uses the server. Only read it: the refresh token is single-use, so
    # a second refresher would race Hermes for it and can sign the bot out.
    with open(token_path) as f:
        token = json.load(f)["access_token"]
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
               "Authorization": f"Bearer {token}", "MCP-Protocol-Version": "2025-06-18"}
    if mcp["session"]:
        headers["Mcp-Session-Id"] = mcp["session"]
    req = urllib.request.Request(f"{executor_url}/mcp/toolkits/{toolkit}?elicitation_mode=browser",
                                 data=json.dumps(msg).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            mcp["session"] = r.headers.get("Mcp-Session-Id") or mcp["session"]
            ctype, body = r.headers.get("Content-Type", ""), r.read().decode()
    except urllib.error.HTTPError as e:
        if e.code == 401:
            # The access token lives an hour. Exit so the bot wakes, as on a key event.
            print(f"KEY executor-{toolkit} token expired: make one call through your execute tool, so Hermes "
                  f"refreshes it, then start this watcher again", flush=True)
            sys.exit(0)
        raise
    if "event-stream" in ctype:
        body = [line[5:] for line in body.splitlines() if line.startswith("data:")][-1]
    return json.loads(body) if body.strip() else None


def call_mcp(tool, payload):
    code = (f"const r = await tools[{json.dumps(f'{integration}.{owner}.{connection}.{tool}')}]({json.dumps(payload)});"
            " return r.ok ? r.data.structuredContent : { error: r.error };")
    for attempt in (1, 2):
        try:
            if not mcp["session"]:
                mcp_post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
                    "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t3-watch", "version": "1"}}})
                mcp_post({"jsonrpc": "2.0", "method": "notifications/initialized"})
            res = mcp_post({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                            "params": {"name": "execute", "arguments": {"code": code}}})
        except Exception as e:  # a lapsed session or a network blip: a new session, once
            mcp["session"] = None
            if attempt == 2:
                return None, repr(e)[:300]
            continue
        out = (res or {}).get("result", {}).get("structuredContent") or {}
        if out.get("status") != "completed" or not isinstance(out.get("result"), dict) or "error" in out["result"]:
            return None, json.dumps(res)[:300]
        return out["result"], None


def call(tool, payload):
    if toolkit:
        return call_mcp(tool, payload)
    # The Executor CLI cuts its output at 64 KiB when stdout is a pipe, so it
    # writes to a file: one whole message can be 100,000 characters.
    try:
        with tempfile.TemporaryFile(mode="w+") as f:
            subprocess.run(["executor", "call", integration, owner, connection, tool, json.dumps(payload)],
                           stdout=f, stderr=subprocess.DEVNULL, text=True, timeout=90, cwd=os.path.expanduser("~"))
            f.seek(0)
            j = json.load(f)
        if not j.get("ok"):
            return None, str(j.get("error"))[:300]
        return json.loads(j["data"]["content"][0]["text"]), None
    except Exception as e:  # network blips: report once per change, keep going
        return None, repr(e)[:300]


def last_message(thread_id):
    """The newest assistant message, whole: maxCharsPerItem, then textOffset paging past it."""
    rd, err = call("t3_thread_read", {"threadId": thread_id, "view": "messages", "beforePosition": 10**9,
                                      "limit": 3, "maxCharsPerItem": 100000})
    msgs = [i for i in (rd or {}).get("items", []) if i.get("type") == "assistant_message"]
    if not msgs:
        return None, err
    item = msgs[-1]
    text = str(item.get("text") or "")
    while item.get("textTruncated") and item.get("nextTextOffset") is not None:
        rd, err = call("t3_thread_read", {"threadId": thread_id, "itemId": item["itemId"],
                                          "textOffset": item["nextTextOffset"], "maxCharsPerItem": 100000})
        part = ((rd or {}).get("items") or [None])[0]
        if not part:
            return text, err or "message paging stopped early"
        text += str(part.get("text") or "")
        item = part
    return text, None


def pending_requests(thread_id):
    """Questions and approvals waiting on the user: only t3_thread_read's thread has pendingRequestCount. None when the read failed."""
    rd, err = call("t3_thread_read", {"threadId": thread_id, "limit": 1})
    return None if err else ((rd or {}).get("thread") or {}).get("pendingRequestCount", 0)


def say(msg):
    print(time.strftime("%H:%M:%S"), "EVENT", msg, flush=True)


last = {"status": None, "pending": None, "msg": None, "err": None}
end = time.time() + hours * 3600
if until_key:
    seen_running = False
    while time.time() < end:
        data, err = call("t3_thread_list", {"allProjects": True, "titleContains": title})
        t = (data or {}).get("threads", [None])[0] if data else None
        if t:
            st, pend = t.get("status"), pending_requests(t["threadId"])
            if pend:
                print(f"KEY waiting on the user: {pend} pending request(s), a question or an approval, thread {t['threadId']}: {t.get('link')}", flush=True)
                sys.exit(0)
            if st in ("running", "starting", "preparing"):
                seen_running = True
            elif seen_running or st in ("failed", "interrupted", "cancelled", "stopped"):
                txt, merr = last_message(t["threadId"])
                print(f"KEY thread {st} (items {t.get('itemCount')}). Last message:", flush=True)
                print(txt if txt is not None else f"(none read: {merr})", flush=True)
                sys.exit(0)
        time.sleep(every)
    print("KEY watch ended (time limit)", flush=True)
    sys.exit(0)
say(f"watching '{title}' on {machine}")
while time.time() < end:
    data, err = call("t3_thread_list", {"allProjects": True, "titleContains": title})
    if err:
        if err != last["err"]:
            say(f"read error: {err}")
        last["err"] = err
    elif data:
        last["err"] = None
        threads = data.get("threads") or []
        if not threads:
            if last["status"] != "missing":
                say("thread not found")
            last["status"] = "missing"
        else:
            t = threads[0]
            st, pend = t.get("status"), pending_requests(t["threadId"])
            if st != last["status"]:
                say(f"status {last['status']} -> {st} (items {t.get('itemCount')})")
                last["status"] = st
            if pend is not None and pend != last["pending"]:
                if pend:
                    say(f"WAITING ON THE USER: {pend} pending request(s), a question or an approval, thread {t['threadId']}: {t.get('link')}")
                last["pending"] = pend
            txt, _ = last_message(t["threadId"])
            if txt is not None and txt != last["msg"]:
                say(f"agent message ({len(txt)} chars):")
                print(txt, flush=True)
                last["msg"] = txt
    time.sleep(every)
say("watch ended (time limit)")
