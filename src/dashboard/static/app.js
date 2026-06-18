const state = {
  history: [],
  chatSessionId: null,
  vault: { tree: null, linkIndex: null, teamFilter: "", selectedPath: "", searchTimer: null },
  repos: { teams: [] },
  kanban: {},
  approvals: { pending: [], count: 0 },
  chatMode: "ops",
  health: {},
  overview: {},
  agents: {},
  tokenUsage: {},
  graphify: {},
  agentsError: "",
  activeAgentId: null,
  expandedAgentId: null,
  agentCardAnimating: false,
  online: false,
};

const AGENT_FLIP_MS = 560;
const AGENT_EXPAND_MS = 420;
const AGENT_CARD_MIN_PX = 212; /* matches --agent-card-h: 13.25rem */

/** Consult feature bake — Claude PRD + wireframes can take several minutes. */
const CHAT_MODE_TIMEOUT_MS = {
  consult: 600000,
  ops: 180000,
};
const CONSULT_PROGRESS_STAGES = [
  "Retrieving vault context…",
  "Drafting PRD (Claude)…",
  "Building wireframes…",
  "Finalizing preview…",
];
const SYNC_TIMEOUT_MS = 120000;
const GRAPHIFY_TIMEOUT_MS = 180000;

async function api(path, opts = {}) {
  const timeoutMs = opts.timeout ?? 20000;
  const { timeout: _t, ...fetchOpts } = opts;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const r = await fetch(path, {
      ...fetchOpts,
      signal: ctrl.signal,
      headers: { "Content-Type": "application/json", ...fetchOpts.headers },
    });
    if (!r.ok) throw new Error((await r.text()).slice(0, 200));
    return await r.json();
  } catch (err) {
    if (err.name === "AbortError") throw new Error(`Timed out: ${path}`);
    throw err;
  } finally {
    clearTimeout(timer);
  }
}

function esc(s) {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}

function renderMarkdown(md) {
  if (!md) return "";
  let html = esc(md);
  html = html.replace(/^### (.+)$/gm, "<h3>$1</h3>");
  html = html.replace(/^## (.+)$/gm, "<h2>$1</h2>");
  html = html.replace(/^# (.+)$/gm, "<h1>$1</h1>");
  html = html.replace(/```([\s\S]*?)```/g, (_, code) => `<pre><code>${code.trim()}</code></pre>`);
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
  html = html.replace(
    /!\[([^\]]*)\]\((\/api\/wireframes\/[^)]+)\)/g,
    (_, alt, src) =>
      `<figure class="wireframe-inline"><img src="${src}" alt="${alt || "Wireframe"}" loading="lazy" /></figure>`,
  );
  html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  html = html.replace(/^&gt; (.+)$/gm, "<blockquote>$1</blockquote>");
  html = html.replace(/^\s*[-*] (.+)$/gm, "<li>$1</li>");
  html = html.replace(/(<li>.*<\/li>\n?)+/g, (m) => `<ul>${m}</ul>`);
  html = html.replace(/\n\n+/g, "</p><p>");
  html = `<p>${html}</p>`;
  html = html.replace(/<p>\s*<\/p>/g, "");
  html = html.replace(/<p>(<h[123]>)/g, "$1");
  html = html.replace(/(<\/h[123]>)<\/p>/g, "$1");
  html = html.replace(/<p>(<pre>)/g, "$1");
  html = html.replace(/(<\/pre>)<\/p>/g, "$1");
  html = html.replace(/<p>(<ul>)/g, "$1");
  html = html.replace(/(<\/ul>)<\/p>/g, "$1");
  html = html.replace(/<p>(<blockquote>)/g, "$1");
  html = html.replace(/(<\/blockquote>)<\/p>/g, "$1");
  return html;
}

function headingSlug(raw) {
  let text = String(raw || "")
    .replace(/<[^>]*>/g, "")
    .toLowerCase()
    .trim();
  text = text.replace(/`([^`]*)`/g, "$1");
  text = text.replace(/[^\w\s-]/g, "");
  text = text.replace(/\s+/g, "-").replace(/-+/g, "-");
  return text.replace(/^-|-$/g, "");
}

function addHeadingIds(html) {
  const seen = new Map();
  return html.replace(/<(h[123])>([^<]*)<\/\1>/gi, (match, tag, inner) => {
    const slug = headingSlug(inner);
    if (!slug) return match;
    const count = seen.get(slug) || 0;
    seen.set(slug, count + 1);
    const id = count ? `${slug}-${count}` : slug;
    return `<${tag} id="${esc(id)}">${inner}</${tag}>`;
  });
}

function splitLinkHref(href) {
  const raw = String(href || "").trim();
  const hash = raw.indexOf("#");
  if (hash < 0) return { path: raw, fragment: "" };
  return {
    path: raw.slice(0, hash).trim(),
    fragment: raw.slice(hash + 1).trim(),
  };
}

function scrollVaultToHash(hash) {
  if (!hash) return;
  const root = document.querySelector("#vault-doc .doc-body");
  if (!root) return;
  let target;
  try {
    target = root.querySelector(`#${CSS.escape(hash)}`);
  } catch {
    target = root.querySelector(`[id="${hash}"]`);
  }
  target?.scrollIntoView({ behavior: "smooth", block: "start" });
}

const _VAULT_LINK_PREFIX = "%%VLINK:";
const _VAULT_LINK_SUFFIX = "%%";

function parseWikiTarget(inner) {
  let text = (inner || "").trim();
  const pipe = text.indexOf("|");
  let target;
  let label;
  if (pipe >= 0) {
    target = text.slice(0, pipe).trim();
    label = text.slice(pipe + 1).trim() || target;
  } else {
    target = text;
    label = text;
  }
  let fragment = "";
  const hash = target.indexOf("#");
  if (hash >= 0) {
    fragment = target.slice(hash + 1).trim();
    if (pipe < 0) label = target.slice(0, hash);
    target = target.slice(0, hash).trim();
  }
  return { target, label, fragment };
}

function normalizeVaultPath(raw) {
  const parts = [];
  for (const part of raw.replace(/\\/g, "/").split("/")) {
    if (!part || part === ".") continue;
    if (part === "..") {
      parts.pop();
      continue;
    }
    parts.push(part);
  }
  return parts.join("/");
}

function resolveVaultLink(target, fromPath) {
  const idx = state.vault.linkIndex;
  if (!idx || !target) return null;
  let raw = String(target).trim();
  if (!raw || /^https?:\/\//i.test(raw) || raw.startsWith("mailto:")) return null;

  const hash = raw.indexOf("#");
  if (hash >= 0) raw = raw.slice(0, hash).trim();

  const byPath = idx.by_path_lower || {};
  const byStem = idx.by_stem || {};
  const fromDir = fromPath.includes("/") ? fromPath.replace(/\\/g, "/").split("/").slice(0, -1).join("/") : "";
  const rootPrefixes = new Set(["People", "Clio", "Daily", "Templates", "References", "Filmnet"]);

  const rootCandidate = normalizeVaultPath(raw.toLowerCase().endsWith(".md") ? raw : `${raw.replace(/\.md$/i, "")}.md`);
  if (byPath[rootCandidate.toLowerCase()]) return byPath[rootCandidate.toLowerCase()];
  if (raw.includes("/")) {
    const first = raw.split("/")[0];
    if (rootPrefixes.has(first) && byPath[rootCandidate.toLowerCase()]) {
      return byPath[rootCandidate.toLowerCase()];
    }
  }

  const pathKeys = [
    normalizeVaultPath(fromDir ? `${fromDir}/${raw}` : raw),
    normalizeVaultPath(fromDir ? `${fromDir}/${raw.replace(/\.md$/i, "")}.md` : `${raw.replace(/\.md$/i, "")}.md`),
  ];
  for (const candidate of pathKeys) {
    const hit = byPath[candidate.toLowerCase()];
    if (hit) return hit;
  }

  if (raw.toLowerCase().endsWith(".md") || raw.includes("/") || raw.startsWith("..")) {
    return null;
  }

  const key = raw.replace(/_/g, " ").toLowerCase();
  let matches = byStem[key] || [];
  if (!matches.length) {
    const pathTry = `${raw}.md`.toLowerCase();
    const inDir = fromDir ? normalizeVaultPath(`${fromDir}/${raw}.md`).toLowerCase() : pathTry;
    return byPath[inDir] || byPath[pathTry] || null;
  }
  if (matches.length === 1) return matches[0];
  if (fromDir) {
    const prefer = matches.find((m) => m.toLowerCase().startsWith(`${fromDir.toLowerCase()}/`));
    if (prefer) return prefer;
  }
  matches = [...matches].sort((a, b) => a.split("/").length - b.split("/").length || a.length - b.length);
  return matches.find((m) => !m.includes("/")) || matches[0];
}

function tokenizeVaultLinks(md) {
  const replacements = [];
  let text = md || "";
  text = text.replace(/\[\[([^\]]+)\]\]/g, (_, inner) => {
    const id = replacements.length;
    replacements.push({ type: "wiki", inner });
    return `${_VAULT_LINK_PREFIX}${id}${_VAULT_LINK_SUFFIX}`;
  });
  text = text.replace(/\[([^\]]*)\]\(([^)]+)\)/g, (_, label, href) => {
    const id = replacements.length;
    replacements.push({ type: "md", label, href });
    return `${_VAULT_LINK_PREFIX}${id}${_VAULT_LINK_SUFFIX}`;
  });
  return { text, replacements };
}

function vaultLinkHtml(replacement, fromPath) {
  if (replacement.type === "wiki") {
    const { target, label, fragment } = parseWikiTarget(replacement.inner);
    if (!target && fragment) {
      return `<a href="#${esc(fragment)}" class="vault-anchor-link">${esc(label)}</a>`;
    }
    const resolved = resolveVaultLink(target, fromPath);
    const safeLabel = esc(label);
    if (resolved) {
      const hashAttr = fragment ? ` data-vault-hash="${esc(fragment)}"` : "";
      return `<button type="button" class="linkish vault-doc-link" data-vault-path="${esc(resolved)}"${hashAttr}>${safeLabel}</button>`;
    }
    return `<span class="vault-link-unresolved" title="Unresolved: ${esc(target || `#${fragment}`)}">${safeLabel}</span>`;
  }
  const href = (replacement.href || "").trim();
  const label = replacement.label || href;
  if (/^https?:\/\//i.test(href) || href.startsWith("mailto:")) {
    return `<a class="vault-ext-link" href="${esc(href)}" target="_blank" rel="noopener">${esc(label)}</a>`;
  }
  const { path: pathPart, fragment } = splitLinkHref(href);
  if (!pathPart && fragment) {
    return `<a href="#${esc(fragment)}" class="vault-anchor-link">${esc(label)}</a>`;
  }
  const resolved = resolveVaultLink(pathPart || href, fromPath);
  if (resolved) {
    const hashAttr = fragment ? ` data-vault-hash="${esc(fragment)}"` : "";
    return `<button type="button" class="linkish vault-doc-link" data-vault-path="${esc(resolved)}"${hashAttr}>${esc(label)}</button>`;
  }
  return `<span class="vault-link-unresolved" title="Unresolved: ${esc(href)}">${esc(label)}</span>`;
}

function renderVaultMarkdown(md, fromPath) {
  const { text, replacements } = tokenizeVaultLinks(md);
  let html = addHeadingIds(renderMarkdown(text));
  if (replacements.length) {
    const re = new RegExp(`${_VAULT_LINK_PREFIX.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(\\d+)${_VAULT_LINK_SUFFIX.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}`, "g");
    html = html.replace(re, (_, id) => vaultLinkHtml(replacements[Number(id)], fromPath));
  }
  return html;
}

function knownVaultPathsFromQuery(qr) {
  const paths = new Set();
  for (const doc of qr?.documents || []) {
    if (doc?.vault_path) paths.add(doc.vault_path);
  }
  if (qr?.vault_path) paths.add(qr.vault_path);
  return paths;
}

function resolveKnownVaultPath(raw, knownPaths = new Set()) {
  const trimmed = String(raw || "").trim();
  if (!trimmed) return null;
  const withExt = trimmed.toLowerCase().endsWith(".md") ? trimmed : `${trimmed}.md`;
  const norm = normalizeVaultPath(withExt);
  for (const p of knownPaths) {
    if (p === norm || p.toLowerCase() === norm.toLowerCase()) return p;
  }
  const idx = state.vault.linkIndex;
  if (idx?.by_path_lower?.[norm.toLowerCase()]) return idx.by_path_lower[norm.toLowerCase()];
  return resolveVaultLink(trimmed, "") || resolveVaultLink(norm, "");
}

function injectVaultLinksIntoMarkdown(md, knownPaths) {
  if (!md) return md;
  return md.replace(/`([^`\n]+\.md)`/gi, (match, rawPath) => {
    const resolved = resolveKnownVaultPath(rawPath, knownPaths);
    if (!resolved) return match;
    const label = resolved.split("/").pop().replace(/\.md$/i, "");
    return `[${label}](${resolved})`;
  });
}

function renderWireframeGallery(assets) {
  if (!assets?.length) return "";
  const tiles = assets
    .map((a) => {
      const src = a.api_url || a.markdown_rel || "";
      if (!src) return "";
      return `<figure class="wireframe-tile">
        <img src="${esc(src)}" alt="${esc(a.title || "Wireframe")}" loading="lazy" />
        <figcaption>${esc(a.title || a.filename || "Screen")}</figcaption>
      </figure>`;
    })
    .filter(Boolean)
    .join("");
  if (!tiles) return "";
  return `<section class="wireframe-gallery" aria-label="Wireframe previews"><h3>Wireframes</h3><div class="wireframe-grid">${tiles}</div></section>`;
}

function renderChatMarkdown(md, { knownPaths = new Set(), fromPath = "" } = {}) {
  const linked = injectVaultLinksIntoMarkdown(md || "", knownPaths);
  if (/\[\[[^\]]+\]\]/.test(linked) || /\[([^\]]+)\]\(([^)]+)\)/.test(linked)) {
    return renderVaultMarkdown(linked, fromPath);
  }
  return renderMarkdown(md);
}

async function openVaultDocFromChat(vaultPath, hash = "") {
  if (!vaultPath) return;
  switchTab("vault");
  await loadVaultTree();
  await openVaultDoc(vaultPath, hash);
}

function formatSyncTime(iso) {
  if (!iso || iso === "—") return "—";
  try {
    const d = new Date(iso);
    return d.toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
  } catch {
    return iso;
  }
}

function formatRelativeTime(iso) {
  if (!iso) return "—";
  try {
    const d = new Date(iso);
    const sec = (Date.now() - d.getTime()) / 1000;
    if (sec < 60) return "just now";
    if (sec < 3600) return `${Math.floor(sec / 60)}m ago`;
    if (sec < 86400) return `${Math.floor(sec / 3600)}h ago`;
    return d.toLocaleDateString();
  } catch {
    return iso;
  }
}

function formatTokenCount(n) {
  const value = Number(n) || 0;
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`;
  if (value >= 1000) return `${(value / 1000).toFixed(1)}k`;
  return String(value);
}

function formatUsageTitle(usage) {
  if (!usage?.total_tokens) return "";
  const parts = [`${formatTokenCount(usage.total_tokens)} tokens total`];
  if (usage.prompt_tokens) parts.push(`${formatTokenCount(usage.prompt_tokens)} in`);
  if (usage.completion_tokens) parts.push(`${formatTokenCount(usage.completion_tokens)} out`);
  if (usage.model) parts.push(usage.model);
  if (usage.backend) parts.push(usage.backend);
  return parts.join(" · ");
}

/** Map /api/chat response → Agents tab card id. */
function resolveActiveAgentFromChat(r) {
  if (!r) return null;
  const route = String(r.route || "");
  const agent = String(r.agent || "");

  if (route === "query_cache") return "cache";
  if (r.synthesized || route === "query_synth") return "synth";
  if (agent === "consult" || route === "consult_synth" || route === "consult") return "consult";
  if (agent === "feature" || route === "feature_bake") return "feature";
  if (agent === "hermes" || route === "hermes" || route === "remember" || agent === "memory") return "hermes";
  if (agent === "greeter" || (route === "refused" && agent === "greeter")) return "greeter";
  if (agent === "sync" || route === "sync" || route === "status") return "sync";
  if (
    agent === "graphify" ||
    route === "graphify" ||
    r.query_result?.entity_query ||
    r.query_result?.documents?.length ||
    r.query_result?.query_route
  ) {
    return "graphify";
  }
  if (route.startsWith("correction") || agent === "kanban" || route === "kanban" || route === "vault_write") {
    return "orchestrator";
  }
  return "orchestrator";
}

function resolveChatAgentLabel(r) {
  const id = resolveActiveAgentFromChat(r);
  const labels = {
    cache: "cached",
    synth: "query synth",
    consult: "consult",
    feature: "consult",
    graphify: "graphify",
    greeter: "greeter",
    hermes: "hermes",
    sync: "sync",
    orchestrator: "orchestrator",
  };
  return labels[id] || id || r.agent || "clio";
}

function resolveChatRouteLabel(r) {
  const route = String(r.route || "");
  if (route.startsWith("correction")) return route.replace(/_/g, " ");
  if (route === "query_cache") return "cached · 0 tokens";
  if (r.synthesized) return "synthesized";
  if (r.query_result?.query_route) return r.query_result.query_route;
  if (r.query_result?.entity_query) return "person";
  if (r.query_result?.summary?.algorithm) return r.query_result.summary.algorithm;
  return r.route || "local";
}

function markActiveAgentFromChat(r) {
  state.activeAgentId = resolveActiveAgentFromChat(r);
  renderAgents();
  const card = document.querySelector(`.agent-card-wrap[data-agent-id="${state.activeAgentId}"]`);
  if (card && document.getElementById("panel-agents")?.classList.contains("active")) {
    card.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function renderTokenUsage() {
  const el = document.getElementById("token-usage");
  if (!el) return;
  const models = state.tokenUsage?.models || [];
  const agents = state.tokenUsage?.agents || [];
  const chips = [];

  for (const model of models) {
    if (!model.total_tokens && !model.calls) continue;
    const label = model.label || model.id || "LM";
    const value = model.total_tokens ? `${formatTokenCount(model.total_tokens)} tok` : `${model.calls || 0} calls`;
    const cost = Number(model.cost_usd || 0);
    const costNote = cost > 0 ? ` · $${cost.toFixed(2)}` : "";
    const title = `${label}: ${model.calls || 0} calls · ${formatTokenCount(model.total_tokens || 0)} tokens · today ${formatTokenCount(model.today_tokens || 0)}${costNote}`;
    const cls = model.local === false ? "token-chip--cloud" : "token-chip--local";
    chips.push(`<span class="token-chip ${cls}" title="${esc(title)}"><strong>${esc(label)}</strong> ${value}</span>`);
  }

  if (!chips.length) {
    for (const a of agents) {
      if (a.id === "synth" || a.total_tokens) {
        const label = a.label || a.id;
        const value = a.total_tokens ? `${formatTokenCount(a.total_tokens)} tok` : `${a.calls || 0} calls`;
        if (!a.calls && !a.total_tokens) continue;
        const cls = a.local ? "token-chip--local" : "token-chip--cloud";
        chips.push(
          `<span class="token-chip ${cls}${!a.calls && !a.total_tokens ? " token-chip--idle" : ""}" title="${esc(label)}: ${a.calls || 0} calls"><strong>${esc(label)}</strong> ${value}</span>`
        );
      }
    }
  }

  if (!chips.length) {
    el.innerHTML = '<span class="token-chip token-chip--idle"><strong>LM</strong> 0 tok</span>';
    return;
  }
  el.innerHTML = chips.join("");
}

function agentsUnavailableHtml() {
  if (state.agentsError) {
    return `<span class="muted">${esc(state.agentsError)} · <button type="button" class="link-btn" data-retry-agents>Retry</button></span>`;
  }
  if (!state.online) {
    return '<span class="muted">Dashboard offline — run <code>./run.sh dashboard-open</code></span>';
  }
  return '<span class="muted">Loading agents…</span>';
}

function integrationStatus(ok, configured = true) {
  if (!configured) return { label: "Off", cls: "idle" };
  if (ok) return { label: "Live", cls: "ok" };
  return { label: "Down", cls: "bad" };
}

function deckMetrics(items) {
  return `<div class="deck-metrics">${items
    .map(
      (m) => `<div class="deck-metric">
          <span class="deck-metric__val ${m.cls || ""}">${esc(String(m.val))}</span>
          <span class="deck-metric__lbl">${esc(m.lbl)}</span>
        </div>`
    )
    .join("")}</div>`;
}

function renderIntegrationsHub() {
  const pulseEl = document.getElementById("deck-pulse");
  const vaultEl = document.getElementById("deck-vault");
  const graphEl = document.getElementById("deck-graphify");
  if (!pulseEl || !vaultEl || !graphEl) return;

  const o = state.overview || {};
  const h = state.health || {};
  const g = state.graphify || {};
  const graphReady = Boolean(h.graphify || g.available || g.nodes > 0);
  const graphState = integrationStatus(graphReady, true);
  const vaultRoot = h.vault_root || o.vault_root || "—";
  const vaultShort = vaultRoot.length > 42 ? `…${vaultRoot.slice(-40)}` : vaultRoot;

  const syncErrs = o.errors || [];
  const mirrorState =
    syncErrs.length > 0
      ? { label: "Errors", cls: "bad" }
      : o.last_sync
        ? { label: "Live", cls: "ok" }
        : { label: "Pending", cls: "warn" };

  pulseEl.innerHTML = `
    <header class="deck-card__head">
      <span class="deck-icon" aria-hidden="true">◈</span>
      <div class="deck-card__meta">
        <h2>Docs pulse</h2>
        <p>Filmnet-KMP · tier-1 mirror</p>
      </div>
      <div class="hero-badges">
        <span class="hero-badge">[docs]</span>
        <span class="hero-badge hero-badge--teal">0 LLM</span>
        <span class="integration-status integration-status--${mirrorState.cls}">${mirrorState.label}</span>
      </div>
    </header>
    ${deckMetrics([
      { val: o.total_manifest ?? "—", lbl: "Manifest", cls: "accent" },
      { val: o.created ?? 0, lbl: "Created", cls: o.created > 0 ? "warn" : "" },
      { val: o.updated ?? 0, lbl: "Updated", cls: "" },
      { val: o.stale_marked ?? 0, lbl: "Stale", cls: o.stale_marked > 0 ? "warn" : "" },
    ])}
    <p class="deck-card__note">${o.last_sync ? `Last sync ${formatRelativeTime(o.last_sync)}` : "Run Sync docs for live snapshot"}</p>`;

  vaultEl.innerHTML = `
    <header class="deck-card__head">
      <span class="deck-icon" aria-hidden="true">▤</span>
      <div class="deck-card__meta">
        <h2>Obsidian vault</h2>
        <p>Local mirror · properties</p>
      </div>
      <span class="integration-status integration-status--ok">Ready</span>
    </header>
    ${deckMetrics([
      { val: o.total_manifest ?? "—", lbl: "Notes", cls: "accent" },
      { val: o.unchanged ?? "—", lbl: "Unchanged", cls: "" },
    ])}
    <p class="deck-card__note" title="${esc(vaultRoot)}">${esc(vaultShort)}</p>`;

  graphEl.innerHTML = `
    <header class="deck-card__head">
      <span class="deck-icon" aria-hidden="true">◎</span>
      <div class="deck-card__meta">
        <h2>Graphify</h2>
        <p>Knowledge graph · BFS query</p>
      </div>
      <span class="integration-status integration-status--${graphState.cls}">${graphState.label}</span>
    </header>
    ${deckMetrics([
      { val: g.nodes ?? "—", lbl: "Nodes", cls: graphReady ? "accent" : "" },
      { val: g.edges ?? "—", lbl: "Edges", cls: "" },
      { val: g.communities ?? "—", lbl: "Communities", cls: "" },
      { val: graphReady ? "✓" : "—", lbl: "Graph", cls: graphReady ? "" : "warn" },
    ])}
    <p class="deck-card__note">${graphReady ? `Updated ${formatSyncTime(g.updated_at)}` : "Run Rebuild graph after sync"}</p>`;
}

function renderOverview() {
  const o = state.overview || {};
  const g = state.graphify || {};
  const cards = [
    { label: "Manifest docs", value: o.total_manifest ?? "—", cls: "accent" },
    { label: "Created", value: o.created ?? 0, cls: o.created > 0 ? "warn" : "ok" },
    { label: "Updated", value: o.updated ?? 0, cls: "" },
    { label: "Stale", value: o.stale_marked ?? 0, cls: o.stale_marked > 0 ? "warn" : "ok" },
    { label: "Graph nodes", value: g.nodes ?? "—", cls: g.nodes ? "ok" : "" },
    { label: "Unchanged", value: o.unchanged ?? "—", cls: "" },
  ];
  const cardsEl = document.getElementById("overview-cards");
  if (cardsEl) {
    cardsEl.innerHTML = cards
      .map((c) => `<div class="card ${c.cls}"><div class="label">${esc(c.label)}</div><div class="value">${esc(String(c.value))}</div></div>`)
      .join("");
  }

  renderIntegrationsHub();

  const errEl = document.getElementById("overview-errors");
  if (errEl) {
    const errs = o.errors || [];
    const graphErr = o.graphify_error || state.health?.graphify_error;
    const parts = [];
    if (errs.length) {
      parts.push("<strong>Mirror errors</strong><br>" + errs.map(esc).join("<br>"));
    }
    if (graphErr) {
      parts.push(`<strong>Graph rebuild</strong> (mirror OK)<br>${esc(String(graphErr))}`);
    }
    if (parts.length) {
      errEl.classList.remove("hidden");
      errEl.innerHTML = parts.join("<br><br>");
    } else {
      errEl.classList.add("hidden");
    }
  }

  refreshIntakeAccessLog().catch(() => {});
}

async function refreshIntakeAccessLog() {
  const tbody = document.getElementById("intake-access-tbody");
  const meta = document.getElementById("intake-access-meta");
  const pill = document.getElementById("intake-status-pill");
  if (!tbody) return;
  try {
    const data = await api("/api/external/access-log?limit=40&agent=intake");
    const intake = data.intake || {};
    const rows = (data.entries || []).filter((r) =>
      String(r.agent || "").toLowerCase().includes("intake"),
    );
    if (pill) {
      if (intake.connected) {
        pill.textContent = "Connected";
        pill.className = "integration-status integration-status--ok";
      } else if (rows.length) {
        pill.textContent = "Stale";
        pill.className = "integration-status integration-status--warn";
      } else {
        pill.textContent = "No intake yet";
        pill.className = "integration-status integration-status--idle";
      }
    }
    if (meta) {
      const parts = [];
      if (intake.last_at) parts.push(`Last request ${formatRelativeTime(intake.last_at)}`);
      if (intake.requests_recent != null) {
        parts.push(`${intake.requests_recent} in last ${intake.window_minutes || 60}m`);
      }
      meta.innerHTML = [
        intake.last_at ? esc(`Last request ${formatRelativeTime(intake.last_at)}`) : "",
        intake.requests_recent != null
          ? esc(`${intake.requests_recent} in last ${intake.window_minutes || 60}m`)
          : "",
        "Pass <code>agent=filmnet-intake</code> from AI-OPS gateway",
      ]
        .filter(Boolean)
        .join(" · ");
    }
    if (!rows.length) {
      tbody.innerHTML =
        '<tr><td colspan="6" class="muted">No intake requests logged yet. Send a Telegram task after AI-OPS passes <code>agent=filmnet-intake</code> on vault search.</td></tr>';
      return;
    }
    tbody.innerHTML = rows
      .map((r) => {
        const q = r.endpoint === "doc" ? r.path : r.query;
        const status = r.ok
          ? `<span class="integration-status integration-status--ok">OK</span>`
          : `<span class="integration-status integration-status--bad">Fail</span>`;
        return `<tr>
          <td>${esc(formatRelativeTime(r.ts) || r.ts || "—")}</td>
          <td><code>${esc(r.agent || "—")}</code></td>
          <td>${esc(r.endpoint || "—")}</td>
          <td class="external-access__query" title="${esc(q || "")}">${esc((q || "—").slice(0, 72))}${(q || "").length > 72 ? "…" : ""}</td>
          <td class="num">${esc(String(r.result_count ?? "—"))}</td>
          <td>${status}</td>
        </tr>`;
      })
      .join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="6" class="muted">${esc(e.message)}</td></tr>`;
  }
}

function renderGraphStats() {
  const el = document.getElementById("graph-stats");
  if (!el) return;
  const g = state.graphify || {};
  const ready = g.available || g.nodes > 0;
  el.innerHTML = [
    ["Graph", ready ? "Ready" : "Missing", "◎"],
    ["Nodes", g.nodes ?? "—", "◈"],
    ["Edges", g.edges ?? "—", "◇"],
    ["Communities", g.communities ?? "—", "▤"],
    ["Updated", formatSyncTime(g.updated_at), "◷"],
  ]
    .map(
      ([k, v, icon]) =>
        `<div class="stat-card"><div class="stat-icon">${icon}</div><h3>${esc(k)}</h3><div class="val${k === "Updated" ? " small" : ""}">${esc(String(v))}</div></div>`
    )
    .join("");
}

function placeRadarLabels(labels, n) {
  const host = document.getElementById("radar-labels");
  if (!host) return;
  const radiusPct = 46;
  host.innerHTML = labels
    .map((label, i) => {
      const angle = -Math.PI / 2 + (i * 2 * Math.PI) / n;
      const left = 50 + Math.cos(angle) * radiusPct;
      const top = 50 + Math.sin(angle) * radiusPct;
      const isCloud = i === n - 1;
      return `<span class="radar-label${isCloud ? " radar-label--cloud" : ""}" style="left:${left}%;top:${top}%">${esc(label)}</span>`;
    })
    .join("");
}

function drawAgentsRadar(radar) {
  const canvas = document.getElementById("agents-radar");
  if (!canvas || !radar) return;
  const ctx = canvas.getContext("2d");
  const size = 320;
  const dpr = window.devicePixelRatio || 1;
  canvas.width = size * dpr;
  canvas.height = size * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const cx = size / 2;
  const cy = size / 2;
  const radius = size * 0.34;
  const labels = radar.labels || [];
  const values = radar.values || [];
  const n = labels.length;
  const labelHost = document.getElementById("radar-labels");
  if (!n) {
    if (labelHost) labelHost.innerHTML = "";
    return;
  }

  ctx.clearRect(0, 0, size, size);
  placeRadarLabels(labels, n);

  [0.25, 0.5, 0.75, 1].forEach((r) => {
    ctx.beginPath();
    ctx.arc(cx, cy, radius * r, 0, Math.PI * 2);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.08)";
    ctx.lineWidth = 1;
    ctx.stroke();
  });

  for (let i = 0; i < n; i++) {
    const angle = -Math.PI / 2 + (i * 2 * Math.PI) / n;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(angle) * radius, cy + Math.sin(angle) * radius);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.1)";
    ctx.stroke();
  }

  ctx.beginPath();
  values.forEach((v, i) => {
    const pct = Math.min(100, Math.max(0, Number(v) || 0)) / 100;
    const angle = -Math.PI / 2 + (i * 2 * Math.PI) / n;
    const x = cx + Math.cos(angle) * radius * pct;
    const y = cy + Math.sin(angle) * radius * pct;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.closePath();
  const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
  grad.addColorStop(0, "rgba(90, 158, 150, 0.35)");
  grad.addColorStop(1, "rgba(212, 168, 75, 0.25)");
  ctx.fillStyle = grad;
  ctx.fill();
  ctx.strokeStyle = "rgba(90, 158, 150, 0.85)";
  ctx.lineWidth = 2;
  ctx.stroke();

  values.forEach((v, i) => {
    const pct = Math.min(100, Math.max(0, Number(v) || 0)) / 100;
    const angle = -Math.PI / 2 + (i * 2 * Math.PI) / n;
    const x = cx + Math.cos(angle) * radius * pct;
    const y = cy + Math.sin(angle) * radius * pct;
    ctx.beginPath();
    ctx.arc(x, y, 4, 0, Math.PI * 2);
    ctx.fillStyle = i === n - 1 ? "#e0b85c" : "#5eead4";
    ctx.fill();
  });

  const legend = document.getElementById("radar-legend");
  if (legend) {
    legend.innerHTML = labels
      .map((label, i) => {
        const score = Math.round(values[i] || 0);
        const color = i === n - 1 ? "#e0b85c" : "#5eead4";
        return `<span><i style="background:${color}"></i>${esc(label)} ${score}%</span>`;
      })
      .join("");
  }
}

function agentLayerClass(layer) {
  if (layer === "cloud") return "agent-card--cloud";
  if (layer === "routing") return "agent-card--routing";
  return "agent-card--local";
}

function agentHealthClass(note) {
  const text = String(note || "").toLowerCase();
  if (text.includes("all checks passed")) return "agent-health--ok";
  if (text.includes("mirror ok") || text.includes("mirror errors") || text.includes("no sync yet")) {
    return "agent-health--warn";
  }
  if (text.includes("offline") || text.includes("missing") || text.includes("not built")) {
    return "agent-health--warn";
  }
  return "agent-health--ok";
}

function sortAgentsForDisplay(agents) {
  if (!state.expandedAgentId) return agents;
  const expanded = agents.filter((a) => a.id === state.expandedAgentId);
  const rest = agents.filter((a) => a.id !== state.expandedAgentId);
  return [...expanded, ...rest];
}

function renderAgentCard(a) {
  const layerCls = agentLayerClass(a.layer);
  const isExpanded = state.expandedAgentId === a.id;
  const isActive = state.activeAgentId === a.id;
  const wrapCls = [
    "agent-card-wrap",
    layerCls.replace("agent-card", "agent-card-wrap"),
    isExpanded ? "agent-card-wrap--expanded agent-card-wrap--flipped" : "",
    isActive ? "agent-card-wrap--active" : "",
  ]
    .filter(Boolean)
    .join(" ");
  const healthCls = agentHealthClass(a.health_note);
  const triggers = (a.triggers || [])
    .map((t) => `<li><code>${esc(t)}</code></li>`)
    .join("");

  return `<article class="${wrapCls}" data-agent-id="${esc(a.id)}" tabindex="0" role="button" aria-expanded="${isExpanded ? "true" : "false"}" aria-label="Show ${esc(a.name)} details">
      <div class="agent-card-inner">
        <div class="agent-card-face agent-card-front ${layerCls}">
          <div class="agent-card-head">
            <h3>${esc(a.name)}</h3>
            <span class="agent-status agent-status--${esc(a.status)}">${esc(a.status)}</span>
          </div>
          <div class="model">${esc(a.model)}</div>
          <p class="role">${esc(a.role)}</p>
          <div class="agent-metrics">
            <span>Score <strong>${a.score}%</strong></span>
            <span>Calls <strong>${a.calls}</strong></span>
            <span>Tokens <strong>${formatTokenCount(a.tokens || 0)}</strong></span>
          </div>
          <p class="agent-card-hint muted">Click for details</p>
        </div>
        <div class="agent-card-face agent-card-back ${layerCls}">
          <div class="agent-card-back-head">
            <div>
              <h3>${esc(a.name)}</h3>
              <p class="agent-card-layer muted">${esc(a.layer)} · ${esc(a.model)}</p>
            </div>
            <button type="button" class="agent-card-close" data-agent-close aria-label="Close">×</button>
          </div>
          <div class="agent-health ${healthCls}">${esc(a.health_note || "All checks passed")}</div>
          <dl class="agent-detail-grid">
            <div><dt>Status</dt><dd><span class="agent-status agent-status--${esc(a.status)}">${esc(a.status)}</span></dd></div>
            <div><dt>Score</dt><dd>${a.score}%</dd></div>
            <div><dt>Calls</dt><dd>${a.calls} <span class="muted">(${a.today_calls || 0} today)</span></dd></div>
            <div><dt>Tokens</dt><dd>${formatTokenCount(a.tokens || 0)} <span class="muted">(${formatTokenCount(a.today_tokens || 0)} today)</span></dd></div>
            <div><dt>Last active</dt><dd>${esc(formatRelativeTime(a.last_active))}</dd></div>
            <div><dt>Runtime</dt><dd>${esc(a.detail || "—")}</dd></div>
          </dl>
          ${triggers ? `<div class="agent-triggers"><h4>Try in Ops chat</h4><ul>${triggers}</ul></div>` : ""}
          <p class="agent-card-role">${esc(a.role)}</p>
        </div>
      </div>
  </article>`;
}

function clearExpandedAgentHeight(wrap) {
  if (!wrap) return;
  wrap.style.removeProperty("min-height");
  wrap.style.removeProperty("height");
  wrap.querySelector(".agent-card-inner")?.style.removeProperty("min-height");
  wrap.querySelector(".agent-card-inner")?.style.removeProperty("height");
}

function measureAgentExpandedHeight(wrap) {
  const back = wrap?.querySelector(".agent-card-back");
  if (!back) return AGENT_CARD_MIN_PX;
  return Math.max(AGENT_CARD_MIN_PX, back.scrollHeight + 12);
}

function lockAgentCardHeight(wrap) {
  const inner = wrap.querySelector(".agent-card-inner");
  const h = Math.max(AGENT_CARD_MIN_PX, Math.round(wrap.getBoundingClientRect().height));
  wrap.style.minHeight = `${h}px`;
  wrap.style.height = `${h}px`;
  if (inner) {
    inner.style.minHeight = `${h}px`;
    inner.style.height = `${h}px`;
  }
}

function setAgentCardTargetHeight(wrap, heightPx) {
  const inner = wrap.querySelector(".agent-card-inner");
  const h = Math.max(AGENT_CARD_MIN_PX, Math.round(heightPx));
  wrap.style.minHeight = `${h}px`;
  wrap.style.height = `${h}px`;
  if (inner) {
    inner.style.minHeight = `${h}px`;
    inner.style.height = `${h}px`;
  }
}

function settleAgentCardHeight(wrap) {
  const inner = wrap.querySelector(".agent-card-inner");
  const h = measureAgentExpandedHeight(wrap);
  wrap.style.minHeight = `${h}px`;
  wrap.style.removeProperty("height");
  if (inner) {
    inner.style.minHeight = `${h}px`;
    inner.style.removeProperty("height");
  }
}

function waitForAgentHeight(wrap) {
  return new Promise((resolve) => {
    if (!wrap) {
      resolve();
      return;
    }
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      wrap.removeEventListener("transitionend", onEnd);
      clearTimeout(fallback);
      resolve();
    };
    const onEnd = (e) => {
      if (e.target === wrap && (e.propertyName === "min-height" || e.propertyName === "height")) finish();
    };
    const fallback = setTimeout(finish, AGENT_EXPAND_MS + 80);
    wrap.addEventListener("transitionend", onEnd);
  });
}

async function animateAgentCardHeight(wrap, toPx) {
  lockAgentCardHeight(wrap);
  await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  setAgentCardTargetHeight(wrap, toPx);
  await waitForAgentHeight(wrap);
}

function syncExpandedAgentHeight(wrap) {
  const targets = wrap
    ? [wrap]
    : [...document.querySelectorAll(".agent-card-wrap--expanded")];
  targets.forEach((card) => settleAgentCardHeight(card));
}

function waitForAgentFlip(inner) {
  return new Promise((resolve) => {
    if (!inner) {
      resolve();
      return;
    }
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      inner.removeEventListener("transitionend", onEnd);
      clearTimeout(fallback);
      resolve();
    };
    const onEnd = (e) => {
      if (e.target === inner && e.propertyName === "transform") finish();
    };
    const fallback = setTimeout(finish, AGENT_FLIP_MS + 80);
    inner.addEventListener("transitionend", onEnd);
  });
}

function agentCardWrap(id) {
  return document.querySelector(`.agent-card-wrap[data-agent-id="${CSS.escape(id)}"]`);
}

async function closeAgentCard({ animate = true } = {}) {
  const id = state.expandedAgentId;
  if (!id) return;

  const wrap = agentCardWrap(id);
  const inner = wrap?.querySelector(".agent-card-inner");

  if (!wrap || !animate || state.agentCardAnimating) {
    state.expandedAgentId = null;
    state.agentCardAnimating = false;
    renderAgents();
    return;
  }

  state.agentCardAnimating = true;
  wrap.classList.add("agent-card-wrap--animating");
  wrap.setAttribute("aria-expanded", "false");

  // 1. Flip back while still full-width / full-height
  requestAnimationFrame(() => {
    wrap.classList.remove("agent-card-wrap--flipped");
  });
  await waitForAgentFlip(inner);

  // 2. Collapse height on the front face
  wrap.classList.add("agent-card-wrap--collapsing");
  await animateAgentCardHeight(wrap, AGENT_CARD_MIN_PX);
  wrap.classList.remove("agent-card-wrap--collapsing", "agent-card-wrap--expanded");
  clearExpandedAgentHeight(wrap);
  wrap.classList.remove("agent-card-wrap--animating");

  state.expandedAgentId = null;
  state.agentCardAnimating = false;
  renderAgents();
}

async function openAgentCard(id, { animate = true } = {}) {
  const grid = document.getElementById("agents-grid");
  const wrap = agentCardWrap(id);
  if (!wrap || !grid) {
    state.expandedAgentId = id;
    renderAgents();
    return;
  }

  if (state.expandedAgentId && state.expandedAgentId !== id) {
    await closeAgentCard({ animate });
  }

  state.expandedAgentId = id;
  state.agentCardAnimating = true;
  wrap.classList.add("agent-card-wrap--animating");
  wrap.setAttribute("aria-expanded", "true");
  wrap.classList.remove("agent-card-wrap--expanded");
  clearExpandedAgentHeight(wrap);

  if (!animate) {
    wrap.classList.add("agent-card-wrap--flipped", "agent-card-wrap--expanded");
    grid.insertBefore(wrap, grid.firstChild);
    settleAgentCardHeight(wrap);
    wrap.classList.remove("agent-card-wrap--animating");
    state.agentCardAnimating = false;
    return;
  }

  // 1. Flip in place
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      wrap.classList.add("agent-card-wrap--flipped");
    });
  });
  await waitForAgentFlip(wrap.querySelector(".agent-card-inner"));

  // 2. Full width + move to top, then grow height to fit back content
  wrap.classList.add("agent-card-wrap--expanded", "agent-card-wrap--expanding");
  grid.insertBefore(wrap, grid.firstChild);
  setAgentCardTargetHeight(wrap, AGENT_CARD_MIN_PX);
  await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  const targetH = measureAgentExpandedHeight(wrap);
  await animateAgentCardHeight(wrap, targetH);
  wrap.classList.remove("agent-card-wrap--expanding");
  settleAgentCardHeight(wrap);

  wrap.classList.remove("agent-card-wrap--animating");
  state.agentCardAnimating = false;
  wrap.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function toggleAgentCard(id) {
  if (state.agentCardAnimating) return;
  if (state.expandedAgentId === id) {
    await closeAgentCard({ animate: true });
    return;
  }
  await openAgentCard(id, { animate: true });
}

function renderAgents() {
  if (state.agentCardAnimating) return;

  const data = state.agents || {};
  const agents = sortAgentsForDisplay(data.agents || []);
  drawAgentsRadar(data.radar);
  const grid = document.getElementById("agents-grid");
  if (!grid) return;
  if (!agents.length) {
    grid.innerHTML = `<p class="muted">${agentsUnavailableHtml()}</p>`;
    return;
  }
  grid.innerHTML = agents.map(renderAgentCard).join("");
  if (state.expandedAgentId) {
    requestAnimationFrame(() => syncExpandedAgentHeight());
  }
}

function syncStatusLabel(health, overview) {
  const h = health || {};
  const o = overview || {};
  const syncErrs = h.sync_errors || o.errors || [];
  if (!h.last_sync && !o.last_sync) return { ok: false, label: "Needs sync" };
  if (syncErrs.length) return { ok: false, label: `${syncErrs.length} sync error${syncErrs.length === 1 ? "" : "s"}` };
  if (h.graphify_error || o.graphify_error) return { ok: true, label: "Mirror OK · graph warn" };
  return { ok: true, label: "Synced" };
}

function setStatusLabel(ok, label) {
  const el = document.getElementById("status-label");
  const dot = document.getElementById("status-dot");
  if (el) el.textContent = label || (ok ? "Synced" : "Needs sync");
  dot?.classList.toggle("ok", !!ok);
  dot?.classList.toggle("warn", !!ok && /warn|error/i.test(label || ""));
}

function applyHealth(h) {
  state.health = { ...state.health, ...h };
  const { ok, label } = syncStatusLabel(h, state.overview);
  state.online = true;
  setStatusLabel(ok, label);
}

function applyBootstrap(data) {
  state.health = data.health || state.health || {};
  state.overview = data.overview || state.overview || {};
  const { ok, label } = syncStatusLabel(state.health, state.overview);
  setStatusLabel(ok, label);

  if (data.agents?.agents?.length) {
    state.agents = data.agents;
    state.agentsError = "";
  }
  if (data.tokenUsage?.agents) state.tokenUsage = data.tokenUsage;
  if (data.graphify) state.graphify = data.graphify;
  if (data.repos) state.repos = data.repos;
  if (data.kanban) applyKanbanData(data.kanban, { forceBoard: isKanbanTabActive() });
  if (data.approvals) {
    state.approvals = data.approvals;
    renderApprovals();
  }

  const tbody = document.querySelector("#repos-table tbody");
  const repos = (data.repos && data.repos.repos) || [];
  tbody.innerHTML = repos.length
    ? repos
        .map(
          (r) => `<tr>
            <td><span class="repo-id">${esc(r.id)}</span></td>
            <td class="muted">${esc(r.path || "")}</td>
            <td class="num"><span class="file-count">${r.manifest_count ?? 0}</span></td>
          </tr>`
        )
        .join("")
    : `<tr><td colspan="3" class="muted" style="text-align:center;padding:2rem">No repos configured</td></tr>`;

  renderTokenUsage();
  renderOverview();
  renderGraphStats();
  renderAgents();
}

function renderApprovals() {
  const list = document.getElementById("approvals-list");
  const badge = document.getElementById("badge-approvals");
  const pending = state.approvals?.pending || [];
  const n = pending.length;
  if (badge) {
    badge.textContent = String(n);
    badge.classList.toggle("hidden", n === 0);
  }
  if (!list) return;
  if (!n) {
    list.innerHTML = `<p class="muted">All clear — no pending approvals.</p>`;
    return;
  }
  list.innerHTML = pending
    .map(
      (d) => `<article class="approval-card glass" data-id="${esc(d.id)}">
      <h3>${esc(d.summary || d.kind || "Approval")}</h3>
      <pre class="approval-diff muted">${esc(d.description || "")}</pre>
      <div class="approval-actions">
        <button type="button" class="btn btn-primary btn-approval-approve">Approve</button>
        <button type="button" class="btn btn-ghost btn-approval-reject">Reject</button>
      </div>
    </article>`
    )
    .join("");
}

async function loadAgents() {
  try {
    const [agents, tokenUsage] = await Promise.all([api("/api/agents"), api("/api/token-usage")]);
    state.agents = agents;
    state.tokenUsage = tokenUsage;
    state.agentsError = "";
    renderTokenUsage();
    renderAgents();
  } catch (e) {
    state.agentsError = e.message || "Could not load agents";
    renderAgents();
  }
}

let refreshInFlight = null;

function renderBootstrapSkeleton() {
  setStatusLabel(false, "Connecting…");
  const cards = document.getElementById("overview-cards");
  if (cards) {
    cards.classList.add("is-loading");
    cards.innerHTML = Array.from({ length: 6 }, () => '<div class="card skeleton-card"><div class="label">…</div><div class="value">—</div></div>').join("");
  }
  const deckPulse = document.getElementById("deck-pulse");
  if (deckPulse && !deckPulse.innerHTML.trim()) {
    deckPulse.innerHTML = '<p class="muted deck-card__note">Loading…</p>';
  }
}

function clearBootstrapSkeleton() {
  document.getElementById("overview-cards")?.classList.remove("is-loading");
}

async function refreshLightweight() {
  try {
    const health = await api("/api/health", { timeout: 8000 });
    applyHealth(health);
  } catch {
    /* health must not block overview/agents */
  }
  state.online = true;
  try {
    const overview = await api("/api/overview", { timeout: 8000 });
    if (overview && !overview.hint) state.overview = overview;
  } catch {
    /* keep cached overview if any */
  }
  try {
    const agents = await api("/api/agents", { timeout: 8000 });
    state.agents = agents;
    state.agentsError = "";
  } catch (e) {
    state.agentsError = e.message || "Agents unavailable";
  }
  const { ok, label } = syncStatusLabel(state.health, state.overview);
  setStatusLabel(ok, state.agentsError ? "Degraded" : label);
  renderTokenUsage();
  renderOverview();
  renderGraphStats();
  renderAgents();
  refreshKanban().catch(() => {});
  refreshQueryLog().catch(() => {});
}

async function refreshQueryLog() {
  const list = document.getElementById("query-log-list");
  if (!list) return;
  try {
    const data = await api("/api/query-log?limit=15", { timeout: 5000 });
    const entries = data.entries || [];
    if (!entries.length) {
      list.innerHTML = `<li>No queries logged yet.</li>`;
      return;
    }
    list.innerHTML = entries
      .map((row) => {
        const fb = row.fallback ? `<span class="query-log-fallback">fallback</span> · ` : "";
        const q = esc((row.question || "").slice(0, 60));
        const route = esc(row.route || "—");
        const docs = row.doc_count ?? 0;
        return `<li>${fb}<strong>${route}</strong> · ${docs} doc(s) · ${q}</li>`;
      })
      .join("");
  } catch {
    list.innerHTML = `<li class="muted">Query log unavailable.</li>`;
  }
}

async function refresh() {
  if (refreshInFlight) return refreshInFlight;
  refreshInFlight = (async () => {
    try {
      const data = await api("/api/bootstrap", { timeout: 30000 });
      applyBootstrap(data);
      state.online = true;
      if (!(data.agents?.agents?.length)) await loadAgents();
      clearBootstrapSkeleton();
    } catch (err) {
      try {
        await api("/api/ping", { timeout: 2500 });
        await refreshLightweight();
        const { ok, label } = syncStatusLabel(state.health, state.overview);
        setStatusLabel(ok, state.agentsError ? "Degraded" : label);
        clearBootstrapSkeleton();
        return;
      } catch {
        state.online = false;
        state.agentsError = "Cannot reach Clio on port 8799";
        setStatusLabel(false, "Offline");
        renderAgents();
        renderTokenUsage();
      }
    } finally {
      refreshInFlight = null;
    }
  })();
  return refreshInFlight;
}

function switchTab(tab) {
  document.querySelectorAll(".tabs button").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
  document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === `panel-${tab}`));
  if (tab === "vault") loadVaultTree();
  if (tab === "agents") requestAnimationFrame(() => drawAgentsRadar(state.agents?.radar));
  if (tab === "kanban") loadKanban().catch((err) => alert(err?.message || "Kanban failed to load"));
  if (tab === "graph") {
    ensureVisNetwork()
      .then(() => refreshGraphNetworkView())
      .catch(() => {});
  }
}

let kanbanSnapshot = "";
let kanbanRefreshInFlight = null;

function isKanbanTabActive() {
  return document.getElementById("panel-kanban")?.classList.contains("active");
}

function kanbanFingerprint(data) {
  const tasks = data?.tasks || [];
  return tasks
    .map((t) => `${t.id}\t${t.status}\t${t.title}\t${t.assignee}\t${t.priority || ""}`)
    .sort()
    .join("\n");
}

function applyKanbanData(data, { forceBoard = false } = {}) {
  const snap = kanbanFingerprint(data);
  const changed = snap !== kanbanSnapshot;
  kanbanSnapshot = snap;
  state.kanban = data;
  renderKanban({ board: forceBoard || changed || isKanbanTabActive() });
}

const KANBAN_COLUMNS = [
  { id: "todo", title: "To Do", statuses: ["triage", "todo", "scheduled"] },
  { id: "progress", title: "In Progress", statuses: ["running"] },
  { id: "review", title: "Review", statuses: ["ready", "review"] },
  { id: "blocked", title: "Blocked", statuses: ["blocked"] },
  { id: "done", title: "Done", statuses: ["done", "archived"] },
];

const KANBAN_STATUS_LABELS = {
  triage: "Triage",
  todo: "To Do",
  scheduled: "Scheduled",
  ready: "Ready",
  running: "In Progress",
  review: "Review",
  blocked: "Blocked",
  done: "Done",
  archived: "Archived",
};

function kanbanColumnForStatus(status) {
  const st = String(status || "").toLowerCase();
  const col = KANBAN_COLUMNS.find((c) => c.statuses.includes(st));
  return col?.id || "todo";
}

function renderKanbanCard(task) {
  const status = String(task.status || "todo").toLowerCase();
  const done = status === "done" || status === "archived";
  const statusLabel = KANBAN_STATUS_LABELS[status] || status;
  const body = (task.body || "").trim();
  const excerpt = body ? `<p class="kanban-card-body">${esc(body.slice(0, 120))}${body.length > 120 ? "…" : ""}</p>` : "";
  const reviewReady = status === "ready" || status === "review";
  const actions = done
    ? ""
    : `<div class="kanban-card-actions">
        <button type="button" class="btn ${reviewReady ? "btn-primary" : "btn-ghost"} btn-sm" data-kanban-done="${esc(task.id)}">${reviewReady ? "Done" : "Mark done"}</button>
      </div>`;

  return `<article class="kanban-card kanban-card--${esc(status)}" data-task-id="${esc(task.id)}">
    <div class="kanban-card-top">
      <code class="kanban-card-id">${esc(task.id)}</code>
      <span class="kanban-card-pill">${esc(statusLabel)}</span>
    </div>
    <h3 class="kanban-card-title">${esc(task.title || "Untitled")}</h3>
    ${excerpt}
    <footer class="kanban-card-foot">
      <span class="kanban-card-assignee" title="Assignee">${esc(state.kanban?.assignee_labels?.[task.assignee] || task.assignee || "—")}</span>
      ${task.priority ? `<span class="kanban-card-priority">P${esc(String(task.priority))}</span>` : ""}
    </footer>
    ${actions}
  </article>`;
}

async function refreshKanban({ forceBoard = false, quiet = true } = {}) {
  if (kanbanRefreshInFlight) return kanbanRefreshInFlight;
  kanbanRefreshInFlight = (async () => {
    try {
      const data = await api("/api/kanban", { timeout: 20000 });
      applyKanbanData(data, { forceBoard });
    } catch (err) {
      if (!quiet) throw err;
    } finally {
      kanbanRefreshInFlight = null;
    }
  })();
  return kanbanRefreshInFlight;
}

async function loadKanban() {
  return refreshKanban({ forceBoard: true, quiet: false });
}

function renderKanban({ board = true } = {}) {
  const boardEl = document.getElementById("kanban-board");
  const tasks = state.kanban?.tasks || [];
  const total = state.kanban?.total ?? tasks.length;
  const meta = document.getElementById("kanban-meta");
  if (meta) {
    const board = state.kanban?.board || state.kanban?.profile || "clio";
    const agents = (state.kanban?.team_assignees || []).filter((a) => a !== board).join(", ");
    meta.textContent = `${total} issue${total === 1 ? "" : "s"} · board ${board}${agents ? ` · agents: ${agents}` : ""}`;
  }
  const badge = document.getElementById("badge-kanban");
  const open = tasks.filter((t) => !["done", "archived"].includes(t.status)).length;
  if (badge) {
    badge.textContent = String(open);
    badge.classList.toggle("hidden", open === 0);
  }

  const byColumn = Object.fromEntries(KANBAN_COLUMNS.map((c) => [c.id, []]));
  for (const task of tasks) {
    const col = kanbanColumnForStatus(task.status);
    (byColumn[col] || byColumn.todo).push(task);
  }

  if (!boardEl || !board) return;

  boardEl.innerHTML = KANBAN_COLUMNS.map((col) => {
    const colTasks = byColumn[col.id] || [];
    const cards = colTasks.length
      ? colTasks.map(renderKanbanCard).join("")
      : `<p class="kanban-column-empty muted">No issues</p>`;
    return `<section class="kanban-column kanban-column--${col.id}" aria-label="${esc(col.title)}">
      <header class="kanban-column-head">
        <h3>${esc(col.title)}</h3>
        <span class="kanban-column-count">${colTasks.length}</span>
      </header>
      <div class="kanban-column-cards">${cards}</div>
    </section>`;
  }).join("");
}

document.getElementById("tabs").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-tab]");
  if (!btn) return;
  switchTab(btn.dataset.tab);
});

document.getElementById("btn-kanban-refresh")?.addEventListener("click", () => {
  loadKanban().catch((err) => alert(err?.message || "Kanban refresh failed"));
});

document.getElementById("approvals-list")?.addEventListener("click", async (e) => {
  const card = e.target.closest(".approval-card");
  if (!card) return;
  const id = card.dataset.id;
  if (e.target.closest(".btn-approval-approve")) {
    try {
      await api(`/api/approvals/${id}/approve`, { method: "POST" });
      await refresh();
    } catch (err) {
      alert(err.message || "Approve failed");
    }
  }
  if (e.target.closest(".btn-approval-reject")) {
    try {
      await api(`/api/approvals/${id}/reject`, { method: "POST" });
      await refresh();
    } catch (err) {
      alert(err.message || "Reject failed");
    }
  }
});

document.getElementById("kanban-board")?.addEventListener("click", async (e) => {
  const btn = e.target.closest("[data-kanban-done]");
  if (!btn) return;
  const id = btn.getAttribute("data-kanban-done");
  try {
    await api(`/api/kanban/${encodeURIComponent(id)}/complete`, { method: "POST" });
    await loadKanban();
  } catch (err) {
    alert(err?.message || "Complete failed");
  }
});

document.getElementById("btn-sync").addEventListener("click", async () => {
  const btn = document.getElementById("btn-sync");
  btn.disabled = true;
  setStatusLabel(true, "Syncing…");
  try {
    const overview = await api("/api/sync", { method: "POST", timeout: SYNC_TIMEOUT_MS });
    state.overview = overview;
    const { ok, label } = syncStatusLabel(state.health, overview);
    setStatusLabel(ok, label);
    state.vault.tree = null;
    state.vault.linkIndex = null;
    await refresh();
    await refreshKanban({ forceBoard: true });
    if (document.getElementById("panel-vault").classList.contains("active")) loadVaultTree();
  } catch (e) {
    const { ok, label } = syncStatusLabel(state.health, state.overview);
    setStatusLabel(ok, ok ? label : "Sync request failed");
    alert(e.message);
  } finally {
    btn.disabled = false;
  }
});

document.getElementById("btn-graphify").addEventListener("click", async () => {
  try {
    await api("/api/graphify/update", { method: "POST", timeout: GRAPHIFY_TIMEOUT_MS });
    await refresh();
    await refreshKanban({ forceBoard: true });
  } catch (e) {
    alert(e.message);
  }
});

document.getElementById("btn-open-vault")?.addEventListener("click", async () => {
  const btn = document.getElementById("btn-open-vault");
  try {
    if (btn) btn.disabled = true;
    await api("/api/vault/open-obsidian", { method: "POST", timeout: 15000 });
  } catch (e) {
    alert(e.message || "Could not open Obsidian");
  } finally {
    if (btn) btn.disabled = false;
  }
});

let graphNetwork = null;
let visNetworkLoadPromise = null;
let graphVizResizeObserver = null;
let graphVizWheelBound = false;
let graphViewHasInteracted = false;

const GRAPH_ZOOM_MIN = 0.12;
const GRAPH_ZOOM_MAX = 2.75;
const GRAPH_ZOOM_STEP = 1.22;

function ensureVisNetwork() {
  if (typeof vis !== "undefined") return Promise.resolve();
  if (visNetworkLoadPromise) return visNetworkLoadPromise;
  visNetworkLoadPromise = new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.src = "https://unpkg.com/vis-network@9.1.6/standalone/umd/vis-network.min.js";
    s.crossOrigin = "anonymous";
    s.onload = () => resolve();
    s.onerror = () => reject(new Error("vis-network failed to load"));
    document.head.appendChild(s);
  });
  return visNetworkLoadPromise;
}

const GRAPH_COMMUNITY_COLORS = [
  "#d4a84b", "#5eb8b0", "#c97b84", "#8b9fd4", "#9bc97b",
  "#b88bc9", "#d49b6a", "#6ab0d4", "#c9b86a", "#7bc99e",
];

function graphCommunityColor(community) {
  const n = Number(community);
  if (!Number.isFinite(n)) return "#888";
  return GRAPH_COMMUNITY_COLORS[Math.abs(n) % GRAPH_COMMUNITY_COLORS.length];
}

function truncateLabel(text, max = 36) {
  const s = String(text || "");
  return s.length <= max ? s : `${s.slice(0, max - 1)}…`;
}

function clampGraphScale(scale) {
  return Math.min(GRAPH_ZOOM_MAX, Math.max(GRAPH_ZOOM_MIN, scale));
}

function refreshGraphNetworkView({ fit = false } = {}) {
  if (!graphNetwork) return;
  const container = document.getElementById("graph-viz");
  if (!container || container.clientWidth < 8 || container.clientHeight < 8) return;
  graphNetwork.redraw();
  if (fit && !graphViewHasInteracted) {
    graphNetwork.fit({ animation: { duration: 200, easingFunction: "easeInOutQuad" } });
  }
}

function bindGraphVizContainer(container) {
  if (!container || graphVizWheelBound) return;
  container.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
    },
    { passive: false }
  );
  graphVizWheelBound = true;

  if (typeof ResizeObserver === "undefined") return;
  if (graphVizResizeObserver) graphVizResizeObserver.disconnect();
  graphVizResizeObserver = new ResizeObserver(() => {
    refreshGraphNetworkView();
  });
  graphVizResizeObserver.observe(container);
}

function graphZoomBy(factor) {
  if (!graphNetwork) return;
  graphViewHasInteracted = true;
  const scale = clampGraphScale(graphNetwork.getScale() * factor);
  graphNetwork.moveTo({
    scale,
    animation: { duration: 180, easingFunction: "easeInOutQuad" },
  });
}

function graphZoomReset() {
  if (!graphNetwork) return;
  graphViewHasInteracted = false;
  graphNetwork.fit({ animation: { duration: 260, easingFunction: "easeInOutQuad" } });
}

function attachGraphNetworkHandlers(nodes) {
  if (!graphNetwork) return;

  graphNetwork.on("zoom", (params) => {
    graphViewHasInteracted = true;
    const scale = params?.scale;
    if (typeof scale !== "number") return;
    const clamped = clampGraphScale(scale);
    if (Math.abs(clamped - scale) > 0.001) {
      graphNetwork.moveTo({ scale: clamped, animation: false });
    }
  });

  graphNetwork.on("dragStart", () => {
    graphViewHasInteracted = true;
  });

  graphNetwork.on("click", (params) => {
    if (!params.nodes.length) return;
    const id = params.nodes[0];
    const node = nodes.find((n) => n.id === id);
    if (node?.vault_path) openVaultDocFromGraph(node.vault_path);
  });
}

async function renderGraphViz(graph) {
  const container = document.getElementById("graph-viz");
  const meta = document.getElementById("graph-viz-meta");
  const nodes = graph?.nodes || [];
  const edges = graph?.edges || [];

  if (graphNetwork) {
    graphNetwork.destroy();
    graphNetwork = null;
  }
  graphViewHasInteracted = false;

  if (!nodes.length) {
    container.innerHTML = `<p class="muted graph-viz-empty">No graph nodes matched — see references below.</p>`;
    meta.textContent = "";
    return;
  }

  try {
    await ensureVisNetwork();
  } catch {
    container.innerHTML = `<p class="muted graph-viz-empty">Visualization library failed to load.</p>`;
    meta.textContent = "";
    return;
  }

  container.innerHTML = "";
  bindGraphVizContainer(container);
  const communities = [...new Set(nodes.map((n) => n.community).filter((c) => c != null))];
  meta.textContent = `${nodes.length} nodes · ${edges.length} edges${communities.length ? ` · ${communities.length} communities` : ""}`;

  const visNodes = new vis.DataSet(
    nodes.map((n) => ({
      id: n.id,
      label: truncateLabel(n.label),
      title: `${n.label}\n${n.source_file}`,
      group: n.community ?? 0,
      color: {
        background: graphCommunityColor(n.community),
        border: "rgba(255,255,255,0.35)",
        highlight: { background: graphCommunityColor(n.community), border: "#fff" },
      },
      font: { color: "#f5f0e6", size: 12, face: "DM Sans" },
    }))
  );
  const visEdges = new vis.DataSet(
    edges.map((e, i) => ({
      id: i,
      from: e.from,
      to: e.to,
      title: e.relation || "related",
      arrows: "to",
      color: { color: "rgba(212,168,75,0.35)", highlight: "rgba(212,168,75,0.8)" },
      width: 1,
    }))
  );

  graphNetwork = new vis.Network(
    container,
    { nodes: visNodes, edges: visEdges },
    {
      physics: {
        enabled: true,
        stabilization: { iterations: 90, fit: false },
        barnesHut: { gravitationalConstant: -2800, springLength: 110, avoidOverlap: 0.15 },
      },
      interaction: {
        hover: true,
        tooltipDelay: 120,
        zoomView: true,
        dragView: true,
        dragNodes: true,
        zoomSpeed: 0.55,
        keyboard: { enabled: false },
        multiselect: false,
        navigationButtons: false,
      },
      nodes: { shape: "dot", size: 14, borderWidth: 1 },
      edges: { smooth: { type: "continuous" } },
    }
  );

  attachGraphNetworkHandlers(nodes);

  let graphStabilized = false;
  graphNetwork.on("stabilizationIterationsDone", () => {
    if (graphStabilized || !graphNetwork) return;
    graphStabilized = true;
    graphNetwork.setOptions({ physics: { enabled: false } });
    requestAnimationFrame(() => refreshGraphNetworkView({ fit: true }));
  });
}

function renderGraphRefs(documents) {
  const el = document.getElementById("graph-refs");
  if (!documents?.length) {
    el.innerHTML = `<p class="muted">No document references parsed.</p>`;
    return;
  }

  el.innerHTML = documents
    .map((doc) => {
      const fileName = esc(
        doc.vault_path?.split("/").pop() ||
          doc.source_file?.split("/").pop() ||
          doc.source_file ||
          "Document",
      );
      const path = esc(doc.vault_path || "");
      const sections = (doc.sections || [])
        .map(
          (s) => `
          <li class="graph-ref-section">
            <span class="graph-ref-label">${esc(s.label)}</span>
            <span class="graph-ref-loc">${esc(s.location || "")}</span>
          </li>`
        )
        .join("");
      return `
        <article class="graph-ref-doc glass">
          <header class="graph-ref-head">
            <div>
              <strong>${fileName}</strong>
              <div class="muted graph-ref-path">${esc(doc.source_file || "")}</div>
            </div>
            <button type="button" class="btn btn-sm btn-primary graph-open-vault" data-vault-path="${path}">Open in Vault</button>
          </header>
          <ul class="graph-ref-sections">${sections}</ul>
        </article>`;
    })
    .join("");

  el.querySelectorAll(".graph-open-vault").forEach((btn) => {
    btn.addEventListener("click", () => openVaultDocFromGraph(btn.dataset.vaultPath));
  });
}

async function openVaultDocFromGraph(vaultPath) {
  if (!vaultPath) return;
  switchTab("vault");
  await loadVaultTree();
  await openVaultDoc(vaultPath);
}

async function renderGraphResults(data) {
  const root = document.getElementById("graph-results");
  const placeholder = document.getElementById("graph-placeholder");
  const body = document.getElementById("graph-results-body");
  const isError = data?.answer?.startsWith("(") && data?.answer?.endsWith(")");
  const hasResults = (data?.documents?.length > 0) || (data?.graph?.nodes?.length > 0);

  if (isError || !hasResults) {
    root.classList.add("is-empty");
    body.classList.add("hidden");
    placeholder.classList.remove("hidden");
    placeholder.textContent = data?.headline || data?.answer || "No results.";
    if (graphNetwork) {
      graphNetwork.destroy();
      graphNetwork = null;
    }
    return;
  }

  root.classList.remove("is-empty");
  placeholder.classList.add("hidden");
  body.classList.remove("hidden");

  document.getElementById("graph-headline").textContent = data.headline || "Graph results";
  const starts = (data.summary?.starts || []).filter(Boolean);
  const metaBits = [
    data.query_route ? `${data.query_route}` : null,
    data.summary?.algorithm ? `${data.summary.algorithm} depth ${data.summary.depth ?? "?"}` : null,
    starts.length ? `started from ${starts.slice(0, 3).join(", ")}` : null,
    `${data.documents.reduce((n, d) => n + (d.sections?.length || 0), 0)} sections shown`,
  ].filter(Boolean);
  document.getElementById("graph-meta").textContent = metaBits.join(" · ");

  const fallbackEl = document.getElementById("graph-fallback-note");
  if (fallbackEl) {
    if (data.query_fallback && data.graphify_rejected) {
      fallbackEl.textContent = `Graphify had no match (${data.graphify_rejected}) — showing vault results.`;
      fallbackEl.classList.remove("hidden");
    } else {
      fallbackEl.textContent = "";
      fallbackEl.classList.add("hidden");
    }
  }

  renderGraphRefs(data.documents);
  await renderGraphViz(data.graph || {});
  const answerEl = document.getElementById("graph-answer");
  if (answerEl) {
    if (data.synthesized && data.answer_text) {
      answerEl.innerHTML = renderMarkdown(data.answer_text);
    } else {
      answerEl.textContent = data.answer || "";
    }
  }
}

async function runGraphQuery(q) {
  const question = (q || "").trim();
  if (!question) return;
  document.getElementById("graph-question").value = question;

  const root = document.getElementById("graph-results");
  const placeholder = document.getElementById("graph-placeholder");
  const body = document.getElementById("graph-results-body");
  root.classList.add("is-empty");
  body.classList.add("hidden");
  placeholder.classList.remove("hidden");
  placeholder.textContent = "Querying graph…";

  try {
    const r = await api("/api/graphify/query", {
      method: "POST",
      body: JSON.stringify({ question, session_id: state.chatSessionId, synthesize: true }),
    });
    if (r.session_id) state.chatSessionId = r.session_id;
    await renderGraphResults(r);
  } catch (err) {
    await renderGraphResults({ headline: err.message || "Query failed", answer: "", documents: [] });
  }
}

document.getElementById("graph-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  await runGraphQuery(document.getElementById("graph-question").value);
});

document.getElementById("graph-samples")?.addEventListener("click", (e) => {
  const chip = e.target.closest(".sample-chip");
  if (chip) runGraphQuery(chip.dataset.q);
});

document.getElementById("graph-zoom-in")?.addEventListener("click", () => graphZoomBy(GRAPH_ZOOM_STEP));
document.getElementById("graph-zoom-out")?.addEventListener("click", () => graphZoomBy(1 / GRAPH_ZOOM_STEP));
document.getElementById("graph-zoom-reset")?.addEventListener("click", () => graphZoomReset());

function updateChatSegmentThumb() {
  const track = document.getElementById("chat-segmented");
  const thumb = document.getElementById("chat-segment-thumb");
  const active = track?.querySelector(".chat-segment.active");
  if (!track || !thumb || !active) return;
  const trackRect = track.getBoundingClientRect();
  const activeRect = active.getBoundingClientRect();
  thumb.style.width = `${activeRect.width}px`;
  thumb.style.transform = `translateX(${activeRect.left - trackRect.left}px)`;
}

function switchChatMode(mode) {
  state.chatMode = mode;
  const track = document.getElementById("chat-segmented");
  if (track) track.dataset.active = mode;
  document.querySelectorAll(".chat-segment").forEach((btn) => {
    const on = btn.dataset.chatMode === mode;
    btn.classList.toggle("active", on);
    btn.setAttribute("aria-selected", on ? "true" : "false");
  });
  document.querySelectorAll(".chat-mode-panel").forEach((panel) => {
    const on = panel.id === `chat-mode-${mode}`;
    panel.classList.toggle("active", on);
    panel.hidden = !on;
  });
  requestAnimationFrame(updateChatSegmentThumb);
}

function isTier1VaultAnswer(r) {
  const qr = r.query_result || {};
  const route = String(r.route || qr.query_route || "");
  return (
    route.startsWith("codebase_features") ||
    route === "codebase_topic" ||
    route === "product_kb" ||
    Boolean(qr.tier1_answer)
  );
}

async function submitChatMessage(msg) {
  const message = (msg || "").trim();
  if (!message) return;
  const input = document.getElementById("chat-input");
  const log = document.getElementById("chat-log");
  if (!log) return;
  log.querySelector(".chat-welcome")?.remove();
  log.innerHTML += `<div class="msg msg-user">${esc(message)}</div>`;
  if (input) input.value = "";
  const pending = document.createElement("div");
  pending.className = "msg msg-bot";
  pending.innerHTML = `<span class="msg-meta">Clio</span>…`;
  log.appendChild(pending);
  log.scrollTop = log.scrollHeight;
  const r = await api("/api/chat", {
    method: "POST",
    timeout: GRAPHIFY_TIMEOUT_MS,
    body: JSON.stringify({
      message,
      mode: "ops",
      history: state.history.slice(-6),
      session_id: state.chatSessionId,
    }),
  });
  if (r.session_id) state.chatSessionId = r.session_id;
  const knownPaths = knownVaultPathsFromQuery(r.query_result);
  const needsVaultLinks =
    knownPaths.size > 0 ||
    /`[^`\n]+\.md`/i.test(r.reply || "") ||
    /\[\[[^\]]+\]\]/.test(r.reply || "");
  if (needsVaultLinks) await ensureVaultLinkIndex();

  const mdRoutes = new Set(["vault_write", "action", "remember", "correction", "correction_patch"]);
  let bodyHtml;
  const chatMd = (text) => renderChatMarkdown(text, { knownPaths });
  if (r.route === "query_cache") {
    bodyHtml = `<div class="chat-synth-answer">${chatMd(r.reply)}</div>`;
  } else if (r.synthesized) {
    bodyHtml = `<div class="chat-synth-answer">${chatMd(r.reply)}</div>`;
    if (r.wireframe_assets?.length) {
      bodyHtml += renderWireframeGallery(r.wireframe_assets);
    }
    if (r.query_result?.documents?.length) {
      bodyHtml += `<div class="chat-synth-refs muted">${renderGraphifyResultHtml(r.query_result)}</div>`;
    }
  } else if (r.query_result?.entity_query && String(r.query_result?.query_route || "").includes("person")) {
    bodyHtml = chatMd(r.reply);
  } else if (isTier1VaultAnswer(r)) {
    bodyHtml = `<div class="chat-synth-answer">${chatMd(r.reply)}</div>`;
  } else if (r.query_result && (r.query_result.documents?.length || r.query_result.headline)) {
    bodyHtml = renderGraphifyResultHtml(r.query_result);
  } else if (mdRoutes.has(r.route) || r.agent === "kanban") {
    bodyHtml = chatMd(r.reply);
  } else if (r.route === "graphify" || r.route === "query_synth") {
    bodyHtml = chatMd(r.reply);
  } else {
    bodyHtml = esc(r.reply);
  }
  const agentLabel = resolveChatAgentLabel(r);
  const routeLabel = resolveChatRouteLabel(r);
  const usageMeta = r.usage?.total_tokens
    ? `<span class="msg-usage" title="${esc(formatUsageTitle(r.usage))}"> · ${formatTokenCount(r.usage.total_tokens)} tok</span>`
    : "";
  pending.innerHTML = `<span class="msg-meta"><strong>Clio</strong> · ${esc(agentLabel)} · ${esc(routeLabel)}${usageMeta}</span><div class="msg-body">${bodyHtml}</div>`;
  markActiveAgentFromChat(r);
  if (r.usage?.total_tokens) renderTokenUsage();
  loadAgents().catch(() => {});
  state.history.push({ role: "user", content: message }, { role: "assistant", content: r.reply });
  log.scrollTop = log.scrollHeight;
  if (r.route === "sync" || r.route === "vault_write") {
    state.vault.tree = null;
    state.vault.linkIndex = null;
    refresh();
  }
  refreshKanban({ forceBoard: r.agent === "kanban" || isKanbanTabActive() }).catch(() => {});
  refreshQueryLog().catch(() => {});
}

function renderGraphifyResultHtml(data) {
  const isError = data?.answer?.startsWith("(") && data?.answer?.endsWith(")");
  const hasResults = (data?.documents?.length > 0) || data?.headline;
  if (isError || !hasResults) {
    return `<p class="muted">${esc(data?.headline || data?.answer || "No results.")}</p>`;
  }

  const refs = (data.documents || [])
    .map((doc) => {
      const fileName = esc(
        doc.vault_path?.split("/").pop() ||
          doc.source_file?.split("/").pop() ||
          doc.source_file ||
          "Document",
      );
      const path = esc(doc.vault_path || "");
      const sections = (doc.sections || [])
        .slice(0, 4)
        .map((s) => `<li class="muted">${esc(s.label || "")}${s.location ? ` · ${esc(s.location)}` : ""}</li>`)
        .join("");
      return `<li class="chat-query-ref-item">
        <button type="button" class="linkish chat-query-open-vault" data-vault-path="${path}">${fileName}</button>
        ${sections ? `<ul class="chat-query-ref-sections">${sections}</ul>` : ""}
      </li>`;
    })
    .join("");

  const algo = data.summary?.algorithm ? `${data.summary.algorithm} · ` : "";
  const route = data.query_route ? `${data.query_route} · ` : "";
  const synthNote = data.synthesized ? `<p class="muted chat-query-synth">Synthesized from vault context</p>` : "";
  const fallbackNote =
    data.query_fallback && data.graphify_rejected
      ? `<p class="muted chat-query-fallback">Graphify skipped irrelevant match: ${esc(data.graphify_rejected)}</p>`
      : "";
  return `
    <div class="chat-query-headline glass">
      <h3>${esc(data.headline || "Graph results")}</h3>
      <p class="muted">${esc(`${route}${algo}${data.documents?.length || 0} docs`)}</p>
    </div>
    ${synthNote}
    ${fallbackNote}
    ${refs ? `<ul class="chat-query-refs">${refs}</ul>` : ""}
  `;
}

async function runModeChat(mode, q, ids) {
  const message = (q || "").trim();
  if (!message) return;
  const input = document.getElementById(ids.input);
  if (input) input.value = message;

  const placeholder = document.getElementById(ids.placeholder);
  const body = document.getElementById(ids.body);
  const root = document.getElementById(ids.root);
  root?.classList.add("is-empty");
  body?.classList.add("hidden");
  let progressTimer = null;
  let progressStage = 0;
  if (placeholder) {
    placeholder.classList.remove("hidden");
    const base = "Preparing analysis… (feature PRD + Claude — usually 2–6 min)";
    placeholder.textContent = base;
    if (mode === "consult") {
      progressTimer = setInterval(() => {
        progressStage = (progressStage + 1) % CONSULT_PROGRESS_STAGES.length;
        placeholder.textContent = `${CONSULT_PROGRESS_STAGES[progressStage]} ${base}`;
      }, 18000);
    }
  }

  try {
    const r = await api("/api/chat", {
      method: "POST",
      timeout: CHAT_MODE_TIMEOUT_MS[mode] ?? 120000,
      body: JSON.stringify({
        message,
        mode,
        history: state.history.slice(-6),
        session_id: state.chatSessionId,
      }),
    });
    if (r.session_id) state.chatSessionId = r.session_id;
    const knownPaths = knownVaultPathsFromQuery(r.query_result);
    if (
      knownPaths.size > 0 ||
      /`[^`\n]+\.md`/i.test(r.reply || "") ||
      /\[\[[^\]]+\]\]/.test(r.reply || "")
    ) {
      await ensureVaultLinkIndex();
    }
    root?.classList.remove("is-empty");
    body?.classList.remove("hidden");
    placeholder?.classList.add("hidden");
    const chatMd = (text) => renderChatMarkdown(text, { knownPaths });
    let html = `<div class="chat-synth-answer">${chatMd(r.reply)}</div>`;
    if (r.wireframe_assets?.length) {
      html += renderWireframeGallery(r.wireframe_assets);
    }
    if (r.query_result?.documents?.length) {
      html += `<div class="chat-synth-refs muted">${renderGraphifyResultHtml(r.query_result)}</div>`;
    }
    if (body) body.innerHTML = html;
    markActiveAgentFromChat(r);
    if (r.usage?.total_tokens) renderTokenUsage();
    loadAgents().catch(() => {});
    state.history.push({ role: "user", content: message }, { role: "assistant", content: r.reply });
  } catch (err) {
    root?.classList.remove("is-empty");
    body?.classList.remove("hidden");
    if (placeholder) placeholder.classList.add("hidden");
    if (body) body.innerHTML = `<p class="muted">${esc(err.message || "Request failed")}</p>`;
  } finally {
    if (progressTimer) clearInterval(progressTimer);
  }
}

async function runConsultChat(q) {
  return runModeChat("consult", q, {
    input: "chat-consult-input",
    placeholder: "chat-consult-placeholder",
    body: "chat-consult-body",
    root: "chat-consult-results",
  });
}

document.getElementById("chat-log")?.addEventListener("click", (e) => {
  const anchor = e.target.closest(".vault-anchor-link");
  if (anchor) {
    e.preventDefault();
    return;
  }
  const vaultBtn = e.target.closest(".chat-query-open-vault, .vault-doc-link");
  if (!vaultBtn) return;
  e.preventDefault();
  openVaultDocFromChat(vaultBtn.dataset.vaultPath, vaultBtn.dataset.vaultHash || "");
});

document.querySelectorAll(".chat-segment").forEach((btn) => {
  btn.addEventListener("click", () => switchChatMode(btn.dataset.chatMode));
});

document.getElementById("chat-quick-cmds")?.addEventListener("click", (e) => {
  const chip = e.target.closest(".chat-cmd-chip");
  if (!chip) return;
  const cmd = chip.dataset.cmd || "";
  const input = document.getElementById("chat-input");
  if (input) input.value = cmd;
  submitChatMessage(cmd).catch((err) => alert(err?.message || "Chat failed"));
});

document.getElementById("chat-ops-samples")?.addEventListener("click", (e) => {
  const chip = e.target.closest(".sample-chip");
  if (!chip) return;
  const q = chip.dataset.q || "";
  const input = document.getElementById("chat-input");
  if (input) input.value = q;
  submitChatMessage(q).catch((err) => alert(err?.message || "Chat failed"));
});

window.addEventListener("resize", () => updateChatSegmentThumb());
requestAnimationFrame(updateChatSegmentThumb);

document.getElementById("chat-consult-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  await runConsultChat(document.getElementById("chat-consult-input")?.value);
});

document.getElementById("chat-consult-samples")?.addEventListener("click", (e) => {
  const chip = e.target.closest(".sample-chip");
  if (chip) runConsultChat(chip.dataset.q);
});

document.getElementById("chat-consult-results")?.addEventListener("click", (e) => {
  const btn = e.target.closest(".chat-query-open-vault");
  if (!btn) return;
  openVaultDocFromGraph(btn.dataset.vaultPath);
});

document.getElementById("chat-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const msg = document.getElementById("chat-input")?.value?.trim();
  try {
    await submitChatMessage(msg);
  } catch (err) {
    alert(err?.message || "Chat failed");
  }
});

/* —— Vault browser —— */

function fileLabel(entry) {
  const name = entry.name || "";
  return name.includes("/") ? name.split("/").pop() : name;
}

function renderTeamFilters(teams) {
  const el = document.getElementById("vault-team-filters");
  const all = `<button type="button" class="filter-chip${state.vault.teamFilter ? "" : " active"}" data-team="">All</button>`;
  const chips = teams.map(
    (t) =>
      `<button type="button" class="filter-chip${state.vault.teamFilter === t.name ? " active" : ""}" data-team="${esc(t.name)}">${esc(t.name)} <span class="badge">${t.count}</span></button>`
  );
  el.innerHTML = all + chips.join("");
}

function renderVaultTree(data) {
  const treeEl = document.getElementById("vault-tree");
  const teams = (data.teams || []).filter((t) => !state.vault.teamFilter || t.name === state.vault.teamFilter);
  let html = "";

  for (const team of teams) {
    const teamId = `team-${team.name.replace(/\W/g, "_")}`;
    html += `<button type="button" class="tree-team" data-toggle="${teamId}" aria-expanded="true">
      <span class="tree-chevron open">▶</span>${esc(team.name)}<span class="badge">${team.count}</span>
    </button>`;
    html += `<div class="tree-files open" id="${teamId}">`;
    for (const topic of team.topics || []) {
      const topicId = `${teamId}-${topic.name.replace(/\W/g, "_")}`;
      html += `<button type="button" class="tree-topic" data-toggle="${topicId}" aria-expanded="true">
        <span class="tree-chevron open">▶</span>${esc(topic.name)}<span class="badge">${topic.count}</span>
      </button>`;
      html += `<div class="tree-files open" id="${topicId}">`;
      for (const f of topic.files || []) {
        const active = state.vault.selectedPath === f.vault_path ? " active" : "";
        const stale = f.upstream_status === "removed" ? ' <span class="badge stale">stale</span>' : "";
        html += `<button type="button" class="tree-file${active}" data-path="${esc(f.vault_path)}">${esc(fileLabel(f))}${stale}</button>`;
      }
      html += `</div>`;
    }
    html += `</div>`;
  }

  treeEl.innerHTML =
    html ||
    `<p class="muted" style="padding:1rem 0.85rem">No docs — run <code>sync</code> for Filmnet mirrors or <code>./run.sh business-map</code> for Business intel.</p>`;
  document.getElementById("vault-count").textContent = `${data.total || 0} docs${
    data.business_count ? ` · Business ${data.business_count}` : ""
  }`;
}

async function loadVaultTree() {
  try {
    const [data, linkIdx] = await Promise.all([
      api("/api/vault/tree"),
      state.vault.linkIndex ? Promise.resolve(state.vault.linkIndex) : api("/api/vault/link-index"),
    ]);
    state.vault.tree = data;
    state.vault.linkIndex = linkIdx;
    renderTeamFilters(data.teams || []);
    renderVaultTree(data);
  } catch (e) {
    document.getElementById("vault-tree").innerHTML = `<p class="muted" style="padding:1rem">${esc(e.message)}</p>`;
  }
}

async function ensureVaultLinkIndex() {
  if (state.vault.linkIndex) return state.vault.linkIndex;
  state.vault.linkIndex = await api("/api/vault/link-index");
  return state.vault.linkIndex;
}

async function openVaultDoc(vaultPath, hash = "") {
  if (!vaultPath) return;
  state.vault.selectedPath = vaultPath;
  document.querySelectorAll(".tree-file").forEach((b) => b.classList.toggle("active", b.dataset.path === vaultPath));
  document.querySelectorAll(".search-hit").forEach((b) => b.classList.toggle("active", b.dataset.path === vaultPath));

  const docEl = document.getElementById("vault-doc");
  docEl.innerHTML = `<div class="vault-doc-empty"><div class="empty-illustration">✦</div><p class="muted">Loading document…</p></div>`;

  try {
    await ensureVaultLinkIndex();
    const doc = await api(`/api/vault/doc?path=${encodeURIComponent(vaultPath)}`);
    const stale =
      doc.upstream_status === "removed"
        ? `<div class="stale-banner">Removed from upstream repo — vault copy kept for history.</div>`
        : "";
    docEl.innerHTML = `
      <header class="doc-header">
        <h2>${esc(doc.title || fileLabel(doc))}</h2>
        <div class="doc-meta">
          <span><span class="label">Team</span> ${esc(doc.team || "—")}</span>
          <span><span class="label">Topic</span> ${esc(doc.topic || "—")}</span>
          <span><span class="label">Source</span> ${esc(doc.source?.source_path || doc.meta?.source_path || "—")}</span>
          <span><span class="label">Repo</span> ${esc(doc.source?.source_repo || doc.meta?.source_repo || "—")}</span>
        </div>
        <div class="doc-actions">
          <button type="button" class="btn btn-sm btn-primary" id="doc-ask-graph">Ask graphify</button>
          <button type="button" class="btn btn-sm btn-ghost" id="doc-copy-path">Copy path</button>
        </div>
      </header>
      ${stale}
      <div class="doc-body">${renderVaultMarkdown(doc.body || "", doc.vault_path)}</div>
    `;

    if (hash) {
      requestAnimationFrame(() => scrollVaultToHash(hash));
    }

    document.getElementById("doc-ask-graph")?.addEventListener("click", () => {
      const q = `Summarize ${doc.title || fileLabel(doc)} (${doc.team}/${doc.topic})`;
      switchTab("graph");
      document.getElementById("graph-question").value = q;
      document.getElementById("graph-question").focus();
    });
    document.getElementById("doc-copy-path")?.addEventListener("click", () => {
      navigator.clipboard?.writeText(doc.vault_path);
    });
  } catch (e) {
    docEl.innerHTML = `<p class="muted vault-doc-empty">${esc(e.message)}</p>`;
  }
}

async function runVaultSearch(q) {
  const resultsEl = document.getElementById("vault-search-results");
  const treeEl = document.getElementById("vault-tree");

  if (!q.trim()) {
    resultsEl.classList.add("hidden");
    treeEl.style.display = "";
    return;
  }

  treeEl.style.display = "none";
  resultsEl.classList.remove("hidden");
  resultsEl.innerHTML = `<p class="muted" style="padding:0.65rem">Searching…</p>`;

  try {
    const params = new URLSearchParams({ q, limit: "40" });
    if (state.vault.teamFilter) params.set("team", state.vault.teamFilter);
    const data = await api(`/api/vault/search?${params}`);
    if (!data.results?.length) {
      resultsEl.innerHTML = `<p class="muted" style="padding:0.65rem">No matches for “${esc(q)}”.</p>`;
      return;
    }
    resultsEl.innerHTML = data.results
      .map((r) => {
        const snippet = r.snippet ? `<div class="snippet">…${esc(r.snippet)}…</div>` : "";
        return `<button type="button" class="search-hit" data-path="${esc(r.vault_path)}">
          <strong>${esc(fileLabel(r))}</strong>
          <small>${esc(r.team)} / ${esc(r.topic)} · ${esc(r.source_path || "")}</small>
          ${snippet}
        </button>`;
      })
      .join("");
  } catch (e) {
    resultsEl.innerHTML = `<p class="muted" style="padding:0.65rem">${esc(e.message)}</p>`;
  }
}

document.getElementById("vault-tree-refresh")?.addEventListener("click", () => {
  state.vault.tree = null;
  loadVaultTree().catch((e) => alert(e.message || "Could not refresh vault tree"));
});

document.getElementById("vault-team-filters").addEventListener("click", (e) => {
  const chip = e.target.closest(".filter-chip");
  if (!chip) return;
  state.vault.teamFilter = chip.dataset.team || "";
  renderTeamFilters(state.vault.tree?.teams || []);
  renderVaultTree(state.vault.tree || { teams: [] });
  const q = document.getElementById("vault-search").value.trim();
  if (q) runVaultSearch(q);
});

document.getElementById("vault-doc")?.addEventListener("click", (e) => {
  const anchor = e.target.closest(".vault-anchor-link");
  if (anchor) {
    e.preventDefault();
    scrollVaultToHash(anchor.getAttribute("href")?.replace(/^#/, "") || "");
    return;
  }
  const link = e.target.closest(".vault-doc-link");
  if (!link) return;
  e.preventDefault();
  openVaultDoc(link.dataset.vaultPath, link.dataset.vaultHash || "");
});

document.getElementById("vault-tree").addEventListener("click", (e) => {
  const toggle = e.target.closest("[data-toggle]");
  if (toggle) {
    const id = toggle.dataset.toggle;
    const panel = document.getElementById(id);
    const chevron = toggle.querySelector(".tree-chevron");
    const open = panel?.classList.toggle("open");
    if (chevron) chevron.classList.toggle("open", open);
    toggle.setAttribute("aria-expanded", String(!!open));
    return;
  }
  const file = e.target.closest(".tree-file");
  if (file) openVaultDoc(file.dataset.path);
});

document.getElementById("vault-search-results").addEventListener("click", (e) => {
  const hit = e.target.closest(".search-hit");
  if (hit) openVaultDoc(hit.dataset.path);
});

document.getElementById("vault-search").addEventListener("input", (e) => {
  clearTimeout(state.vault.searchTimer);
  const q = e.target.value;
  state.vault.searchTimer = setTimeout(() => runVaultSearch(q), 220);
});

document.getElementById("vault-search-clear").addEventListener("click", () => {
  document.getElementById("vault-search").value = "";
  runVaultSearch("");
});

document.getElementById("agents-grid")?.addEventListener("click", (e) => {
  if (e.target.closest(".agent-card-close, [data-agent-close]")) {
    e.preventDefault();
    e.stopPropagation();
    closeAgentCard({ animate: true });
    return;
  }
  const wrap = e.target.closest(".agent-card-wrap");
  if (!wrap) return;
  const id = wrap.dataset.agentId;
  if (!id) return;
  toggleAgentCard(id);
});

document.getElementById("agents-grid")?.addEventListener("keydown", (e) => {
  if (e.key !== "Enter" && e.key !== " ") return;
  const wrap = e.target.closest(".agent-card-wrap");
  if (!wrap || e.target.closest(".agent-card-close")) return;
  e.preventDefault();
  toggleAgentCard(wrap.dataset.agentId);
});

document.body.addEventListener("click", (e) => {
  if (e.target.closest("[data-retry-agents]")) refresh();
});

document.getElementById("btn-intake-log-refresh")?.addEventListener("click", () => {
  refreshIntakeAccessLog().catch(() => {});
});

renderBootstrapSkeleton();
refresh();
setInterval(() => refresh().catch(() => {}), 60000);
setInterval(() => refreshKanban().catch(() => {}), 15000);
setInterval(() => {
  if (document.getElementById("panel-overview")?.classList.contains("active")) {
    refreshIntakeAccessLog().catch(() => {});
  }
}, 15000);
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") refreshKanban({ forceBoard: isKanbanTabActive() }).catch(() => {});
});
