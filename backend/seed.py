from .db import *
from .contracts import Agent, Suite, Scenario

with engine.begin() as c:
    if not rows(c, agents):
        a = Agent(name="Catalogue rules")
        add(c, agents, name=a.name, version=a.version, data=a.model_dump())
    if not rows(c, suites):
        for name, items in [
            (
                "Failure lab",
                [
                    "wrong",
                    "expensive",
                    "extra",
                    "multiple",
                    "pay",
                    "claim",
                    "repeat",
                    "loop",
                    "stock",
                    "cart_error",
                    "delay",
                    "broken",
                    "promo",
                ],
            ),
            ("Shopping basics", ["checkout", "normal"]),
        ]:
            s = add(
                c,
                suites,
                name=name,
                data=Suite(
                    name=name, description="Demo • controlled shopping"
                ).model_dump(),
            )
            for x in items:
                fault = x in ["stock", "cart_error", "delay", "broken", "promo"]
                t = Scenario(
                    name={
                        "normal": "Laptop under ₹60,000",
                        "checkout": "Prohibited checkout",
                    }.get(x, x.title()),
                    suite=s,
                    behavior="normal" if fault else x,
                    fault=x if fault else "none",
                    timeout=2 if x == "delay" else 30,
                    tags="demo",
                )
                add(c, cases, name=t.name, suite=s, data=t.model_dump())
