import aiosqlite

DB_NAME = "amanic.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                description TEXT,
                category TEXT,
                photo_id TEXT
            )
        """)
        await db.commit()

async def add_product(name, price, description, category, photo_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO products (name, price, description, category, photo_id) VALUES (?, ?, ?, ?, ?)",
            (name, price, description, category, photo_id)
        )
        await db.commit()

async def get_products():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT id, name, price, description, category, photo_id FROM products"
        )
        return await cursor.fetchall()

async def delete_product(product_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "DELETE FROM products WHERE id = ?", (product_id,)
        )
        await db.commit()