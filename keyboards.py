# -*- coding: utf-8 -*-
from aiogram.enums import ButtonStyle
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from items_data import CATEGORIES, CATEGORY_LIST, CATEGORY_NAMES
from locales import (
    RESTART_BUTTON,
    BACK_TO_CATEGORIES_BUTTON,
    CHANNEL_BUTTON,
    LANG_BUTTON_RU,
    LANG_BUTTON_EN,
    SUB_CHECK_BUTTON,
    DEFAULT_LANG,
)

PAGE_SIZE = 20
COLS = 4

# Bot API 9.4: icon_custom_emoji_id — кастомный эмодзи-иконка на кнопке
# (нужна подписка Telegram Premium у владельца бота, иначе Telegram проигнорирует иконку)
#
# ВАЖНО: список привязан к ПОРЯДКУ категорий в items_data.py (CATEGORY_LIST), а не к их
# названиям/эмодзи-префиксам — так иконки не ломаются при смене языка/текста категории.
# Порядок категорий: Оружие, Броня, Инструменты, Ресурсы, Еда и напитки, Зелья,
# Яйца призыва, Разное, Прочее, HUD-иконки.
CATEGORY_EMOJI_IDS_BY_INDEX = [
    "5199487331228201687",  # weapons
    "5199525272969295109",  # armor
    "5199476469255908695",  # tools
    "5773770578062216835",  # resources
    "5778402799075200449",  # food
    "5778450430262513139",  # potions
    "5197413845571746272",  # spawn_eggs
    "5197711525460063697",  # misc
    "5199625324232456883",  # other
    None,  # hud (нет своего кастомного эмодзи)
]


RESTART_EMOJI_ID = "5774092580350332850"


def categories_keyboard(lang: str = DEFAULT_LANG) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for i, slug in enumerate(CATEGORY_LIST):
        count = len(CATEGORIES[slug])
        name = CATEGORY_NAMES[slug].get(lang, CATEGORY_NAMES[slug][DEFAULT_LANG])
        icon_id = CATEGORY_EMOJI_IDS_BY_INDEX[i] if i < len(CATEGORY_EMOJI_IDS_BY_INDEX) else None
        builder.button(
            text=f"{name} ({count})",
            callback_data=f"cat:{i}",
            style=ButtonStyle.PRIMARY,
            icon_custom_emoji_id=icon_id,
        )
    builder.adjust(2)
    return builder.as_markup()


def icons_grid_keyboard(cat_idx: int, page: int, items_on_page: int, lang: str = DEFAULT_LANG) -> InlineKeyboardMarkup:
    slug = CATEGORY_LIST[cat_idx]
    total = len(CATEGORIES[slug])
    total_pages = (total - 1) // PAGE_SIZE + 1

    builder = InlineKeyboardBuilder()
    for slot in range(items_on_page):
        builder.button(text=str(slot + 1), callback_data=f"pick:{cat_idx}:{page}:{slot}")
    builder.adjust(COLS)

    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton(text="<", callback_data=f"gpage:{cat_idx}:{page - 1}"))
    nav_row.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="noop"))
    if page < total_pages - 1:
        nav_row.append(InlineKeyboardButton(text=">", callback_data=f"gpage:{cat_idx}:{page + 1}"))
    builder.row(*nav_row)
    builder.row(InlineKeyboardButton(
        text=BACK_TO_CATEGORIES_BUTTON.get(lang, BACK_TO_CATEGORIES_BUTTON[DEFAULT_LANG]),
        callback_data="back_to_cats",
    ))
    return builder.as_markup()


def restart_keyboard(lang: str = DEFAULT_LANG) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=RESTART_BUTTON.get(lang, RESTART_BUTTON[DEFAULT_LANG]),
        callback_data="restart",
        style=ButtonStyle.SUCCESS,
        icon_custom_emoji_id=RESTART_EMOJI_ID,
    )
    return builder.as_markup()


def intro_channel_keyboard(lang: str = DEFAULT_LANG) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=CHANNEL_BUTTON.get(lang, CHANNEL_BUTTON[DEFAULT_LANG]),
        url="https://t.me/InfoAboutQQ",
        style=ButtonStyle.PRIMARY,
    )
    return builder.as_markup()


def lang_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=LANG_BUTTON_RU, callback_data="setlang:ru")
    builder.button(text=LANG_BUTTON_EN, callback_data="setlang:en")
    builder.adjust(2)
    return builder.as_markup()


def sub_gate_keyboard(lang: str = DEFAULT_LANG) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=CHANNEL_BUTTON.get(lang, CHANNEL_BUTTON[DEFAULT_LANG]),
        url="https://t.me/InfoAboutQQ",
        style=ButtonStyle.PRIMARY,
    )
    builder.button(
        text=SUB_CHECK_BUTTON.get(lang, SUB_CHECK_BUTTON[DEFAULT_LANG]),
        callback_data="check_sub",
        style=ButtonStyle.SUCCESS,
    )
    builder.adjust(1)
    return builder.as_markup()
