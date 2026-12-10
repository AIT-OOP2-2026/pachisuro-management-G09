from peewee import Model, ForeignKeyField, DateField, IntegerField
from .db import db
from .user import User
from .machine import Machine


class Record(Model):
    """収支記録：どのユーザーが、いつ、どの機種で、いくら使って、いくら回収したか"""
    user = ForeignKeyField(User, backref='records')
    machine = ForeignKeyField(Machine, backref='records')
    date = DateField()
    investment = IntegerField()  # 投資額（円）
    payout = IntegerField()      # 回収額（円）

    class Meta:
        database = db

    @property
    def balance(self):
        """収支（回収額 − 投資額）。DBには保存せず、表示のたびに計算する"""
        return self.payout - self.investment