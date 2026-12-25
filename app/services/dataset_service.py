"""Dataset management service for image labeling, annotation, and export."""

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class DatasetItem:
    """Single labeled image item within a dataset."""

    item_id: str
    image_path: str
    labels: List[str] = field(default_factory=list)
    annotations: Dict[str, Any] = field(default_factory=dict)
    review_status: str = "pending"


@dataclass
class Dataset:
    """Represents a curated image dataset."""

    dataset_id: str
    name: str
    description: str = ""
    items: List[DatasetItem] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class DatasetService:
    """Manages dataset creation, labeling, review workflows, search, and export."""

    def __init__(self) -> None:
        self._datasets: Dict[str, Dataset] = {}

    def create_dataset(self, name: str, description: str = "") -> Dataset:
        """Create a new dataset."""
        ds_id = str(uuid.uuid4())
        ds = Dataset(dataset_id=ds_id, name=name.strip(), description=description.strip())
        self._datasets[ds_id] = ds
        return ds

    def get_dataset(self, dataset_id: str) -> Dataset:
        """Retrieve a dataset by ID."""
        if dataset_id not in self._datasets:
            raise KeyError(f"Dataset '{dataset_id}' not found.")
        return self._datasets[dataset_id]

    def add_item(
        self,
        dataset_id: str,
        image_path: str,
        labels: Optional[List[str]] = None,
        annotations: Optional[Dict[str, Any]] = None,
    ) -> DatasetItem:
        """Add an image item with labels and annotations to a dataset."""
        ds = self.get_dataset(dataset_id)
        item = DatasetItem(
            item_id=str(uuid.uuid4()),
            image_path=image_path,
            labels=list(labels or []),
            annotations=dict(annotations or {}),
        )
        ds.items.append(item)
        return item

    def review_item(self, dataset_id: str, item_id: str, status: str) -> DatasetItem:
        """Update annotation review status (pending, approved, rejected)."""
        if status not in ("pending", "approved", "rejected"):
            raise ValueError(f"Invalid review status: {status}")
        ds = self.get_dataset(dataset_id)
        for item in ds.items:
            if item.item_id == item_id:
                item.review_status = status
                return item
        raise KeyError(f"Dataset item '{item_id}' not found.")

    def search_items(self, dataset_id: str, label_query: str) -> List[DatasetItem]:
        """Search dataset items by label substring."""
        ds = self.get_dataset(dataset_id)
        q = label_query.strip().lower()
        return [
            item for item in ds.items if any(q in lbl.lower() for lbl in item.labels)
        ]

    def get_statistics(self, dataset_id: str) -> Dict[str, Any]:
        """Return summary statistics for a dataset."""
        ds = self.get_dataset(dataset_id)
        approved = sum(1 for i in ds.items if i.review_status == "approved")
        pending = sum(1 for i in ds.items if i.review_status == "pending")
        rejected = sum(1 for i in ds.items if i.review_status == "rejected")
        return {
            "dataset_id": ds.dataset_id,
            "name": ds.name,
            "total_items": len(ds.items),
            "approved": approved,
            "pending": pending,
            "rejected": rejected,
        }

    def export_json(self, dataset_id: str) -> str:
        """Export dataset metadata and items as JSON."""
        ds = self.get_dataset(dataset_id)
        payload = {
            "dataset_id": ds.dataset_id,
            "name": ds.name,
            "description": ds.description,
            "items": [
                {
                    "item_id": i.item_id,
                    "image_path": i.image_path,
                    "labels": i.labels,
                    "annotations": i.annotations,
                    "review_status": i.review_status,
                }
                for i in ds.items
            ],
        }
        return json.dumps(payload, indent=2)
