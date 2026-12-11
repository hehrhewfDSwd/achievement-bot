# -*- coding: utf-8 -*-
"""Локализация текстов интерфейса бота (ru/en)."""

DEFAULT_LANG = "ru"
SUPPORTED_LANGS = ("ru", "en")

DEFAULT_HEADER = {
    "ru": "Достижение получено!",
    "en": "Achievement obtained!",
}

DONE_CAPTION = {
    "ru": 'Готово! <tg-emoji emoji-id="5199480046963669703">😒</tg-emoji>',
    "en": 'Done! <tg-emoji emoji-id="5199480046963669703">😒</tg-emoji>',
}

INTRO_REQUIREMENTS = {
    "ru": (
        "Обязательное снаряжение для использования бота\n"
        '<tg-emoji emoji-id="5199487331228201687">😑</tg-emoji>'
        '<tg-emoji emoji-id="5199723331091185091">😡</tg-emoji>'
        '<tg-emoji emoji-id="5199525272969295109">🫢</tg-emoji>'
        '<tg-emoji emoji-id="5199479381243737880">🫠</tg-emoji>'
        '<tg-emoji emoji-id="5197184915224936083">🫣</tg-emoji>\n'
        "и подписаться на канал ниже:"
    ),
    "en": (
        "Required loadout to use this bot\n"
        '<tg-emoji emoji-id="5199487331228201687">😑</tg-emoji>'
        '<tg-emoji emoji-id="5199723331091185091">😡</tg-emoji>'
        '<tg-emoji emoji-id="5199525272969295109">🫢</tg-emoji>'
        '<tg-emoji emoji-id="5199479381243737880">🫠</tg-emoji>'
        '<tg-emoji emoji-id="5197184915224936083">🫣</tg-emoji>\n'
        "and subscribe to the channel below:"
    ),
}

CHANNEL_BUTTON = {"ru": "📢 Канал", "en": "📢 Channel"}

GREETING = {
    "ru": (
        "Привет! Давай создадим ачивку в стиле Minecraft "
        '<tg-emoji emoji-id="5778635281359965687">🏆</tg-emoji>\n\n'
        "Сначала выбери категорию иконки:"
    ),
    "en": (
        "Hey! Let's create a Minecraft-style achievement "
        '<tg-emoji emoji-id="5778635281359965687">🏆</tg-emoji>\n\n'
        "First, choose an icon category:"
    ),
}

CHOOSE_CATEGORY = {
    "ru": "Выбери категорию иконки:",
    "en": "Choose an icon category:",
}

CATEGORY_CAPTION = {
    "ru": "Категория: {category}\nВыбери номер иконки:",
    "en": "Category: {category}\nPick an icon number:",
}

ICON_CHOSEN = {
    "ru": (
        "Иконка выбрана: <b>{name}</b>\n\n"
        "Теперь пришли текст, который будет под заголовком «{header}» "
        "(например: «Найти любовь своей жизни»)."
    ),
    "en": (
        "Icon selected: <b>{name}</b>\n\n"
        "Now send the text that will appear under the header \"{header}\" "
        "(e.g. \"Find the love of your life\")."
    ),
}

NO_SLOT = {"ru": "Такого слота нет", "en": "No such slot"}

NO_ICON_YET = {
    "ru": "Сначала выбери иконку — напиши /start",
    "en": "Pick an icon first — send /start",
}

GENERATING = {"ru": "Генерирую картинку… ⏳", "en": "Generating the image… ⏳"}

GENERATION_FAILED = {
    "ru": "Не получилось сгенерировать картинку 😔\n{error}",
    "en": "Couldn't generate the image 😔\n{error}",
}

SEND_TEXT_PLEASE = {
    "ru": "Пришли текст сообщением, пожалуйста 🙂",
    "en": "Please send the text as a message 🙂",
}

FALLBACK = {
    "ru": "Напиши /start, чтобы создать ачивку.",
    "en": "Send /start to create an achievement.",
}

RESTART_BUTTON = {"ru": "Создать ещё одну", "en": "Create another one"}

BACK_TO_CATEGORIES_BUTTON = {"ru": "К категориям", "en": "To categories"}

CHOOSE_LANG = {
    "ru": "Выбери язык бота:",
    "en": "Choose the bot language:",
}

LANG_SET = {
    "ru": "Язык переключён на русский 🇷🇺",
    "en": "Language switched to English 🇬🇧",
}

LANG_BUTTON_RU = "🇷🇺 Русский"
LANG_BUTTON_EN = "🇬🇧 English"

SUB_GATE_TEXT = {
    "ru": "Чтобы пользоваться ботом, подпишись на канал ниже, а затем нажми «Я подписался»:",
    "en": "To use the bot, subscribe to the channel below, then tap \"I've subscribed\":",
}

SUB_CHECK_BUTTON = {"ru": "✅ Я подписался", "en": "✅ I've subscribed"}

SUB_STILL_NOT = {
    "ru": "Подписка не найдена 😔 Подпишись на канал и попробуй снова.",
    "en": "Subscription not found 😔 Subscribe to the channel and try again.",
}

SUB_CHECK_ERROR = {
    "ru": "Не удалось проверить подписку, попробуй ещё раз чуть позже.",
    "en": "Couldn't verify the subscription, please try again shortly.",
}


def t(lang: str, table: dict, **kwargs) -> str:
    """Достаёт строку из таблицы локализации по языку (с фолбэком на ru) и форматирует."""
    text = table.get(lang, table.get(DEFAULT_LANG))
    return text.format(**kwargs) if kwargs else text
