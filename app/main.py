from fastapi import FastAPI, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .routers import links, stats, auth as auth_router, utm
from .db import get_session
from .models import Link
from .auth import current_user
from .cache import refresh_cache

app = FastAPI(title="VK.cc Shortener API")
app.include_router(auth_router.router)
app.include_router(links.router)
app.include_router(stats.router)
app.include_router(utm.router)

templates = Jinja2Templates(directory="templates")

@app.get("/")
async def index(request: Request, session: AsyncSession = Depends(get_session), user=Depends(current_user)):
    q = await session.execute(select(Link).where(Link.owner_id == user.id).order_by(Link.id.desc()).limit(100))
    items = list(q.scalars())
    return templates.TemplateResponse("index.html", {"request": request, "items": items, "user": user})

@app.on_event("startup")
async def startup():
    import asyncio
    asyncio.create_task(refresh_cache())
