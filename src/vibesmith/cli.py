import typer
from rich.console import Console
from rich.panel import Panel
from rich.theme import Theme

from vibesmith import __version__

console = Console(theme=Theme({"brand": "bold yellow", "accent": "yellow"}))

BANNER = r"""
       _ _                         _ _   _
__   _(_) |__   ___  ___ _ __ ___ (_) |_| |__
\ \ / / | '_ \ / _ \/ __| '_ ` _ \| | __| '_ \
 \ V /| | |_) |  __/\__ \ | | | | | | |_| | | |
  \_/ |_|_.__/ \___||___/_| |_| |_|_|\__|_| |_|
""".strip("\n")

app = typer.Typer(name="vibesmith", help="Messy Python in, solid Python service out.")


def _version_callback(value: bool) -> None:
    if value:
        console.print(__version__, style="brand")
        raise typer.Exit()


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(
        False, "--version", callback=_version_callback, is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    if ctx.invoked_subcommand is None:
        console.print(BANNER, style="brand", highlight=False)
        typer.echo(ctx.get_help())


@app.command()
def about() -> None:
    """Show what vibesmith is and its current status."""
    console.print(
        Panel(
            "Turns a messy Python script into a solid, tested, principled "
            "service, with a human approving both what the generated service "
            "does and how it's written.\n\n"
            "[accent]Status:[/accent] early / pre-alpha. Only the CLI and "
            "packaging foundation is built - the generation pipeline is not "
            "implemented yet.",
            title="[brand]vibesmith[/brand]",
            border_style="accent",
        )
    )


if __name__ == "__main__":
    app()
