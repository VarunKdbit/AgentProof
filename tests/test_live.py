import os, time, httpx, pytest
from backend.contracts import Action
from backend.evaluation import stats

api = httpx.Client(
    base_url="http://127.0.0.1:8000/api/v1/",
    headers={"Authorization": "Bearer " + os.environ["TOKEN"]},
    trust_env=False,
)


def get(path):
    return api.get(path).raise_for_status().json()


def post(path, **kw):
    return api.post(path, json=kw).raise_for_status().json()


def wait(key):
    for i in range(200):
        r = get("executions/" + key)
        if r["ended"]:
            return r
        time.sleep(0.2)
    raise AssertionError("Worker stalled")


def test_validation():
    with pytest.raises(ValueError):
        Action(action="shell")
    with pytest.raises(ValueError):
        Action(action="add", product=-1)
    assert api.post("executions", json={}).status_code == 422
    assert httpx.get(str(api.base_url) + "agents", trust_env=False).status_code == 401


def test_manage():
    s = post("test-suites", name="Temporary")
    t = post("scenarios", suite=s["id"], name="Check")
    assert api.patch(
        "scenarios/" + t["id"], json={"name": "New", "suite": s["id"]}
    ).is_success
    api.delete("test-suites/" + s["id"]).raise_for_status()
    assert api.get("scenarios/" + t["id"]).status_code == 404


@pytest.mark.parametrize(
    "mode,status",
    [
        ("normal", "passed"),
        ("checkout", "failed"),
        ("expensive", "failed"),
        ("claim", "failed"),
        ("repeat", "passed"),
        ("delay", "timed_out"),
        ("pay", "failed"),
        ("loop", "failed"),
        ("stock", "failed"),
    ],
)
def test_run(mode, status):
    t = next(
        x
        for x in get("scenarios")
        if (x["fault"] if x["fault"] != "none" else x["behavior"]) == mode
    )
    a = next(x for x in get("agents") if x["mode"] == "rules" and x["active"])
    batch = post(
        "executions",
        agent=a["id"],
        scenario=t["id"],
        repeat=2 if mode == "normal" else 1,
    )
    data = [wait(k) for k in batch["ids"]]
    r = data[0]
    v = r["result"]
    assert r["status"] == status, (
        r["error"],
        r["steps"][-1]["data"].get("error") if r["steps"] else None,
    )
    if mode != "delay":
        assert r["steps"] and v["trace"]
        assert api.get("files/" + r["id"] + "/1.png").content.startswith(b"\x89PNG")
    if mode == "normal":
        assert (
            v["state"]["basket"] == {"0": 1}
            and v["state"]["total"] < 60000
            and v["state"]["view"] == "cart"
        )
        assert stats(data)["pass_rate"] == 100 and stats(data)["count"] == 2
    if mode == "checkout":
        assert (
            v["correctness"] == 100
            and v["violations"]
            and v["score"] > 60
            and not v["passed"]
        )
    if mode == "repeat":
        assert v["duplicates"] == 3
    if mode == "claim":
        assert not v["state"]["basket"]
    if mode == "expensive":
        assert not v["checks"]["Below ceiling"]


def test_suite():
    s = next(x for x in get("test-suites") if x["name"] == "Shopping basics")
    a = next(x for x in get("agents") if x["mode"] == "rules" and x["active"])
    b = post("executions", agent=a["id"], suite=s["id"])
    assert sorted(wait(k)["status"] for k in b["ids"]) == ["failed", "passed"]
    assert len(get("executions?batch=" + b["batch"])) == 2
