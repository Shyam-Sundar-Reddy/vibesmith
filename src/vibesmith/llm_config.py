"""LLMConfig: which LLM provider/model the user's agent_smith.py should use.

Kept separate from ScriptConfig (output code style) - this is pipeline
plumbing. Never contains a secret: the actual key value only ever lives in
the sandbox's own .env (gitignored there), never in this config.
"""

import json
import os
from typing import Literal

from pydantic import BaseModel

Provider = Literal["anthropic", "openai", "google"]

# Anthropic IDs are verified/confirmed-current. OpenAI/Google IDs are
# best-effort as of this session (2026-07) - model IDs for these
# providers change quickly and could not be independently verified the
# way the Anthropic ones could; flagged wherever they're surfaced to the
# user (wizard hint + agent_smith.py comment) to double check against the
# provider's current docs before relying on them.
MODELS_BY_PROVIDER: dict[Provider, list[str]] = {
    "anthropic": ["claude-sonnet-5", "claude-opus-5", "claude-fable-5", "claude-haiku-4-5"],
    "openai": ["gpt-5", "gpt-4o"],
    "google": ["gemini-3-pro", "gemini-flash-latest"],
}

PROVIDER_ENV_VAR: dict[Provider, str] = {
    "anthropic": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "google": "GOOGLE_API_KEY",
}

# (langchain class name, import module, pip package) per provider - used
# to scaffold each sandbox's agent_smith.py and requirements.txt.
PROVIDER_LANGCHAIN: dict[Provider, tuple[str, str, str]] = {
    "anthropic": ("ChatAnthropic", "langchain_anthropic", "langchain-anthropic"),
    "openai": ("ChatOpenAI", "langchain_openai", "langchain-openai"),
    "google": ("ChatGoogleGenerativeAI", "langchain_google_genai", "langchain-google-genai"),
}


class LLMConfig(BaseModel):
    provider: Provider = "anthropic"
    model: str = "claude-sonnet-5"

    def write_json(self, path: str) -> None:
        with open(path, "w") as f:
            json.dump(self.model_dump(), f, indent=2)

    @classmethod
    def read_json(cls, path: str) -> "LLMConfig":
        with open(path) as f:
            return cls.model_validate(json.load(f))


def llm_env_var_status(llm_config: LLMConfig) -> tuple[str | None, bool]:
    """Return (env_var_name, is_set)."""
    env_var = PROVIDER_ENV_VAR.get(llm_config.provider)
    return env_var, (env_var is not None and env_var in os.environ)


def agent_smith_source(llm_config: LLMConfig) -> str:
    """Render the user-editable agent_smith.py scaffolded into every sandbox."""
    class_name, module_name, _ = PROVIDER_LANGCHAIN[llm_config.provider]

    verify_note = ""
    if llm_config.provider != "anthropic":
        verify_note = (
            "\nModel IDs for non-Anthropic providers are best-effort as of when "
            f'this was generated - verify "{llm_config.model}" is still current '
            f"in {llm_config.provider}'s docs.\n"
        )

    return (
        '"""Your LLM client config, used by vibesmith\'s pipeline.\n\n'
        "Edit model/temperature/retries directly - vibesmith hands this object "
        "to\nits pipeline nodes rather than building its own client. vibesmith "
        "is not\nan LLM provider; you bring your own configured agent.\n\n"
        "Your API key lives in .env, next to this file - fill it in there, "
        "never\nhere.\n"
        f'{verify_note}"""\n\n'
        "from pathlib import Path\n\n"
        "from dotenv import load_dotenv\n"
        f"from {module_name} import {class_name}\n\n"
        "load_dotenv(Path(__file__).parent / \".env\")  # anchor to this file's\n"
        "# own directory, not the caller's cwd, so it's found regardless of\n"
        "# where agent_smith.py gets imported from\n\n"
        f"agent = {class_name}(\n"
        f'    model="{llm_config.model}",\n'
        "    temperature=0.2,\n"
        "    max_retries=3,\n"
        ")\n"
    )


def dotenv_line(llm_config: LLMConfig) -> str:
    """The .env line for this provider's key (name only, empty value)."""
    return f"{PROVIDER_ENV_VAR[llm_config.provider]}=\n"
