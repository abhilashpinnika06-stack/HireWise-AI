from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any, Optional

from config import Config
from app.database.seed_data import build_seed_data
from app.utils.security import new_id, utc_now_iso

COLLECTIONS = [
    "recruiters",
    "jobs",
    "candidates",
    "screening_results",
    "ai_workflows",
    "interview_questions",
    "recruiter_feedback",
    "audit_logs",
]


class DataRepository:
    """Unified repository supporting Firebase Firestore when configured and a thread-safe local JSON store otherwise."""

    def __init__(self, store_path: Path | None = None) -> None:
        self._lock = threading.RLock()
        self._store_path = store_path or Config.LOCAL_DB_PATH
        self._firestore = None
        self.mode = "local_store"
        self._init_backend()

    def _init_backend(self) -> None:
        Config.ensure_directories()
        creds_path = Config.FIREBASE_CREDENTIALS_PATH
        if creds_path and Path(creds_path).is_file():
            try:
                import firebase_admin
                from firebase_admin import credentials, firestore

                if not firebase_admin._apps:
                    cred = credentials.Certificate(creds_path)
                    options = {"projectId": Config.FIREBASE_PROJECT_ID} if Config.FIREBASE_PROJECT_ID else {}
                    firebase_admin.initialize_app(cred, options)
                self._firestore = firestore.client()
                self.mode = "firestore"
                return
            except Exception as exc:
                print(f"[HireWise DB] Firestore init failed ({exc}). Falling back to local store.")

        self.mode = "local_store"
        if not self._store_path.exists():
            seed = build_seed_data()
            self._write_local(seed)

    def _read_local(self) -> dict[str, list[dict[str, Any]]]:
        if not self._store_path.exists():
            seed = build_seed_data()
            self._write_local(seed)
            return seed
        with self._store_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        for col in COLLECTIONS:
            data.setdefault(col, [])
        return data

    def _write_local(self, data: dict[str, list[dict[str, Any]]]) -> None:
        self._store_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._store_path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
        tmp.replace(self._store_path)

    def list(self, collection: str, filters: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
        if self.mode == "firestore" and self._firestore is not None:
            ref = self._firestore.collection(collection)
            if filters:
                for k, v in filters.items():
                    ref = ref.where(k, "==", v)
            return [{**doc.to_dict(), "id": doc.id} for doc in ref.stream()]

        with self._lock:
            items = list(self._read_local().get(collection, []))
        if filters:
            for k, v in filters.items():
                items = [item for item in items if item.get(k) == v]
        return items

    def get(self, collection: str, doc_id: str) -> Optional[dict[str, Any]]:
        if self.mode == "firestore" and self._firestore is not None:
            doc = self._firestore.collection(collection).document(doc_id).get()
            if not doc.exists:
                return None
            return {**doc.to_dict(), "id": doc.id}

        with self._lock:
            for item in self._read_local().get(collection, []):
                if item.get("id") == doc_id:
                    return dict(item)
        return None

    def find_one(self, collection: str, filters: dict[str, Any]) -> Optional[dict[str, Any]]:
        results = self.list(collection, filters)
        return results[0] if results else None

    def create(self, collection: str, doc: dict[str, Any], doc_id: Optional[str] = None) -> dict[str, Any]:
        item = dict(doc)
        item["id"] = doc_id or item.get("id") or new_id(collection[:3])
        item.setdefault("created_at", utc_now_iso())

        if self.mode == "firestore" and self._firestore is not None:
            self._firestore.collection(collection).document(item["id"]).set(item)
            return item

        with self._lock:
            data = self._read_local()
            data.setdefault(collection, []).insert(0, item)
            self._write_local(data)
        return item

    def update(self, collection: str, doc_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        patch = {**updates, "updated_at": utc_now_iso()}
        if self.mode == "firestore" and self._firestore is not None:
            ref = self._firestore.collection(collection).document(doc_id)
            snap = ref.get()
            if not snap.exists:
                return None
            ref.update(patch)
            return {**snap.to_dict(), **patch, "id": doc_id}

        with self._lock:
            data = self._read_local()
            items = data.setdefault(collection, [])
            for idx, item in enumerate(items):
                if item.get("id") == doc_id:
                    updated = {**item, **patch, "id": doc_id}
                    items[idx] = updated
                    self._write_local(data)
                    return dict(updated)
        return None

    def delete(self, collection: str, doc_id: str) -> bool:
        if self.mode == "firestore" and self._firestore is not None:
            ref = self._firestore.collection(collection).document(doc_id)
            if not ref.get().exists:
                return False
            ref.delete()
            return True

        with self._lock:
            data = self._read_local()
            items = data.setdefault(collection, [])
            new_items = [item for item in items if item.get("id") != doc_id]
            if len(new_items) == len(items):
                return False
            data[collection] = new_items
            self._write_local(data)
            return True

    def log_audit(
        self,
        actor: str,
        actor_id: str,
        action: str,
        entity_type: str,
        entity_id: str,
        details: str,
    ) -> dict[str, Any]:
        entry = {
            "actor": actor,
            "actor_id": actor_id,
            "action": action,
            "entity_type": entity_type,
            "entity_id": entity_id,
            "details": details,
            "timestamp": utc_now_iso(),
        }
        return self.create("audit_logs", entry)


repo = DataRepository()
