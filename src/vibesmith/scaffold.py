"""Interactive init wizard: collect a ScriptConfig, then scaffold the
output sandbox (config.json, folder skeleton, requirements.txt, venv).
"""

import subprocess
import sys
import venv
from pathlib import Path

import questionary

from vibesmith.config import ScriptConfig
from vibesmith.llm_config import (
    MODELS_BY_PROVIDER,
    PROVIDER_ENV_VAR,
    PROVIDER_LANGCHAIN,
    LLMConfig,
    Provider,
    agent_smith_source,
    dotenv_line,
)

Track = str  # "scripts" | "cli" | "service"

CUSTOM_MODEL = "__custom__"
SANDBOX_ROOT = Path("sandbox")


def ask_sandbox_name() -> str:
    name = questionary.text("Sandbox name?").ask()
    if not name or not name.strip():
        raise KeyboardInterrupt
    return name.strip()


def ask_track() -> Track:
    track = questionary.select(
        "What are you here for?",
        choices=[
            questionary.Choice("Script Smith - clean up a messy script", "scripts"),
            questionary.Choice("CLI Smith - build a CLI package (coming soon)", "cli"),
            questionary.Choice("Service Smith - build a service (coming soon)", "service"),
        ],
        default="scripts",
    ).ask()

    if track is None:
        raise KeyboardInterrupt
    return track


def ask_config() -> ScriptConfig:
    modular = questionary.confirm(
        "Split into modules if the script has distinct concerns?", default=True
    ).ask()

    error_handling = questionary.select(
        "Error handling:",
        choices=[
            questionary.Choice("custom exception classes + centralized handler", "custom"),
            questionary.Choice("inline", "inline"),
        ],
        default="custom",
    ).ask()

    logging_ = questionary.select(
        "Logging:",
        choices=[
            questionary.Choice("structured (structlog)", "structured"),
            questionary.Choice("stdlib logging", "stdlib"),
        ],
        default="structured",
    ).ask()

    docstring_style = questionary.select(
        "Docstring style:",
        choices=[
            questionary.Choice("google", "google"),
            questionary.Choice("numpy", "numpy"),
            questionary.Choice("none", "none"),
        ],
        default="google",
    ).ask()

    generate_tests = questionary.confirm("Generate tests?", default=True).ask()

    if any(v is None for v in (modular, error_handling, logging_, docstring_style, generate_tests)):
        raise KeyboardInterrupt

    return ScriptConfig(
        modular=modular,
        error_handling=error_handling,
        logging=logging_,
        docstring_style=docstring_style,
        generate_tests=generate_tests,
    )


def ask_llm_config() -> LLMConfig | None:
    """Ask which provider/model to use. Returns None if the user picked
    the not-yet-supported custom model option."""
    provider: Provider = questionary.select(
        "Which LLM provider should vibesmith use to run the pipeline?",
        choices=[
            questionary.Choice("Anthropic (Claude) - recommended", "anthropic"),
            questionary.Choice("OpenAI", "openai"),
            questionary.Choice("Google (Gemini)", "google"),
        ],
        default="anthropic",
    ).ask()

    if provider is None:
        raise KeyboardInterrupt

    prompt = "Which model?"
    if provider != "anthropic":
        prompt += " (best-effort list - verify against the provider's current docs)"

    model = questionary.select(
        prompt,
        choices=[
            *(questionary.Choice(m, m) for m in MODELS_BY_PROVIDER[provider]),
            questionary.Choice("Custom model (coming soon)", CUSTOM_MODEL),
        ],
        default=MODELS_BY_PROVIDER[provider][0],
    ).ask()

    if model is None:
        raise KeyboardInterrupt
    if model == CUSTOM_MODEL:
        return None

    return LLMConfig(provider=provider, model=model)


def _venv_python(sandbox: Path) -> Path:
    return sandbox / ".venv" / ("Scripts" if sys.platform == "win32" else "bin") / "python"


def _pip_install_requirements(sandbox: Path) -> None:
    # Invoke pip as `python -m pip`, not the pip.exe stub directly - on
    # Windows, freshly-created unsigned .exe stubs can be transiently
    # blocked by Smart App Control right after creation; python.exe is
    # the already-signed interpreter and isn't affected.
    subprocess.run(
        [str(_venv_python(sandbox)), "-m", "pip", "install", "-q", "-r", str(sandbox / "requirements.txt")],
        check=True,
    )


SANDBOX_GITIGNORE = ".env\n.venv/\n__pycache__/\n"


def create_sandbox(output: Path, config: ScriptConfig, llm_config: LLMConfig) -> None:
    output.mkdir(parents=True)

    config.write_json(str(output / "config.json"))
    llm_config.write_json(str(output / "llm.json"))

    (output / "ore").mkdir()
    (output / "forged").mkdir()

    (output / "agent_smith.py").write_text(agent_smith_source(llm_config))
    (output / ".env").write_text(dotenv_line(llm_config))
    (output / ".gitignore").write_text(SANDBOX_GITIGNORE)

    requirements = [PROVIDER_LANGCHAIN[llm_config.provider][2], "python-dotenv"]
    if config.logging == "structured":
        requirements.append("structlog")
    if config.generate_tests:
        requirements.append("pytest")
    (output / "requirements.txt").write_text("\n".join(requirements) + "\n")

    venv.create(output / ".venv", with_pip=True)
    _pip_install_requirements(output)


def update_llm_config(sandbox: Path, llm_config: LLMConfig) -> None:
    """Switch an existing sandbox to a different provider/model: rewrite
    llm.json and agent_smith.py, add the new provider's key line to .env
    (existing lines/values kept, in case you switch back), and make sure
    the new provider's package is installed in the sandbox's venv (old
    provider's package is left installed too - not removed)."""
    llm_config.write_json(str(sandbox / "llm.json"))
    (sandbox / "agent_smith.py").write_text(agent_smith_source(llm_config))

    env_path = sandbox / ".env"
    env_lines = env_path.read_text().splitlines() if env_path.exists() else []
    env_var = PROVIDER_ENV_VAR[llm_config.provider]
    if not any(line.startswith(f"{env_var}=") for line in env_lines):
        env_lines.append(env_var + "=")
        env_path.write_text("\n".join(env_lines) + "\n")

    requirements_path = sandbox / "requirements.txt"
    lines = requirements_path.read_text().splitlines() if requirements_path.exists() else []
    package = PROVIDER_LANGCHAIN[llm_config.provider][2]
    if package not in lines:
        lines.append(package)
        requirements_path.write_text("\n".join(lines) + "\n")

    _pip_install_requirements(sandbox)
