import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from .settings import settings
from .vk import vk_short, vk_stats
from .utils import add_utm
from .db import AsyncSessionLocal
from .auth import create_web_token
from .models import User
from sqlalchemy import select

bot = Bot(settings.TG_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(m: Message):
    await m.answer(
        "Пришли ссылку или несколько (каждая с новой строки).\n"
        "Опционально: первая строка — тег в [квадратных скобках].\n\n"
        "Пример:\n[лендинг_A]\nhttps://t.me/xxx\nhttps://example.com/?a=1\n\n"
        "Команда /login — получить код для входа в веб-админку."
    )

@dp.message(Command("login"))
async def login(m: Message):
    async with AsyncSessionLocal() as s:
        q = await s.execute(select(User).where(User.tg_id == m.from_user.id))
        u = q.scalar_one_or_none()
        if not u:
            from .models import User as U
            u = U(tg_id=m.from_user.id, role="owner")
            s.add(u)
            await s.commit()
            await s.refresh(u)
        code = await create_web_token(s, u.id)
    await m.answer(
        "Веб-вход: открой админку (/ — корень API) и обменяй код на токен через /auth/token.\n"
        f"Код: `{code}` (одноразовый)",
        parse_mode="Markdown"
    )

@dp.message(F.text)
async def bulk_add(m: Message):
    lines = [l.strip() for l in m.text.splitlines() if l.strip()]
    tag = None
    if lines and lines[0].startswith("[") and lines[0].endswith("]"):
        tag = lines.pop(0)[1:-1][:64]

    results = []
    for raw in lines:
        url = add_utm(raw, None)
        try:
            resp = await vk_short(url, private=True)
            results.append((url, resp["short_url"], resp["key"]))
        except Exception as e:
            results.append((url, f"ERR: {e}", None))

    kb = InlineKeyboardBuilder()
    for _, short_url, key in results[:3]:
        if key:
            kb.button(text=f"📈 Стат 7д ({short_url.split('/')[-1]})", callback_data=f"stats:{key}:day:7")
    kb.adjust(1)

    text = "\n".join(f"• {src} → {short}" for src, short, _ in results[:25])
    await m.answer(f"Готово:\n{text}", reply_markup=kb.as_markup())

@dp.callback_query(F.data.startswith("stats:"))
async def stats(cb: CallbackQuery):
    _, key, interval, cnt = cb.data.split(":")
    data = await vk_stats(key, interval=interval, count=int(cnt))
    total = sum([i.get("views", 0) for i in data.get("stats", [])])
    await cb.message.answer(f"Клики {interval}/{cnt}: {total}")
    await cb.answer()

if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))
