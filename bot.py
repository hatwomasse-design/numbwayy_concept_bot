import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# ================= НАСТРОЙКИ =================
BOT_TOKEN = 9158461871:AAHBLwC1XEmQ1BRa8aQ91DmOM0Vpwa9R65I
ADMIN_ID = 7580266791
# =============================================

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class OrderFlow(StatesGroup):
    project_type = State()
    style = State()
    features = State()
    deadline = State()
    budget = State()
    comment = State()


# Варианты выбора
PROJECT_TYPES = {
    "landing": "Лендинг под запуск / товар",
    "portfolio": "Портфолио / личный бренд",
    "corporate": "Корпоративный сайт / агентство",
    "shop": "Интернет-магазин / каталог",
    "webapp": "Веб-приложение / сервис / SaaS",
    "promo": "Промо-сайт / спецпроект с интерактивом",
    "redesign": "Редизайн существующего сайта",
    "other": "Другое / пока не определился",
}

STYLES = {
    "minimal": "Строгий минимализм (швейцарский стиль)",
    "dark": "Dark UI / Tech / футуризм",
    "brutal": "Брутализм / смелая типографика",
    "luxury": "Премиум / сдержанная эстетика",
    "editorial": "Журнальная верстка / контент-фокус",
    "bright": "Яркий / динамичный / молодежный",
    "advice": "Нужен совет по стилю",
}

FEATURES = {
    "anim": "Сложные анимации и переходы",
    "3d": "3D-графика / WebGL / интерактив",
    "pay": "Оплата / корзина / эквайринг",
    "crm": "Заявки в Telegram / CRM",
    "cms": "Админка для правки текстов",
    "seo": "Базовая SEO-оптимизация",
    "copy": "Написание текстов с нуля",
    "multi": "Мультиязычность",
}

DEADLINES = {
    "asap": "Срочно (до 5–7 дней)",
    "2w": "Оптимально (2–3 недели)",
    "1m": "Спокойно (от 1 месяца)",
    "flex": "Без жесткого дедлайна",
}

BUDGETS = {
    "b1": "До 15 000 ₽",
    "b2": "15 000 – 35 000 ₽",
    "b3": "35 000 – 70 000 ₽",
    "b4": "70 000+ ₽",
    "b5": "Обсудим после оценки",
}


def build_kb(options: dict, prefix: str, cols: int = 1) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(text=label, callback_data=f"{prefix}:{key}")
        for key, label in options.items()
    ]
    rows = [buttons[i : i + cols] for i in range(0, len(buttons), cols)]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def build_features_kb(selected: list[str]) -> InlineKeyboardMarkup:
    rows = []
    for key, label in FEATURES.items():
        mark = "✅ " if key in selected else "▫️ "
        rows.append(
            [InlineKeyboardButton(text=f"{mark}{label}", callback_data=f"feat:{key}")]
        )
    rows.append(
        [InlineKeyboardButton(text="➡️ Далее", callback_data="feat_done")]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def generate_concept(data: dict) -> str:
    ptype = data.get("project_type")
    style = data.get("style")
    feats = data.get("features", [])

    # Базовая рекомендация структуры
    structures = {
        "landing": "Hero-экран с УТП → Проблема/Решение → Преимущества → Кейсы/Отзывы → Форма заявки.",
        "portfolio": "Первый экран с позиционированием → Интерактивная витрина работ → О подходе → Контакты.",
        "corporate": "О компании и цифрах → Услуги и направления → Кейсы → Команда → Бриф/Заявка.",
        "shop": "Главный экран с акциями → Фильтры и каталог → Карточка товара → Корзина и быстрый чекаут.",
        "webapp": "Экран презентации продукта → Демо-блок / функционал → Тарифы → FAQ → Регистрация.",
        "promo": "Интерактивный первый экран → Сторителлинг по блокам → Детали продукта → Целевое действие.",
        "redesign": "Аудит текущего UX → Новый визуальный концепт → Пересборка ключевых страниц → Тесты.",
        "other": "После созвона составим карту экранов и подберем оптимальную архитектуру.",
    }

    recs = []
    if style == "minimal":
        recs.append("Чистая модульная сетка, акцент на типографике и свободном пространстве.")
    elif style == "dark":
        recs.append("Глубокая темная палитра, контрастные акценты и ощущение технологичного продукта.")
    elif style == "brutal":
        recs.append("Крупные шрифты, резкие контрасты и нестандартная подача блоков.")
    elif style == "luxury":
        recs.append("Сдержанная цветовая гамма, плавные микровзаимодействия и акцент на деталях.")
    elif style == "editorial":
        recs.append("Асимметричная верстка с упором на визуал, тексты и плавное чтение.")
    elif style == "bright":
        recs.append("Насыщенные акценты, живые кнопки и динамичная подача оффера.")
    else:
        recs.append("Подберем 2–3 визуальных референса под вашу нишу на старте.")

    if "3d" in feats:
        recs.append("Внедрим легкую интерактивную графику без просадки скорости на мобильных.")
    if "pay" in feats:
        recs.append("Продумаем максимально короткий путь к оплате, чтобы не терять конверсию.")
    if "crm" in feats:
        recs.append("Настроим мгновенную доставку заявок в Telegram или вашу CRM.")

    return (
        f"🧩 <b>Предварительный концепт</b>\n\n"
        f"<b>Рекомендуемая структура:</b>\n{structures.get(ptype, structures['other'])}\n\n"
        f"<b>Визуал и акценты:</b>\n• " + "\n• ".join(recs)
    )


@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Подобрать концепт сайта", callback_data="start_quiz")]
        ]
    )
    await message.answer(
        "Привет! Я помогу за минуту подобрать концепт сайта под твою задачу "
        "и сразу передать заявку @numbwayy.\n\n"
        "Ответь на несколько коротких вопросов кнопками 👇",
        reply_markup=kb,
    )


@dp.callback_query(F.data == "start_quiz")
async def step_type(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderFlow.project_type)
    await callback.message.edit_text(
        "<b>Шаг 1/5.</b> Какой сайт или проект нужен?",
        parse_mode="HTML",
        reply_markup=build_kb(PROJECT_TYPES, "type"),
    )
    await callback.answer()


@dp.callback_query(OrderFlow.project_type, F.data.startswith("type:"))
async def step_style(callback: CallbackQuery, state: FSMContext):
    key = callback.data.split(":")[1]
    await state.update_data(project_type=key)
    await state.set_state(OrderFlow.style)
    await callback.message.edit_text(
        "<b>Шаг 2/5.</b> Какой визуальный стиль ближе?",
        parse_mode="HTML",
        reply_markup=build_kb(STYLES, "style"),
    )
    await callback.answer()


@dp.callback_query(OrderFlow.style, F.data.startswith("style:"))
async def step_features(callback: CallbackQuery, state: FSMContext):
    key = callback.data.split(":")[1]
    await state.update_data(style=key, features=[])
    await state.set_state(OrderFlow.features)
    await callback.message.edit_text(
        "<b>Шаг 3/5.</b> Что важно добавить? (можно выбрать несколько вариантов):",
        parse_mode="HTML",
        reply_markup=build_features_kb([]),
    )
    await callback.answer()


@dp.callback_query(OrderFlow.features, F.data.startswith("feat:"))
async def toggle_feature(callback: CallbackQuery, state: FSMContext):
    key = callback.data.split(":")[1]
    data = await state.get_data()
    selected = data.get("features", [])
    if key in selected:
        selected.remove(key)
    else:
        selected.append(key)
    await state.update_data(features=selected)
    await callback.message.edit_reply_markup(reply_markup=build_features_kb(selected))
    await callback.answer()


@dp.callback_query(OrderFlow.features, F.data == "feat_done")
async def step_deadline(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderFlow.deadline)
    await callback.message.edit_text(
        "<b>Шаг 4/5.</b> Какие желаемые сроки?",
        parse_mode="HTML",
        reply_markup=build_kb(DEADLINES, "dl"),
    )
    await callback.answer()


@dp.callback_query(OrderFlow.deadline, F.data.startswith("dl:"))
async def step_budget(callback: CallbackQuery, state: FSMContext):
    key = callback.data.split(":")[1]
    await state.update_data(deadline=key)
    await state.set_state(OrderFlow.budget)
    await callback.message.edit_text(
        "<b>Шаг 5/5.</b> На какой бюджет ориентируешься?",
        parse_mode="HTML",
        reply_markup=build_kb(BUDGETS, "bg"),
    )
    await callback.answer()


@dp.callback_query(OrderFlow.budget, F.data.startswith("bg:"))
async def show_result(callback: CallbackQuery, state: FSMContext):
    key = callback.data.split(":")[1]
    await state.update_data(budget=key)
    data = await state.get_data()

    concept_text = generate_concept(data)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Записаться / оставить заявку", callback_data="book")],
            [InlineKeyboardButton(text="🔄 Пройти заново", callback_data="start_quiz")],
        ]
    )
    await callback.message.edit_text(
        concept_text,
        parse_mode="HTML",
        reply_markup=kb,
    )
    await callback.answer()


@dp.callback_query(F.data == "book")
async def ask_comment(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderFlow.comment)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⏭ Пропустить и отправить заявку", callback_data="send_no_comment")]
        ]
    )
    await callback.message.edit_text(
        "Напиши одним сообщением пару слов о проекте (или прикрепи ссылку/референс).\n"
        "Если пока нечего добавить — нажми «Пропустить».",
        reply_markup=kb,
    )
    await callback.answer()


async def send_lead(user, data: dict, comment_text: str):
    feats_list = [FEATURES[f] for f in data.get("features", [])]
    feats_str = ", ".join(feats_list) if feats_list else "Не выбрано"
    username = f"@{user.username}" if user.username else f"ID: {user.id} ({user.full_name})"

    text = (
        "🔥 <b>Новая заявка на сайт!</b>\n\n"
        f"👤 <b>Клиент:</b> {username}\n"
        f"📌 <b>Тип:</b> {PROJECT_TYPES.get(data.get('project_type'))}\n"
        f"🎨 <b>Стиль:</b> {STYLES.get(data.get('style'))}\n"
        f"⚙️ <b>Опции:</b> {feats_str}\n"
        f"⏱ <b>Сроки:</b> {DEADLINES.get(data.get('deadline'))}\n"
        f"💰 <b>Бюджет:</b> {BUDGETS.get(data.get('budget'))}\n\n"
        f"💬 <b>Комментарий:</b>\n{comment_text}"
    )
    await bot.send_message(ADMIN_ID, text, parse_mode="HTML")


@dp.callback_query(OrderFlow.comment, F.data == "send_no_comment")
async def finish_no_comment(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await send_lead(callback.from_user, data, "Без комментария")
    await state.clear()
    await callback.message.edit_text(
        "Заявка улетела @numbwayy! Он скоро свяжется с тобой в личке 🙌"
    )
    await callback.answer()


@dp.message(OrderFlow.comment)
async def finish_with_comment(message: Message, state: FSMContext):
    data = await state.get_data()
    await send_lead(message.from_user, data, message.text or "Без текста")
    await state.clear()
    await message.answer(
        "Готово! Заявка и комментарий отправлены @numbwayy. Скоро напишет тебе в личку 🙌"
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

