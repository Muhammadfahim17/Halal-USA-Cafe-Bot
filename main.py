import asyncio
import json
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage
from api_token import TOKEN, ADMIN_ID

storage = MemoryStorage()
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=storage)

user_router = Router()

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="✅ Выбрать штаты")],
        [KeyboardButton(text="🔍 Поиск")],
        [KeyboardButton(text="ℹ️ О боте")]
    ],
    resize_keyboard=True
)

def load_data():
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {"restaurants": {}}


@user_router.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "<b>Добро пожаловать в Halal USA Cafe Bot! 🚀</b>\n\n"
        "Я помогу тебе найти рестораны по штатам.\n\n"
        "Выбери действие ниже 👇",
        reply_markup=main_menu,
        parse_mode="HTML"
    )


@user_router.message(Command("admin"))
async def admin_for_non_admin(message: Message):
    if message.from_user.id == ADMIN_ID:
        from admin import admin_menu
        await message.answer(
            "✅ Вы вошли в админ-панель",
            reply_markup=admin_menu
        )
    else:
        await message.answer("❌ У вас нет доступа к админ-панели")


@user_router.message(F.text == "✅ Выбрать штаты")
async def choose_state(message: Message):
    db = load_data()
    states = sorted(db.get("restaurants", {}).keys())
    if not states:
        await message.answer("Сейчас нет добавленных штатов 😔", reply_markup=main_menu)
        return

    buttons = []
    row = []
    for state in states:
        row.append(KeyboardButton(text=state))
        if len(row) == 3:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([KeyboardButton(text="⬅️ Назад в меню")])

    kb = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True, row_width=3)
    await message.answer("<b>Выберите штат:</b>", reply_markup=kb, parse_mode="HTML")


@user_router.message(F.text == "ℹ️ О боте")
async def about(message: Message):
    await message.answer(
        "<b>Halal USA Cafe Bot</b>\n\n"
        "• Рестораны по штатам\n"
        "• Поиск по названию ресторана\n"
        "• Телефон, адрес, доставка, Telegram",
        reply_markup=main_menu,
        parse_mode="HTML"
    )


@user_router.message(F.text == "🔍 Поиск")
async def search_start(message: Message):
    await message.answer(
        "Введите название ресторана для поиска:",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="⬅️ Назад в меню")]],
            resize_keyboard=True
        )
    )


@user_router.message()
async def handle_message(message: Message):
    if message.from_user.id == ADMIN_ID and message.text in [
        "➕ Добавить штат", "➕ Добавить ресторан", 
        "🗑 Удалить ресторан", "❌ Выйти", "⬅️ Назад"
    ]:
        return  
    
    text = message.text
    db = load_data()

    if text == "⬅️ Назад в меню":
        await message.answer("Главное меню:", reply_markup=main_menu)
        return

    
    if text in db.get("restaurants", {}):
        restaurants = db["restaurants"][text]
        if not restaurants:
            await message.answer(f"В штате {text} пока нет ресторанов 😔", reply_markup=main_menu)
            return

        response = f"<b>Рестораны в штате {text}:</b>\n\n"
        for r in restaurants:
            response += (
                f"• <b>{r['name']}</b>\n"
                f"  📞 {r['phone']}\n"
                f"  📍 {r['address']}\n"
                f"  🚚 Доставка: {'Да' if r['delivery'] else 'Нет'}\n"
                f"  💬 Telegram: {r['telegram']}\n\n"
            )
        await message.answer(response, reply_markup=main_menu, parse_mode="HTML")
        return

    
    found = []
    for state, restaurants in db.get("restaurants", {}).items():
        for r in restaurants:
            if text.lower() in r["name"].lower():
                found.append(r)

    if found:
        response = f"<b>Найденные рестораны по запросу '{text}':</b>\n\n"
        for r in found:
            response += (
                f"• <b>{r['name']}</b>\n"
                f"  📞 {r['phone']}\n"
                f"  📍 {r['address']}\n"
                f"  🚚 Доставка: {'Да' if r['delivery'] else 'Нет'}\n"
                f"  💬 Telegram: {r['telegram']}\n\n"
            )
        await message.answer(response, reply_markup=main_menu, parse_mode="HTML")
    else:
        await message.answer(f"По запросу '{text}' ничего не найдено 😔", reply_markup=main_menu)


from admin import admin_router
dp.include_router(admin_router)
dp.include_router(user_router) 

async def main():
    print("Bot started")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())