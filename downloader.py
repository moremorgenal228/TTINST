import aiohttp
import aiofiles
import uuid
from pathlib import Path
from config import INSTAGRAM_API, TIKTOK_API
import logging

logger = logging.getLogger(__name__)

async def save_file(url: str) -> Path | None:
    filename = Path(f"/tmp/{uuid.uuid4()}.mp4")
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60)) as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    logger.warning("Failed to download file, status=%s", resp.status)
                    return None
                content = await resp.read()
        async with aiofiles.open(filename, "wb") as f:
            await f.write(content)
        return filename
    except Exception as e:
        logger.exception("save_file error: %s", e)
        return None

async def download_instagram(link: str) -> Path | None:
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            async with session.post(INSTAGRAM_API, data={"q": link}) as resp:
                if resp.status != 200:
                    logger.warning("instagram parser returned status %s", resp.status)
                    return None
                data = await resp.json()
        video_url = data.get("medias", [{}])[0].get("url")
        if not video_url:
            return None
        return await save_file(video_url)
    except Exception as e:
        logger.exception("download_instagram error: %s", e)
        return None

async def download_tiktok(link: str) -> Path | None:
    try:
        url = f"{TIKTOK_API}?url={link}"
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    logger.warning("tiktok parser returned status %s", resp.status)
                    return None
                data = await resp.json()
        # TikWM returns nested structure; try common keys
        video_url = data.get("data", {}).get("play") or data.get("video", {}).get("no_watermark") or data.get("url")
        if not video_url:
            return None
        return await save_file(video_url)
    except Exception as e:
        logger.exception("download_tiktok error: %s", e)
        return None
