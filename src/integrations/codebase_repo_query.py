"""Tier-1 codebase feature lists from vault Business/KB scans (0 LLM)."""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

from src.integrations.backend_repos import BackendRepo, list_backend_repos
from src.integrations.codebase_vault_refs import related_vault_paths
from src.integrations.entity_query import _load_body
from src.integrations.markdown_sections import extract_markdown_section

_FEATURE_INTENT = re.compile(
    r"\b(?:features?|capabilities|functionality|what\s+does|services?\s+does)\b",
    re.I,
)

_REPO_FOLLOWUP = re.compile(
    r"\b(?:how|what)\s+(?:abt|about)\b|"
    r"\b(?:tell\s+me\s+about|same\s+for|what\s+of)\b|"
    r"^\s*(?:and|also)\s+",
    re.I,
)

_CODEBASE_REPLY = re.compile(
    r"\*\*[\w.-]+/[\w.-]+\*\*\s+—",
    re.I,
)

_REPO_FROM_REPLY = re.compile(
    r"\*\*([\w.-]+/[\w.-]+)\*\*\s+—",
    re.I,
)

_REPO_DOMAIN = re.compile(
    r"\b(?:discount|voucher|subscription|ticket|cinema|payment|plan|entitlement|"
    r"grpc|admin|worker|sms|refund|gateway|policy|policies|code|codes)\b",
    re.I,
)

_COUNT_OR_TYPE = re.compile(
    r"\b(?:how\s+many|how\s+much|what\s+types?|what\s+kinds?|which\s+types?|"
    r"list|enumerate|explain|describe|tell\s+me)\b",
    re.I,
)

_WE_OUR = re.compile(r"\b(?:we|our|us)\b", re.I)

_TOPIC_STOP = frozenset({
    "what", "how", "many", "much", "types", "type", "kinds", "kind", "have", "has",
    "does", "do", "the", "our", "we", "about", "tell", "list", "explain", "describe",
    "neptune", "subscriptions", "filmnet", "repo", "service", "module", "there",
    "they", "them", "some", "any", "all", "from", "with", "that", "this",
})

_PRONOUN = re.compile(
    r"\b(?:it|this|that|the\s+repo|the\s+service|the\s+module)\b",
    re.I,
)

_DETAIL_FOLLOWUP = re.compile(
    r"\b(?:more\s+details?|tell\s+me\s+more|gimme\s+more|give\s+me\s+more|go\s+deeper|expand|elaborate)\b",
    re.I,
)

# Headings shown to users (metadata sections excluded).
_DISPLAY_HEADINGS = (
    "Code-analyzed features",
    "Feature Titles",
    "Summary",
    "Public API",
    "Internal Admin API",
    "Confirmed gRPC capabilities",
    "Confirmed internal admin capabilities",
    "Confirmed Responsibilities From Code",
    "API Surface",
    "Payment Web Endpoints",
    "Worker / Messaging",
    "Domain Model / Data",
)

_EXPANDED_HEADINGS = _DISPLAY_HEADINGS + (
    "Confirmed From Code",
    "Technology Stack",
    "Runtime / Deployment",
    "Environment Configuration",
    "gRPC",
    "REST",
    "Observed methods",
    "Implemented service class",
)

_RETRIEVAL_HEADINGS = ("Codebase reference",) + _DISPLAY_HEADINGS


@lru_cache(maxsize=1)
def _repo_resolution_index() -> tuple[dict[str, BackendRepo], dict[str, BackendRepo], list[tuple[str, BackendRepo]]]:
    """
    Indexes for backend repo resolution:
    - unique single-token repo names
    - unique vault-slug tails
    - unambiguous phrase aliases (longest-match used at query time)
    """
    repos = list_backend_repos()
    by_name: dict[str, BackendRepo] = {}
    name_hits: dict[str, int] = {}
    for repo in repos:
        key = repo.name.lower()
        name_hits[key] = name_hits.get(key, 0) + 1
    for repo in repos:
        if name_hits[repo.name.lower()] == 1:
            by_name[repo.name.lower()] = repo

    by_slug_tail: dict[str, BackendRepo] = {}
    tail_hits: dict[str, int] = {}
    for repo in repos:
        tail = repo.vault_slug().rsplit("-", 1)[-1].lower()
        tail_hits[tail] = tail_hits.get(tail, 0) + 1
    for repo in repos:
        tail = repo.vault_slug().rsplit("-", 1)[-1].lower()
        if tail_hits[tail] == 1:
            by_slug_tail[tail] = repo

    alias_hits: dict[str, list[BackendRepo]] = {}

    def _register_alias(phrase: str, repo: BackendRepo) -> None:
        key = re.sub(r"\s+", " ", phrase.lower().strip())
        compact = re.sub(r"[^a-z0-9]", "", key)
        if len(compact) < 4:
            return
        alias_hits.setdefault(key, []).append(repo)
        if compact != key:
            alias_hits.setdefault(compact, []).append(repo)

    for repo in repos:
        name = repo.name.lower()
        slug = repo.vault_slug().lower()
        for phrase in (
            name,
            name.replace(".", " "),
            name.replace("_", "-"),
            slug,
            slug.replace("-", " "),
            slug.rsplit("-", 1)[-1],
            repo.id.lower(),
            repo.id.lower().replace("/", " "),
        ):
            _register_alias(phrase, repo)

    aliases: list[tuple[str, BackendRepo]] = []
    for phrase, hits in alias_hits.items():
        if len(hits) == 1:
            aliases.append((phrase, hits[0]))
    aliases.sort(key=lambda row: len(re.sub(r"[^a-z0-9]", "", row[0])), reverse=True)
    return by_name, by_slug_tail, aliases


def _compact_alnum(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def _question_tokens(question: str) -> list[str]:
    return re.findall(r"[a-z][a-z0-9_-]+", (question or "").lower())


def _match_concatenated_tokens(question: str, by_name: dict[str, BackendRepo], by_slug_tail: dict[str, BackendRepo]) -> BackendRepo | None:
    """Join adjacent tokens — e.g. ip + locator → iplocator."""
    tokens = _question_tokens(question)
    for start in range(len(tokens)):
        for end in range(start + 2, min(start + 6, len(tokens)) + 1):
            joined = "".join(tokens[start:end])
            if joined in by_name:
                return by_name[joined]
            if joined in by_slug_tail:
                return by_slug_tail[joined]
    return None


def _match_phrase_aliases(question: str, aliases: list[tuple[str, BackendRepo]]) -> BackendRepo | None:
    q_norm = re.sub(r"\s+", " ", (question or "").lower()).strip()
    q_compact = _compact_alnum(question)
    for phrase, repo in aliases:
        p_compact = _compact_alnum(phrase)
        if len(p_compact) < 4:
            continue
        if p_compact in q_compact:
            return repo
        if phrase in q_norm:
            return repo
    return None


def resolve_repo_from_question(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> BackendRepo | None:
    q = (question or "").lower()
    if not q:
        return None

    # Strong: full repo id or vault slug in question.
    for repo in list_backend_repos():
        repo_id = repo.id.lower()
        slug = repo.vault_slug().lower()
        if repo_id in q or repo_id.replace("/", " ") in q:
            return repo
        if slug in q or slug.replace("-", " ") in q:
            return repo

    by_name, by_slug_tail, aliases = _repo_resolution_index()

    # Conversation continuity — before weak token matches (payment → wrong repo).
    if history and _recent_codebase_context(history):
        hist = resolve_repo_from_history(history)
        if hist is not None:
            if _REPO_FOLLOWUP.search(question or ""):
                alt = _match_phrase_aliases(question, aliases) or _match_concatenated_tokens(
                    question, by_name, by_slug_tail
                )
                if alt is None:
                    for token in _question_tokens(question):
                        if token in by_name:
                            alt = by_name[token]
                            break
                        if token in by_slug_tail:
                            alt = by_slug_tail[token]
                            break
                if alt is not None:
                    return alt
            if _is_contextual_codebase_followup(question) or len((question or "").strip()) < 160:
                return hist

    for repo in list_backend_repos():
        name = repo.name.lower()
        group = repo.group.lower()
        if group in q and name in q:
            return repo
        if group in q:
            tokens = [t for t in re.findall(r"[a-z0-9]+", name) if len(t) > 2]
            if tokens and all(t in q for t in tokens):
                return repo
        if len(name) >= 8 and name.replace(".", " ") in q:
            return repo

    for token in _question_tokens(question):
        if token in by_name:
            return by_name[token]
        if token in by_slug_tail:
            return by_slug_tail[token]

    hit = _match_concatenated_tokens(question, by_name, by_slug_tail)
    if hit is not None:
        return hit

    hit = _match_phrase_aliases(question, aliases)
    if hit is not None:
        return hit

    if history and _recent_codebase_context(history) and _REPO_FOLLOWUP.search(question or ""):
        return _match_phrase_aliases(question, aliases) or _match_concatenated_tokens(
            question, by_name, by_slug_tail
        )

    return None


def _is_contextual_codebase_followup(question: str) -> bool:
    q = (question or "").strip()
    if not q or len(q) > 180:
        return False
    if _PRONOUN.search(q) or _WE_OUR.search(q):
        return True
    if _DETAIL_FOLLOWUP.search(q):
        return True
    if _COUNT_OR_TYPE.search(q):
        return True
    if _FEATURE_INTENT.search(q) and len(_question_tokens(q)) < 10:
        return True
    if _REPO_DOMAIN.search(q) and len(_question_tokens(q)) < 14:
        return True
    return False


def resolve_repo_from_history(history: list[dict[str, str]] | None) -> BackendRepo | None:
    if not history:
        return None
    for turn in reversed(history[-8:]):
        content = turn.get("content") or ""
        if turn.get("role") == "assistant":
            m = _REPO_FROM_REPLY.search(content)
            if m:
                rid = m.group(1).lower()
                for repo in list_backend_repos():
                    if repo.id.lower() == rid:
                        return repo
        q_lower = content.lower()
        for repo in list_backend_repos():
            rid = repo.id.lower()
            if f"**{rid}**" in q_lower or rid in q_lower:
                return repo
    return None


def is_backend_repo_question(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> bool:
    """True when question targets a known Filmnet backend repo (any phrasing)."""
    return resolve_repo_from_question(question, history=history) is not None


def _recent_codebase_context(history: list[dict[str, str]] | None) -> bool:
    if not history:
        return False
    for turn in reversed(history[-6:]):
        role = turn.get("role") or ""
        content = turn.get("content") or ""
        if role == "assistant" and _CODEBASE_REPLY.search(content):
            return True
        if role == "user" and _FEATURE_INTENT.search(content):
            for repo in list_backend_repos():
                if repo.id.lower() in content.lower() or repo.name.lower() in content.lower():
                    return True
    return False


def is_codebase_feature_query(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> bool:
    """
    True when chat should use tier-1 vault codebase notes (not vault search / synth).

    Matches explicit feature questions, casual repo follow-ups ("how about payment?"),
    and short continuations after a prior codebase_features answer.
    """
    q = question or ""
    repo = resolve_repo_from_question(question, history=history)
    if repo is None and history and _FEATURE_INTENT.search(q) and _PRONOUN.search(q):
        repo = resolve_repo_from_history(history)
    if repo is None:
        return False

    if _FEATURE_INTENT.search(q):
        return True
    if _REPO_FOLLOWUP.search(q):
        return True
    if history and _recent_codebase_context(history):
        if len(q.strip()) < 140:
            return True
        if _DETAIL_FOLLOWUP.search(q):
            return True
    return False


def _repo_explicit_in_question(question: str, repo: BackendRepo) -> bool:
    q = (question or "").lower()
    rid = repo.id.lower()
    if rid in q or rid.replace("/", " ") in q:
        return True
    slug = repo.vault_slug().lower()
    if slug in q or slug.replace("-", " ") in q:
        return True
    if repo.group.lower() in q and repo.name.lower() in q:
        return True
    return False


def _is_domain_topic_question(question: str) -> bool:
    q = question or ""
    if _COUNT_OR_TYPE.search(q):
        return True
    if _REPO_DOMAIN.search(q) and len(q.strip()) < 180:
        return True
    if _WE_OUR.search(q) and len(q.strip()) < 140:
        return True
    return False


def is_codebase_topic_query(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> bool:
    """
    Domain questions about a backend repo — discount types, voucher flows, etc.
    Uses vault keyword retrieval (0 LLM), not vault search / synth.

    Matches explicit single-turn questions ("discount codes in neptune subscriptions")
    and follow-ups after a prior codebase_features answer.
    """
    repo = resolve_repo_from_question(question, history=history)
    if repo is None:
        return False
    q = question or ""
    if _FEATURE_INTENT.search(q) and not _REPO_DOMAIN.search(q):
        return False
    if _REPO_FOLLOWUP.search(q):
        return False
    if not _is_domain_topic_question(q):
        return False
    if _repo_explicit_in_question(question, repo):
        return True
    if history and _recent_codebase_context(history):
        return True
    return False


def _topic_keywords(question: str) -> list[str]:
    tokens = _question_tokens(question)
    keywords = [t for t in tokens if t not in _TOPIC_STOP and len(t) >= 4]
    q_low = (question or "").lower()
    for stem in ("discount", "voucher", "subscription", "ticket", "payment", "policy"):
        if stem in q_low and stem not in keywords:
            keywords.insert(0, stem)
    return keywords[:6]


def collect_topic_hits(repo: BackendRepo, question: str) -> list[tuple[str, str]]:
    keywords = _topic_keywords(question)
    if not keywords:
        return []
    hits: list[tuple[str, str]] = []
    seen: set[str] = set()

    def _extract_subsection(body: str, heading: str) -> str:
        section = extract_markdown_section(body, heading)
        if section:
            return section
        pattern = rf"^###\s+{re.escape(heading)}\s*\n(.*?)(?=^###\s+|^##\s+|\Z)"
        m = re.search(pattern, body, re.M | re.S)
        return m.group(1).strip() if m else ""

    def _add_line(vault_path: str, stripped: str) -> None:
        if stripped.startswith("src/") or stripped.endswith("**"):
            return
        low = stripped.lower()
        if "deprecation" in low or "paramref" in low or ".cs`:" in stripped:
            return
        text = stripped.lstrip("-* ").strip()
        key = re.sub(r"\s+", " ", low)[:220]
        if key in seen:
            return
        seen.add(key)
        hits.append((vault_path, text))

    extra_headings: tuple[str, ...] = ()
    q_low = question.lower()
    if any(k in q_low for k in ("payment", "gateway", "gateways", "saman", "vandar", "tara")):
        extra_headings = ("Payment Web Endpoints",)

    for vault_path in related_vault_paths(repo):
        body = _load_body(vault_path)
        if not body:
            continue
        for heading in extra_headings:
            section = _extract_subsection(body, heading)
            if not section:
                continue
            for line in section.splitlines():
                stripped = line.strip()
                if stripped and not stripped.startswith("#"):
                    _add_line(vault_path, stripped if stripped.startswith("- ") else f"- {stripped}")

        for line in body.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            low = stripped.lower()
            if not any(k in low for k in keywords):
                continue
            if not (stripped.startswith(("- ", "* ")) or "|" in stripped or len(stripped) > 24):
                continue
            _add_line(vault_path, stripped)

    return hits


def format_codebase_topic_answer(
    repo: BackendRepo,
    question: str,
    hits: list[tuple[str, str]],
) -> str:
    lines = [f"**{repo.id}** — {question.strip()}", ""]
    q_low = question.lower()
    if re.search(r"discount|voucher", q_low):
        domain_hits = [
            (vp, text)
            for vp, text in hits
            if re.search(r"discount|voucher|policy|plan", text, re.I)
        ]
    elif re.search(r"payment|gateway", q_low):
        domain_hits = [
            (vp, text)
            for vp, text in hits
            if re.search(r"payment|gateway|saman|vandar|tara|digipay|subscription\.web", text, re.I)
        ]
    else:
        domain_hits = []
    use_hits = domain_hits or hits

    if "how many" in q_low or "types" in q_low or "kinds" in q_low:
        distinct = [text for _, text in use_hits if text.startswith("-") or "—" in text or "|" not in text[:3]]
        if not distinct:
            distinct = [text for _, text in use_hits]
        count = len(distinct)
        noun = "discount/voucher/policy areas" if "discount" in q_low or "voucher" in q_low else "matching items"
        lines.append(f"From vault codebase scans, **`{repo.id}`** documents **{count}** {noun}:")
        lines.append("")

    shown: set[str] = set()
    for vault_path, text in use_hits[:22]:
        key = text.lower()
        if key in shown:
            continue
        shown.add(key)
        lines.append(f"- {text}")

    sources = sorted({vp for vp, _ in use_hits[:8]})
    lines.append("")
    for vp in sources[:4]:
        lines.append(f"_Source: `{vp}`_")
    lines.append("")
    lines.append("_Tier-1 vault retrieval — 0 LLM._")
    return "\n".join(lines).strip()


def try_codebase_topic_result(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any] | None:
    if not is_codebase_topic_query(question, history=history):
        return None
    repo = resolve_repo_from_question(question, history=history)
    if repo is None:
        repo = resolve_repo_from_history(history)
    if repo is None:
        return None

    hits = collect_topic_hits(repo, question)
    if len(hits) < 2:
        return None

    answer = format_codebase_topic_answer(repo, question, hits)
    if len(answer.strip()) < 80:
        return None

    documents: list[dict[str, Any]] = []
    for vault_path, text in hits[:6]:
        documents.append(
            {
                "vault_path": vault_path,
                "source_file": vault_path.rsplit("/", 1)[-1],
                "sections": [{"label": text[:280], "location": ""}],
            }
        )

    return {
        "answer": answer,
        "tier1_answer": answer,
        "skip_synthesize": True,
        "headline": f"{repo.id} — topic",
        "summary": {
            "algorithm": "codebase_topic",
            "repo_id": repo.id,
            "hit_count": len(hits),
        },
        "documents": documents,
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "query_route": "codebase_topic",
    }


def resolve_codebase_topic_turn(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> tuple[dict[str, Any], str, dict[str, Any] | None] | None:
    hit = try_codebase_topic_result(question, history=history)
    if hit is None:
        return None
    return hit, str(hit["tier1_answer"]), None


def is_codebase_detail_followup(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> bool:
    if not _DETAIL_FOLLOWUP.search(question or ""):
        return False
    if not history or not _recent_codebase_context(history):
        return False
    return resolve_repo_from_history(history) is not None or resolve_repo_from_question(
        question, history=history
    ) is not None


def collect_feature_blocks(
    repo: BackendRepo,
    *,
    headings: tuple[str, ...] | None = None,
) -> list[tuple[str, str, str]]:
    blocks: list[tuple[str, str, str]] = []
    seen: set[tuple[str, str]] = set()
    use_headings = headings or _DISPLAY_HEADINGS
    for vault_path in related_vault_paths(repo):
        body = _load_body(vault_path)
        if not body:
            continue
        for heading in use_headings:
            content = extract_markdown_section(body, heading)
            if not content or len(content.strip()) < 8:
                continue
            key = (heading.lower(), re.sub(r"\s+", " ", content.lower())[:240])
            if key in seen:
                continue
            seen.add(key)
            blocks.append((vault_path, heading, content.strip()))
    return blocks


def _heading_rank(heading: str) -> int:
    try:
        return _DISPLAY_HEADINGS.index(heading)
    except ValueError:
        return 99


def tier1_answer_is_substantive(answer: str) -> bool:
    bullets = len(re.findall(r"^[-*]\s+\S", answer or "", re.M))
    return bullets >= 4


def format_codebase_feature_answer(repo: BackendRepo, blocks: list[tuple[str, str, str]]) -> str:
    lines = [f"**{repo.id}** — features and capabilities:", ""]
    seen_bullets: set[str] = set()
    ordered = sorted(blocks, key=lambda row: _heading_rank(row[1]))
    for vault_path, heading, content in ordered:
        if heading == "Codebase reference":
            continue
        lines.append(f"### {heading}")
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith(("- ", "* ")):
                key = re.sub(r"\s+", " ", stripped.lower())
                if key in seen_bullets:
                    continue
                seen_bullets.add(key)
            lines.append(line)
        lines.append("")
        lines.append(f"_Source: `{vault_path}`_")
        lines.append("")
    return "\n".join(lines).strip()


def try_codebase_feature_result(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
    expanded: bool = False,
) -> dict[str, Any] | None:
    if expanded:
        if not is_codebase_detail_followup(question, history=history):
            return None
    elif not is_codebase_feature_query(question, history=history):
        return None

    repo = resolve_repo_from_question(question, history=history)
    if repo is None and history:
        repo = resolve_repo_from_history(history)
    if repo is None:
        return None

    headings = _EXPANDED_HEADINGS if expanded else None
    blocks = collect_feature_blocks(repo, headings=headings)
    if not blocks:
        return None

    answer = format_codebase_feature_answer(repo, blocks)
    if not tier1_answer_is_substantive(answer):
        return None
    documents: list[dict[str, Any]] = []
    for vault_path, heading, content in blocks[:8]:
        documents.append(
            {
                "vault_path": vault_path,
                "source_file": vault_path.rsplit("/", 1)[-1],
                "sections": [{"label": f"{heading}: {content[:280]}", "location": ""}],
            }
        )

    return {
        "answer": answer,
        "tier1_answer": answer,
        "skip_synthesize": True,
        "headline": f"{repo.id} — features",
        "summary": {
            "algorithm": "codebase_features",
            "repo_id": repo.id,
            "section_count": len(blocks),
        },
        "documents": documents,
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "query_route": "codebase_features_expanded" if expanded else "codebase_features",
    }


def resolve_codebase_detail_turn(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> tuple[dict[str, Any], str, dict[str, Any] | None] | None:
    hit = try_codebase_feature_result(question, history=history, expanded=True)
    if hit is None:
        return None
    return hit, str(hit["tier1_answer"]), None


def resolve_codebase_feature_turn(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
    auto_analyze: bool = True,
) -> tuple[dict[str, Any], str, dict[str, Any] | None] | None:
    """
    Dedicated repo-feature path — tier-1 vault → optional 14B clone analysis.
    Returns (query_result, reply, usage) or None if not a repo-feature question.
    """
    if not is_codebase_feature_query(question, history=history):
        return None

    hit = try_codebase_feature_result(question, history=history)
    if hit is not None:
        return hit, str(hit["tier1_answer"]), None

    repo = resolve_repo_from_question(question, history=history)
    if not auto_analyze:
        slug = repo.vault_slug() if repo else "?"
        return (
            {
                "headline": "Codebase features — needs analysis",
                "query_route": "codebase_features_pending",
                "documents": [],
                "summary": {"algorithm": "codebase_features_pending"},
                "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
            },
            (
                f"I found `{repo.id if repo else '?'}` in config but not enough feature detail in the vault yet. "
                f"Run `./run.sh backend-analyze {repo.id if repo else 'neptune/subscriptions'}` "
                "(LM Studio 14B) or ask again with auto-learn enabled."
            ),
            None,
        )

    from src.integrations.backend_repo_analyze import auto_analyze_for_question

    analyzed = auto_analyze_for_question(question)
    if not analyzed.get("ok"):
        from src.integrations.query_insufficient import insufficient_fallback

        return (
            {
                "headline": "Codebase analysis failed",
                "query_route": "codebase_features_error",
                "documents": [],
                "summary": {"algorithm": "codebase_features_error"},
                "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
                "repo_analyze": analyzed,
            },
            insufficient_fallback(question, analyzed),
            None,
        )

    repos = ", ".join(f"`{r}`" for r in analyzed.get("repos") or [])
    prefix = f"_Clio analyzed local clone(s) {repos} and updated the vault._\n\n"

    hit = try_codebase_feature_result(question, history=history)
    if hit is not None:
        out = dict(hit)
        out["query_route"] = "codebase_features_analyzed"
        out["repo_analyze"] = analyzed
        return out, prefix + str(hit["tier1_answer"]), {"backend": "repo_analyze", "total_tokens": 0}

    analysis_text = ""
    for row in analyzed.get("outcomes") or []:
        if row.get("analysis"):
            analysis_text = str(row["analysis"])
            break
    if analysis_text:
        return (
            {
                "headline": f"{analyzed.get('repos', ['repo'])[0]} — code analysis",
                "query_route": "codebase_features_analyzed",
                "documents": [],
                "summary": {"algorithm": "codebase_features_analyzed"},
                "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
                "repo_analyze": analyzed,
            },
            prefix + analysis_text,
            {"backend": "repo_analyze", "total_tokens": 0},
        )

    from src.integrations.query_insufficient import insufficient_fallback

    return (
        {
            "headline": "Codebase analysis incomplete",
            "query_route": "codebase_features_error",
            "documents": [],
            "summary": {},
            "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
            "repo_analyze": analyzed,
        },
        insufficient_fallback(question, analyzed),
        None,
    )
