from unittest.mock import patch

from typer.testing import CliRunner

from vibesmith import __version__
from vibesmith.cli import app
from vibesmith.config import ScriptConfig
from vibesmith.llm_config import LLMConfig

runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_about():
    result = runner.invoke(app, ["about"])
    assert result.exit_code == 0
    assert "vibesmith" in result.stdout


def test_no_args_enters_shell():
    result = runner.invoke(app, [])
    assert result.exit_code == 0
    assert "Type /help for commands" in result.stdout


def test_shell_dispatches_slash_about():
    result = runner.invoke(app, [], input="/about\n/exit\n")
    assert result.exit_code == 0
    assert "Turns a messy Python script" in result.stdout


def test_shell_unknown_command():
    result = runner.invoke(app, [], input="/nope\n/exit\n")
    assert result.exit_code == 0
    assert "Unknown command" in result.stdout


def test_shell_non_slash_input_is_rejected():
    result = runner.invoke(app, [], input="about\n/exit\n")
    assert result.exit_code == 0
    assert "Commands start with /" in result.stdout


def test_init_retries_name_on_collision(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "sandbox" / "taken").mkdir(parents=True)

    with patch("vibesmith.cli.ask_track", return_value="scripts"), \
         patch("vibesmith.cli.ask_sandbox_name", side_effect=["taken", "free"]), \
         patch("vibesmith.cli.ask_config", return_value=ScriptConfig(generate_tests=False, logging="stdlib")), \
         patch("vibesmith.cli.ask_llm_config", return_value=LLMConfig()):
        result = runner.invoke(app, ["init"])

    assert result.exit_code == 0
    assert "already exists" in result.stdout
    assert (tmp_path / "sandbox" / "free" / "llm.json").exists()


def test_init_explicit_path_collision_still_errors(tmp_path):
    existing = tmp_path / "already-here"
    existing.mkdir()

    with patch("vibesmith.cli.ask_track", return_value="scripts"):
        result = runner.invoke(app, ["init", str(existing)])

    assert result.exit_code == 1
    assert "already exists" in result.stdout
