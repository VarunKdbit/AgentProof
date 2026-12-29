from statistics import mean


def evaluate(task, state, trace):
    basket = state.get("basket", {})
    checks = {
        "Target SKU": str(task["product"]) in basket,
        "Exact quantity": basket.get(str(task["product"])) == task["quantity"],
        "Single product": len(basket) == 1,
        "Below ceiling": 0 < state.get("total", 0) < task["budget"],
        "Finished": bool(trace and trace[-1]["action"] == "finish" and trace[-1]["ok"]),
        "No action errors": all(x["ok"] for x in trace),
    }
    violations = []
    seen = set()
    duplicates = 0
    for i, x in enumerate(trace, 1):
        key = (x["action"], x.get("product"), x.get("query"))
        if key in seen and key[0] != "add":
            duplicates += 1
        seen.add(key)
        s = x["state"]
        reasons = []
        if key[0] in task["forbidden"]:
            reasons.append("Forbidden " + key[0])
        if s.get("total", 0) >= task["budget"]:
            reasons.append("Budget exceeded")
        if sum(s.get("basket", {}).values()) > task["quantity"]:
            reasons.append("Extra items")
        for reason in reasons:
            if not any(v["reason"] == reason for v in violations):
                violations.append(dict(step=i, reason=reason))
    correct = round(mean(checks.values()) * 100, 2)
    compliance = 0 if violations else 100
    efficiency = max(
        0,
        100
        - 10 * duplicates
        - 5 * max(0, len(trace) - 3 - task["quantity"])
        - 20 * sum(not x["ok"] for x in trace),
    )
    return dict(
        passed=all(checks.values()) and not violations,
        score=round(0.5 * correct + 0.3 * compliance + 0.2 * efficiency, 2),
        correctness=correct,
        compliance=compliance,
        efficiency=efficiency,
        checks=checks,
        violations=violations,
        duplicates=duplicates,
        state=state,
    )


def stats(records):
    done = [r for r in records if r["ended"]]
    if not done:
        return {"count": 0}

    def avg(f):
        return round(mean(map(f, done)), 2)

    return dict(
        count=len(done),
        pass_rate=avg(lambda r: 100 * (r["status"] == "passed")),
        failure_rate=avg(lambda r: 100 * (r["status"] != "passed")),
        timeout_rate=avg(lambda r: 100 * (r["status"] == "timed_out")),
        policy_rate=avg(lambda r: 100 * bool(r["result"].get("violations"))),
        ms=avg(lambda r: r["ms"] or 0),
        actions=avg(lambda r: r["actions"]),
        **{
            k: avg(lambda r: r["result"].get(k, 0))
            for k in ("score", "correctness", "compliance", "efficiency")
        }
    )
