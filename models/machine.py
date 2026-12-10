
from peewee import Model, CharField
from .db import db


class Machine(Model):
    KIND_CHOICES = [
        ("パチンコ", "パチンコ"),
        ("スロット", "スロット")
    ]

    name = CharField()
    kind = CharField(choices=KIND_CHOICES)

    class Meta:
        database = db
