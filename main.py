
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import init_db, add_product, get_products, delete_product

TOKEN = "YOUR_BOT_TOKEN"
ADMIN_ID = 5004683113

# Пока сайт не размещён в интернете
CATALOG_URL = "http://127.0.0.1:5500/webapp/index.html"

bot = Bot(token=TOKEN)
dp = Dispatcher()

user_states = {}


def main_menu(is_admin=False):
    kb = InlineKeyboardBuilder()

    kb.button(
        text="🛍 Открыть каталог",
        url=CATALOG_URL
    )

    if is_admin:
        kb.button(
            text="⚙️ Админ-панель",
            callback_data="admin"
        )

    kb.adjust(1)
    return kb.as_markup()


def admin_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="➕ Добавить товар", callback_data="add")
    kb.button(text="📦 Все товары", callback_data="products")
    kb.adjust(1)
    return kb.as_markup()


@dp.message(CommandStart())
async def start(message: Message):
    is_admin = message.from_user.id == ADMIN_ID

    await message.answer(
        "🖤 AMANIC SHOP\nДобро пожаловать!",
        reply_markup=main_menu(is_admin)
    )


@dp.callback_query(F.data == "admin")
async def admin_panel(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Нет доступа", show_alert=True)
        return

    await call.message.answer(
        "⚙️ АДМИН-ПАНЕЛЬ AMANIC SHOP",
        reply_markup=admin_menu()
    )
    await call.answer()


@dp.callback_query(F.data == "add")
async def add_start(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Нет доступа", show_alert=True)
        return

    user_states[call.from_user.id] = {"step": "name"}
    await call.message.answer("Введите название товара:")
    await call.answer()


@dp.callback_query(F.data == "products")
async def show_products(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Нет доступа", show_alert=True)
        return

    products = await get_products()

    if not products:
        await call.message.answer("Пока товаров нет.")
    else:
        for p in products:
            kb = InlineKeyboardBuilder()
            kb.button(
                text="🗑 Удалить",
                callback_data=f"delete:{p[0]}"
            )

            await call.message.answer(
                f"📦 {p[1]}\n💰 {p[2]} ₽\n{p[3] or ''}",
                reply_markup=kb.as_markup()
            )

    await call.answer()


@dp.callback_query(F.data.startswith("delete:"))
async def remove_product(call: CallbackQuery):
    if call.from_user.id != ADMIN_ID:
        await call.answer("Нет доступа", show_alert=True)
        return

    product_id = int(call.data.split(":")[1])
    await delete_product(product_id)

    await call.answer("Товар удалён!")
    await call.message.answer("✅ Товар удалён.")


@dp.message()
async def add_product_step(message: Message):
    user_id = message.from_user.id

    if user_id != ADMIN_ID or user_id not in user_states:
        return

    state = user_states[user_id]
    step = state["step"]

    if step == "name":
        state["name"] = message.text
        state["step"] = "price"
        await message.answer("Введите цену в рублях:")

    elif step == "price":
        try:
            state["price"] = int(message.text)
            if state["price"] <= 0:
                raise ValueError
        except (ValueError, TypeError):
            await message.answer("Введите положительную цену числом.")
            return

        state["step"] = "description"
        await message.answer("Введите описание товара:")

    elif step == "description":
        state["description"] = message.text or ""
        state["step"] = "category"
        await message.answer(
            "Введите категорию: hats, clothes или bags"
        )

    elif step == "category":
        if message.text not in ["hats", "clothes", "bags"]:
            await message.answer("Выбери hats, clothes или bags.")
            return

        state["category"] = message.text
        state["step"] = "photo"
        await message.answer("Отправьте фотографию товара:")

    elif step == "photo":
        if not message.photo:
            await message.answer("Пожалуйста, отправьте фотографию.")
            return

        photo_id = message.photo[-1].file_id

        await add_product(
            state["name"],
            state["price"],
            state["description"],
            state["category"],
            photo_id
        )

        del user_states[user_id]

        await message.answer(
            "✅ Товар добавлен в каталог!",
            reply_markup=admin_menu()
        )


async def main():
    await init_db()
    print("AMANIC SHOP запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
