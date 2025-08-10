from pydantic import BaseModel, HttpUrl
from typing import Optional, List

class LinkCreate(BaseModel):
    url: HttpUrl
    tag: Optional[str] = None
    alias: Optional[str] = None

class LinkOut(BaseModel):
    id: int
    source_url: str
    tag: str | None
    vk_short: str
    vk_key: str
    is_active: bool
    class Config:
        from_attributes = True

class BulkCreate(BaseModel):
    items: List[LinkCreate]

class StatsOut(BaseModel):
    total: int
    buckets: list[dict]
