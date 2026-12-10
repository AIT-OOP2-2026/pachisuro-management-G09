from peewee import SqliteDatabase
from .db import db
from .user import User
from .product import Product
from .order import Order
from .record import Record

MODELS = [
    User,
    Product,
    Order,
    Record,
]

def initialize_database():
    db.connect()
    db.create_tables(MODELS, safe=True)
    db.close()