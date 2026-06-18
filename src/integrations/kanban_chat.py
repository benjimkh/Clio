"""Clio kanban chat — pipeline-only (sync / graphify / vault)."""

from __future__ import annotations

from forge_kanban_pipeline import KanbanChatConfig, KanbanChatResult, handle_kanban_chat

from src.integrations.hermes_kanban import (
    KanbanError,
    complete_tasks,
    list_tasks,
    show_task,
)

_CONFIG = KanbanChatConfig(
    agent_label="Clio",
    pipeline_refuse_message=(
        "Clio kanban is **pipeline-only** — tasks come from `./run.sh sync-docs`, graphify, and vault jobs.\n\n"
        "Use `kanban list` · `kanban show t_…` · `kanban done t_…` · docs: **Sync docs**, **Vault** tab."
    ),
    empty_list_message=(
        "No pipeline tasks open. Run **Sync docs** — kanban items appear when sync or graphify need attention."
    ),
)


def try_handle_kanban_chat(message: str) -> KanbanChatResult | None:
    return handle_kanban_chat(
        message,
        _CONFIG,
        list_tasks=list_tasks,
        complete_tasks=complete_tasks,
        show_task=show_task,
        kanban_error_type=KanbanError,
    )
