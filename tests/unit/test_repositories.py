"""Unit tests for the repository layer."""

import pytest

from app.extensions import db
from app.repositories import (
    CaptionRepository,
    CollectionRepository,
    ImageRepository,
    UserRepository,
)


@pytest.fixture(autouse=True)
def _setup_db(app):
    """Ensure tables exist for repository tests."""
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def test_user_repository_crud(app):
    """UserRepository should create, fetch, update, and delete users."""
    with app.app_context():
        repo = UserRepository()
        user = repo.create(
            username="repo_tester",
            email="repo_tester@example.com",
            password_hash="hashed_pw",
        )
        assert user.id is not None
        assert repo.get_by_username("repo_tester") is not None
        assert repo.get_by_email("repo_tester@example.com") is not None

        updated = repo.update(user, username="repo_tester_v2")
        assert updated.username == "repo_tester_v2"

        repo.delete(updated)
        assert repo.get_by_id(user.id) is None


def test_image_and_caption_repositories(app):
    """ImageRepository and CaptionRepository should persist and query records."""
    with app.app_context():
        img_repo = ImageRepository()
        cap_repo = CaptionRepository()

        img = img_repo.create(
            filename="sample.jpg",
            width=800,
            height=600,
            image_format="JPEG",
            file_size_bytes=102400,
        )
        assert img_repo.get_by_filename("sample.jpg") is not None

        cap = cap_repo.create(
            image_filename=img.filename,
            caption="A sunny beach",
            is_favorite=True,
        )
        assert len(cap_repo.get_favorites()) >= 1
        assert len(cap_repo.search_by_text("sunny")) >= 1

        cap_repo.delete(cap)
        img_repo.delete(img)


def test_collection_repository(app):
    """CollectionRepository should create and query collections by name."""
    with app.app_context():
        col_repo = CollectionRepository()
        col = col_repo.create(name="Nature Shots", description="Outdoor photos")
        assert col_repo.get_by_name("Nature Shots") is not None
        assert col_repo.count() >= 1
        col_repo.delete(col)
