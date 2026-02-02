"""Tests for database operations."""

import pytest

from applied import db


class TestInitDb:
    def test_creates_database(self, temp_data_dir):
        db.init_db()

        assert (temp_data_dir / "applications.db").exists()

    def test_idempotent(self, temp_data_dir):
        db.init_db()
        db.init_db()  # Should not raise

        assert (temp_data_dir / "applications.db").exists()


class TestAddApplication:
    def test_adds_application(self, initialized_db):
        app_id = db.add_application(
            url="https://example.com/job",
            employer="Acme Inc",
            title="Software Engineer",
        )

        assert app_id == 1

    def test_returns_incrementing_ids(self, initialized_db):
        id1 = db.add_application(url="https://example.com/job1")
        id2 = db.add_application(url="https://example.com/job2")

        assert id2 == id1 + 1

    def test_stores_all_fields(self, initialized_db):
        app_id = db.add_application(
            url="https://example.com/job",
            employer="Acme Inc",
            title="Software Engineer",
            summary="A great job",
            raw_content="Full job posting...",
            resume_path="abc123.pdf.gz",
            resume_name="my_resume.pdf",
            cover_letter_path="def456.pdf.gz",
            cover_letter_name="cover.pdf",
        )

        app = db.get_application(app_id)
        assert app["url"] == "https://example.com/job"
        assert app["employer"] == "Acme Inc"
        assert app["title"] == "Software Engineer"
        assert app["summary"] == "A great job"
        assert app["raw_content"] == "Full job posting..."
        assert app["resume_path"] == "abc123.pdf.gz"
        assert app["resume_name"] == "my_resume.pdf"
        assert app["cover_letter_path"] == "def456.pdf.gz"
        assert app["cover_letter_name"] == "cover.pdf"
        assert app["status"] == "applied"


class TestGetApplication:
    def test_returns_application(self, initialized_db):
        app_id = db.add_application(url="https://example.com/job", employer="Acme")

        app = db.get_application(app_id)

        assert app is not None
        assert app["employer"] == "Acme"

    def test_returns_none_for_missing(self, initialized_db):
        app = db.get_application(999)

        assert app is None


class TestGetAllApplications:
    def test_returns_empty_list_when_none(self, initialized_db):
        apps = db.get_all_applications()

        assert apps == []

    def test_returns_all_applications(self, initialized_db):
        db.add_application(url="https://example.com/job1", employer="Acme")
        db.add_application(url="https://example.com/job2", employer="Beta")

        apps = db.get_all_applications()

        assert len(apps) == 2

    def test_orders_by_date_descending(self, initialized_db):
        # Add first, then update second with explicit earlier date
        id1 = db.add_application(url="https://example.com/job1", employer="First")
        id2 = db.add_application(url="https://example.com/job2", employer="Second")

        # Set first app to an earlier date
        db.update_application(id1, applied_date="2020-01-01 00:00:00")

        apps = db.get_all_applications()

        # Most recent first (Second was not modified, First was set to 2020)
        assert apps[0]["employer"] == "Second"
        assert apps[1]["employer"] == "First"


class TestUpdateStatus:
    def test_updates_status(self, initialized_db):
        app_id = db.add_application(url="https://example.com/job")

        result = db.update_status(app_id, "interviewing")

        assert result is True
        app = db.get_application(app_id)
        assert app["status"] == "interviewing"

    def test_returns_false_for_missing(self, initialized_db):
        result = db.update_status(999, "interviewing")

        assert result is False


class TestUpdateApplication:
    def test_updates_employer(self, initialized_db):
        app_id = db.add_application(url="https://example.com/job", employer="Old")

        db.update_application(app_id, employer="New")

        app = db.get_application(app_id)
        assert app["employer"] == "New"

    def test_updates_multiple_fields(self, initialized_db):
        app_id = db.add_application(url="https://example.com/job")

        db.update_application(
            app_id,
            employer="Acme",
            title="Engineer",
            resume_path="resume.gz",
            resume_name="resume.pdf",
        )

        app = db.get_application(app_id)
        assert app["employer"] == "Acme"
        assert app["title"] == "Engineer"
        assert app["resume_path"] == "resume.gz"
        assert app["resume_name"] == "resume.pdf"

    def test_returns_old_row(self, initialized_db):
        app_id = db.add_application(url="https://example.com/job", employer="Old")

        old_row = db.update_application(app_id, employer="New")

        assert old_row["employer"] == "Old"

    def test_returns_none_for_missing(self, initialized_db):
        result = db.update_application(999, employer="New")

        assert result is None


class TestDeleteApplication:
    def test_deletes_application(self, initialized_db):
        app_id = db.add_application(url="https://example.com/job")

        db.delete_application(app_id)

        assert db.get_application(app_id) is None

    def test_returns_deleted_row(self, initialized_db):
        app_id = db.add_application(url="https://example.com/job", employer="Acme")

        row = db.delete_application(app_id)

        assert row["employer"] == "Acme"

    def test_returns_none_for_missing(self, initialized_db):
        result = db.delete_application(999)

        assert result is None
