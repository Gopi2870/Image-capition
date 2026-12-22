"""Integration tests for SQLAlchemy models and history service."""

from datetime import datetime, timedelta, timezone
from app.extensions import db
from app.models.collection import Collection
from app.models.image import ImageMetadata
from app.services.history_service import (
    cleanup_old_history,
    filter_history,
    get_recent_history,
    save_caption_history,
    search_history,
    toggle_favorite,
)


def test_caption_history_crud_and_search(app):
    with app.app_context():
        db.create_all()
        e1 = save_caption_history("dog.png", "a cute dog on grass", "#dog #grass", "Animals")
        e2 = save_caption_history("cat.png", "a sleeping cat", "#cat", "Animals")

        assert len(get_recent_history()) == 2
        assert len(search_history("dog")) == 1
        assert search_history("dog")[0].id == e1.id

        toggle_favorite(e2.id)
        favs = filter_history(favorites_only=True)
        assert len(favs) == 1
        assert favs[0].id == e2.id


def test_cleanup_old_history_preserves_favorites(app):
    with app.app_context():
        db.create_all()
        old = save_caption_history("old.png", "old caption", "#old")
        fav = save_caption_history("fav.png", "fav caption", "#fav")
        toggle_favorite(fav.id)

        past = datetime.now(timezone.utc) - timedelta(days=45)
        old.created_at = past
        fav.created_at = past
        db.session.commit()

        deleted = cleanup_old_history(days=30)
        assert deleted == 1
        remaining = get_recent_history()
        assert len(remaining) == 1
        assert remaining[0].id == fav.id


def test_image_metadata_and_collection_models(app):
    with app.app_context():
        db.create_all()
        meta = ImageMetadata(
            filename="photo.png", width=800, height=600, image_format="PNG", file_size_bytes=12345
        )
        col = Collection(name="Travel", description="Vacation photos")
        db.session.add_all([meta, col])
        db.session.commit()

        assert meta.to_dict()["width"] == 800
        assert col.to_dict()["name"] == "Travel"
