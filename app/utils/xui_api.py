from py3xui import AsyncApi, Client
import urllib3
import uuid
from datetime import datetime, timedelta
import secrets
import string
import logging

logger = logging.getLogger("bot")

ALPHABET = string.ascii_lowercase + string.digits  # a-z0-9

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HOST_URL = "https://185.240.102.194:28447/hfCOQ36QqlqwM9O/"
USERNAME = "kutia"
PASSWORD = "AxidomRus-2102"     


def generate_sub_id(length: int = 16) -> str:
    return ''.join(secrets.choice(ALPHABET) for _ in range(length))


async def startup_api() -> AsyncApi:
    api = AsyncApi(
        host=HOST_URL,
        username=USERNAME,
        password=PASSWORD,
        use_tls_verify=False
    )
    await api.login()
    return api

async def get_clients(inbound_id: int) -> list[dict]:
    api = await startup_api()
    inbound = await api.inbound.get_by_id(inbound_id)
    clients_data = inbound.settings.clients or []

    clients_info = []
    for client in clients_data:
        clients_info.append({
            "tg_id": client.tg_id or None,
            "email": client.email,
            "enable": client.enable,
            "expiry_time": client.expiry_time,
            "id": client.id,
            "sub_id": client.sub_id
        })

    return clients_info


async def get_or_create_client(tg_id: int, inbound_id: int, email: str, days: int):
    api = await startup_api()
    inbound = await api.inbound.get_by_id(inbound_id)

    if inbound.settings.clients is None:
        inbound.settings.clients = []

    now_ms = int(datetime.now().timestamp() * 1000)
    add_ms = days * 24 * 60 * 60 * 1000

    for client in inbound.settings.clients:
        if client.email == email:
            if client.expiry_time > now_ms:
                client.expiry_time += add_ms
            else:
                client.expiry_time = now_ms + add_ms

            client.enable = True

            await api.inbound.update(inbound_id, inbound)
            return client

    expiry_time = now_ms + add_ms

    new_client = Client(
        id=str(uuid.uuid4()),
        email=email,
        enable=True,
        flow="xtls-rprx-vision",
        subId=generate_sub_id(),
        tgId=tg_id,
        expiry_time=expiry_time
    )

    inbound.settings.clients.append(new_client)
    await api.inbound.update(inbound_id, inbound)

    return new_client

if __name__ == "__main__":
    # a=get_or_create_client(1033291215, 1, "test", 2)
    # print(a)
    pass