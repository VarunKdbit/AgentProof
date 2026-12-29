from .test_live import get, wait, post
from sdk.client import Client
import os, uuid


def test_http_versions():
    client = Client(os.environ["TOKEN"])
    name = "SDK " + uuid.uuid4().hex[:6]
    t = next(x["id"] for x in get("scenarios") if x["name"].startswith("Laptop"))
    scores = []
    for v in ("1.0", "2.0"):
        a = client.register(name, v)
        k = client.run(a["id"], t)
        wait(k)
        scores.append(get("analytics/agents")[a["id"]]["pass_rate"])
        assert client.result(k)["passed"] == (v == "1.0")
    assert scores == [100, 0]


def test_cancel():
    a = next(x for x in get("agents") if x["mode"] == "rules" and x["active"])
    t = next(x for x in get("scenarios") if x["behavior"] == "loop")
    key = post("executions", agent=a["id"], scenario=t["id"])["ids"][0]
    post("executions/" + key + "/cancel")
    assert wait(key)["status"] == "cancelled"
