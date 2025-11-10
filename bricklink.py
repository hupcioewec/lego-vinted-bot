import aiohttp
from bs4 import BeautifulSoup
import re
from db import cache_bricklink_price, get_cached_bricklink

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; Bot/1.0)"}

async def fetch_bricklink_avg(set_num, use_cache=True):
    if use_cache:
        cached = await get_cached_bricklink(set_num)
        if cached:
            return cached['avg_price']

    url = f"https://www.bricklink.com/catalogPG.asp?S={set_num}-1"
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=HEADERS, timeout=30) as resp:
            text = await resp.text()

    m = re.search(r"Avg\s*Price[^0-9$]*\$?\s*([0-9,]+\.?[0-9]*)", text, re.IGNORECASE)
    if not m:
        m = re.search(r"Average[^0-9$]*\$?\s*([0-9,]+\.?[0-9]*)", text, re.IGNORECASE)

    if m:
        price_str = m.group(1).replace(',', '')
        try:
            avg = float(price_str)
            await cache_bricklink_price(set_num, avg)
            return avg
        except:
            return None
    return None
