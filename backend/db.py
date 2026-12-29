import os
from sqlalchemy import create_engine, select, func
from .schema import *

engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)


def rows(c, t, *filters):
    return [
        dict(x)
        for x in c.execute(
            select(t).where(*filters).order_by(t.c.created.desc())
        ).mappings()
    ]


def one(c, t, key):
    return next(iter(rows(c, t, t.c.id == key)), None)


def add(c, t, **kw):
    return c.execute(t.insert().values(**kw)).inserted_primary_key[0]
