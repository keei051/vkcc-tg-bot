from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import User, Link

async def get_or_create_user(session: AsyncSession, tg_id: int) -> User:
    q = await session.execute(select(User).where(User.tg_id == tg_id))
    user = q.scalar_one_or_none()
    if user:
        return user
    user = User(tg_id=tg_id)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

async def create_link(session: AsyncSession, *, owner_id: int, source_url: str, tag: str | None, vk_key: str, vk_short: str, alias: str | None):
    link = Link(owner_id=owner_id, source_url=source_url, tag=tag, vk_key=vk_key, vk_short=vk_short, alias=alias)
    session.add(link)
    await session.commit()
    await session.refresh(link)
    return link

async def list_links(session: AsyncSession, owner_id: int, tag: str | None = None, limit: int = 50, offset: int = 0):
    stmt = select(Link).where(Link.owner_id == owner_id)
    if tag:
        stmt = stmt.where(Link.tag == tag)
    stmt = stmt.order_by(Link.id.desc()).limit(limit).offset(offset)
    res = await session.execute(stmt)
    return list(res.scalars())
