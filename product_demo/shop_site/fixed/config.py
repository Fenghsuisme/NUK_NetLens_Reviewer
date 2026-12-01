"""小芳的手作商店：網站設定"""
import os

DATABASE_NAME = "shop_demo"
DATABASE_HOST = "localhost"
DATABASE_PORT = 5432
DATABASE_USER = "shop_admin"
DATABASE_PASSWORD = os.environ["DATABASE_PASSWORD"]

SHOP_NAME = "小芳的手作商店"
CONTACT_EMAIL = "service@example.com"
CURRENCY = "TWD"

SHIPPING_FEE = 80
FREE_SHIPPING_THRESHOLD = 1200
MAX_ITEMS_PER_ORDER = 20

ORDER_STATUS = {
    "pending": "待付款",
    "paid": "已付款",
    "shipped": "已出貨",
    "done": "已完成",
}


def database_url():
    return f"postgresql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"
