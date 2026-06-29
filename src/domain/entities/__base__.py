from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True, kw_only=True)
class BaseEntity:
    id: UUID
    created_at: datetime
    updated_at: datetime
    is_active: bool = True
