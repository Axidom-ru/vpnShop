import os
from sqlalchemy import String, BigInteger, Integer, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine
from dotenv import load_dotenv

# ====================== Загрузка конфигурации ======================
load_dotenv()
os.makedirs("data", exist_ok=True)

# ====================== Движок и сессии ======================
engine = create_async_engine(url=os.getenv('DB_URL'), echo=False)
async_session = async_sessionmaker(engine)

# ====================== Базовый класс ======================
class Base(AsyncAttrs, DeclarativeBase):
    pass

# ====================== МОДЕЛИ ======================

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=True)
    username: Mapped[str] = mapped_column(String(255), nullable=True)
    email: Mapped[str] = mapped_column(String(255), nullable=True)
    trafic_id: Mapped[int] = mapped_column(Integer, ForeignKey("trafic_plan.id"), nullable=True)
    admin_lvl: Mapped[int] = mapped_column(default=0, nullable=False)
    vip_lvl: Mapped[int] = mapped_column(default=0, nullable=False)

    def __repr__(self):
        return f"<User id={self.id} tg_id={self.tg_id}>"


class Catalog(Base):
    __tablename__ = 'catalogs'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=True)
    activate: Mapped[bool] = mapped_column(Boolean, nullable=True)
    prise: Mapped[int] = mapped_column(Integer, default=0)
    country: Mapped[str] = mapped_column(String(255), nullable=True)
    text: Mapped[str] = mapped_column(String(), nullable=True)

    def __repr__(self):
        return f"<Catalog id={self.id} name={self.name}>"


class UserVpn(Base):
    __tablename__ = 'users_vpn'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=True)
    enable: Mapped[bool] = mapped_column(Boolean, nullable=True)
    expiry_time: Mapped[int] = mapped_column(Integer, nullable=True)
    vpn_id: Mapped[str] = mapped_column(String(255), nullable=True)
    sub_id: Mapped[str] = mapped_column(String(255), nullable=True)

    def __repr__(self):
        return f"<UserVpn id={self.id} tg_id={self.tg_id}>"
    
    
class TraficPlan(Base):
    __tablename__ = 'trafic_plan'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    month_count: Mapped[int] = mapped_column(Integer, nullable=True)
    price: Mapped[int] = mapped_column(Integer, nullable=True)
    enable: Mapped[bool] = mapped_column(Boolean, nullable=True)

    def __repr__(self):
        return f"<TraficPlan id={self.id}>"


# ====================== ФУНКЦИЯ СОЗДАНИЯ ТАБЛИЦ ======================
async def async_main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
