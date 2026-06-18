"""Forge greeter module — reusable scope gate and Qwen handoff."""

from forge_greeter.parser import parse_greeter_json
from forge_greeter.profile import load_profile, scope_from_profile, system_prompt_from_profile
from forge_greeter.runner import GreeterRuntime, run_greeter, scope_gate, static_fallback
from forge_greeter.scope import ScopeConfig, evaluate_chat_scope
from forge_greeter.types import GreeterResult

__all__ = [
    "GreeterResult",
    "GreeterRuntime",
    "ScopeConfig",
    "evaluate_chat_scope",
    "load_profile",
    "parse_greeter_json",
    "run_greeter",
    "scope_from_profile",
    "scope_gate",
    "static_fallback",
    "system_prompt_from_profile",
]
