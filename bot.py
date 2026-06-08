import asyncio
import logging
import json
import os

from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from aiogram.filters import CommandStart

from config import BOT_TOKEN
from parser import parse_category, NEWS_URL, DEKANAT_URL, ABIT_URL


logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)

SUB_FILE = "subscriptions.json"
LAST_FILE = "last_seen.json"


DEPARTMENTS_INFO = {

"dep_tuo": """<b>Кафедра теории управления и оптимизации</b>

🎓 Направления:
• 01.03.02 Прикладная математика и информатика
• 01.04.02 Магистратура (ИИ и моделирование)

🔬 Наука:
• Дифференциальные игры
• Управление при неопределенности
• Нечеткие модели
• Численные методы

📍 Каб. 451
📞 8 (351) 799-72-28
✉ tuo@csu.ru
""",

"dep_matan": """<b>Кафедра математического анализа</b>

🎓 Направления:
• 02.03.01 Математика и КН
• Магистратура: Fractional Differential Equations

🔬 Наука:
• Дифференциальные уравнения
• Динамические системы
• Теория вероятностей

📍 Каб. 447
📞 8 (351) 799-72-35
✉ matan@csu.ru
""",

"dep_topology": """<b>Кафедра компьютерной топологии и алгебры</b>

🔬 Наука:
• Топология 3-многообразий
• Теория узлов
• Алгебра Ли
• Квантовая топология

📍 Каб. 419
📞 8 (351) 799-72-02
✉ topology@csu.ru
""",

"dep_security": """<b>Кафедра компьютерной безопасности и прикладной алгебры</b>

🎓 Специальность:
10.05.01 Компьютерная безопасность

🔐 Специализации:
• Анализ безопасности
• Компьютерная экспертиза

💻 Изучаем:
C, C++, Python, Java, криптография, пинтест

📍 Каб. 412, 417
📞 +7 (351) 799-72-92
✉ kb@csu.ru
""",

"dep_vmit": """<b>Кафедра вычислительной механики и ИТ</b>

🎓 Направления:
• Фундаментальная информатика
• Робототехника

🔬 Наука:
• Нейросети
• Обработка изображений
• Механика жидкости и газа

📍 Каб. 418
📞 8 (351) 799-71-21
✉ vmit@csu.ru
""",

"dep_vm": """<b>Кафедра вычислительной математики</b>

🎓 Направления:
• Прикладная математика
• Магистратура: Численные методы

🔬 Наука:
• Асимптотические методы
• Уравнения с разрывами
• ИИ и анализ данных

📍 Каб. 438
📞 +7 (351) 799-72-31
✉ szan@csu.ru
"""
}

FACULTY_INFO = """<b>Математический факультет ЧелГУ</b>

📅 Основан: <b>1976 г.</b>
👨‍🏫 Преподаватели: 17 докторов наук, 30 кандидатов наук, приглашённые профессора из ИММ УрО РАН и РФЯЦ
🎓 Студенты: более 650

<b>Бакалавриат:</b>
• Математика и компьютерные науки
• Прикладная математика и информатика
• Фундаментальная информатика и ИТ


<b>Специалитет:</b>
• Компьютерная безопасность

<b>Магистратура:</b>
• Математика: Геометрия и топология, Уравнения в ЧПУ
• Фундаментальная информатика: Робототехника
• Прикладная математика: ИИ в фундаментальных и прикладных исследованиях

<b>Кафедры:</b>
• Вычислительная математика
• Вычислительная механика и ИТ
• Компьютерная безопасность и прикладная алгебра
• Компьютерная топология и алгебра
• Математический анализ
• Теория управления и оптимизация

<b>Достижения студентов:</b>
🏆 Стипендии Президента РФ, Правительства РФ, губернатора и Законодательного собрания Челябинской области
🌐 Участие во всероссийских и международных конференциях и олимпиадах

<b>Декан факультета:</b>
👤 Скорынин Антон Сергеевич — и.о. декана, заведующий учебно-вычислительной лабораторией, старший преподаватель кафедры вычислительной механики и ИТ
📞 Телефон: +7 (351) 799-71-18
✉ Email: math_faculty@csu.ru
"""


def load_json(file):
    if not os.path.exists(file):
        return {}
    with open(file, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def is_subscribed(user_id, category):
    data = load_json(SUB_FILE)
    return data.get(str(user_id), {}).get(category, False)


def subscribe(user_id, category):
    data = load_json(SUB_FILE)
    user_id = str(user_id)
    data.setdefault(user_id, {})
    data[user_id][category] = True
    save_json(SUB_FILE, data)


def unsubscribe(user_id, category):
    data = load_json(SUB_FILE)
    user_id = str(user_id)
    if user_id in data:
        data[user_id][category] = False
        save_json(SUB_FILE, data)


def get_subscribers(category):
    data = load_json(SUB_FILE)
    return [
        int(user_id)
        for user_id, subs in data.items()
        if subs.get(category)
    ]


def main_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📰 Новости", callback_data="news")],
            [InlineKeyboardButton(text="📢 Объявления деканата", callback_data="announcements")],
            [InlineKeyboardButton(text="🎓 Поступающим", callback_data="applicants")],
            [InlineKeyboardButton(text="🏛 Кафедры матфака", callback_data="departments")],
            [InlineKeyboardButton(text="ℹ О факультете", callback_data="about")]
        ]
    )


def section_keyboard(category, subscribed):
    buttons = []

    if not subscribed:
        buttons.append([InlineKeyboardButton(text="✅ Подписаться", callback_data=f"sub_{category}")])
    else:
        buttons.append([InlineKeyboardButton(text="❌ Отписаться", callback_data=f"unsub_{category}")])

    buttons.append([InlineKeyboardButton(text="⬅ Назад", callback_data="back")])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def departments_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Кафедра теории управления и оптимизации", callback_data="dep_tuo")],
            [InlineKeyboardButton(text="Кафедра математического анализа", callback_data="dep_matan")],
            [InlineKeyboardButton(text="Кафедра компьютерной топологии и алгебры", callback_data="dep_topology")],
            [InlineKeyboardButton(text="Кафедра компьютерной безопасности и кприкладной алгебры", callback_data="dep_security")],
            [InlineKeyboardButton(text="Кафедра вычеслительной механики и информационыых технологий", callback_data="dep_vmit")],
            [InlineKeyboardButton(text="Кафедра вычислительной математики ", callback_data="dep_vm")],
            [InlineKeyboardButton(text="⬅ Назад", callback_data="back")]
        ]
    )


def format_news(items):
    text = "📌 Последние новости:\n\n"
    for item in items[:5]:
        text += f"• <b>{item['title']}</b>\n{item['date']}\n{item['link']}\n\n"
    return text


@router.message(CommandStart())
async def start(message: Message):
    await message.answer("Добро пожаловать!\nЭто бот математического факультета, созданный для помощи студентам и поступающим!\nВыберите раздел:", reply_markup=main_menu())


@router.callback_query(F.data.in_(["news", "announcements", "applicants"]))
async def open_section(callback: CallbackQuery):
    category = callback.data

    urls = {
        "news": NEWS_URL,
        "announcements": DEKANAT_URL,
        "applicants": ABIT_URL
    }

    items = await asyncio.to_thread(parse_category, urls[category])
    subscribed = is_subscribed(callback.from_user.id, category)

    await callback.message.edit_text(
        format_news(items),
        reply_markup=section_keyboard(category, subscribed),
        parse_mode="HTML"
    )

    await callback.answer()


@router.callback_query(F.data.startswith("sub_"))
async def handle_subscribe(callback: CallbackQuery):
    category = callback.data.replace("sub_", "")
    subscribe(callback.from_user.id, category)
    await callback.answer("Вы подписались ✅")
    await open_section(callback)


@router.callback_query(F.data.startswith("unsub_"))
async def handle_unsubscribe(callback: CallbackQuery):
    category = callback.data.replace("unsub_", "")
    unsubscribe(callback.from_user.id, category)
    await callback.answer("Вы отписались ❌")
    await open_section(callback)


@router.callback_query(F.data == "departments")
async def open_departments(callback: CallbackQuery):
    await callback.message.edit_text("Выберите кафедру:", reply_markup=departments_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("dep_"))
async def show_department(callback: CallbackQuery):
    await callback.message.edit_text(
        DEPARTMENTS_INFO.get(callback.data),
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="⬅ Назад", callback_data="departments")]]
        ),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "about")
async def about_faculty(callback: CallbackQuery):
    await callback.message.edit_text(
        FACULTY_INFO,
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="⬅ Назад", callback_data="back")]]
        ),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "back")
async def back(callback: CallbackQuery):
    await callback.message.edit_text("Главное меню:", reply_markup=main_menu())
    await callback.answer()


async def check_updates():
    while True:
        try:
            last_seen = load_json(LAST_FILE)

            sections = {
                "news": NEWS_URL,
                "announcements": DEKANAT_URL,
                "applicants": ABIT_URL
            }

            for category, url in sections.items():
                items = await asyncio.to_thread(parse_category, url)
                if not items:
                    continue

                last_link = last_seen.get(category)
                new_items = []

                for item in items:
                    if item["link"] == last_link:
                        break
                    new_items.append(item)

                if new_items:
                    subscribers = get_subscribers(category)

                    for item in reversed(new_items):
                        for user_id in subscribers:
                            await bot.send_message(
                                user_id,
                                f"🔥 Новая новость!\n\n"
                                f"<b>{item['title']}</b>\n"
                                f"{item['date']}\n\n"
                                f"{item['link']}",
                                parse_mode="HTML"
                            )

                    last_seen[category] = items[0]["link"]
                    save_json(LAST_FILE, last_seen)

        except Exception as e:
            logging.error(f"Ошибка проверки: {e}")

        await asyncio.sleep(300)


async def main():
    asyncio.create_task(check_updates())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())