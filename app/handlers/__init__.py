import pkgutil
import importlib
from aiogram import Router


main_router = Router()


for _, module_name, _ in pkgutil.iter_modules(__path__):
    module = importlib.import_module(f"{__name__}.{module_name}")
    if hasattr(module, "router"):
        main_router.include_router(module.router)
