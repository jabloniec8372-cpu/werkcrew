"""Environment-driven model provider selection.

WERKcrew's agent loop (orchestrator.py, m7_orchestrator.py) only depends on
getting back a Strands ``Model`` instance through an injected
``model_factory``. This module adds an explicit switch so that factory can
point at Amazon Bedrock (the original M4 default) or at any OpenAI-compatible
endpoint — including a local FreeLLMAPI instance — without touching the
orchestration, tools, session or prompt code at all.

Nothing here changes what the model is allowed to do: the system prompt,
NO_DECEPTION validation and deterministic tools in orchestrator.py/tools.py
apply identically regardless of which provider served the completion.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Mapping

from werkcrew_ai.agent.bedrock import AgentConfigurationError, build_live_bedrock_model


DEFAULT_MODEL_PROVIDER = "bedrock"
VALID_MODEL_PROVIDERS = ("bedrock", "openai_compat")


@dataclass(frozen=True, slots=True)
class OpenAICompatibleSettings:
    """Configuration for any OpenAI-compatible chat-completions endpoint.

    This is provider-agnostic on purpose: a local FreeLLMAPI router, a direct
    OpenAI account, or any other OpenAI-compatible proxy all fit the same
    three settings. Nothing here is specific to FreeLLMAPI.
    """

    base_url: str
    api_key: str
    model_id: str
    max_tokens: int = 1400

    @classmethod
    def from_environment(
        cls,
        environment: Mapping[str, str] | None = None,
    ) -> OpenAICompatibleSettings:
        source = os.environ if environment is None else environment

        base_url = source.get("WERKCREW_OPENAI_BASE_URL", "").strip()
        api_key = (
            source.get("WERKCREW_OPENAI_API_KEY", "").strip()
            or source.get("FREELLMAPI_API_KEY", "").strip()
        )
        model_id = source.get("WERKCREW_OPENAI_MODEL_ID", "").strip() or "auto:smart"

        raw_max_tokens = source.get("WERKCREW_OPENAI_MAX_TOKENS", "").strip()
        try:
            max_tokens = int(raw_max_tokens) if raw_max_tokens else 1400
        except ValueError as exc:
            raise AgentConfigurationError(
                "WERKCREW_OPENAI_MAX_TOKENS musi być dodatnią liczbą całkowitą."
            ) from exc
        if max_tokens <= 0:
            raise AgentConfigurationError(
                "WERKCREW_OPENAI_MAX_TOKENS musi być dodatnią liczbą całkowitą."
            )

        missing = []
        if not base_url:
            missing.append("WERKCREW_OPENAI_BASE_URL")
        if not api_key:
            missing.append("WERKCREW_OPENAI_API_KEY (lub FREELLMAPI_API_KEY)")
        if missing:
            raise AgentConfigurationError(
                "Brak konfiguracji live OpenAI-compatible: " + ", ".join(missing) + "."
            )

        return cls(
            base_url=base_url,
            api_key=api_key,
            model_id=model_id,
            max_tokens=max_tokens,
        )


def build_openai_compatible_model(settings: OpenAICompatibleSettings) -> Any:
    try:
        from strands.models.openai import OpenAIModel
    except ImportError as exc:
        raise AgentConfigurationError(
            "Brak zainstalowanego pakietu 'strands-agents[openai]'. "
            "Zainstaluj: python -m pip install \"strands-agents[openai]\"."
        ) from exc

    return OpenAIModel(
        client_args={"api_key": settings.api_key, "base_url": settings.base_url},
        model_id=settings.model_id,
        params={"temperature": 0.0, "max_tokens": settings.max_tokens},
    )


def build_live_openai_compatible_model() -> Any:
    return build_openai_compatible_model(OpenAICompatibleSettings.from_environment())


def selected_model_provider(environment: Mapping[str, str] | None = None) -> str:
    source = os.environ if environment is None else environment
    provider = source.get("WERKCREW_MODEL_PROVIDER", "").strip() or DEFAULT_MODEL_PROVIDER
    if provider not in VALID_MODEL_PROVIDERS:
        raise AgentConfigurationError(
            "WERKCREW_MODEL_PROVIDER musi być jedną z wartości: "
            + ", ".join(VALID_MODEL_PROVIDERS)
            + f" (otrzymano: '{provider}')."
        )
    return provider


def model_provider_label(environment: Mapping[str, str] | None = None) -> str:
    """Human-facing name of the active provider for UI badges. Never raises."""
    try:
        provider = selected_model_provider(environment)
    except AgentConfigurationError:
        return "nieprawidłowy WERKCREW_MODEL_PROVIDER"
    if provider == "openai_compat":
        return "OpenAI-compatible endpoint"
    return "Amazon Bedrock"


def build_live_model() -> Any:
    """Single entry point used as the orchestrators' default model_factory.

    Reads WERKCREW_MODEL_PROVIDER once per call (so a running process can be
    pointed at a different provider between agent runs without a restart,
    the same way the existing Bedrock settings are read per-call today).
    """

    provider = selected_model_provider()
    if provider == "openai_compat":
        return build_live_openai_compatible_model()
    return build_live_bedrock_model()
