from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.theme import Theme

from vibesmith import __version__
from vibesmith.llm_config import llm_env_var_status
from vibesmith.scaffold import (
    SANDBOX_ROOT,
    ask_config,
    ask_llm_config,
    ask_sandbox_name,
    ask_track,
    create_sandbox,
    update_llm_config,
)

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
        shell()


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


LESSONS = {
    "scripts": {
        "border": "accent",
        "panels": [
            (
                "What counts as a script",
                "A single file that runs top to bottom to do one thing (process "
                "data, run a task) - not something other code is meant to "
                "import. If it needs to be imported and reused, that's a "
                "module/package, not a script - a different track.",
            ),
            (
                "Naming (PEP 8 - the standard for all Python code)",
                "[accent]snake_case[/accent] - functions, variables, file names\n"
                "[accent]PascalCase[/accent] - classes\n"
                "[accent]UPPER_SNAKE_CASE[/accent] - constants\n"
                "[accent]_leading_underscore[/accent] - internal-only, not part "
                "of the public interface",
            ),
            (
                "Size (general practice, not a hard rule)",
                "[accent]Functions:[/accent] short enough to read in one "
                "glance - roughly 20-40 lines, one responsibility each. If you "
                "need a comment to separate sections inside a function, that's "
                "usually two functions.\n"
                "[accent]Files:[/accent] fine up to a few hundred lines; past "
                "~400-500, split by responsibility rather than growing further.\n"
                "[accent]Type hints + docstrings[/accent] make intent explicit "
                "instead of making the reader trace the logic to find out.",
            ),
            (
                "The pipeline",
                "[accent]1. Ingest[/accent] - read your script.\n"
                "[accent]2. Understand[/accent] - write a plain-language doc: "
                "what goes in, what the logic does, what comes out. You approve "
                "it or send it back with feedback - nothing is generated from a "
                "doc you haven't signed off on.\n"
                "[accent]3. Test first[/accent] - tests are generated from the "
                "approved doc, before any implementation exists. You review "
                "whether they cover what you actually care about.\n"
                "[accent]4. Code[/accent] - written to satisfy those approved "
                "tests, then run and retried by the tool itself until green.\n"
                "[accent]5. Final review[/accent] - a lighter pass, since the "
                "doc and tests already did the heavy checking.\n"
                "[accent]6. Write[/accent] - everything lands in your output "
                "folder.\n\n"
                "Why this order: tests coming from the *doc* (not the original "
                "messy code) means passing tests actually prove the rewrite "
                "preserved intent - not just that new code agrees with old "
                "code.\n\n"
                "This is the only track built so far - start it with "
                "[accent]vibesmith init[/accent].",
            ),
        ],
    },
    "cli": {
        "border": "dim",
        "panels": [
            (
                "CLI Smith",
                "Same approval-gated mental model as Script Smith - doc first, "
                "then tests, then code - aimed at turning a script into an "
                "installable CLI tool (entry points, packaging, argument "
                "parsing) instead of a single rewritten file.\n\n"
                "[dim]Not built yet.[/dim]",
            ),
        ],
    },
    "service": {
        "border": "dim",
        "panels": [
            (
                "Service Smith",
                "Same mental model again, aimed at turning a script into a "
                "deployable service (FastAPI by default) - routes, layering, "
                "tests, Dockerfile, instead of a single rewritten file.\n\n"
                "[dim]Not built yet.[/dim]",
            ),
        ],
    },
}


@app.command()
def explain() -> None:
    """Pick a track and learn how it works."""
    try:
        track = ask_track()
    except KeyboardInterrupt:
        console.print("\n[accent]Cancelled.[/accent]")
        raise typer.Exit(1)

    lesson = LESSONS[track]
    for title, body in lesson["panels"]:
        console.print(Panel(body, title=f"[brand]{title}[/brand]", border_style=lesson["border"]))


@app.command()
def init(
    output: Optional[Path] = typer.Argument(
        None, help="Folder to create the sandbox in. If omitted, you'll be asked for a "
        f"name and it's created under ./{SANDBOX_ROOT}/<name>.",
    ),
) -> None:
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

    if output is None:
        while True:
            try:
                output = SANDBOX_ROOT / ask_sandbox_name()
            except KeyboardInterrupt:
                console.print("\n[accent]Cancelled.[/accent]")
                raise typer.Exit(1)
            if output.exists():
                console.print(f"[error]{output} already exists.[/error] Try a different name.")
                output = None
                continue
            break
    elif output.exists():
        console.print(f"[error]{output} already exists.[/error]")
        raise typer.Exit(1)

    try:
        config = ask_config()
    except KeyboardInterrupt:
        console.print("\n[accent]Cancelled.[/accent]")
        raise typer.Exit(1)

    try:
        llm_config = ask_llm_config()
    except KeyboardInterrupt:
        console.print("\n[accent]Cancelled.[/accent]")
        raise typer.Exit(1)

    if llm_config is None:
        console.print(
            "[accent]Custom models aren't available yet.[/accent] Run "
            "'vibesmith init' again and pick one of the listed models."
        )
        raise typer.Exit(1)

    with console.status("[brand]Creating sandbox...[/brand]"):
        create_sandbox(output, config, llm_config)

    env_var, is_set = llm_env_var_status(llm_config)
    if is_set:
        console.print(f"[accent]{env_var}[/accent] is already set - vibesmith will use it.")
    else:
        console.print(
            f"[error]Note:[/error] set the [accent]{env_var}[/accent] environment "
            f"variable before running the pipeline (never stored in {output})."
        )

    console.print(f"[brand]Done.[/brand] Sandbox created at [accent]{output}[/accent]")


@app.command()
def model(
    sandbox: Path = typer.Argument(Path("."), help="Sandbox to update (defaults to the current directory)."),
) -> None:
    """Switch an existing sandbox's LLM provider/model."""
    if not (sandbox / "llm.json").exists():
        console.print(f"[error]{sandbox} isn't a vibesmith sandbox[/error] (no llm.json found).")
        raise typer.Exit(1)

    try:
        llm_config = ask_llm_config()
    except KeyboardInterrupt:
        console.print("\n[accent]Cancelled.[/accent]")
        raise typer.Exit(1)

    if llm_config is None:
        console.print(
            "[accent]Custom models aren't available yet.[/accent] Run "
            "'vibesmith model' again and pick one of the listed models."
        )
        raise typer.Exit(1)

    with console.status("[brand]Updating sandbox...[/brand]"):
        update_llm_config(sandbox, llm_config)

    env_var, is_set = llm_env_var_status(llm_config)
    if not is_set:
        console.print(
            f"[error]Note:[/error] set the [accent]{env_var}[/accent] environment "
            "variable before running the pipeline."
        )

    console.print(f"[brand]Done.[/brand] {sandbox} now uses [accent]{llm_config.provider}/{llm_config.model}[/accent].")


SHELL_HELP = (
    "/about            - what vibesmith is\n"
    "/explain          - pick a track and learn how it works\n"
    "/init [path]      - scaffold a new sandbox (asks for a name if omitted)\n"
    "/model [path]     - switch an existing sandbox's LLM (defaults to .)\n"
    "/help             - this message\n"
    "/exit             - quit"
)


def shell() -> None:
    """Interactive prompt: type /commands instead of running `vibesmith <cmd>`
    from a fresh shell each time. Every /command here also works as a plain
    `vibesmith <cmd>` from a normal terminal - this is an additional entry
    point, not a replacement."""
    console.print(BANNER, style="brand", highlight=False)
    console.print("Type /help for commands, /exit to quit.\n", style="dim")

    while True:
        try:
            line = input("vibesmith> ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print()
            break

        if not line:
            continue
        if not line.startswith("/"):
            console.print("[accent]Commands start with /[/accent] - try /help")
            continue

        name, *args = line[1:].split()

        try:
            if name in ("exit", "quit"):
                break
            elif name == "help":
                console.print(SHELL_HELP)
            elif name == "about":
                about()
            elif name == "explain":
                explain()
            elif name == "init":
                init(Path(args[0]) if args else None)
            elif name == "model":
                model(Path(args[0]) if args else Path("."))
            else:
                console.print(f"[error]Unknown command:[/error] /{name} - try /help")
        except typer.Exit:
            pass  # the command already printed its own error/status


if __name__ == "__main__":
    app()
