from cryptobot import CryptoBotClient
from cryptobot.models import Asset

client = CryptoBotClient("53372:AAo2zlG5KeLWZKJf5YfCnrbGVLJl4d1CIf7", is_mainnet=False)

invoice = client.create_invoice(
    asset=Asset.USDT,
    amount=5,
    description="Оплата услуги"
)

print(invoice.bot_invoice_url)
