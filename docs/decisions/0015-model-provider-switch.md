# 0015 — Model Provider Switch (Bedrock | OpenAI-compatible)

- **Status:** USTALONE
- **Data:** 2026-12-06

## Kontekst

ADR [0005](0005-orkiestracja-agenta-strands-m4.md) ustalił Amazon Bedrock jako jedyny skonfigurowany provider modelu językowego dla agenta Strands. To wymaga konta AWS z dostępem do Bedrock, co nie zawsze jest dostępne (np. do developmentu, testów lub demo bez budżetu AWS).

Strands Agents SDK jest model-agnostic: `Agent` przyjmuje dowolny obiekt `Model`, niezależnie od providera. Orchestrator (`WerkcrewAgentOrchestrator`, `PersistentDispatchOrchestrator`) już przyjmował wstrzykiwany `model_factory: Callable[[], Any]` — granica między agentem a providerem modelu była ustalona od M4, tylko nieużywana do przełączania providerów w runtime.

## Decyzja

1. Nowy moduł `agent/providers.py` dodaje `OpenAICompatibleSettings` (analogiczne do `BedrockSettings` z ADR-0005) dla dowolnego OpenAI-compatible endpointu: lokalny FreeLLMAPI router, bezpośrednie OpenAI-compatible API lub inny zgodny proxy. Nic w tej konfiguracji nie jest specyficzne dla jednego dostawcy.
2. `build_live_model()` jest nowym, pojedynczym punktem wejścia używanym jako domyślny `model_factory` w `api/app.py` (zarówno dla M4 agent orchestratora, jak i M7). Czyta `WERKCREW_MODEL_PROVIDER` (`bedrock` domyślnie, `openai_compat` jako alternatywa) **przy każdym wywołaniu**, analogicznie do istniejącego per-call odczytu ustawień Bedrock.
3. Wybór providera nie zmienia system promptu, tools, NO_DECEPTION validation, interrupt/resume ani żadnej logiki deterministycznej w `orchestrator.py`/`tools.py`. Provider dostarcza wyłącznie `DRAFT_TEXT`; reszta kontraktów z ADR-0002 i ADR-0010 obowiązuje identycznie.
4. Brakująca konfiguracja (`WERKCREW_OPENAI_BASE_URL`, `WERKCREW_OPENAI_API_KEY`/`FREELLMAPI_API_KEY`) kończy się `AgentConfigurationError` przed jakimkolwiek wywołaniem providera — ta sama zasada fail-fast co w `BedrockSettings`.
5. `strands-agents[openai]` jest opcjonalnym extra (nie dodanym na sztywno do `requirements.txt`); brak zainstalowanego pakietu kończy się czytelnym `AgentConfigurationError`, nie surowym `ImportError`.

## Granice

To ADR nie ocenia jakości function-callingu żadnego konkretnego modelu/providera dostępnego przez OpenAI-compatible endpoint — to zależy od konkretnego modelu wybranego w runtime (np. `auto:smart` w FreeLLMAPI) i może się różnić między providerami. Nie zmienia też SQLite business state, migracji ani kontraktów M1–M8; dotyczy wyłącznie tego, który `Model` otrzymuje `Agent`.
