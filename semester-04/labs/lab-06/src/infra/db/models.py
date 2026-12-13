from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True, frozen=True)
class User:
    id: int
    username: str
    password_hash: bytes
    created_at: datetime


@dataclass(slots=True, frozen=True)
class FileMeta:
    id: int
    owner_id: int
    original_name: str
    stored_name: str
    content_type: str
    size: int
    uploaded_at: datetime
