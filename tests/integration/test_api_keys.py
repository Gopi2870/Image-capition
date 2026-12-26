"""Integration tests for ApiKeyService and WebhookModel."""

import pytest

from app.extensions import db
from app.services.api_key_service import ApiKeyService


@pytest.fixture(autouse=True)
def _setup_db(app):
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def test_api_key_lifecycle_and_webhooks(app):
    """ApiKeyService should create, verify, track usage, revoke keys, and manage webhooks."""
    with app.app_context():
        svc = ApiKeyService()
        record, raw_key = svc.create_key("CI Pipeline")
        assert raw_key.startswith("aiip_")

        verified = svc.verify_key(raw_key)
        assert verified is not None
        assert verified.usage_count == 1

        svc.revoke_key(record.id)
        assert svc.verify_key(raw_key) is None

        hook = svc.register_webhook("https://example.com/hook", "batch.completed")
        assert hook.id is not None
        assert len(svc.list_webhooks("batch.completed")) == 1
