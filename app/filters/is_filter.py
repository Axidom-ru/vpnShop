from aiogram.filters import BaseFilter
from aiogram.types import Message
from app.database.requests import get_admins

class IsAdmin(BaseFilter):
    def __init__(self, min_level: int = 1):
        self.min_level = min_level

    async def __call__(self, message: Message) -> bool:
        admins = await get_admins(self.min_level)
        return message.from_user.id in admins
