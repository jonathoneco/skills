# Tools: Executor

Executor is the one catalog of remote tools for every agent. Each client keeps one Executor entry per toolkit instead of its own copy of each server, credential, and policy. Machine-local CLIs and deterministic scripts stay native. This file holds the procedure. The user's values for it are in the facts file's § Executor (SKILL.md, The user's facts). `<executorUrl>` below is the facts file's `executorUrl`.

## Deployment

The facts file's **Where it runs** names the host, what defines the deployment, and the commands that pull, restart and back up Executor.

- Self-hosted Executor 1.x is one container, `executor-selfhost`, running as UID 65532. `<executorUrl>` is the URL every agent and every OAuth flow uses; a browser alias, when the user has one, is for people.
- Environment: `EXECUTOR_WEB_BASE_URL` is `<executorUrl>`, which makes it the OAuth issuer and callback origin. `EXECUTOR_TRUSTED_ORIGINS` admits a browser alias. `EXECUTOR_ALLOW_STDIO_MCP=true` lets a connection run a stdio server inside the container, and `EXECUTOR_ALLOW_LOCAL_NETWORK=true` lets one reach a private address.
- The first browser account is the owner; further users need single-use invitations.
- The 1.6.10 server process grows by about 0.4 GiB an hour; a nightly restart returns the memory.

### State

A named volume mounted at `/data` holds the SQLite database, the encryption and session keys, and every connection's credentials. Back it up off the host, and snapshot it before an upgrade.

> **Hazard:** a bind mount in place of the named volume breaks startup, because UID 65532 cannot write `/data/secret.key`.

### Sandbox

The `execute` sandbox has 64 MiB of memory with no setting to raise it. That caps every file a call builds or receives.

### Upgrade

1. Snapshot the state volume.
2. Pull the new image and restart Executor with the commands the facts file's **Where it runs** gives.
3. **Done when** `/` returns 200, `/mcp` rejects an unauthenticated request, the container is healthy, and one read-only tool works through an agent.

## Toolkits

A toolkit is an **access boundary**: each has its own MCP URL, `<executorUrl>/mcp/toolkits/<slug>`, and an agent sees only the connections its toolkit holds. Toolkits follow authority, never a client or a machine. The facts file's **Toolkits** names each toolkit, what it holds, and who uses it.

Each Hermes bot is an access boundary and gets exactly one toolkit, on the user's sign-in, and its model reaches every tool through it; a bot's scripts use a script key ([Executor CLI](#executor-cli)). Bots that need the same function each hold the same connection under the same policies in their own toolkit. The split scopes the tools a bot sees. A bot with a terminal can read tokens and call another toolkit URL.

Agents find their connections through `tools.search` inside `execute`. After you change a toolkit, run `scripts/executor-toolkits --write` (in this skill's folder): it writes the live toolkit table into the `facts/` file that holds its two markers, `<!-- toolkits:begin (scripts/executor-toolkits --write) -->` and `<!-- toolkits:end -->`. Done when it prints `wrote <n> toolkits into <file>`.

The unscoped `<executorUrl>/mcp` is the **admin endpoint**: it sees every connection plus `executor.coreTools.*`. Toolkit endpoints block `executor.coreTools.*` and answer `tool_blocked`; admin work goes through `/mcp` or the Executor CLI.

## Restricted agent identities

A toolkit filters calls made through its URL. A personal API key still carries its owner's account authority when used at another URL. A restricted agent uses a separate non-admin member account, with its provider credentials saved as that member's Personal connections. A member cannot see the user's Personal connections or create admin invitations, but can see Workspace connections, including the public Context7 connection. Keep sensitive credentials out of Workspace connections when they must be private to one agent.

The invitation and Better Auth APIs accept a personal API key in `x-api-key`. Sending that key as a bearer token to the invitation API returns 401. The core API and MCP endpoints continue to accept API-key bearer tokens. Create a member through `POST /api/admin/invites` with `role: "member"`, then `POST /api/auth/sign-up/email` with `name`, `email`, `password`, and `inviteCode`. Verify the resulting member is refused by the invitation admin API before handing its credential to an agent.

A member's own API key manages that member's own things over REST: its connections, its toolkits, and their policy and connection rows. An admin cannot make a connection owned by another member: the admin plane, `/api/admin/users*`, is read-only.

## Clients

The facts file's **Clients** lists each client, its Executor entries, and the file that holds them.

- Every entry is machine-local; a dotfiles repo holds none. A client needs a fresh session after an entry is added or changed.
- **Signing in a client on a remote host from another machine's browser.** The OAuth callback lands on the remote host's loopback, so forward its port first: Codex runs `codex mcp login -c mcp_oauth_callback_port=<port> <name>` on the remote host and the browser's machine holds `ssh -N -L <port>:127.0.0.1:<port> <remote host>` while the user approves; Claude takes the port from the entry's fixed `callbackPort`, with the same forward held around `/mcp`.
- Codex on Linux sets `mcp_oauth_credentials_store = "file"`, storing tokens in `~/.codex/.credentials.json` (0600). The default keyring store hangs after the OAuth callback on Linux.

> **Hazard:** Hermes reaches Executor by `<executorUrl>`; pointing it at Executor's loopback port breaks the OAuth origin. A Hermes container with host networking resolves the name as its host does.

### Hosted connectors

Claude Code downloads the claude.ai account's connectors at every session start, and Codex downloads the ChatGPT account's apps, so removing one inside a client does not last. A connector that duplicates an Executor connection is blocked in client config instead. claude.ai and ChatGPT on the web and phone keep it. The facts file's **Hosted connectors** lists the ones the user blocks.

- Claude Code: `deniedMcpServers` in the user's Claude Code settings blocks a connector by display name, such as `claude.ai Gmail`. `claude mcp list`, run with the claude.ai login, then leaves it out. Under a model gateway's auth Claude Code loads no claude.ai connector at all.
- Codex: `[apps.<id>] enabled = false` in `~/.codex/config.toml`. The IDs come from `~/.codex/cache/codex_apps_tools/`. If a blocked app's tools reappear, disconnect it at chatgpt.com, which also removes it from ChatGPT.
- The Claude desktop app's local sessions ignore `deniedMcpServers`; there, only disconnecting at claude.ai removes a connector.

### Executor CLI

The `executor` CLI runs the same on every host and inside Hermes. Its interactive admin login is `~/.executor/server-connections.json` (0600). Scripts with no MCP client call tools through the CLI with a separate personal API key, the script key. The facts file's **The CLI and script keys** gives the CLI's profile name, the hosts and bots that hold a key, and the bot home that holds the admin login inside Hermes.

Each script key is an owner-only file at `~/.config/executor/script-api-key` (0600) on its host; inside Hermes it sits in a bot's home. A script key is also accepted on the admin endpoint `/mcp` and the toolkit REST routes (`/api/toolkits/<id>/policies`, `/api/toolkits/<id>/connections`), so a bot with a key changes toolkits with no device login. How a script calls the CLI with its key: [SKILL.md](SKILL.md#scripts-with-no-model-the-cli-with-the-script-key). The keys act as the user across their account, not as toolkit-scoped credentials; keep their values out of Git and chat.

> **Hazard:** an interactive CLI device login stores no refresh token and lapses about 7 days after approval. CLI admin commands still need it. A script that reads a key file fails closed when the file is absent.

#### Renewing the CLI login

Renewal needs the user at a browser to approve a device code. A login left waiting for approval exits with `Login failed: HTTP 429`, so start it when they are ready.

1. Run `executor login --base-url <executorUrl> --name <profile> --no-browser` on the machine whose login lapsed, with the profile name from the facts file's **The CLI and script keys**. Inside Hermes, run it from the host as the agent user, in the home of the bot that holds the admin login: `docker exec -it -u hermes -e HOME=<that bot's home> hermes executor login ...` with the same flags.
2. Give the user the printed verification URL and code.
3. **Done when** an admin read through the renewed login works on that machine: `scripts/executor-toolkits` (in this skill's folder) prints the toolkit table, and `executor whoami` names `<executorUrl>` and "Token valid for ~10079 min". `executor-toolkits` always uses the device login, so it proves the login; `executor-admin` does not, because it uses the API key file when one exists. Inside Hermes, run both commands with the `HOME` from step 1.
   A login under a new `--name` adds a second profile and makes it `defaultProfile`, and the lapsed one stays in `profiles`. A script of your own reads the profile that `defaultProfile` names, as `scripts/executor-admin` and `scripts/executor-toolkits` do.

> **Hazard:** inside Hermes the `executor` launcher runs the CLI with the caller's `HOME`, so only the bot home that ran `executor login` holds the admin device login. Once it lapses, `scripts/executor-toolkits` fails, because it reads only the device login. `executor-admin` and the toolkit REST routes keep working on a script key. Renew the login as [Renewing the CLI login](#renewing-the-cli-login) says.

### Routes that stay native

Machine-local CLIs, deterministic scripts, and the operations Executor does not expose stay native. The facts file's **Native routes** lists the user's. When a connection with no native route fails on auth, the work waits for the user to reconnect it.

## Operating

### Adding a connection

A service on Executor's own host that Executor calls is published as a Tailscale Service. Executor's container cannot reach its own host: its Docker gateway address, its tailnet IP, and a Serve port on that IP all time out, while a Service's own address answers.

1. Use the web UI's Connect button.
2. When Connect fails because the provider cannot fetch Executor's tailnet-only client metadata URL (Granola, Cloudflare and PostHog all fail this way), register by DCR through the admin endpoint instead: `executor.coreTools.oauth.probe`, then `oauth.clients.registerDynamic`, then `oauth.start`, run as a paused admin action (below). Reconnect those connections the same way; the Reconnect button fails for them too.
3. A hosted MCP server with no integration yet (Notion's `https://mcp.notion.com/mcp` was one) is added without the UI: in one paused-admin session, `executor.mcp.addServer({name, slug, endpoint, remoteTransport: "auto", authenticationTemplate: [{slug: "oauth2", kind: "oauth2"}]})`, then `oauth.clients.registerDynamic` and `oauth.start`.
   A server that takes a static key or bearer token instead of OAuth gets an `apiKey` authentication template in `addServer`. Then `executor.coreTools.connections.createHandoff` returns a form link, and the user pastes the secret into that form, so the secret never passes through the session. When the secret sits in a file on a host, copy it to the clipboard of the machine the user sits at without printing it (on a Mac, `ssh <host> 'cat <file>' | pbcopy`), and clear the clipboard after the user saves the form (`pbcopy </dev/null`).
   An OpenAPI connection's add-account form checks the key with the integration's health-check call; with none set, Executor picks one, which can be wrong (for WorkOS, an SSO call that answers 401 to any `sk_` key). Give each `addSpec` a `healthCheck` on a plain list or whoami read; a failed check does not stop the save. Its `operation` is the tool name, `<tag>.<camelCased operationId>` (`account.whoami`, not `whoami`); an operationId leaves the form at `Unchecked: Health check operation ... not found`. `updateSpec` cannot change it. `GET /api/integrations/<slug>/health-check/candidates` lists the valid names, and `PUT /api/integrations/<slug>/health-check` with `{"spec":{"operation":"<tool name>"}}` sets one in place; both take the CLI login token.
4. Add it to the toolkit that matches its authority and set its policy (below).
5. **Done when** the proof passes: the connection's identity, toolkit membership, and policy are checked, and one representative live read succeeds through the intended toolkit and, when scripts will call it, once through the CLI with the script key. Skip repeating the read on every client, and skip writes made only to retest transport.
6. Then remove the native duplicates it replaces from each client, with the user approving the exact targets first.

### Connections from a script

`POST /api/connections` with `{"owner": "user", "name", "integration", "template", "value"}` makes a connection with its credential, with no approval. REST is not gated. `owner: "user"` means the caller's own account, so the bearer decides who owns the connection. For a `bearer` template, `value` is the raw token; Executor adds the `Bearer ` prefix. No call changes a stored credential: to replace one, `DELETE /api/connections/user/<integration>/<name>` (200 or 404 both mean gone), POST again, then `POST /api/connections/user/<integration>/<name>/refresh`. Toolkit rows and policies match the address by pattern, so they carry over.

Keep the value out of argv and output: read the key and the token from the user's secret store into variables in one script, and send them in the HTTP body and header, such as with curl `--config <(...)`. The MCP route `executor.coreTools.connections.create` takes no value, only a `from` reference, and pauses for approval.

### A connection that borrows another's OAuth item

A `bearer` connection made with `connections.create` `from: {provider: "encrypted", id: "oauth:<src-owner>:<src-integration>:<uuid>:<src-name>"}` (the borrower) reads the source connection's token through that OAuth item and keeps working as the token refreshes. A new sign-in of the source (`oauth.start`) makes a new item, which orphans the borrower's `from`. When the provider revokes the source's grant, the borrower fails in two stages:

- **Before the new sign-in:** Executor shows the source healthy with a future `expiresAt`, yet its calls fail on the provider's auth error (PostHog: `INVALID_API_KEY`), and the borrower fails with `connection_rejected … HTTP 401`. Sign the source in again with `oauth.start` ([Adding a connection](#adding-a-connection), step 2, when Reconnect fails).
- **After the new sign-in:** the source works, and the borrower fails with `connection_value_missing … has no resolvable credential value`. Recreate the borrower:
  1. Find the new id. `oauth.start` returns no item id, so after the callback lands, run `executor.coreTools.providers.items({ provider: "encrypted" })` through `scripts/executor-admin` as a paused admin action. Take the uuid that has a plain `oauth:<src-owner>:<src-integration>:<uuid>:<src-name>` entry; `:refresh` and `:store-probe` entries do not mark the current item, and the old uuid's `:refresh` entry lingers.
  2. In one `scripts/executor-admin` run, which accepts both pauses, give the borrower's address: `connections.remove({ owner, name, integration })`, then `connections.create({ owner, name, integration, template: "bearer", from: { provider: "encrypted", id: "<new id>" } })`. Toolkit rows and policies carry over, as [Connections from a script](#connections-from-a-script) says.
  3. **Done when** one allowed read succeeds through each toolkit that holds the borrower and a tool the toolkit blocks still answers `tool_blocked`.

### After an MCP server changes its tools

Executor re-reads every connection's tool list on its own about every 15 minutes (`executor tool sync` in `docker logs executor-selfhost`). A deployed change to a tool's name, description, or schema reaches agents after the next sync, with nothing to approve. Check it through the route agents use, `tools.search({ namespace, query })` from a toolkit's `execute`. A sync that cannot reach the server logs `executor tool sync preserved catalog` with the reason and keeps the old list. To refresh sooner, run `executor.coreTools.connections.refresh` as a paused admin action (below).

### Paused admin actions

> **Hazard:** an OAuth sign-in started by `oauth.start` expires after 15 minutes (`OAUTH2_SESSION_TTL_MS`). Start it only when the user is ready to open the link.

> **Hazard:** Hermes masks the long `state` value in an `oauth.start` `authorizationUrl` in tool output, so a link copied from that output fails. A link inside a preview-pane file or an inline widget also stays inert. Hand the link over through the clipboard of the machine the user sits at: write the URL to a file without printing it, copy the file to that clipboard (on a Mac, `ssh <that Mac> pbcopy < url.txt`), and the user pastes it into their browser. After the sign-in lands, delete the file and clear the clipboard with `pbcopy </dev/null`.

An admin tool that pauses for approval (`oauth.start`, `connections.remove`, creating a policy) must be run and approved in **one HTTP MCP session** to `<executorUrl>/mcp?elicitation_mode=model`, authenticated with the host's personal API key file when it exists, or else the bearer token from the CLI's `~/.executor/server-connections.json` (read it into the request and keep it out of output): call `execute`, then `resume` with the returned execution ID and `action: "accept"`. **Run it with `scripts/executor-admin <file.ts>`** (in this skill's folder), which does exactly this: it accepts every pause in a loop, since one run can pause once per gated call, prints each pause to stderr and the final result to stdout, and keeps the token out of its output. Use it only for calls the user approved for this task, because it answers every pause with "accept".

#### Who answers a pause

A pause belongs to the account that made the call. Only that account can approve it: an admin who is another account gets 403, and no admin override exists. The client's `elicitation_mode` query parameter on its MCP URL picks how the pause is answered:

- `model`, the default when the URL sets none: Executor gives the agent a `resume` tool with `accept`, `decline`, or `cancel`. The agent can accept its own pause, so `require_approval` is not a gate for an agent in this mode; only `block` is.
- `browser`: the pause returns a URL, and the owner approves it in a signed-in browser session.
- `native`: the MCP client, such as Hermes, asks its own user.

The facts file's **Clients**, or its record under this heading, says which mode each of the user's clients runs in, and what that leaves open.

> **Hazard:** `executor call` followed by `executor resume` always fails with `ApprovalExpiredError`, because the pause ends when the CLI exits. `executor mcp` forwards to a local bridge the self-hosted server rejects as `Unauthorized`.

### Policies

`approve` runs a tool with no prompt, `require_approval` prompts, `block` refuses. User and org policies go through `executor.coreTools.policies.*`. Toolkit policies go through the web UI or `POST`/`DELETE /api/toolkits/<id>/policies`. Patterns are an exact tool ID or a trailing `*`; a method prefix does not match. Within one toolkit, the first rule by `position` decides, and each new rule gets an earlier position than every existing one, so the rule added last wins. To block a few tools under a wildcard `approve`, add the `approve` first and the `block` rules after it; read the order back with `GET /api/toolkits/<id>/policies`. A toolkit's `approve` overrides a user `require_approval` for calls through that toolkit. Inside a toolkit only the toolkit's rows count, so an org `block` refuses calls outside every toolkit and leaves toolkit calls to the toolkit's rows. A POST may carry `position` to put a rule at a chosen place, such as just above an older catch-all it replaces.

> **Hazard:** a user-level `approve` alone leaves the toolkit's plugin default of require approval in force, so the tool still pauses. A scheduled or unattended run has no one to answer the pause. For any connection an unattended run uses, add an `approve` policy in every toolkit that exposes it as well.

### Moving a connection between toolkits

`POST` or `DELETE /api/toolkits/<id>/connections`, authenticated with the Executor CLI's login token or a script key. No CLI command exists, and Codex's MCP OAuth token is refused there.

### Moving a connection to another OAuth client

Call `oauth.start` with the new client and the connection's existing `owner`, `name`, `integration`, and `template`. The connection keeps its address, toolkit membership, and policies; the old credential works until the provider's callback lands. Register a new confidential client with `oauth.clients.createHandoff`, whose URL opens Executor's form so the user types the secret there. `oauth.clients.list` shows client IDs, never secrets.
