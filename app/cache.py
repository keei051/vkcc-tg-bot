import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .db import AsyncSessionLocal
from .models import Link, ClickCache
from .vk import vk_stats

async def refresh_cache():
    while True:
        try:
            async with AsyncSessionLocal() as s:
                q = await s.execute(select(Link).where(Link.is_active == True).limit(200))
                links = list(q.scalars())
                for lk in links:
                    resp = await vk_stats(lk.vk_key, interval="day", count=7, extended=True)
                    total = 0
                    for b in resp.get("stats", []):
                        total += b.get("views", 0)
                    cc = ClickCache(link_id=lk.id, bucket="day", date=None, clicks=total)
                    s.add(cc)
                await s.commit()
        except Exception:
            pass
        await asyncio.sleep(300)
