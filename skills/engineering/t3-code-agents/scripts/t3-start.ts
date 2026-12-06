// Body of one `mcp__executor_<toolkit>__execute` call, on the bot's own toolkit; not a standalone program.
// `facts`: the `t3` object of the json block in the user's facts file, pasted unchanged. The sandbox reads no file.
const facts = null as null | {
  machines: { name: string; short?: string; connection: string; byLoad: boolean }[];
  mainCheckoutRepos: string[];
};
const ask = {
  repo: null as string | null,
  title: "",
  message: "",
  requestId: "",
  machine: null as string | null, // a machine's `name` from facts.machines
  model: null as null | { provider: string; model: string; options?: Record<string, unknown> },
  dryRun: false, // true: return { order, busy, down } and start nothing
};
if (!facts?.machines.length) return { error: "set facts to the t3 object from the user's facts file; its machines list needs at least one machine" };
if (!ask.model || !ask.title || !ask.message || !ask.requestId) return { error: "fill model, title, message and requestId first" };
// Each machine's T3 tools, found by walking its connection path, such as "t3_code_desktop.user.desktop".
const all: Record<string, any> = {};
for (const m of facts.machines) all[m.name] = m.connection.split(".").reduce((t: any, k) => t?.[k], tools as any);
// Turn a throw or a !ok result into { error, detail }, and a good result into { data }.
const call = async (what: string, p: Promise<any>): Promise<{ data?: any; error?: string; detail?: unknown }> => {
  try {
    const r = await p;
    return r.ok ? { data: r.data.structuredContent } : { error: what + " failed", detail: r.error ?? r };
  } catch (e) { return { error: what + " threw", detail: String(e) }; }
};
// How many threads work on each machine now, and whether this ask already started on one.
// A status outside this list counts as working: a new thread is "preparing" before it is "running".
const atRest = ["idle", "completed", "failed", "rolled_back", "interrupted", "cancelled", "stopped"];
const slug = ask.title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40);
const busy: Record<string, number> = {};
const down: Record<string, unknown> = {};
for (const [name, t] of Object.entries(all)) {
  if (!t) { down[name] = "no tools for " + name; continue; }
  const list = await call("t3_thread_list", t.t3_thread_list({ allProjects: true }));
  if (list.error) { down[name] = list.detail ?? list.error; continue; }
  const threads: any[] = list.data.threads;
  busy[name] = threads.filter((x) => !atRest.includes(x.status)).length;
  // The same title in the last 15 minutes is a retry. Return that thread and start nothing.
  const dup = threads.find((x) => x.title === ask.title && Date.now() - Date.parse(x.createdAt) < 900000);
  if (dup) return { machine: name, threadId: dup.threadId, link: dup.link, alreadyStarted: true };
}
const up = Object.keys(busy);
if (up.length === 0) return { error: "no T3 Code machine answered", down };
if (ask.machine && !up.includes(ask.machine)) return { error: ask.machine + " did not answer", busy, down };
// Fewest working threads wins, among the machines picked by load. The facts list order breaks a tie.
const order = ask.machine ? [ask.machine]
  : facts.machines.filter((m) => m.byLoad && up.includes(m.name)).map((m) => m.name).sort((a, b) => busy[a] - busy[b]);
if (order.length === 0) return { error: "no machine picked by load answered", busy, down };
if (ask.dryRun) return { order, busy, down };
for (const name of order) {
  const t = all[name];
  let project: any = null;
  if (ask.repo) {
    const projects = await call("t3_project_list", t.t3_project_list({}));
    if (projects.error) { down[name] = projects.detail ?? projects.error; continue; }
    project = projects.data.projects.find((p: any) => p.workspaceRoot.endsWith("/src/" + ask.repo)) ?? null;
    if (!project) continue;
  }
  // A repo in facts.mainCheckoutRepos works in its main checkout. Every other repo gets a new worktree.
  const where = !project ? { scratch: true }
    : facts.mainCheckoutRepos.includes(ask.repo as string) ? { projectId: project.id }
    : { projectId: project.id, workspaceStrategy: { type: "worktree", baseRef: "origin/main", startFromOrigin: true,
        // A named branch skips T3's branch-name model call, which can time out at 20 s.
        branch: "t3/" + slug + "-" + Date.now().toString(36).slice(-4) } };
  const r = await call("t3_thread_launch", t.t3_thread_launch({ ...where, title: ask.title, message: ask.message,
    modelSelection: ask.model, runtimeMode: "full-access", clientRequestId: ask.requestId }));
  if (r.error) return { machine: name, busy, ...r };
  return { machine: name, busy, threadId: r.data.threadId, link: r.data.link };
}
return { error: "no machine that answered has the project " + ask.repo, busy, down };
