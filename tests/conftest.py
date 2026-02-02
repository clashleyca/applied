"""Pytest fixtures for applied tests."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest


@pytest.fixture
def temp_data_dir(tmp_path):
    """Provide a temporary data directory and patch modules to use it."""
    data_dir = tmp_path / ".applied"
    files_dir = data_dir / "files"
    db_path = data_dir / "applications.db"
    config_path = data_dir / "config.json"

    with patch.multiple(
        "applied.db",
        DATA_DIR=data_dir,
        DB_PATH=db_path,
    ), patch.multiple(
        "applied.storage",
        DATA_DIR=data_dir,
        FILES_DIR=files_dir,
    ), patch.multiple(
        "applied.config",
        DATA_DIR=data_dir,
        CONFIG_PATH=config_path,
    ):
        yield data_dir


@pytest.fixture
def initialized_db(temp_data_dir):
    """Provide an initialized database."""
    from applied import db

    db.init_db()
    return temp_data_dir


@pytest.fixture
def sample_file(tmp_path):
    """Create a sample file for testing storage."""
    file_path = tmp_path / "resume.pdf"
    file_path.write_bytes(b"Sample resume content for testing")
    return file_path
