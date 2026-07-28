import subprocess

from vibesmith.config import ScriptConfig
from vibesmith.llm_config import LLMConfig
from vibesmith.scaffold import _venv_python, create_sandbox, update_llm_config


def test_create_sandbox_writes_config_and_deps(tmp_path):
    out = tmp_path / "sandbox"
    config = ScriptConfig(logging="structured")
    llm_config = LLMConfig()

    create_sandbox(out, config, llm_config)

    assert ScriptConfig.read_json(str(out / "config.json")) == config
    requirements = (out / "requirements.txt").read_text()
    assert "structlog" in requirements
    assert "langchain-anthropic" in requirements
    assert (out / ".venv").exists()


def test_create_sandbox_has_input_and_output_no_src(tmp_path):
    out = tmp_path / "sandbox"

    create_sandbox(out, ScriptConfig(), LLMConfig())

    assert (out / "input").is_dir()
    assert (out / "output").is_dir()
    assert list((out / "input").iterdir()) == []
    assert list((out / "output").iterdir()) == []
    assert not (out / "src").exists()


def test_create_sandbox_writes_llm_json_and_agent_py(tmp_path):
    out = tmp_path / "sandbox"
    llm_config = LLMConfig(provider="google", model="gemini-3-pro")

    create_sandbox(out, ScriptConfig(), llm_config)

    assert LLMConfig.read_json(str(out / "llm.json")) == llm_config
    agent_py = (out / "agent.py").read_text()
    assert "gemini-3-pro" in agent_py
    assert "langchain_google_genai" in agent_py
    assert "langchain-google-genai" in (out / "requirements.txt").read_text()


def test_update_llm_config_switches_provider_and_installs_it(tmp_path):
    out = tmp_path / "sandbox"
    create_sandbox(out, ScriptConfig(generate_tests=False, logging="stdlib"), LLMConfig())

    new_config = LLMConfig(provider="google", model="gemini-3-pro")
    update_llm_config(out, new_config)

    assert LLMConfig.read_json(str(out / "llm.json")) == new_config
    agent_py = (out / "agent.py").read_text()
    assert "gemini-3-pro" in agent_py
    requirements = (out / "requirements.txt").read_text()
    assert "langchain-anthropic" in requirements  # old package kept, not removed
    assert "langchain-google-genai" in requirements  # new package added

    installed = subprocess.run(
        [str(_venv_python(out)), "-m", "pip", "list"],
        capture_output=True, text=True, check=True,
    ).stdout
    assert "langchain-google-genai" in installed
