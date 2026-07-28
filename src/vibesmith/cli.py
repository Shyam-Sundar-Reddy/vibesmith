from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.theme import Theme

from vibesmith import __version__
from vibesmith.scaffold import ask_config, ask_track, create_sandbox

console = Console(theme=Theme({"brand": "bold yellow", "accent": "yellow", "error": "bold red"}))

BANNER = r"""
       _ _                         _ _   _
__   _(_) |__   ___  ___ _ __ ___ (_) |_| |__
\ \ / / | '_ \ / _ \/ __| '_ ` _ \| | __| '_ \
 \ V /| | |_) |  __/\__ \ | | | | | | |_| | | |
  \_/ |_|_.__/ \___||___/_| |_| |_|_|\__|_| |_|
""".strip("\n")

app = typer.Typer(name="vibesmith", help="Messy Python script in, clean modular script out.")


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
            "Turns a messy Python script into clean, modular, tested code, "
            "with a human approving both what the rewritten script does and "
            "how it's written.\n\n"
            "[accent]Status:[/accent] early / pre-alpha. Only the CLI and "
            "packaging foundation is built - the generation pipeline is not "
            "implemented yet.",
            title="[brand]vibesmith[/brand]",
            border_style="accent",
        )
    )


@app.command()
def init(output: Path = typer.Argument(..., help="Folder to create the sandbox in.")) -> None:
    """Walk through setup questions, then scaffold an output sandbox."""
    try:
        track = ask_track()
    except KeyboardInterrupt:
        console.print("\n[accent]Cancelled.[/accent]")
        raise typer.Exit(1)

    if track != "scripts":
        console.print(
            f"[accent]{track} isn't available yet.[/accent] Only script cleanup "
            "is supported right now - run 'vibesmith init' again and pick "
            "'Script Smith'."
        )
        raise typer.Exit(1)

    if output.exists():
        console.print(f"[error]{output} already exists.[/error]")
        raise typer.Exit(1)

    try:
        config = ask_config()
    except KeyboardInterrupt:
        console.print("\n[accent]Cancelled.[/accent]")
        raise typer.Exit(1)

    with console.status("[brand]Creating sandbox...[/brand]"):
        create_sandbox(output, config)

    console.print(f"[brand]Done.[/brand] Sandbox created at [accent]{output}[/accent]")


if __name__ == "__main__":
    app()
