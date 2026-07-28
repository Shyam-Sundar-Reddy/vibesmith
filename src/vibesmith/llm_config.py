"""LLMConfig: which LLM provider/model the user's agent.py should use.

Kept separate from ScriptConfig (output code style) - this is pipeline
plumbing. Never contains a secret: the API key lives only in the
provider's env var, never written to disk here.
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
# user (wizard hint + agent.py comment) to double check against the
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
