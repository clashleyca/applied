"""Tests for configuration management."""

import json

import pytest

from applied import config


class TestConfig:
    def test_get_returns_default_when_missing(self, temp_data_dir):
        result = config.get("nonexistent", default="fallback")

        assert result == "fallback"

    def test_get_returns_none_default(self, temp_data_dir):
        result = config.get("nonexistent")

        assert result is None

    def test_set_and_get(self, temp_data_dir):
        config.set("quotes", False)

        assert config.get("quotes") is False

    def test_set_creates_config_file(self, temp_data_dir):
        config.set("key", "value")

        config_path = temp_data_dir / "config.json"
        assert config_path.exists()

    def test_persists_across_calls(self, temp_data_dir):
        config.set("key1", "value1")
        config.set("key2", "value2")

        assert config.get("key1") == "value1"
        assert config.get("key2") == "value2"

    def test_handles_various_types(self, temp_data_dir):
        config.set("string", "hello")
        config.set("number", 42)
        config.set("boolean", True)
        config.set("list", [1, 2, 3])

        assert config.get("string") == "hello"
        assert config.get("number") == 42
        assert config.get("boolean") is True
        assert config.get("list") == [1, 2, 3]
