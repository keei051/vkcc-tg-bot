import time, secrets
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .settings import settings
from .db import get_session
from .models import User, WebToken

JWT_ALG = "HS256"
JWT_TTL = 60 * 60 * 24
security = HTTPBearer(auto_error=False)

async def create_web_token(session: AsyncSession, user_id: int) -> str:
    code = secrets.token_urlsafe(24)
    tok = WebToken(user_id=user_id, code=code)
    session.add(tok)
    await session.commit()
    return code

async def exchange_code_for_jwt(session: AsyncSession, code: str) -> str:
    q = await session.execute(select(WebToken).where(WebToken.code == code, WebToken.is_used == False))
    rec = q.scalar_one_or_none()
    if not rec:
        raise HTTPException(400, "invalid code")
    rec.is_used = True
    await session.commit()
    payload = {"sub": rec.user_id, "iat": int(time.time()), "exp": int(time.time()) + JWT_TTL}
    return jwt.encode(payload, settings.TG_TOKEN + settings.VK_TOKEN, algorithm=JWT_ALG)

async def current_user(creds: HTTPAuthorizationCredentials = Depends(security), session: AsyncSession = Depends(get_session)) -> User:
    if not creds:
        raise HTTPException(401, "no auth")
    try:
        data = jwt.decode(creds.credentials, settings.TG_TOKEN + settings.VK_TOKEN, algorithms=[JWT_ALG])
        uid = data.get("sub")
    except Exception:
        raise HTTPException(401, "bad token")
    q = await session.execute(select(User).where(User.id == uid))
    user = q.scalar_one_or_none()
    if not user:
        raise HTTPException(401, "user not found")
    return user

def require_role(*roles: str):
    async def dep(user: User = Depends(current_user)):
        if user.role not in roles:
            raise HTTPException(403, "forbidden")
        return user
    return dep
