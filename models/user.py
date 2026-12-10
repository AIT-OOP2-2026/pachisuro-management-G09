from peewee import CharField, Model
from .db import db


class User(Model):
    name = CharField()

    class Meta:
        database = db
        