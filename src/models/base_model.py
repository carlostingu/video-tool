from peewee import *
from .connection import db

class BaseModel(Model):
    class Meta:
        database = db