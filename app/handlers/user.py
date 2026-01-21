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

from app.utils.common import show_catalogs
import app.keyboards as kb
import app.database.requests as rq
import app.utils.xui_api as xui

router = Router()
MAX_MESSAGE_LENGTH = 4000
MAX_PHOTO_BYTES = 8 * 1024 * 1024  # 8 MB
MAX_ARTICLE_LEN = 30 
INBOUND_ID = 1

logger = logging.getLogger("bot")

#===== Команды =====
@router.message(CommandStart())
async def cmd_start(message: Message):
    try:
        user = await rq.get_user(message.from_user.id)
        if not user:
            await rq.set_user(message.from_user.id, message.from_user.first_name, message.from_user.username)
        # await user_profile(message)
        await message.answer("Чуваш VPN\n\nИнструкция", reply_markup=await kb.start_menu())

    except Exception:
        logger.exception("Ошибка в cmd_start для пользователя %s", message.from_user.id)
        await message.answer("Произошла внутренняя ошибка. Попробуйте позже.")


@router.callback_query(F.data.startswith("menu:"))
async def user_profile(callback: CallbackQuery):
    try:
        _, action, *args = callback.data.split(":")
        if action == "profile":
            user = await rq.get_user(callback.from_user.id)
            await callback.message.edit_text(f"ID: {user.id}\n\nEmail: {user.email if user.email == 'None' else 'Отсуствует'}", reply_markup=await kb.profile_menu())
        if action == "plans":
            await callback.message.edit_text("Вы покупаете подписку", reply_markup=await kb.tariff_plans(await rq.get_traficPlans()))
        if action == "sub":
            user = await rq.get_user(callback.from_user.id)
            trafic_id = user.trafic_id
            if trafic_id:
                trafic_plan = await rq.get_traficPlan(trafic_id)
                month_count = trafic_plan.month_count
            else:
                month_count = 0

            userVpn = await rq.get_userVpn(callback.from_user.id)
            if userVpn:
                if userVpn.expiry_time == 0:
                    expiry_time_str = "Бесконечно"
                else:
                    expiry_time = datetime.fromtimestamp(userVpn.expiry_time / 1000)
                    expiry_time_str = expiry_time.strftime("%d.%m.%Y %H:%M")

                sub_id = f"http://185.240.102.194:2096/kf36QerloDh5Ey/{userVpn.sub_id}"
                expiry_time = userVpn.expiry_time if userVpn.expiry_time != 0 else "Бесрочно"
            else:
                expiry_time = "Отсуствует подписка"
                sub_id = "Отсуствует подписка"

            await callback.message.edit_text(f"ID: {(await rq.get_user(callback.from_user.id)).id}\n\nТекущий план: {month_count if month_count != 0 else "Бесрочный"} {"месяц" if month_count != 0 else ""}\n\nДата окончания: {expiry_time}\n\nКлюч: {sub_id}", reply_markup=await kb.setting_sub())
    
        await callback.answer()
    except Exception:
        logger.exception("Ошибка в user_profile для пользователя %s", callback.from_user.id)
        await callback.message.answer("Произошла внутренняя ошибка. Попробуйте позже.")
    
    
@router.callback_query(F.data.startswith("plan:"))
async def plan_menu(callback: CallbackQuery):
    try:
        _, action, plan_id, *args = callback.data.split(":")
        if action == "info":
            trafic_plan = await rq.get_traficPlan(plan_id)
            await callback.message.edit_text(f"Тарифный план: {trafic_plan.month_count} {"мес." if trafic_plan.month_count != 0 else ""}\nЦена: {trafic_plan.price} руб", reply_markup=await kb.payment_method(plan_id, callback.from_user.id))
    except Exception:
        logger.exception("Ошибка в plan_menu для пользователя %s", callback.from_user.id)
        await callback.message.answer("Произошла внутренняя ошибка. Попробуйте позже.")
    
@router.message(Command("test"))
async def test(message: Message):
    userVpn = xui.get_or_create_client(message.from_user.id, 1, "test", 1)
    await rq.set_userVpn(userVpn.tg_id, userVpn.email, userVpn.enable, userVpn.expiry_time, userVpn.id, userVpn.sub_id)
    await message.answer(f"http://185.240.102.194:2096/kf36QerloDh5Ey/{userVpn.sub_id}")