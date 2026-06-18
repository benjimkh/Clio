"""SQLite store — glossary + memory per Hermes agent."""

from __future__ import annotations

import re
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

SCHEMA_VERSION = 1


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class AgentStore:
    """Domain glossary + memory for one agent (`data/<agent_id>.db`)."""

    def __init__(
        self,
        db_path: str | Path,
        *,
        agent_id: str,
        min_phrase_len: int = 6,
        max_glossary_rows: int = 2000,
        max_memory_rows: int = 5000,
        glossary_prune_days: int = 730,
        memory_prune_days: int = 365,
    ) -> None:
        self.db_path = Path(db_path)
        self.agent_id = agent_id
        self.min_phrase_len = min_phrase_len
        self.max_glossary_rows = max_glossary_rows
        self.max_memory_rows = max_memory_rows
        self.glossary_prune_days = glossary_prune_days
        self.memory_prune_days = memory_prune_days
        self._init_lock = threading.Lock()
        self._initialized = False

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(str(self.db_path), timeout=30)
        con.row_factory = sqlite3.Row
        try:
            yield con
            con.commit()
        finally:
            con.close()

    def init_db(self) -> None:
        with self._init_lock:
            if self._initialized:
                return
            with self._connection() as con:
                self._ensure_schema(con)
            self._initialized = True

    def _ensure_schema(self, con: sqlite3.Connection) -> None:
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS schema_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS glossary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                locale TEXT NOT NULL DEFAULT 'en',
                phrase_src TEXT NOT NULL,
                title_en TEXT NOT NULL,
                tags TEXT,
                hit_count INTEGER NOT NULL DEFAULT 1,
                last_used_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(locale, phrase_src)
            );

            CREATE TABLE IF NOT EXISTS memory_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL DEFAULT 'general',
                phrase TEXT NOT NULL,
                content TEXT NOT NULL,
                source TEXT,
                hit_count INTEGER NOT NULL DEFAULT 1,
                last_used_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(category, phrase)
            );

            CREATE INDEX IF NOT EXISTS idx_glossary_locale ON glossary(locale);
            CREATE INDEX IF NOT EXISTS idx_memory_category ON memory_notes(category);
            """
        )
        con.execute(
            "INSERT OR IGNORE INTO schema_meta(key, value) VALUES (?, ?)",
            ("schema_version", str(SCHEMA_VERSION)),
        )
        self._ensure_fts(con)

    def _fts_available(self, con: sqlite3.Connection) -> bool:
        try:
            con.execute("CREATE VIRTUAL TABLE IF NOT EXISTS _fts_probe USING fts5(x)")
            con.execute("DROP TABLE IF EXISTS _fts_probe")
            return True
        except sqlite3.OperationalError:
            return False

    def _ensure_fts(self, con: sqlite3.Connection) -> None:
        if not self._fts_available(con):
            return
        con.executescript(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS glossary_fts USING fts5(
                phrase_src, title_en, locale UNINDEXED,
                content='glossary', content_rowid='id', tokenize='unicode61'
            );
            CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(
                phrase, content, category UNINDEXED,
                content='memory_notes', content_rowid='id', tokenize='unicode61'
            );

            CREATE TRIGGER IF NOT EXISTS glossary_ai AFTER INSERT ON glossary BEGIN
                INSERT INTO glossary_fts(rowid, phrase_src, title_en, locale)
                VALUES (new.id, new.phrase_src, new.title_en, new.locale);
            END;
            CREATE TRIGGER IF NOT EXISTS glossary_ad AFTER DELETE ON glossary BEGIN
                INSERT INTO glossary_fts(glossary_fts, rowid, phrase_src, title_en, locale)
                VALUES ('delete', old.id, old.phrase_src, old.title_en, old.locale);
            END;
            CREATE TRIGGER IF NOT EXISTS glossary_au AFTER UPDATE ON glossary BEGIN
                INSERT INTO glossary_fts(glossary_fts, rowid, phrase_src, title_en, locale)
                VALUES ('delete', old.id, old.phrase_src, old.title_en, old.locale);
                INSERT INTO glossary_fts(rowid, phrase_src, title_en, locale)
                VALUES (new.id, new.phrase_src, new.title_en, new.locale);
            END;

            CREATE TRIGGER IF NOT EXISTS memory_ai AFTER INSERT ON memory_notes BEGIN
                INSERT INTO memory_fts(rowid, phrase, content, category)
                VALUES (new.id, new.phrase, new.content, new.category);
            END;
            CREATE TRIGGER IF NOT EXISTS memory_ad AFTER DELETE ON memory_notes BEGIN
                INSERT INTO memory_fts(memory_fts, rowid, phrase, content, category)
                VALUES ('delete', old.id, old.phrase, old.content, old.category);
            END;
            CREATE TRIGGER IF NOT EXISTS memory_au AFTER UPDATE ON memory_notes BEGIN
                INSERT INTO memory_fts(memory_fts, rowid, phrase, content, category)
                VALUES ('delete', old.id, old.phrase, old.content, old.category);
                INSERT INTO memory_fts(rowid, phrase, content, category)
                VALUES (new.id, new.phrase, new.content, new.category);
            END;
            """
        )
        try:
            con.execute("INSERT INTO glossary_fts(glossary_fts) VALUES('rebuild')")
            con.execute("INSERT INTO memory_fts(memory_fts) VALUES('rebuild')")
        except sqlite3.OperationalError:
            pass

    def _phrase_ok(self, phrase: str) -> bool:
        return len((phrase or "").strip()) >= self.min_phrase_len

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        parts = re.findall(r"[\w\u0600-\u06FF]{2,}", (text or "").lower())
        return {p for p in parts if len(p) >= 2}

    @staticmethod
    def _fts_quote(token: str) -> str:
        return '"' + token.replace('"', '""') + '"'

    def stats(self) -> dict[str, Any]:
        self.init_db()
        with self._connection() as con:
            glossary_total = int(con.execute("SELECT COUNT(*) FROM glossary").fetchone()[0])
            memory_total = int(con.execute("SELECT COUNT(*) FROM memory_notes").fetchone()[0])
        return {
            "agent_id": self.agent_id,
            "glossary_total": glossary_total,
            "memory_total": memory_total,
            "db_path": str(self.db_path),
        }

    def upsert_glossary(
        self,
        *,
        locale: str,
        phrase_src: str,
        title_en: str,
        tags: str | None = None,
    ) -> None:
        if not self._phrase_ok(phrase_src):
            return
        self.init_db()
        now = _utc_now()
        with self._connection() as con:
            con.execute(
                """
                INSERT INTO glossary (locale, phrase_src, title_en, tags, hit_count, last_used_at, created_at)
                VALUES (?, ?, ?, ?, 1, ?, ?)
                ON CONFLICT(locale, phrase_src) DO UPDATE SET
                    title_en = excluded.title_en,
                    tags = excluded.tags,
                    hit_count = hit_count + 1,
                    last_used_at = excluded.last_used_at
                """,
                (locale, phrase_src[:200], title_en[:500], tags, now, now),
            )
            self._cap_rows(con, "glossary", self.max_glossary_rows)

    def lookup_glossary(self, locale: str, text: str) -> dict[str, Any] | None:
        self.init_db()
        t = (text or "").strip()
        if not t:
            return None
        with self._connection() as con:
            row = con.execute(
                "SELECT * FROM glossary WHERE locale = ? AND phrase_src = ?",
                (locale, t),
            ).fetchone()
            if row:
                self._bump_glossary(con, int(row["id"]))
                return dict(row)
            hit = self._substring_glossary(con, locale, t)
            if hit:
                self._bump_glossary(con, int(hit["id"]))
            return hit

    def _substring_glossary(
        self, con: sqlite3.Connection, locale: str, text: str
    ) -> dict[str, Any] | None:
        tokens = sorted(self._tokenize(text), key=len, reverse=True)
        rows: list[sqlite3.Row] = []
        if tokens:
            try:
                match = " OR ".join(
                    self._fts_quote(tok) for tok in tokens[:12] if len(tok) >= 3
                )
                if match:
                    rows = con.execute(
                        """
                        SELECT g.* FROM glossary g
                        INNER JOIN (SELECT rowid FROM glossary_fts WHERE glossary_fts MATCH ? AND locale = ?) f
                        ON g.id = f.rowid
                        WHERE g.locale = ?
                        ORDER BY LENGTH(g.phrase_src) DESC LIMIT 32
                        """,
                        (match, locale, locale),
                    ).fetchall()
            except sqlite3.OperationalError:
                rows = []
        if not rows:
            rows = con.execute(
                "SELECT * FROM glossary WHERE locale = ? ORDER BY LENGTH(phrase_src) DESC",
                (locale,),
            ).fetchall()
        best: dict[str, Any] | None = None
        best_len = 0
        for row in rows:
            phrase = str(row["phrase_src"] or "")
            if phrase and phrase in text and len(phrase) > best_len:
                best = dict(row)
                best_len = len(phrase)
        return best

    def _bump_glossary(self, con: sqlite3.Connection, row_id: int) -> None:
        con.execute(
            "UPDATE glossary SET hit_count = hit_count + 1, last_used_at = ? WHERE id = ?",
            (_utc_now(), row_id),
        )

    def list_glossary(self, *, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        self.init_db()
        with self._connection() as con:
            rows = con.execute(
                "SELECT * FROM glossary ORDER BY hit_count DESC, last_used_at DESC LIMIT ? OFFSET ?",
                (max(1, min(limit, 500)), max(0, offset)),
            ).fetchall()
        return [dict(r) for r in rows]

    def delete_glossary(self, row_id: int) -> bool:
        self.init_db()
        with self._connection() as con:
            cur = con.execute("DELETE FROM glossary WHERE id = ?", (row_id,))
            return int(cur.rowcount) > 0

    def upsert_memory(
        self,
        *,
        category: str,
        phrase: str,
        content: str,
        source: str | None = None,
    ) -> None:
        if not self._phrase_ok(phrase) or not (content or "").strip():
            return
        self.init_db()
        now = _utc_now()
        with self._connection() as con:
            con.execute(
                """
                INSERT INTO memory_notes (category, phrase, content, source, hit_count, last_used_at, created_at)
                VALUES (?, ?, ?, ?, 1, ?, ?)
                ON CONFLICT(category, phrase) DO UPDATE SET
                    content = excluded.content,
                    source = excluded.source,
                    hit_count = hit_count + 1,
                    last_used_at = excluded.last_used_at
                """,
                (category[:64], phrase[:200], content[:2000], source, now, now),
            )
            self._cap_rows(con, "memory_notes", self.max_memory_rows)

    def lookup_memory(self, category: str, phrase: str) -> dict[str, Any] | None:
        self.init_db()
        with self._connection() as con:
            row = con.execute(
                "SELECT * FROM memory_notes WHERE category = ? AND phrase = ?",
                (category, phrase),
            ).fetchone()
            if not row:
                return None
            self._bump_memory(con, int(row["id"]))
            return dict(row)

    def search_memory(self, query: str, *, limit: int = 10) -> list[dict[str, Any]]:
        self.init_db()
        tokens = [t for t in sorted(self._tokenize(query), key=len, reverse=True) if len(t) >= 3][:8]
        if not tokens:
            return []
        match = " OR ".join(self._fts_quote(tok) for tok in tokens)
        with self._connection() as con:
            try:
                rows = con.execute(
                    """
                    SELECT m.* FROM memory_notes m
                    INNER JOIN (SELECT rowid FROM memory_fts WHERE memory_fts MATCH ?) f
                    ON m.id = f.rowid
                    ORDER BY m.hit_count DESC LIMIT ?
                    """,
                    (match, max(1, min(limit, 50))),
                ).fetchall()
            except sqlite3.OperationalError:
                rows = con.execute(
                    "SELECT * FROM memory_notes ORDER BY hit_count DESC LIMIT ?",
                    (limit,),
                ).fetchall()
        return [dict(r) for r in rows]

    def list_memory(self, *, category: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        self.init_db()
        if category:
            sql = "SELECT * FROM memory_notes WHERE category = ? ORDER BY hit_count DESC LIMIT ?"
            params: tuple[Any, ...] = (category, max(1, min(limit, 500)))
        else:
            sql = "SELECT * FROM memory_notes ORDER BY hit_count DESC LIMIT ?"
            params = (max(1, min(limit, 500)),)
        with self._connection() as con:
            rows = con.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def delete_memory(self, row_id: int) -> bool:
        self.init_db()
        with self._connection() as con:
            cur = con.execute("DELETE FROM memory_notes WHERE id = ?", (row_id,))
            return int(cur.rowcount) > 0

    def _bump_memory(self, con: sqlite3.Connection, row_id: int) -> None:
        con.execute(
            "UPDATE memory_notes SET hit_count = hit_count + 1, last_used_at = ? WHERE id = ?",
            (_utc_now(), row_id),
        )

    def _cap_rows(self, con: sqlite3.Connection, table: str, max_rows: int) -> None:
        if max_rows <= 0:
            return
        count = int(con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
        overflow = count - max_rows
        if overflow <= 0:
            return
        con.execute(
            f"""
            DELETE FROM {table} WHERE id IN (
                SELECT id FROM {table}
                ORDER BY hit_count ASC, last_used_at ASC, id ASC
                LIMIT ?
            )
            """,
            (overflow,),
        )

    def prune_stale_glossary(self) -> int:
        if self.glossary_prune_days <= 0:
            return 0
        self.init_db()
        cutoff = datetime.now(timezone.utc).timestamp() - (self.glossary_prune_days * 86400)
        cutoff_iso = datetime.fromtimestamp(cutoff, tz=timezone.utc).isoformat()
        with self._connection() as con:
            cur = con.execute("DELETE FROM glossary WHERE last_used_at < ?", (cutoff_iso,))
            return int(cur.rowcount)

    def prune_stale_memory(self) -> int:
        if self.memory_prune_days <= 0:
            return 0
        self.init_db()
        cutoff = datetime.now(timezone.utc).timestamp() - (self.memory_prune_days * 86400)
        cutoff_iso = datetime.fromtimestamp(cutoff, tz=timezone.utc).isoformat()
        with self._connection() as con:
            cur = con.execute("DELETE FROM memory_notes WHERE last_used_at < ?", (cutoff_iso,))
            return int(cur.rowcount)

    def run_maintenance(self) -> dict[str, int]:
        return {
            "glossary_pruned": self.prune_stale_glossary(),
            "memory_pruned": self.prune_stale_memory(),
        }

    def learn_from_approval(
        self,
        record: dict[str, Any],
        *,
        phrase_key: str = "summary",
        content_key: str = "description",
        category: str = "approval",
        locale: str = "en",
    ) -> None:
        """Learn domain glossary + memory from an approved draft (deterministic)."""
        phrase = str(record.get(phrase_key) or record.get("title") or "").strip()
        content = str(record.get(content_key) or record.get("title_en") or "").strip()
        meta = record.get("meta") or {}
        if meta.get("locale"):
            locale = str(meta["locale"])
        if phrase and content and phrase != content:
            self.upsert_glossary(locale=locale, phrase_src=phrase, title_en=content[:500])
            self.upsert_memory(category=category, phrase=phrase[:200], content=content[:2000], source="approval")
