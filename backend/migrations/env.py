from alembic import context
from backend.db import engine, m

with engine.connect() as conn:
    context.configure(connection=conn, target_metadata=m)
    with context.begin_transaction():
        context.run_migrations()
