# 🍽️ Halal USA Cafe Bot 🇺🇸

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" />
  <img src="https://img.shields.io/badge/Aiogram-3.x-green" />
  <img src="https://img.shields.io/badge/Telegram-Bot-blue" />
</p>

> 🤖 **Halal USA Cafe Bot** — умный Telegram-бот для поиска халяльных ресторанов по штатам США с удобной админ‑панелью.

---

## ✨ Возможности

### 👤 Пользователь

* 🗺️ Выбор ресторанов по **штатам**
* 🔍 **Поиск** ресторана по названию среди всех штатов
* 📞 Контакты: телефон, адрес, Telegram
* 🚚 Информация о доставке
* ⬅️ Удобная навигация с кнопкой «Назад»

### 🛠️ Администратор

* 🔐 Вход по команде **/admin** (доступ только по `ADMIN_ID`)
* ➕ Добавление штатов
* ➕ Добавление ресторанов
* 🗑 Удаление ресторанов
* 📂 Хранение данных в `data.json`

---

## 🧠 Почему этот проект полезен?

✅ Реальный кейс Telegram‑бота
✅ Чистая архитектура (routers, handlers, data layer)
✅ Подходит для учебных и коммерческих проектов
✅ Легко масштабируется (БД, API, WebApp)

---

## 📁 Структура проекта

```
📦 halal-usa-cafe-bot
 ┣ 📜 main.py          # Точка входа
 ┣ 📜 admin.py         # Админ‑панель
 ┣ 📜 api_token.py     # TOKEN и ADMIN_ID
 ┣ 📜 data.json        # Данные ресторанов
 ┗ 📜 README.md        # Документация
```

---

## ⚙️ Установка и запуск

### 1️⃣ Клонировать проект

```bash
git clone https://github.com/your-username/halal-usa-cafe-bot.git
cd halal-usa-cafe-bot
```

### 2️⃣ Создать виртуальное окружение

```bash
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux / Mac
```

### 3️⃣ Установить зависимости

```bash
pip install -r requirements.txt
```

### 4️⃣ Настроить токены

Файл `api_token.py`:

```python
TOKEN = "YOUR_BOT_TOKEN"
ADMIN_ID = 123456789
```

### 5️⃣ Запуск бота

```bash
python main.py
```

---

## 📄 Формат `data.json`

```json
{
  "restaurants": {
    "California": [
      {
        "name": "Halal Burger LA",
        "phone": "+1 555 123 456",
        "address": "Los Angeles, CA",
        "delivery": true,
        "telegram": "@halalburgerla"
      }
    ]
  }
}
```

---

## 🌟 Дополнительные идеи (Roadmap)

* 🗄 Подключение базы данных (PostgreSQL / SQLite)
* 🌐 Web‑панель администратора
* 📍 Геолокация ресторанов
* ⭐ Рейтинги и отзывы
* 🌍 Мультиязычность

---

## 🔒 Безопасность

* Админ‑доступ только по `ADMIN_ID`
* Пользователь не может выполнять админ‑действия
* Все данные валидируются

---

## 🧑‍💻 Автор

👤 **Muhammadfahim**
📍 Telegram Bot Developer
🚀 Python • Aiogram • API

---

## ❤️ Благодарности

Если проект был полезен — ⭐ поставь звезду репозиторию!

> "Простой бот сегодня — большой проект завтра" 🚀
