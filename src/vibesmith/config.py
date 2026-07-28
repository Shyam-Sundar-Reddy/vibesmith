"""ScriptConfig: how a messy script should be rewritten.

Kept separate from the understanding doc (what the script does) so codegen
always receives two explicit inputs. Loaded from CLI flags or config.yaml.
"""

from typing import Literal

import yaml
from pydantic import BaseModel

ErrorHandling = Literal["custom", "inline"]
Logging = Literal["structured", "stdlib"]
DocstringStyle = Literal["google", "numpy", "none"]


class ScriptConfig(BaseModel):
    modular: bool = True
    error_handling: ErrorHandling = "custom"
    logging: Logging = "structured"
    docstring_style: DocstringStyle = "google"
    generate_tests: bool = True

    def write_yaml(self, path: str) -> None:
        with open(path, "w") as f:
            yaml.safe_dump(self.model_dump(), f, sort_keys=False)

    @classmethod
    def read_yaml(cls, path: str) -> "ScriptConfig":
        with open(path) as f:
            return cls.model_validate(yaml.safe_load(f))
