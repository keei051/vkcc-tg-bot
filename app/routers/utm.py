from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_session
from ..models import UTMPreset, User
from ..auth import current_user

router = APIRouter(prefix="/utm", tags=["utm"])

@router.post("/set")
async def set_preset(tag: str, utm_source: str | None = None, utm_medium: str | None = None,
                     utm_campaign: str | None = None, utm_content: str | None = None,
                     utm_term: str | None = None,
                     session: AsyncSession = Depends(get_session), user: User = Depends(current_user)):
    q = await session.execute(select(UTMPreset).where(UTMPreset.owner_id == user.id, UTMPreset.tag == tag))
    p = q.scalar_one_or_none()
    if not p:
        p = UTMPreset(owner_id=user.id, tag=tag)
        session.add(p)
    p.utm_source = utm_source
    p.utm_medium = utm_medium
    p.utm_campaign = utm_campaign
    p.utm_content = utm_content
    p.utm_term = utm_term
    await session.commit()
    return {"ok": True}
