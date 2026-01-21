from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from typing import Tuple
from urllib.parse import quote_plus
import app.database.requests as rq

async def start_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="Оформить подписку", callback_data=f"menu:plans:")
    builder.button(text="Профиль", callback_data=f"menu:profile:")
    builder.adjust(1)
    return builder.as_markup()

async def profile_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="Оформить подписку", callback_data="menu:plans:")
    builder.button(text="Управление подпиской", callback_data="menu:sub:")
    builder.adjust(1)
    return builder.as_markup()

async def setting_sub():
    builder = InlineKeyboardBuilder()
    builder.button(text="Продлить подписку", callback_data="menu:plans:")
    builder.button(text="Назад", callback_data="menu:profile:")
    builder.adjust(1)
    return builder.as_markup()

async def tariff_plans(trafic_plans):
    builder = InlineKeyboardBuilder()
    for plan in trafic_plans:
        plan_id, month_count, price = plan
        if month_count != 0:
            builder.button(
                text=f"{month_count} месяц {price} руб",
                callback_data=f"plan:info:{plan_id}:"
            )
    builder.button(text="Назад", callback_data="menu:profile:")
    builder.adjust(1)
    return builder.as_markup()

async def payment_method(plan_id, user_id):
    builder = InlineKeyboardBuilder()
    builder.button(text="Карта", callback_data=f"pay:card:{plan_id}:")
    builder.button(text="CryptoBot", callback_data=f"pay:card:{plan_id}:{user_id}")
    builder.button(text="Назад", callback_data="menu:plans:")
    builder.adjust(1)
    return builder.as_markup()