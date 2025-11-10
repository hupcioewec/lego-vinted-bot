import os
import asyncio
import logging
from dotenv import load_dotenv
import discord
from discord import Embed

from vinted_scraper import fetch_vinted_listings, fetch_offer_detail
from parser import extract_set_numbers
from bricklink import fetch_bricklink_avg
from db import init_db, is_seen, mark_seen

load_dotenv()
def run_webserver():
    import webserver
    webserver.app.run(host='0.0.0.0', port=8080)


DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
CHANNEL_ID = int(os.getenv('DISCORD_CHANNEL_ID', '0'))
SEARCH_URL = os.getenv('VINTED_SEARCH_URL')
CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '120'))

logging.basicConfig(level=logging.INFO)

intents = discord.Intents.default()
client = discord.Client(intents=intents)

async def analyze_and_alert(channel, item):
    import aiohttp
    async with aiohttp.ClientSession() as session:
        desc = await fetch_offer_detail(session, item['url'])

    text_for_parse = item['title'] + ' ' + (desc or '')
    sets = extract_set_numbers(text_for_parse)

    if not sets:
        return

    for s in sets:
        bl_price = await fetch_bricklink_avg(s)
        if bl_price is None:
            continue

        v_price = item.get('price')
        if v_price is None:
            continue

        # Note: Bricklink price is typically in USD. Consider adding currency conversion.
        if v_price < bl_price:
            embed = Embed(title=f"🔥 Okazja LEGO: {s}", url=item['url'])
            embed.add_field(name='Tytuł', value=item['title'], inline=False)
            embed.add_field(name='Cena Vinted (PLN)', value=str(v_price), inline=True)
            embed.add_field(name='Bricklink avg (USD)', value=str(bl_price), inline=True)
            await channel.send(embed=embed)

@client.event
async def on_ready():
    print(f"Zalogowano jako {client.user}")
    await init_db()
    channel = client.get_channel(CHANNEL_ID)
    if channel is None:
        print("Nie znaleziono kanału — sprawdź CHANNEL_ID")
        return

    while True:
        try:
            listings = await fetch_vinted_listings(SEARCH_URL)
            for item in listings:
                seen = await is_seen(item['url'])
                if seen:
                    continue

                await mark_seen(item)
                await analyze_and_alert(channel, item)

        except Exception as e:
            logging.exception("Błąd podczas sprawdzania ofert")


        await asyncio.sleep(CHECK_INTERVAL)

if __name__ == '__main__':
    from multiprocessing import Process

    p = Process(target=run_webserver)
    p.start()

    client.run(DISCORD_TOKEN)
