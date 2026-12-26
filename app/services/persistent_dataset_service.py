"""Persistent Dataset Management service backed by SQLAlchemy."""

import json
import random
from typing import Any, Dict, List, Optional

from app.extensions import db
from app.models.dataset import DatasetItemModel, DatasetModel


class PersistentDatasetService:
    """Full-featured dataset CRUD, splitting, COCO/YOLO export, and quality reporting."""

    def create_dataset(self, name: str, description: str = "") -> DatasetModel:
        """Create and persist a new dataset."""
        cleaned = name.strip()
        if not cleaned:
            raise ValueError("Dataset name cannot be empty.")
        if DatasetModel.query.filter_by(name=cleaned).first():
            raise ValueError(f"Dataset '{cleaned}' already exists.")
        ds = DatasetModel(name=cleaned, description=description.strip())
        db.session.add(ds)
        db.session.commit()
        return ds

    def list_datasets(self) -> List[Dict[str, Any]]:
        """List all datasets with item counts."""
        return [
            {
                "id": ds.id,
                "name": ds.name,
                "description": ds.description,
                "item_count": len(ds.items),
                "created_at": ds.created_at.isoformat(),
            }
            for ds in DatasetModel.query.order_by(DatasetModel.id.desc()).all()
        ]

    def add_item(
        self,
        dataset_id: int,
        image_path: str,
        labels: Optional[List[str]] = None,
        annotations: Optional[Dict[str, Any]] = None,
        review_status: str = "pending",
    ) -> DatasetItemModel:
        """Add an image item to a dataset."""
        ds = db.session.get(DatasetModel, dataset_id)
        if not ds:
            raise KeyError(f"Dataset {dataset_id} not found.")
        item = DatasetItemModel(
            dataset_id=dataset_id,
            image_path=image_path.strip(),
            labels_json=json.dumps(labels or []),
            annotations_json=json.dumps(annotations or {}),
            review_status=review_status,
        )
        db.session.add(item)
        db.session.commit()
        return item

    def query_items(
        self,
        dataset_id: int,
        label: Optional[str] = None,
        review_status: Optional[str] = None,
        page: int = 1,
        per_page: int = 20,
    ) -> Dict[str, Any]:
        """Search, filter, and paginate items in a dataset."""
        ds = db.session.get(DatasetModel, dataset_id)
        if not ds:
            raise KeyError(f"Dataset {dataset_id} not found.")
        items = ds.items
        if review_status:
            items = [i for i in items if i.review_status == review_status]
        if label:
            q = label.strip().lower()
            items = [i for i in items if q in i.labels_json.lower()]

        total = len(items)
        start = max(0, (page - 1) * per_page)
        sliced = items[start : start + per_page]
        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "items": [
                {
                    "id": i.id,
                    "image_path": i.image_path,
                    "labels": json.loads(i.labels_json),
                    "annotations": json.loads(i.annotations_json),
                    "review_status": i.review_status,
                }
                for i in sliced
            ],
        }

    def split_dataset(
        self,
        dataset_id: int,
        train_ratio: float = 0.7,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        seed: int = 42,
    ) -> Dict[str, List[int]]:
        """Split dataset item IDs into train, validation, and test partitions."""
        if abs((train_ratio + val_ratio + test_ratio) - 1.0) > 0.01:
            raise ValueError("Split ratios must sum to 1.0.")
        ds = db.session.get(DatasetModel, dataset_id)
        if not ds:
            raise KeyError(f"Dataset {dataset_id} not found.")
        ids = [i.id for i in ds.items]
        rng = random.Random(seed)
        rng.shuffle(ids)
        n = len(ids)
        train_end = int(n * train_ratio)
        val_end = train_end + int(n * val_ratio)
        return {
            "train": ids[:train_end],
            "val": ids[train_end:val_end],
            "test": ids[val_end:],
        }

    def export_coco(self, dataset_id: int) -> Dict[str, Any]:
        """Export dataset in COCO JSON format."""
        ds = db.session.get(DatasetModel, dataset_id)
        if not ds:
            raise KeyError(f"Dataset {dataset_id} not found.")
        categories: Dict[str, int] = {}
        images = []
        annotations = []
        ann_id = 1
        for item in ds.items:
            images.append({"id": item.id, "file_name": item.image_path})
            for lbl in json.loads(item.labels_json):
                if lbl not in categories:
                    categories[lbl] = len(categories) + 1
                annotations.append({
                    "id": ann_id,
                    "image_id": item.id,
                    "category_id": categories[lbl],
                })
                ann_id += 1
        return {
            "info": {"description": ds.name},
            "images": images,
            "annotations": annotations,
            "categories": [{"id": cid, "name": name} for name, cid in categories.items()],
        }

    def duplicate_dataset(self, dataset_id: int, new_name: str) -> DatasetModel:
        """Duplicate a dataset and all its items."""
        src = db.session.get(DatasetModel, dataset_id)
        if not src:
            raise KeyError(f"Dataset {dataset_id} not found.")
        clone = self.create_dataset(new_name, src.description)
        for item in src.items:
            db.session.add(
                DatasetItemModel(
                    dataset_id=clone.id,
                    image_path=item.image_path,
                    labels_json=item.labels_json,
                    annotations_json=item.annotations_json,
                    review_status=item.review_status,
                )
            )
        db.session.commit()
        return clone

    def delete_dataset(self, dataset_id: int) -> None:
        """Delete a dataset and its items safely."""
        ds = db.session.get(DatasetModel, dataset_id)
        if not ds:
            raise KeyError(f"Dataset {dataset_id} not found.")
        db.session.delete(ds)
        db.session.commit()
