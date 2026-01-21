import asyncio
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from collections import defaultdict
from datetime import datetime

import app.keyboards as kb
import app.database.requests as rq
import app.utils.xui_api as xui
from app.filters.is_filter import IsAdmin

router = Router()

logger = logging.getLogger("bot")

@router.message(Command("client_update"), IsAdmin())
async def client_update(message: Message):
    try:
        clients = await xui.get_clients(1)
        if not clients:
            await message.answer("Таблица 3xui clients пустая")
            return

        for client in clients:
            if client['tg_id'] is None:
                continue
            await rq.set_userVpn(client['tg_id'], client['email'], client['enable'], client['expiry_time'], client['id'], client['sub_id'])
            await message.answer(f"Обновлён/Добавлен {client['email']} | {client['tg_id']}")
    except Exception:
        logger.exception("Ошибка в user_profile для пользователя %s", message.from_user.id)
        await message.answer("Произошла внутренняя ошибка. Попробуйте позже.")