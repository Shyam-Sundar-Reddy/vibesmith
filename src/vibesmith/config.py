"""ScriptConfig: how a messy script should be rewritten.

Kept separate from the understanding doc (what the script does) so codegen
always receives two explicit inputs. Loaded from CLI flags or config.json.
"""

import json
from typing import Literal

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

    def write_json(self, path: str) -> None:
        with open(path, "w") as f:
            json.dump(self.model_dump(), f, indent=2)

    @classmethod
    def read_json(cls, path: str) -> "ScriptConfig":
        with open(path) as f:
            return cls.model_validate(json.load(f))
