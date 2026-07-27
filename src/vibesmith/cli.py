import typer

from vibesmith import __version__

app = typer.Typer(name="vibesmith", help="Vibesmith CLI.")


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(__version__)
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", callback=_version_callback, is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    pass


@app.command()
def hello(name: str = typer.Argument("world", help="Name to greet.")) -> None:
    """Greet someone."""
    typer.echo(f"Hello from vibesmith, {name}!")


if __name__ == "__main__":
    app()
