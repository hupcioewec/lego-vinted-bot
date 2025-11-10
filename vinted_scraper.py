import aiohttp
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; Bot/1.0)"}

async def fetch(session, url):
    async with session.get(url, headers=HEADERS, timeout=30) as resp:
        return await resp.text()

async def fetch_vinted_listings(search_url, limit=30):
    async with aiohttp.ClientSession() as session:
        html = await fetch(session, search_url)
        soup = BeautifulSoup(html, "lxml")

        results = []
        cards = soup.select(".feed-grid__item") or soup.select(".catalog-item") or soup.select(".catalog-list__item")
        for c in cards[:limit]:
            a = c.find('a', href=True)
            if not a:
                continue
            href = a['href']
            if href.startswith('/'):
                url = 'https://www.vinted.pl' + href
            else:
                url = href

            title_el = c.find('h3') or c.find('a')
            title = title_el.text.strip() if title_el else ''

            price = None
            price_text = c.select_one(".price") or c.select_one(".catalog-item__price") or c.select_one("span.ui-text--body-1")
            if price_text:
                p = price_text.text.replace('zł', '').replace(',', '.').strip()
                try:
                    price = float(''.join(ch for ch in p if (ch.isdigit() or ch == '.')))
                except:
                    price = None

            results.append({"title": title, "url": url, "price": price})

        return results

async def fetch_offer_detail(session, url):
    html = await fetch(session, url)
    soup = BeautifulSoup(html, 'lxml')
    desc_el = soup.select_one('.item-description') or soup.select_one('.description') or soup.select_one('.details__description')
    desc = desc_el.get_text(separator=' ', strip=True) if desc_el else ''
    return desc
