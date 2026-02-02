"""Tests for file storage operations."""

import gzip

import pytest

from applied import storage


class TestStoreFile:
    def test_stores_file(self, temp_data_dir, sample_file):
        stored_name = storage.store_file(str(sample_file))

        assert stored_name.endswith(".pdf.gz")
        stored_path = temp_data_dir / "files" / stored_name
        assert stored_path.exists()

    def test_compresses_content(self, temp_data_dir, sample_file):
        stored_name = storage.store_file(str(sample_file))

        stored_path = temp_data_dir / "files" / stored_name
        with gzip.open(stored_path, "rb") as f:
            content = f.read()

        assert content == b"Sample resume content for testing"

    def test_raises_for_missing_file(self, temp_data_dir):
        with pytest.raises(FileNotFoundError):
            storage.store_file("/nonexistent/file.pdf")

    def test_generates_unique_names(self, temp_data_dir, sample_file):
        name1 = storage.store_file(str(sample_file))
        name2 = storage.store_file(str(sample_file))

        assert name1 != name2


class TestRetrieveFile:
    def test_retrieves_content(self, temp_data_dir, sample_file):
        stored_name = storage.store_file(str(sample_file))

        content = storage.retrieve_file(stored_name)

        assert content == b"Sample resume content for testing"

    def test_writes_to_dest_path(self, temp_data_dir, sample_file, tmp_path):
        stored_name = storage.store_file(str(sample_file))
        dest = tmp_path / "output.pdf"

        storage.retrieve_file(stored_name, str(dest))

        assert dest.read_bytes() == b"Sample resume content for testing"

    def test_raises_for_missing(self, temp_data_dir):
        with pytest.raises(FileNotFoundError):
            storage.retrieve_file("nonexistent.pdf.gz")


class TestDeleteFile:
    def test_deletes_file(self, temp_data_dir, sample_file):
        stored_name = storage.store_file(str(sample_file))

        result = storage.delete_file(stored_name)

        assert result is True
        stored_path = temp_data_dir / "files" / stored_name
        assert not stored_path.exists()

    def test_returns_false_for_missing(self, temp_data_dir):
        result = storage.delete_file("nonexistent.pdf.gz")

        assert result is False


class TestGetFilePath:
    def test_returns_full_path(self, temp_data_dir):
        path = storage.get_file_path("test.pdf.gz")

        assert path == temp_data_dir / "files" / "test.pdf.gz"
