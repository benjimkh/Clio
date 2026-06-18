"""Farsi speech-to-text for Convert — local faster-whisper, tier-1 (no LLM)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.config import PROJECT_ROOT, get_settings
from src.integrations.transcribe_fa_normalize import normalize_transcribe_text

ALLOWED_AUDIO_SUFFIXES = frozenset(
    {".wav", ".mp3", ".m4a", ".ogg", ".webm", ".flac", ".mp4", ".aac", ".opus", ".mpeg", ".mpga"}
)

PROMPTS_DIR = PROJECT_ROOT / "knowledge" / "prompts"
HOTWORDS_FILE = PROMPTS_DIR / "transcribe-fa-hotwords.txt"
INITIAL_PROMPT_FILE = PROMPTS_DIR / "transcribe-fa-initial-prompt.txt"
INITIAL_PROMPT_FILMNET_FILE = PROMPTS_DIR / "transcribe-fa-initial-prompt-filmnet.txt"

_model = None
_model_key: str | None = None


class TranscribeError(Exception):
    """STT failed or dependency missing."""


def is_available() -> bool:
    try:
        import faster_whisper  # noqa: F401

        return True
    except ImportError:
        return False


def model_is_loaded() -> bool:
    return _model is not None


def _read_prompt_file(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip()


def transcribe_hotwords() -> str:
    settings = get_settings()
    if settings.clio_transcribe_hotwords.strip():
        return settings.clio_transcribe_hotwords.strip()
    return _read_prompt_file(HOTWORDS_FILE)


def transcribe_initial_prompt() -> str:
    settings = get_settings()
    if settings.clio_transcribe_initial_prompt.strip():
        return settings.clio_transcribe_initial_prompt.strip()
    return _read_prompt_file(INITIAL_PROMPT_FILE)


def transcribe_decode_options() -> dict[str, Any]:
    """Whisper decode knobs — high quality defaults for Persian voice memos + Meet tab audio."""
    settings = get_settings()
    quality = settings.clio_transcribe_quality.lower().strip()
    if quality == "high":
        return {
            "beam_size": 8,
            "best_of": 5,
            "patience": 1.5,
            "vad_filter": True,
            "vad_parameters": {
                "min_silence_duration_ms": 900,
                "speech_pad_ms": 350,
                "threshold": 0.42,
            },
            "condition_on_previous_text": True,
            "compression_ratio_threshold": 2.2,
            "log_prob_threshold": -0.85,
            "no_speech_threshold": 0.55,
        }
    return {
        "beam_size": 5,
        "best_of": 5,
        "patience": 1.0,
        "vad_filter": True,
        "condition_on_previous_text": True,
    }


def _require_available() -> None:
    if not is_available():
        raise TranscribeError('Install STT deps: ./run.sh transcribe-install')


def _get_model():
    global _model, _model_key

    _require_available()
    from faster_whisper import WhisperModel

    settings = get_settings()
    key = "|".join(
        [
            settings.clio_transcribe_model.strip(),
            settings.clio_transcribe_device.strip(),
            settings.clio_transcribe_compute_type.strip(),
        ]
    )
    if not key.split("|")[0]:
        raise TranscribeError("CLIO_TRANSCRIBE_MODEL is empty")

    if _model is None or _model_key != key:
        _model = WhisperModel(
            settings.clio_transcribe_model.strip(),
            device=settings.clio_transcribe_device,
            compute_type=settings.clio_transcribe_compute_type,
        )
        _model_key = key
    return _model


def validate_audio_path(path: Path | str) -> Path:
    audio = Path(path).expanduser()
    if not audio.is_file():
        raise TranscribeError(f"Audio file not found: {audio}")
    suffix = audio.suffix.lower()
    if suffix and suffix not in ALLOWED_AUDIO_SUFFIXES:
        allowed = ", ".join(sorted(ALLOWED_AUDIO_SUFFIXES))
        raise TranscribeError(f"Unsupported audio type {suffix!r} — use {allowed}")
    return audio


def transcribe_fa(audio_path: Path | str, *, source_name: str | None = None) -> dict[str, Any]:
    """Transcribe a local audio file to Persian text."""
    audio = validate_audio_path(audio_path)
    settings = get_settings()
    hotwords = transcribe_hotwords() or None
    initial_prompt = transcribe_initial_prompt() or None
    decode = transcribe_decode_options()

    try:
        model = _get_model()
        segments, info = model.transcribe(
            str(audio),
            language="fa",
            task="transcribe",
            initial_prompt=initial_prompt,
            hotwords=hotwords,
            **decode,
        )
        raw_text = "".join(seg.text for seg in segments).strip()
        text = raw_text
        if settings.clio_transcribe_normalize:
            text = normalize_transcribe_text(raw_text)
    except TranscribeError:
        raise
    except Exception as exc:
        raise TranscribeError(str(exc)) from exc

    if not text:
        raise TranscribeError("No speech detected — try a clearer recording or longer clip.")

    return {
        "text": text,
        "raw_text": raw_text if raw_text != text else None,
        "model": settings.clio_transcribe_model,
        "quality": settings.clio_transcribe_quality,
        "compute_type": settings.clio_transcribe_compute_type,
        "normalized": bool(settings.clio_transcribe_normalize),
        "language": getattr(info, "language", "fa") or "fa",
        "language_probability": float(getattr(info, "language_probability", 0.0) or 0.0),
        "duration_sec": float(getattr(info, "duration", 0.0) or 0.0),
        "source_filename": source_name or audio.name,
    }
