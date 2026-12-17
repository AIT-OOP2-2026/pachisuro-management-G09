from peewee import CharField, Model
from .db import db


class User(Model):
    name = CharField()

    class Meta:
        database = db

    @property
    def total_investment(self):
        return sum(record.investment for record in self.records)

    @property
    def total_payout(self):
        return sum(record.payout for record in self.records)

    @property
    def total_balance(self):
        return self.total_payout - self.total_investment
