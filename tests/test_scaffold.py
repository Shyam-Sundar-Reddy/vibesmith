from vibesmith.config import ScriptConfig
from vibesmith.llm_config import LLMConfig
from vibesmith.scaffold import create_sandbox


def test_create_sandbox_modular(tmp_path):
    out = tmp_path / "sandbox"
    config = ScriptConfig(modular=True, logging="structured")
    llm_config = LLMConfig()

    create_sandbox(out, config, llm_config)

    assert ScriptConfig.read_json(str(out / "config.json")) == config
    assert "structlog" in (out / "requirements.txt").read_text()
    assert (out / "src" / "__init__.py").exists()
    assert (out / ".venv").exists()


def test_create_sandbox_single_file_has_no_src_dir(tmp_path):
    out = tmp_path / "sandbox"
    create_sandbox(out, ScriptConfig(modular=False), LLMConfig())

    assert not (out / "src").exists()


def test_create_sandbox_writes_llm_json(tmp_path):
    out = tmp_path / "sandbox"
    llm_config = LLMConfig(provider="google", model="gemini-3-pro")

    create_sandbox(out, ScriptConfig(modular=False), llm_config)

    assert LLMConfig.read_json(str(out / "llm.json")) == llm_config
