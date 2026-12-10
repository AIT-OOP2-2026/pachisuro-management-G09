
from peewee import SqliteDatabase
from .db import db
from .user import User
from .product import Product
from .order import Order
from .machine import Machine

# モデルのリスト
MODELS = [
    User,
    Product,
    Order,
    Machine,
]

# データベースの初期化関数
def initialize_database():
    db.connect()
    db.create_tables(MODELS, safe=True)
    db.close()
