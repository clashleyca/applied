"""Tests for CLI commands."""

from unittest.mock import patch

import pytest
from click.testing import CliRunner

from applied.cli import main


@pytest.fixture
def runner():
    return CliRunner()


@pytest.fixture
def cli_env(temp_data_dir):
    """Set up CLI environment with mocked data directory."""
    # Disable quotes during tests
    with patch("applied.cli.config.get", return_value=False):
        yield temp_data_dir


class TestMainGroup:
    def test_help(self, runner):
        result = runner.invoke(main, ["--help"])

        assert result.exit_code == 0
        assert "Track your job applications" in result.output


class TestAddCommand:
    def test_add_with_employer(self, runner, cli_env):
        result = runner.invoke(main, ["add", "--employer", "Acme Inc"])

        assert result.exit_code == 0
        assert "Added application #1" in result.output
        assert "Employer: Acme Inc" in result.output

    def test_add_requires_url_or_employer(self, runner, cli_env):
        result = runner.invoke(main, ["add"])

        assert result.exit_code == 1
        assert "Provide a URL or at least --employer" in result.output

    def test_add_with_title(self, runner, cli_env):
        result = runner.invoke(
            main, ["add", "--employer", "Acme", "--title", "Engineer"]
        )

        assert result.exit_code == 0
        assert "Title: Engineer" in result.output


class TestListCommand:
    def test_list_empty(self, runner, cli_env):
        result = runner.invoke(main, ["list"])

        assert result.exit_code == 0
        assert "No applications found" in result.output

    def test_list_shows_applications(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Acme Inc", "--title", "Engineer"])

        result = runner.invoke(main, ["list"])

        assert result.exit_code == 0
        assert "Acme Inc" in result.output
        assert "Engineer" in result.output


class TestShowCommand:
    def test_show_displays_details(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Acme Inc", "--title", "Engineer"])

        result = runner.invoke(main, ["show", "1"])

        assert result.exit_code == 0
        assert "Application #1" in result.output
        assert "Employer: Acme Inc" in result.output
        assert "Title: Engineer" in result.output

    def test_show_not_found(self, runner, cli_env):
        result = runner.invoke(main, ["show", "999"])

        assert result.exit_code == 1
        assert "not found" in result.output


class TestStatusCommand:
    def test_update_status(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Acme"])

        result = runner.invoke(main, ["status", "1", "interviewing"])

        assert result.exit_code == 0
        assert "Updated application #1 to 'interviewing'" in result.output

    def test_status_invalid_value(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Acme"])

        result = runner.invoke(main, ["status", "1", "invalid"])

        assert result.exit_code == 2  # Click validation error

    def test_status_not_found(self, runner, cli_env):
        result = runner.invoke(main, ["status", "999", "applied"])

        assert result.exit_code == 1
        assert "not found" in result.output


class TestUpdateCommand:
    def test_update_employer(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Old Name"])

        result = runner.invoke(main, ["update", "1", "--employer", "New Name"])

        assert result.exit_code == 0
        assert "Updated application #1" in result.output
        assert "Employer: New Name" in result.output

    def test_update_requires_fields(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Acme"])

        result = runner.invoke(main, ["update", "1"])

        assert result.exit_code == 1
        assert "Specify --employer" in result.output

    def test_update_not_found(self, runner, cli_env):
        result = runner.invoke(main, ["update", "999", "--employer", "New"])

        assert result.exit_code == 1
        assert "not found" in result.output


class TestDeleteCommand:
    def test_delete_with_confirm(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Acme"])

        result = runner.invoke(main, ["delete", "1"], input="y\n")

        assert result.exit_code == 0
        assert "Deleted application #1" in result.output

    def test_delete_with_yes_flag(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Acme"])

        result = runner.invoke(main, ["delete", "1", "--yes"])

        assert result.exit_code == 0
        assert "Deleted application #1" in result.output

    def test_delete_cancelled(self, runner, cli_env):
        runner.invoke(main, ["add", "--employer", "Acme"])

        result = runner.invoke(main, ["delete", "1"], input="n\n")

        assert result.exit_code == 0
        assert "Cancelled" in result.output

    def test_delete_not_found(self, runner, cli_env):
        result = runner.invoke(main, ["delete", "999", "--yes"])

        assert result.exit_code == 1
        assert "not found" in result.output


class TestConfigCommand:
    def test_set_config(self, runner, cli_env):
        result = runner.invoke(main, ["config", "quotes", "off"])

        assert result.exit_code == 0
        assert "Set quotes = False" in result.output

    def test_set_config_on(self, runner, cli_env):
        result = runner.invoke(main, ["config", "quotes", "on"])

        assert result.exit_code == 0
        assert "Set quotes = True" in result.output
