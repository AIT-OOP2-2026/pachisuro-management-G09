from .db import db
from .user import User
from .machine import Machine
from .record import Record

MODELS = [
    User,
    Machine,
    Record,
]

def initialize_database():
    db.connect()
    db.create_tables(MODELS, safe=True)
    db.close()