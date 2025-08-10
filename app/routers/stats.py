from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import io, csv
from ..db import get_session
from ..models import Link, User
from ..vk import vk_stats
from ..schemas import StatsOut
from ..auth import current_user, require_role

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("/{link_id}", response_model=StatsOut)
async def link_stats(link_id: int, interval: str = "day", count: int = 7, session: AsyncSession = Depends(get_session), user: User = Depends(current_user)):
    q = await session.execute(select(Link).where(Link.id == link_id, Link.owner_id == user.id))
    link = q.scalar_one()
    resp = await vk_stats(link.vk_key, interval=interval, count=count, extended=True)
    buckets = resp.get("stats", [])
    total = sum([b.get("views", 0) for b in buckets])
    return StatsOut(total=total, buckets=buckets)

@router.get("/export/csv", dependencies=[Depends(require_role("owner","manager"))])
async def export_csv(session: AsyncSession = Depends(get_session), user: User = Depends(current_user)):
    q = await session.execute(select(Link).where(Link.owner_id == user.id).order_by(Link.id.desc()))
    rows = list(q.scalars())
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "source_url", "tag", "vk_short", "vk_key", "created_at"])
    for r in rows:
        w.writerow([r.id, r.source_url, r.tag, r.vk_short, r.vk_key, r.created_at])
    return Response(content=buf.getvalue(), media_type="text/csv")
