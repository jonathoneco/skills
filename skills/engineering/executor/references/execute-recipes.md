# Recipes inside `execute`

Worked patterns for operations whose inputs or runtime quirks are not obvious from `tools.describe.tool`. `<connection>` is the user's connection for that provider, from the facts file's **Connections** line. The facts file's **Recipes** line links the user's own recipes.

## Read a Gmail message body

`format: "full"` returns base64url parts. The QuickJS sandbox has no `TextDecoder`, and `atob` output can come back empty, so decode by hand into a byte string and strip HTML:

```ts
const B64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
function b64(s){s=s.replace(/-/g,'+').replace(/_/g,'/').replace(/=+$/,'');let bits=0,val=0,out='';
  for(const c of s){const i=B64.indexOf(c);if(i<0)continue;val=((val<<6)|i)&0xffffff;bits+=6;
    if(bits>=8){bits-=8;out+=String.fromCharCode((val>>bits)&255);}}return out;}
function text(p){let t='';const walk=x=>{if(!x)return;if(x.body&&x.body.data)t+=b64(x.body.data)+' ';(x.parts||[]).forEach(walk);};walk(p);
  return t.replace(/<style[\s\S]*?<\/style>/gi,'').replace(/<[^>]+>/g,' ').replace(/&[a-z#0-9]+;/gi,' ')
          .replace(/[^\x20-\x7e]/g,' ').replace(/\s+/g,' ');}
```

Slice the result around an anchor (`Dear`, `Bill Amount`, `Hi <name>`) and return only that window. List first with `format: "metadata"` and `metadataHeaders: ["Subject","Date"]` plus `snippet`; open full bodies only for the few messages that need them.

## Granola meetings

`list_meetings` returns XML-ish text in `r.data.content[].text`, led by a huge `upcoming_meetings` block, and no usable `structuredContent`. Regex the `<meeting id=… title=… date=… captured_by_me=…>` tags inside `execute` and return one line per meeting. `time_range: 'custom'` includes `to_date`. Teammates often record the same session, so expect near-duplicate titles minutes apart, one `captured_by_me=true` and one not.

## Edit an existing Notion page

Read it with `pages.retrievePageMarkdown({page_id})` (markdown in `data.markdown`), apply each change as an exact regex replace, and refuse to write if any pattern missed, so a stale anchor never silently drops an edit. Then write the whole page back with `updatePageMarkdown({page_id, body:{type:"replace_content",replace_content:{new_str}}})` and read it again to confirm the new text is there. Top-level `type`/`replace_content` is refused as unknown arguments; they go inside `body`. Notion's markdown escapes `$` as `\$`, so patterns and replacements must match that escape. Tables come back as `<table><tr><td>` HTML; anchor on whole `<td>…</td>` cells.

## Make a Notion HTML block

An HTML block is an `embed` block backed by an uploaded `.html` file. Upload the file, then attach the upload to a block. Set `N` to the user's Notion connection. `toolFile` is the `executor-calls` skill's Send a file helper. Replace `PAGE_ID`, `HTML`, and `CAPTION`.

```ts
const N = "notion_api.user.<connection>.";
const up = await tools[N + "fileUploads.createAFileUpload"]({
  body: { mode: "single_part", filename: "Journeys overview.html", content_type: "text/html" } });
if (!up.ok) return up;
const file = toolFile("Journeys overview.html", "text/html", HTML);
const sent = await tools[N + "fileUploads.sendAFileUpload"]({ file_upload_id: up.data.id, body: { file } });
if (!sent.ok || sent.data.status !== "uploaded" || sent.data.content_length !== file.byteLength) return sent;
const added = await tools[N + "blocks.patchBlockChildren"]({ block_id: PAGE_ID, body: { children: [{
  object: "block", type: "embed",
  embed: { type: "file_upload", file_upload: { id: up.data.id }, caption: [{ type: "text", text: { content: CAPTION } }] } }] } });
if (!added.ok) return added;
return { upload: up.data.id, block: added.data.results[0].id };
```

- Done when `blocks.getBlockChildren` on the page shows an `embed` whose `url` ends in the file name.
- `filename` and `content_type` at create set the file's name and type (naming rule: the `notion-pages` skill's HTML blocks).
- One upload id can back several blocks. Add `after: <block id>` in `body` to place a block after an existing one; remove one with `blocks.deleteABlock({block_id})`.
- Notion's docs put a file over 20 MiB on `mode: "multi_part"`, with a `part_number` on each send, then `completeAFileUpload`. A single-part upload needs no complete.

## Batch Linear work through the GraphQL API

Integration `linear_graphql` is added from `https://api.linear.app/graphql` by introspection, which Linear serves without a key; it holds one tool per root field, `query.<field>` and `mutation.<field>` (about 550). Use it where the MCP tools would make one call per ticket: `mutation.issueBatchUpdate` applies one identical `input` to up to 50 issue UUIDs, `mutation.issueBatchCreate` creates many, and `query.issues` with `filter` and `first` reads many. A tool returns only scalar fields unless `select` names more, written without outer braces: `select: "nodes { identifier title state { name } }"`. Varied updates still cost one call each, since a tool is one root field and aliasing several into one request is not offered. To send a body from a local file, which the `execute` sandbox cannot read, call the tool through the Executor CLI and let `jq --rawfile` build the input: `executor call --base-url <executorUrl> tools linear_graphql user <connection> mutation issueCreate "$(jq -nc --rawfile d draft.md --arg t "$TEAM_ID" --arg n "Title" '{input: {teamId: $t, title: $n, description: $d}, select: "issue { identifier id }"}')"`; a user policy that approves the tool keeps the CLI from pausing. Read the stored body back with `query.issue` (`select: "description"`) to diff against the draft. Each call's input must fit in one command-line argument, 1 MB on macOS. Linear's rate limit is per user, so two connections on one key draw on one hourly budget.

## Run calls in parallel inside one `execute`

The QuickJS sandbox has no `setTimeout` or other timers, so a per-call timeout written with `Promise.race` and a timer fails with "'setTimeout' is not defined". Run a pool of async workers over a shared index (`while (next < items.length) { const i = next++; ... }`, then `await Promise.all(workers)`), and put any timeout on the caller's HTTP request instead. Retry a failed call as the `executor-calls` skill says.
