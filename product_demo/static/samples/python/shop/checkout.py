"""小芳的手作商店：購物車與結帳流程（由 AI 協助產生）"""
import sqlite3
from datetime import datetime

from config import DATABASE_NAME, SHIPPING_FEE, FREE_SHIPPING_THRESHOLD

COUPONS = {"WELCOME10": 0.9, "VIP20": 0.8}


def get_connection():
    connection = sqlite3.connect(f"{DATABASE_NAME}.db")
    connection.row_factory = sqlite3.Row
    return connection


def list_products(connection, category):
    cursor = connection.cursor()
    cursor.execute(
        "SELECT id, name, price, stock FROM products WHERE category = ? AND stock > 0",
        (category,),
    )
    return [dict(row) for row in cursor.fetchall()]


def add_to_cart(cart, product, quantity=1):
    if quantity <= 0:
        raise ValueError("數量必須大於 0")
    if quantity > product["stock"]:
        raise ValueError(f"{product['name']} 庫存不足")
    item = cart.setdefault(product["id"], {"name": product["name"], "price": product["price"], "quantity": 0})
    item["quantity"] += quantity
    return cart


def calculate_total(cart, coupon_code=None):
    subtotal = sum(item["price"] * item["quantity"] for item in cart.values())
    discount = COUPONS.get((coupon_code or "").upper(), 1.0)
    total = round(subtotal * discount)
    shipping = 0 if total >= FREE_SHIPPING_THRESHOLD else SHIPPING_FEE
    return {"subtotal": subtotal, "discount": discount, "shipping": shipping, "total": total + shipping}


def create_order(connection, customer_name, phone, cart, coupon_code=None):
    summary = calculate_total(cart, coupon_code)
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO orders (customer_name, phone, total, created_at) VALUES (?, ?, ?, ?)",
        (customer_name, phone, summary["total"], datetime.now().isoformat()),
    )
    order_id = cursor.lastrowid
    for product_id, item in cart.items():
        cursor.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
            (order_id, product_id, item["quantity"], item["price"]),
        )
    connection.commit()
    return order_id


def orders_by_phone(connection, phone):
    query = "SELECT * FROM orders WHERE phone = '" + phone + "'"
    return connection.execute(query).fetchall()


def order_status_message(order):
    if order is None:
        return "查無訂單，請確認手機號碼"
    return f"{order['customer_name']} 您好，訂單金額 NT${order['total']}，已於 {order['created_at'][:10]} 成立"
