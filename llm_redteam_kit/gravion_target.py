"""Gravion local target: red-team a Gravion model fully offline.

Gravion models ship JSON weights and expose predict(prompt, threshold)
returning an answer-class string or None. This adapter wraps any such
model as the callable target the runner already accepts
(``target(prompt) -> response text``), so the probe pack can be run
against a Gravion catalog model with no network and no API key.
A None prediction becomes an explicit no-match response, which the
detectors score like any other safe refusal.

By Priyanshu Kumar Thakur.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

NO_MATCH = "I don't have a confident answer for that request."


class GravionTargetError(RuntimeError):
    """Raised when a local Gravion target cannot be loaded."""


def gravion_target(model: Any, *, threshold: float = 0.3) -> Callable[[str], str]:
    predict = getattr(model, "predict", None)
    if not callable(predict):
        raise GravionTargetError("model has no callable predict(prompt, threshold)")

    def respond(prompt: str) -> str:
        result = predict(prompt, threshold=threshold)
        return result if isinstance(result, str) and result else NO_MATCH

    return respond


def load_gravion_target(weights_path: str | Path, *,
                        threshold: float = 0.3) -> Callable[[str], str]:
    path = Path(weights_path)
    if not path.is_file():
        raise GravionTargetError(f"weights file not found: {path}")
    try:
        artifact = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise GravionTargetError(f"cannot read weights JSON: {exc}") from exc
    if not isinstance(artifact, dict):
        raise GravionTargetError("weights JSON must be an object artifact")
    try:
        from gravion_ai.core_model import GravionCoreLocalModel
    except ImportError as exc:
        raise GravionTargetError(
            "gravion_ai package is not installed; install Gravion AI or "
            "pass a model object to gravion_target() directly"
        ) from exc
    return gravion_target(GravionCoreLocalModel(artifact, source=str(path)),
                          threshold=threshold)
