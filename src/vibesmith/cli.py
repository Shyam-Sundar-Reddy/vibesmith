import typer
from rich.panel import Panel

from vibesmith import __version__
from vibesmith.ui import console

app = typer.Typer(name="vibesmith", help="Vibesmith CLI.", no_args_is_help=False)


def _version_callback(value: bool) -> None:
    if value:
        console.print(__version__, style="brand")
        raise typer.Exit()


BANNER = r"""
       _ _                         _ _   _
__   _(_) |__   ___  ___ _ __ ___ (_) |_| |__
\ \ / / | '_ \ / _ \/ __| '_ ` _ \| | __| '_ \
 \ V /| | |_) |  __/\__ \ | | | | | | |_| | | |
  \_/ |_|_.__/ \___||___/_| |_| |_|_|\__|_| |_|
""".strip("\n")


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
        console.print("Messy Python in, solid Python service out.\n", style="dim")
        console.print(ctx.get_help())


@app.command()
def about() -> None:
    """Show what vibesmith is and its current status."""
    body = (
        "vibesmith turns a messy Python script into a solid, tested,\n"
        "principled service, with a human approving both what the generated\n"
        "service does and how it's written.\n\n"
        "[warning]Status:[/warning] early / pre-alpha. Only the CLI/packaging\n"
        "foundation is built so far - the generation pipeline is not\n"
        "implemented yet.\n\n"
        "Run [accent]vibesmith --help[/accent] to see available commands."
    )
    console.print(Panel(body, title="[brand]vibesmith[/brand]", border_style="accent"))


if __name__ == "__main__":
    app()
