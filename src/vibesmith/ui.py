from rich.console import Console
from rich.theme import Theme

theme = Theme(
    {
        "brand": "bold yellow",
        "accent": "yellow",
        "dim": "grey58",
        "success": "bold green",
        "error": "bold red",
        "warning": "yellow",
    }
)

console = Console(theme=theme)
