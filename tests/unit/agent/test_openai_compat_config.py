import pytest

from werkcrew_ai.agent import (
    AgentConfigurationError,
    DEFAULT_MODEL_PROVIDER,
    OpenAICompatibleSettings,
    build_openai_compatible_model,
    selected_model_provider,
)


def test_missing_base_url_and_key_are_reported_before_provider_call() -> None:
    with pytest.raises(AgentConfigurationError, match="WERKCREW_OPENAI_BASE_URL"):
        OpenAICompatibleSettings.from_environment({})


def test_environment_settings_do_not_invent_base_url_or_key() -> None:
    settings = OpenAICompatibleSettings.from_environment(
        {
            "WERKCREW_OPENAI_BASE_URL": "http://localhost:3001/v1",
            "WERKCREW_OPENAI_API_KEY": "freellmapi-actual-key",
        }
    )

    assert settings.base_url == "http://localhost:3001/v1"
    assert settings.api_key == "freellmapi-actual-key"
    assert settings.model_id == "auto:smart"
    assert settings.max_tokens == 1400


def test_falls_back_to_freellmapi_api_key_env_var() -> None:
    settings = OpenAICompatibleSettings.from_environment(
        {
            "WERKCREW_OPENAI_BASE_URL": "http://localhost:3001/v1",
            "FREELLMAPI_API_KEY": "freellmapi-from-fallback",
        }
    )

    assert settings.api_key == "freellmapi-from-fallback"


def test_explicit_openai_api_key_wins_over_freellmapi_fallback() -> None:
    settings = OpenAICompatibleSettings.from_environment(
        {
            "WERKCREW_OPENAI_BASE_URL": "http://localhost:3001/v1",
            "WERKCREW_OPENAI_API_KEY": "explicit-key",
            "FREELLMAPI_API_KEY": "fallback-key",
        }
    )

    assert settings.api_key == "explicit-key"


def test_environment_can_override_model_id_and_max_tokens() -> None:
    settings = OpenAICompatibleSettings.from_environment(
        {
            "WERKCREW_OPENAI_BASE_URL": "http://localhost:3001/v1",
            "WERKCREW_OPENAI_API_KEY": "key",
            "WERKCREW_OPENAI_MODEL_ID": "auto:fast",
            "WERKCREW_OPENAI_MAX_TOKENS": "900",
        }
    )

    assert settings.model_id == "auto:fast"
    assert settings.max_tokens == 900


@pytest.mark.parametrize("value", ["0", "-1", "not-a-number"])
def test_invalid_max_tokens_fail_before_provider_call(value: str) -> None:
    with pytest.raises(AgentConfigurationError, match="dodatnią liczbą całkowitą"):
        OpenAICompatibleSettings.from_environment(
            {
                "WERKCREW_OPENAI_BASE_URL": "http://localhost:3001/v1",
                "WERKCREW_OPENAI_API_KEY": "key",
                "WERKCREW_OPENAI_MAX_TOKENS": value,
            }
        )


def test_default_provider_is_bedrock_and_unknown_values_are_rejected() -> None:
    assert selected_model_provider({}) == DEFAULT_MODEL_PROVIDER == "bedrock"

    with pytest.raises(AgentConfigurationError, match="WERKCREW_MODEL_PROVIDER"):
        selected_model_provider({"WERKCREW_MODEL_PROVIDER": "not-a-real-provider"})

    assert selected_model_provider({"WERKCREW_MODEL_PROVIDER": "openai_compat"}) == (
        "openai_compat"
    )


def test_build_openai_compatible_model_without_extra_installed_fails_clearly(
    monkeypatch,
) -> None:
    """If strands-agents[openai] isn't installed, fail with a clear message
    rather than a bare ModuleNotFoundError traceback."""

    import builtins

    real_import = builtins.__import__

    def _blocking_import(name, *args, **kwargs):
        if name == "strands.models.openai":
            raise ImportError("simulated: optional dependency not installed")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _blocking_import)

    settings = OpenAICompatibleSettings(
        base_url="http://localhost:3001/v1",
        api_key="key",
        model_id="auto:smart",
    )

    with pytest.raises(AgentConfigurationError, match="strands-agents\\[openai\\]"):
        build_openai_compatible_model(settings)


def test_model_provider_label_reflects_selected_provider() -> None:
    from werkcrew_ai.agent import model_provider_label

    assert model_provider_label({}) == "Amazon Bedrock"
    assert model_provider_label({"WERKCREW_MODEL_PROVIDER": "openai_compat"}) == "OpenAI-compatible endpoint"
    assert "nieprawidłowy" in model_provider_label({"WERKCREW_MODEL_PROVIDER": "nope"})
