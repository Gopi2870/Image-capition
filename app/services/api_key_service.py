"""Service for API key lifecycle and webhook subscriptions."""

import hashlib
import secrets
from typing import Dict, List, Optional, Tuple

from app.extensions import db
from app.models.api_key import ApiKeyModel, WebhookModel


class ApiKeyService:
    """Manages API key generation, verification, revocation, and webhooks."""

    @staticmethod
    def _hash_key(raw_key: str) -> str:
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    def create_key(self, name: str) -> Tuple[ApiKeyModel, str]:
        """Generate a new API key, returning (model, raw_key)."""
        raw_key = f"aiip_{secrets.token_urlsafe(24)}"
        record = ApiKeyModel(
            name=name.strip(),
            key_prefix=raw_key[:10],
            key_hash=self._hash_key(raw_key),
        )
        db.session.add(record)
        db.session.commit()
        return record, raw_key

    def verify_key(self, raw_key: str) -> Optional[ApiKeyModel]:
        """Verify an API key and increment its usage counter if active."""
        key_hash = self._hash_key(raw_key)
        record = ApiKeyModel.query.filter_by(key_hash=key_hash, is_active=True).first()
        if record:
            record.usage_count += 1
            db.session.commit()
        return record

    def revoke_key(self, key_id: int) -> ApiKeyModel:
        """Revoke an API key by ID."""
        record = db.session.get(ApiKeyModel, key_id)
        if not record:
            raise KeyError(f"API key {key_id} not found.")
        record.is_active = False
        db.session.commit()
        return record

    def register_webhook(self, url: str, event_type: str) -> WebhookModel:
        """Register a webhook subscription."""
        if not url.startswith(("http://", "https://")):
            raise ValueError("Webhook URL must start with http:// or https://")
        hook = WebhookModel(url=url.strip(), event_type=event_type.strip())
        db.session.add(hook)
        db.session.commit()
        return hook

    def list_webhooks(self, event_type: Optional[str] = None) -> List[Dict[str, object]]:
        """List active webhooks, optionally filtered by event_type."""
        q = WebhookModel.query.filter_by(is_active=True)
        if event_type:
            q = q.filter_by(event_type=event_type)
        return [
            {"id": w.id, "url": w.url, "event_type": w.event_type}
            for w in q.all()
        ]
