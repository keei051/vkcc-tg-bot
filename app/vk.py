import httpx
from aiolimiter import AsyncLimiter
from .settings import settings

VK_API = "https://api.vk.com/method"
limiter = AsyncLimiter(4, 1)  # 4 req/sec

class VkError(RuntimeError):
    pass

async def vk_short(url: str, private: bool = True) -> dict:
    async with limiter:
        async with httpx.AsyncClient(timeout=20) as cl:
            r = await cl.post(f"{VK_API}/utils.getShortLink", data={
                "access_token": settings.VK_TOKEN,
                "v": settings.VK_API_V,
                "url": url,
                "private": 1 if private else 0,
            })
            d = r.json()
            if "error" in d:
                raise VkError(str(d["error"]))
            return d["response"]  # {short_url, key}

async def vk_stats(key: str, interval="day", count=7, extended=True) -> dict:
    async with limiter:
        async with httpx.AsyncClient(timeout=20) as cl:
            r = await cl.post(f"{VK_API}/utils.getLinkStats", data={
                "access_token": settings.VK_TOKEN,
                "v": settings.VK_API_V,
                "key": key,
                "interval": interval,
                "intervals_count": count,
                "extended": 1 if extended else 0,
            })
            d = r.json()
            if "error" in d:
                raise VkError(str(d["error"]))
            return d["response"]
