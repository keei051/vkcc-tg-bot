from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_session
from ..models import User
from ..auth import create_web_token, exchange_code_for_jwt

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/code")
async def issue_code(tg_id: int, session: AsyncSession = Depends(get_session)):
    q = await session.execute(select(User).where(User.tg_id == tg_id))
    user = q.scalar_one_or_none()
    if not user:
        user = User(tg_id=tg_id, role="owner")
        session.add(user)
        await session.commit()
        await session.refresh(user)
    code = await create_web_token(session, user.id)
    return {"code": code}

@router.post("/token")
async def token(code: str, session: AsyncSession = Depends(get_session)):
    jwt_str = await exchange_code_for_jwt(session, code)
    return {"access_token": jwt_str, "token_type": "bearer"}
