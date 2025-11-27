import os
from aiogram import Bot, Dispatcher, executor, types
import sqlite3

bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher(bot)

# DATABASE
conn = sqlite3.connect("market.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS sellers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    shop_type TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seller_id INTEGER,
    product_name TEXT,
    price INTEGER
)
""")
conn.commit()


@dp.message_handler(commands=['start'])
async def start(msg: types.Message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("🛒 Xaridor", "🏪 Sotuvchi")
    await msg.answer("Xush kelibsiz! Rolingizni tanlang:", reply_markup=kb)


@dp.message_handler(lambda m: m.text == "🛒 Xaridor")
async def buyer(msg: types.Message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("Narxlarni ko‘rish")
    await msg.answer("Tanlang:", reply_markup=kb)


@dp.message_handler(lambda m: m.text == "Narxlarni ko‘rish")
async def choose_type(msg: types.Message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("Offline do‘konlar", "Online do‘konlar")
    await msg.answer("Qaysi turdagi do‘kon?", reply_markup=kb)


@dp.message_handler(lambda m: m.text in ["Offline do‘konlar", "Online do‘konlar"])
async def ask_product(msg: types.Message):
    msg.bot.shop_type = "offline" if "Offline" in msg.text else "online"
    await msg.answer("Mahsulot nomini kiriting:")


@dp.message_handler()
async def product_search(msg: types.Message):
    pname = msg.text.lower()

    cur.execute("""
        SELECT sellers.name, products.price 
        FROM products
        JOIN sellers ON sellers.id = products.seller_id
        WHERE LOWER(products.product_name)=?
        ORDER BY products.price ASC
    """, (pname,))

    result = cur.fetchall()

    if not result:
        return

    text = "Topilgan narxlar:\n\n"
    for i, (shop, price) in enumerate(result, 1):
        text += f"{i}) {shop} — {price} so‘m\n"

    await msg.answer(text)


if __name__ == "__main__":
    executor.start_polling(dp)
