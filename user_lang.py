# -*- coding: utf-8 -*-
"""
Простое персистентное хранилище языка пользователя (ru/en).

Хранит данные в локальном JSON-файле рядом с ботом. Этого достаточно для
одного инстанса бота на Railway — файл переживает рестарт контейнера, но не
переживает пересоздание volume/редеплой с нуля. Если бот будет
масштабироваться на несколько инстансов или понадобится надёжное хранение —
стоит заменить на нормальную БД (Postgres/SQLite).
"""
import json
import logging
import os
import threading

from locales import DEFAULT_LANG, SUPPORTED_LANGS

_STORAGE_PATH = os.path.join(os.path.dirname(__file__), "data", "user_langs.json")
_lock = threading.Lock()
_cache: dict[str, str] | None = None


def _load() -> dict[str, str]:
    global _cache
    if _cache is not None:
        return _cache
    try:
        with open(_STORAGE_PATH, encoding="utf-8") as f:
            _cache = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        _cache = {}
    return _cache


def _save() -> None:
    os.makedirs(os.path.dirname(_STORAGE_PATH), exist_ok=True)
    try:
        with open(_STORAGE_PATH, "w", encoding="utf-8") as f:
            json.dump(_cache, f, ensure_ascii=False, indent=2)
    except OSError:
        logging.exception("Не удалось сохранить user_langs.json")


def get_lang(user_id: int) -> str | None:
    """Возвращает сохранённый язык пользователя или None, если ещё не выбирал."""
    with _lock:
        data = _load()
        return data.get(str(user_id))


def get_lang_or_default(user_id: int) -> str:
    return get_lang(user_id) or DEFAULT_LANG


def set_lang(user_id: int, lang: str) -> None:
    if lang not in SUPPORTED_LANGS:
        raise ValueError(f"Unsupported lang: {lang}")
    with _lock:
        data = _load()
        data[str(user_id)] = lang
        _save()
