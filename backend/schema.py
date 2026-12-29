from sqlalchemy import (
    MetaData,
    Table,
    Column as C,
    String,
    JSON,
    Integer,
    ForeignKey,
    DateTime,
    func,
    Boolean,
    UniqueConstraint,
)
from uuid import uuid4

m = MetaData()


def table(name, *cols):
    return Table(
        name,
        m,
        C("id", String, primary_key=True, default=lambda: str(uuid4())),
        C(
            "created",
            DateTime(timezone=True),
            server_default=func.now(),
            nullable=False,
            index=True,
        ),
        *cols
    )


def ref(name, target, optional=False):
    return C(
        name,
        String,
        ForeignKey(target + ".id", ondelete="SET NULL" if optional else "CASCADE"),
        nullable=optional,
        index=True,
    )


def data(name="data"):
    return C(name, JSON, nullable=False)


def label(name="name"):
    return C(name, String, nullable=False)


agents = table(
    "agents", label(), label("version"), data(), UniqueConstraint("name", "version")
)
suites = table("suites", label(), data())
cases = table("scenarios", label(), ref("suite", "suites"), data())
batches = table("batches", data())
runs = table(
    "runs",
    ref("batch", "batches"),
    ref("agent", "agents", True),
    ref("scenario", "scenarios", True),
    ref("suite", "suites", True),
    data("snapshot"),
    C("status", String, index=True, nullable=False),
    C("started", DateTime(timezone=True)),
    C("ended", DateTime(timezone=True)),
    C("ms", Integer),
    C("cancel", Boolean, default=False),
    C("error", String),
)
events = table("events", ref("run", "runs"), label("status"))
steps = table(
    "steps",
    ref("run", "runs"),
    C("number", Integer),
    data(),
    UniqueConstraint("run", "number"),
)
results = table("results", ref("run", "runs"), data(), UniqueConstraint("run"))
reports = table("reports", data())
audit = table("audit", label("operation"), label("target"))
