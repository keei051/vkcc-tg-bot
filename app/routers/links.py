from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_session
from .. import schemas, crud
from ..vk import vk_short
from ..utils import add_utm
from ..models import UTMPreset, User
from ..auth import current_user

router = APIRouter(prefix="/links", tags=["links"])

@router.post("/bulk", response_model=list[schemas.LinkOut])
async def bulk_create(payload: schemas.BulkCreate, session: AsyncSession = Depends(get_session), user: User = Depends(current_user)):
    out = []
    for item in payload.items:
        utm = None
        if item.tag:
            q = await session.execute(select(UTMPreset).where(UTMPreset.owner_id == user.id, UTMPreset.tag == item.tag))
            p = q.scalar_one_or_none()
            if p:
                utm = {k:v for k,v in dict(
                    utm_source=p.utm_source, utm_medium=p.utm_medium, utm_campaign=p.utm_campaign,
                    utm_content=p.utm_content, utm_term=p.utm_term
                ).items() if v}
        u = add_utm(str(item.url), utm)
        resp = await vk_short(u, private=True)
        link = await crud.create_link(session,
                                      owner_id=user.id,
                                      source_url=u,
                                      tag=item.tag,
                                      alias=item.alias,
                                      vk_key=resp["key"],
                                      vk_short=resp["short_url"]) 
        out.append(link)
    return out

@router.get("/", response_model=list[schemas.LinkOut])
async def list_links(tag: str | None = None, limit: int = 50, offset: int = 0, session: AsyncSession = Depends(get_session), user: User = Depends(current_user)):
    items = await crud.list_links(session, owner_id=user.id, tag=tag, limit=limit, offset=offset)
    return items
