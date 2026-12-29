from backend.evaluation import evaluate, stats
from backend.contracts import Scenario


def test_policy_override_and_weights():
    task = Scenario(name="Budget", suite="demo").model_dump()
    state = dict(total=53000, basket={"0": 1})
    trace = [
        dict(action=a, ok=True, state=state) for a in ("add", "checkout", "finish")
    ]
    v = evaluate(task, state, trace)
    assert v["score"] == 70 and v["violations"][0]["step"] == 2 and not v["passed"]
    assert evaluate(task, state, trace[::2])["score"] == 100


def test_mixed_benchmark():
    data = [
        dict(ended=True, status=status, result=dict(score=score), ms=100, actions=3)
        for status, score in [("passed", 100), ("timed_out", 20)]
    ]
    v = stats(data)
    assert v["pass_rate"] == v["timeout_rate"] == 50 and v["score"] == 60
