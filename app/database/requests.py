# requests.py
import datetime
import logging
from typing import List, Optional

from sqlalchemy import select, delete, func, cast
from sqlalchemy.types import String
from sqlalchemy.exc import SQLAlchemyError

from app.database.models import async_session, User, Catalog, UserVpn, TraficPlan

logger = logging.getLogger("bot")


# ====================== ПОЛЬЗОВАТЕЛИ ======================
async def set_user(tg_id: int, name: str, username: Optional[str]):
    try:
        async with async_session() as session:
            user = await session.scalar(select(User).where(User.tg_id == tg_id))
            if not user:
                session.add(User(tg_id=tg_id, name=name, username=username))
                await session.commit()
    except SQLAlchemyError:
        logger.exception("Ошибка set_user for %s", tg_id)
        raise

async def set_userVpn(tg_id: int, email: str, enable: bool, expiry_time: int, vpn_id: int, sub_id: int):
    try:
        async with async_session() as session:
            existing_user = await session.scalar(select(UserVpn).where(UserVpn.vpn_id == vpn_id))

            if existing_user:
                existing_user.tg_id = tg_id
                existing_user.email = email
                existing_user.enable = enable
                existing_user.expiry_time = expiry_time
                existing_user.sub_id = sub_id
                logger.info(f"♻️ Обновлён существующий пользователь: {email} | {tg_id}")
            else:
                new_user = UserVpn(tg_id=tg_id, email=email, enable=enable, expiry_time=expiry_time, vpn_id=vpn_id, sub_id=sub_id)
                session.add(new_user)
                logger.info(f"📥 Добавлен новый пользователь: {email} | {tg_id}")

            await session.commit()

    except SQLAlchemyError:
        logger.exception("Ошибка set_userVpn for %s", tg_id)
        raise


async def get_user(tg_id: int) -> Optional[User]:
    async with async_session() as session:
        return await session.scalar(select(User).where(User.tg_id == tg_id))
    
async def get_userVpn(tg_id: int) -> Optional[User]:
    async with async_session() as session:
        return await session.scalar(select(UserVpn).where(UserVpn.tg_id == tg_id))
    
async def get_traficPlan(id: int) -> Optional[User]:
    async with async_session() as session:
        return await session.scalar(select(TraficPlan).where(TraficPlan.id == id))
    
async def get_traficPlans():
    async with async_session() as session:
        result = await session.scalars(select(TraficPlan))
        plans = result.all()
        return [[plan.id, plan.month_count, plan.price] for plan in plans]
    
async def get_usersVpn():
    async with async_session() as session:
        result = await session.scalars(select(UserVpn))
        return result.all()
    
    
async def get_admins(min_level: int = 1) -> List[int]:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.admin_lvl >= min_level))
        admins = result.scalars().all()
        return [admin.tg_id for admin in admins]