import json
from aiogram import Router, F
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import BaseFilter

from api_token import ADMIN_ID

admin_router = Router(name="admin")

class IsAdmin(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id == ADMIN_ID

admin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Добавить штат")],
        [KeyboardButton(text="➕ Добавить ресторан")],
        [KeyboardButton(text="🗑 Удалить ресторан")],
        [KeyboardButton(text="❌ Выйти")]
    ],
    resize_keyboard=True
)

back_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="⬅️ Назад")]],
    resize_keyboard=True
)


class AddState(StatesGroup):
    state_code = State()

class AddRestaurant(StatesGroup):
    choose_state = State()
    name         = State()
    phone        = State()
    address      = State()
    delivery     = State()
    telegram     = State()

class DeleteRestaurant(StatesGroup):
    choose_state     = State()
    choose_restaurant = State()


def load_data():
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {"restaurants": {}}

def save_data(data):
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# Обработчик кнопок админ-панели
@admin_router.message(IsAdmin(), F.text == "➕ Добавить штат")
async def add_state_start(message: Message, state: FSMContext):
    await state.set_state(AddState.state_code)
    await message.answer("Введите код штата (2 буквы):", reply_markup=back_kb)


@admin_router.message(IsAdmin(), AddState.state_code)
async def add_state_save(message: Message, state: FSMContext):
    if message.text == "⬅️ Назад":
        await state.clear()
        await message.answer("Отменено", reply_markup=admin_menu)
        return

    code = message.text.strip().upper()
    if len(code) != 2 or not code.isalpha():
        await message.answer("Код — ровно 2 латинские буквы", reply_markup=back_kb)
        return

    data = load_data()
    if code in data.get("restaurants", {}):
        await message.answer("Такой штат уже есть", reply_markup=back_kb)
        return

    data.setdefault("restaurants", {})[code] = []
    save_data(data)

    await message.answer(f"Штат {code} добавлен ✅", reply_markup=admin_menu)
    await state.clear()


@admin_router.message(IsAdmin(), F.text == "➕ Добавить ресторан")
async def add_restaurant_start(message: Message, state: FSMContext):
    data = load_data()
    states = sorted(data.get("restaurants", {}).keys())

    if not states:
        await message.answer("Сначала добавьте штат", reply_markup=admin_menu)
        return

    buttons = [[KeyboardButton(text=s)] for s in states]
    buttons.append([KeyboardButton(text="⬅️ Назад")])

    kb = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

    await state.set_state(AddRestaurant.choose_state)
    await message.answer("Выберите штат:", reply_markup=kb)


@admin_router.message(IsAdmin(), AddRestaurant.choose_state)
async def add_restaurant_state(message: Message, state: FSMContext):
    if message.text == "⬅️ Назад":
        await state.clear()
        await message.answer("Отменено", reply_markup=admin_menu)
        return

    data = load_data()
    if message.text not in data.get("restaurants", {}):
        await message.answer("Выберите штат из списка")
        return

    await state.update_data(state_selected=message.text)
    await state.set_state(AddRestaurant.name)
    await message.answer("Название ресторана:", reply_markup=back_kb)


@admin_router.message(IsAdmin(), AddRestaurant.name)
async def add_restaurant_name(message: Message, state: FSMContext):
    if message.text == "⬅️ Назад":
        await state.clear()
        await message.answer("Отменено", reply_markup=admin_menu)
        return

    await state.update_data(name=message.text)
    await state.set_state(AddRestaurant.phone)
    await message.answer("Телефон:")


@admin_router.message(IsAdmin(), AddRestaurant.phone)
async def add_restaurant_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await state.set_state(AddRestaurant.address)
    await message.answer("Адрес:")


@admin_router.message(IsAdmin(), AddRestaurant.address)
async def add_restaurant_address(message: Message, state: FSMContext):
    await state.update_data(address=message.text)
    await state.set_state(AddRestaurant.delivery)
    await message.answer("Есть доставка? (Да/Нет)")


@admin_router.message(IsAdmin(), AddRestaurant.delivery)
async def add_restaurant_delivery(message: Message, state: FSMContext):
    delivery = message.text.lower() in ["да", "yes"]
    await state.update_data(delivery=delivery)
    await state.set_state(AddRestaurant.telegram)
    await message.answer("Telegram (или 'Нет'):")


@admin_router.message(IsAdmin(), AddRestaurant.telegram)
async def add_restaurant_finish(message: Message, state: FSMContext):
    data_state = await state.get_data()
    rest = {
        "name": data_state["name"],
        "phone": data_state["phone"],
        "address": data_state["address"],
        "delivery": data_state["delivery"],
        "telegram": message.text if message.text.lower() != "нет" else "Не указан"
    }

    data = load_data()
    data["restaurants"][data_state["state_selected"]].append(rest)
    save_data(data)

    await message.answer(
        f"Ресторан <b>{rest['name']}</b> добавлен в {data_state['state_selected']} ✅",
        reply_markup=admin_menu,
        parse_mode="HTML"
    )
    await state.clear()
    
    
    
@admin_router.message(IsAdmin(), F.text == "🗑 Удалить ресторан")
async def delete_restaurant_start(message: Message, state: FSMContext):
    data = load_data()
    states = sorted(data.get("restaurants", {}).keys())
    if not states:
        await message.answer("Сначала добавьте штат", reply_markup=admin_menu)
        return

    buttons = [[KeyboardButton(text=s)] for s in states]
    buttons.append([KeyboardButton(text="⬅️ Назад")])
    kb = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

    await state.set_state(DeleteRestaurant.choose_state)
    await message.answer("Выберите штат для удаления ресторана:", reply_markup=kb)


@admin_router.message(IsAdmin(), DeleteRestaurant.choose_state)
async def delete_restaurant_choose_state(message: Message, state: FSMContext):
    if message.text == "⬅️ Назад":
        await state.clear()
        await message.answer("Отменено", reply_markup=admin_menu)
        return

    data = load_data()
    if message.text not in data.get("restaurants", {}):
        await message.answer("Выберите штат из списка")
        return

    await state.update_data(state_selected=message.text)
    restaurants = data["restaurants"][message.text]

    if not restaurants:
        await state.clear()
        await message.answer("В этом штате нет ресторанов", reply_markup=admin_menu)
        return

    buttons = [[KeyboardButton(text=r["name"])] for r in restaurants]
    buttons.append([KeyboardButton(text="⬅️ Назад")])
    kb = ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

    await state.set_state(DeleteRestaurant.choose_restaurant)
    await message.answer("Выберите ресторан для удаления:", reply_markup=kb)


@admin_router.message(IsAdmin(), DeleteRestaurant.choose_restaurant)
async def delete_restaurant_confirm(message: Message, state: FSMContext):
    if message.text == "⬅️ Назад":
        await state.clear()
        await message.answer("Отменено", reply_markup=admin_menu)
        return

    data_state = await state.get_data()
    state_selected = data_state["state_selected"]

    data = load_data()
    restaurants = data["restaurants"][state_selected]

    restaurant_to_delete = next((r for r in restaurants if r["name"] == message.text), None)
    if not restaurant_to_delete:
        await message.answer("Ресторан не найден, выберите снова")
        return

    restaurants.remove(restaurant_to_delete)
    save_data(data)

    await state.clear()
    await message.answer(f"Ресторан <b>{restaurant_to_delete['name']}</b> удалён ✅", reply_markup=admin_menu, parse_mode="HTML")


@admin_router.message(IsAdmin(), F.text == "❌ Выйти")
async def admin_exit(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Вы вышли из админ-панели", reply_markup=ReplyKeyboardRemove())