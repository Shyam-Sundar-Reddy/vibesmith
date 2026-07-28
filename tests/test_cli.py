from typer.testing import CliRunner

from vibesmith import __version__
from vibesmith.cli import app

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
