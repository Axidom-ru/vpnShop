from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
import app.keyboards as kb
import logging


logger = logging.getLogger(__name__)

MAX_MESSAGE_LENGTH = 4000

async def safe_edit_message(callback: CallbackQuery, text: str, reply_markup=None):
    try:
        if len(text) > MAX_MESSAGE_LENGTH:
            text = text[:MAX_MESSAGE_LENGTH - 3] + "..."
        await callback.message.edit_text(text=text, reply_markup=reply_markup)
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            await callback.answer("Ошибка при обновлении сообщения")
            logger.exception("Ошибка edit_text: %s", e)
            raise e

async def show_catalogs(target, page: int = 0, admin: int = 0):
    text, markup = await kb.catalog_list_page(page, admin=admin)
    if isinstance(target, Message):
        await target.answer(text, reply_markup=markup)
        
    elif isinstance(target, CallbackQuery):
        await safe_edit_message(target, text, markup)