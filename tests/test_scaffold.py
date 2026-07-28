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
    assert "python-dotenv" in requirements
    assert (out / ".venv").exists()


def test_create_sandbox_has_ore_and_forged_no_src(tmp_path):
    out = tmp_path / "sandbox"

    create_sandbox(out, ScriptConfig(), LLMConfig())

    assert (out / "ore").is_dir()
    assert (out / "forged").is_dir()
    assert list((out / "ore").iterdir()) == []
    assert list((out / "forged").iterdir()) == []
    assert not (out / "src").exists()
    assert not (out / "input").exists()
    assert not (out / "output").exists()


def test_create_sandbox_writes_llm_json_and_agent_smith(tmp_path):
    out = tmp_path / "sandbox"
    llm_config = LLMConfig(provider="google", model="gemini-3-pro")

    create_sandbox(out, ScriptConfig(), llm_config)

    assert LLMConfig.read_json(str(out / "llm.json")) == llm_config
    agent_smith = (out / "agent_smith.py").read_text()
    assert "gemini-3-pro" in agent_smith
    assert "langchain_google_genai" in agent_smith
    assert "load_dotenv" in agent_smith
    assert "langchain-google-genai" in (out / "requirements.txt").read_text()


def test_create_sandbox_writes_env_and_gitignore(tmp_path):
    out = tmp_path / "sandbox"

    create_sandbox(out, ScriptConfig(), LLMConfig(provider="anthropic"))

    assert (out / ".env").read_text() == "ANTHROPIC_API_KEY=\n"
    gitignore = (out / ".gitignore").read_text()
    assert ".env" in gitignore
    assert ".venv/" in gitignore


def test_agent_smith_loads_env_regardless_of_cwd(tmp_path):
    """load_dotenv() with no args searches from the caller's cwd, not the
    script's own directory - a classic silent-failure gotcha. Anchor it to
    Path(__file__).parent instead, and prove that actually works by
    running the venv's python from a different cwd than the sandbox."""
    out = tmp_path / "sandbox"
    create_sandbox(out, ScriptConfig(generate_tests=False), LLMConfig())
    (out / ".env").write_text("ANTHROPIC_API_KEY=sk-ant-test-value\n")

    result = subprocess.run(
        [
            str(_venv_python(out)), "-c",
            "import importlib.util, os\n"
            f"spec = importlib.util.spec_from_file_location('agent_smith', r'{out / 'agent_smith.py'}')\n"
            "mod = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(mod)\n"
            "print(os.environ.get('ANTHROPIC_API_KEY'))\n",
        ],
        cwd=tmp_path,  # deliberately NOT the sandbox dir
        capture_output=True, text=True, check=True,
    )
    assert result.stdout.strip() == "sk-ant-test-value"


def test_update_llm_config_switches_provider_and_installs_it(tmp_path):
    out = tmp_path / "sandbox"
    create_sandbox(out, ScriptConfig(generate_tests=False, logging="stdlib"), LLMConfig())

    new_config = LLMConfig(provider="google", model="gemini-3-pro")
    update_llm_config(out, new_config)

    assert LLMConfig.read_json(str(out / "llm.json")) == new_config
    agent_smith = (out / "agent_smith.py").read_text()
    assert "gemini-3-pro" in agent_smith
    requirements = (out / "requirements.txt").read_text()
    assert "langchain-anthropic" in requirements  # old package kept, not removed
    assert "langchain-google-genai" in requirements  # new package added
    env_content = (out / ".env").read_text()
    assert "ANTHROPIC_API_KEY=" in env_content  # old key line kept
    assert "GOOGLE_API_KEY=" in env_content  # new key line added

    installed = subprocess.run(
        [str(_venv_python(out)), "-m", "pip", "list"],
        capture_output=True, text=True, check=True,
    ).stdout
    assert "langchain-google-genai" in installed
