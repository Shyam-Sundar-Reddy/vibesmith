from vibesmith.llm_config import LLMConfig, llm_env_var_status


def test_llm_config_defaults():
    config = LLMConfig()
    assert config.provider == "anthropic"
    assert config.model == "claude-sonnet-5"


def test_llm_config_round_trip(tmp_path):
    path = tmp_path / "llm.json"
    config = LLMConfig(provider="openai", model="gpt-5")

    config.write_json(str(path))

    assert LLMConfig.read_json(str(path)) == config


def test_llm_env_var_status_anthropic_unset(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    env_var, is_set = llm_env_var_status(LLMConfig(provider="anthropic"))

    assert env_var == "ANTHROPIC_API_KEY"
    assert is_set is False


def test_llm_env_var_status_anthropic_set(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-fake")

    env_var, is_set = llm_env_var_status(LLMConfig(provider="anthropic"))

    assert env_var == "ANTHROPIC_API_KEY"
    assert is_set is True


def test_llm_env_var_status_google(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    env_var, is_set = llm_env_var_status(LLMConfig(provider="google", model="gemini-3-pro"))

    assert env_var == "GOOGLE_API_KEY"
    assert is_set is False
