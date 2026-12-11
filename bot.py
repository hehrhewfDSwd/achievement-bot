# -*- coding: utf-8 -*-
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, Router, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode, ButtonStyle
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
# -*- coding: utf-8 -*-
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, Router, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, CallbackQuery, BufferedInputFile, InputMediaPhoto, ReactionTypeEmoji

from items_data import CATEGORIES, ITEM_NAMES, CATEGORY_LIST, CATEGORY_NAMES
from keyboards import (
    categories_keyboard,
    icons_grid_keyboard,
    restart_keyboard,
    lang_keyboard,
    sub_gate_keyboard,
    PAGE_SIZE,
)
from image_generator import generate_achievement, generate_achievement_sticker, generate_icon_grid
from locales import t, DEFAULT_LANG
import locales as L
from user_lang import get_lang, get_lang_or_default, set_lang
from subscription_checker import is_subscribed_to_all

REQUIRED_CHANNELS = ["@InfoAboutQQ"]

logging.basicConfig(level=logging.INFO)
router = Router()

REACTION_EMOJI = "🏆"


@router.message.outer_middleware()
async def react_with_emoji(handler, event: Message, data):
    """Ставит эмодзи-реакцию на каждое входящее сообщение пользователя.
    Кастомные (Premium) эмодзи-реакции в личных чатах недоступны ботам в принципе —
    Bot API разрешает их только если реакцию такой же кастомной эмодзи уже поставил
    Premium-пользователь, либо если её явно разрешил админ группы/канала. В личке
    ни того, ни другого нет, поэтому используется обычная эмодзи из разрешённого набора."""
    try:
        await event.bot.set_message_reaction(
            chat_id=event.chat.id,
            message_id=event.message_id,
            reaction=[ReactionTypeEmoji(emoji=REACTION_EMOJI)],
        )
    except Exception:
        logging.exception("Не удалось поставить реакцию на сообщение")
    return await handler(event, data)


class AchievementFSM(StatesGroup):
    choosing_lang = State()
    checking_sub = State()
    choosing_icon = State()
    waiting_description = State()


def _page_items(cat_idx: int, page: int) -> list[str]:
    slug = CATEGORY_LIST[cat_idx]
    items = CATEGORIES[slug]
    start = page * PAGE_SIZE
    return items[start:start + PAGE_SIZE]


async def _send_grid(message_or_call, cat_idx: int, page: int, edit: bool, lang: str):
    slug = CATEGORY_LIST[cat_idx]
    category_name = CATEGORY_NAMES[slug].get(lang, CATEGORY_NAMES[slug][DEFAULT_LANG])
    page_items = _page_items(cat_idx, page)
    png = generate_icon_grid(page_items, ITEM_NAMES[lang])
    photo = BufferedInputFile(png, filename="grid.png")
    kb = icons_grid_keyboard(cat_idx, page, len(page_items), lang=lang)
    caption = t(lang, L.CATEGORY_CAPTION, category=category_name)

    if edit:
        await message_or_call.message.edit_media(
            media=InputMediaPhoto(media=photo, caption=caption),
            reply_markup=kb,
        )
    else:
        await message_or_call.answer_photo(photo, caption=caption, reply_markup=kb)


async def _send_intro(message: Message, lang: str):
    await message.answer(
        t(lang, L.GREETING),
        reply_markup=categories_keyboard(lang),
    )


async def _check_subscription(user_id: int, username: str | None) -> bool:
    try:
        return await is_subscribed_to_all(user_id, REQUIRED_CHANNELS, username=username)
    except Exception:
        logging.exception("Ошибка обращения к сервису проверки подписки")
        # fail-open: если сервис недоступен — не блокируем пользователя
        return True


async def _start_flow(message: Message, state: FSMContext, lang: str, user_id: int, username: str | None):
    subscribed = await _check_subscription(user_id, username)
    if not subscribed:
        await state.set_state(AchievementFSM.checking_sub)
        await message.answer(t(lang, L.INTRO_REQUIREMENTS), reply_markup=sub_gate_keyboard(lang))
        return

    await state.set_state(AchievementFSM.choosing_icon)
    await _send_intro(message, lang)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    lang = get_lang(message.from_user.id)

    if lang is None:
        await state.set_state(AchievementFSM.choosing_lang)
        await message.answer(t(DEFAULT_LANG, L.CHOOSE_LANG), reply_markup=lang_keyboard())
        return

    await _start_flow(message, state, lang, message.from_user.id, message.from_user.username)


@router.message(Command("lang"))
async def cmd_lang(message: Message, state: FSMContext):
    lang = get_lang_or_default(message.from_user.id)
    await state.set_state(AchievementFSM.choosing_lang)
    await message.answer(t(lang, L.CHOOSE_LANG), reply_markup=lang_keyboard())


@router.callback_query(F.data.startswith("setlang:"))
async def cb_set_lang(call: CallbackQuery, state: FSMContext):
    lang = call.data.split(":", 1)[1]
    set_lang(call.from_user.id, lang)
    await call.answer(t(lang, L.LANG_SET))
    await call.message.delete()

    await _start_flow(call.message, state, lang, call.from_user.id, call.from_user.username)


@router.callback_query(F.data == "check_sub")
async def cb_check_sub(call: CallbackQuery, state: FSMContext):
    lang = get_lang_or_default(call.from_user.id)
    subscribed = await _check_subscription(call.from_user.id, call.from_user.username)
    if not subscribed:
        await call.answer(t(lang, L.SUB_STILL_NOT), show_alert=True)
        return

    await call.answer()
    await call.message.delete()
    await state.set_state(AchievementFSM.choosing_icon)
    await _send_intro(call.message, lang)


@router.callback_query(F.data == "restart")
async def cb_restart(call: CallbackQuery, state: FSMContext):
    lang = get_lang_or_default(call.from_user.id)
    await state.clear()
    await state.set_state(AchievementFSM.choosing_icon)
    await call.message.answer(t(lang, L.CHOOSE_CATEGORY), reply_markup=categories_keyboard(lang))
    await call.answer()


@router.callback_query(F.data.startswith("cat:"))
async def cb_choose_category(call: CallbackQuery, state: FSMContext):
    lang = get_lang_or_default(call.from_user.id)
    cat_idx = int(call.data.split(":", 1)[1])
    await call.message.delete()
    await _send_grid(call.message, cat_idx, page=0, edit=False, lang=lang)
    await call.answer()


@router.callback_query(F.data.startswith("gpage:"))
async def cb_page(call: CallbackQuery):
    lang = get_lang_or_default(call.from_user.id)
    _, cat_idx, page = call.data.split(":")
    await _send_grid(call, int(cat_idx), int(page), edit=True, lang=lang)
    await call.answer()


@router.callback_query(F.data == "back_to_cats")
async def cb_back_to_cats(call: CallbackQuery):
    lang = get_lang_or_default(call.from_user.id)
    await call.message.delete()
    await call.message.answer(t(lang, L.CHOOSE_CATEGORY), reply_markup=categories_keyboard(lang))
    await call.answer()


@router.callback_query(F.data == "noop")
async def cb_noop(call: CallbackQuery):
    await call.answer()


@router.callback_query(F.data.startswith("pick:"))
async def cb_pick_icon(call: CallbackQuery, state: FSMContext):
    lang = get_lang_or_default(call.from_user.id)
    _, cat_idx, page, slot = call.data.split(":")
    page_items = _page_items(int(cat_idx), int(page))
    slot = int(slot)
    if slot >= len(page_items):
        await call.answer(t(lang, L.NO_SLOT), show_alert=True)
        return
    item_id = page_items[slot]
    name = ITEM_NAMES[lang].get(item_id, item_id)

    await state.update_data(item_id=item_id)
    await state.set_state(AchievementFSM.waiting_description)

    await call.message.delete()
    await call.message.answer(t(lang, L.ICON_CHOSEN, name=name, header=t(lang, L.DEFAULT_HEADER)))
    await call.answer()


@router.message(AchievementFSM.waiting_description, F.text)
async def msg_description(message: Message, state: FSMContext):
    lang = get_lang_or_default(message.from_user.id)
    data = await state.get_data()
    item_id = data.get("item_id")
    description = message.text.strip()

    if not item_id:
        await message.answer(t(lang, L.NO_ICON_YET))
        await state.clear()
        return

    header = t(lang, L.DEFAULT_HEADER)
    wait_msg = await message.answer(t(lang, L.GENERATING))
    try:
        png_bytes = generate_achievement(header, description, item_id)
        photo = BufferedInputFile(png_bytes, filename="achievement.png")
        await message.answer_photo(
            photo,
            caption=t(lang, L.DONE_CAPTION),
            reply_markup=restart_keyboard(lang),
        )

        try:
            sticker_bytes = generate_achievement_sticker(header, description, item_id)
            sticker_file = BufferedInputFile(sticker_bytes, filename="achievement.webp")
            await message.answer_sticker(sticker_file)
        except Exception:
            logging.exception("Ошибка генерации стикера (фото уже отправлено, не критично)")
    except Exception as e:
        logging.exception("Ошибка генерации ачивки")
        await message.answer(t(lang, L.GENERATION_FAILED, error=e))
    finally:
        await wait_msg.delete()

    await state.clear()


@router.message(AchievementFSM.waiting_description)
async def msg_description_wrong_type(message: Message):
    lang = get_lang_or_default(message.from_user.id)
    await message.answer(t(lang, L.SEND_TEXT_PLEASE))


@router.message()
async def fallback(message: Message):
    lang = get_lang_or_default(message.from_user.id)
    await message.answer(t(lang, L.FALLBACK))


async def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise RuntimeError("Не задан BOT_TOKEN в переменных окружения")

    bot = Bot(token=token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
