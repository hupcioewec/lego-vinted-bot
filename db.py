import aiosqlite

DB_PATH = "data.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript('''
        CREATE TABLE IF NOT EXISTS seen_offers (
            url TEXT PRIMARY KEY,
            title TEXT,
            price REAL,
            detected_sets TEXT,
            first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS bricklink_cache (
            set_num TEXT PRIMARY KEY,
            avg_price REAL,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        ''')
        await db.commit()

async def mark_seen(offer):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO seen_offers(url, title, price, detected_sets) VALUES (?, ?, ?, ?)",
            (offer['url'], offer['title'], offer['price'], ','.join(offer.get('sets', [])))
        )
        await db.commit()

async def is_seen(url):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM seen_offers WHERE url = ?", (url,))
        row = await cur.fetchone()
        return row is not None

async def cache_bricklink_price(set_num, avg_price):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO bricklink_cache(set_num, avg_price, last_updated) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (set_num, avg_price)
        )
        await db.commit()

async def get_cached_bricklink(set_num):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT avg_price, last_updated FROM bricklink_cache WHERE set_num = ?", (set_num,))
        row = await cur.fetchone()
        if not row:
            return None
        return {"avg_price": row[0], "last_updated": row[1]}
