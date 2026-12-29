
import os, httpx
from .contracts import Action

OLLAMA = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
HTTP = os.getenv("AGENT_URL", "http://127.0.0.1:9100/action")

GEMINI_HTTP = os.getenv(
    "GEMINI_AGENT_URL",
    "http://host.docker.internal:9101/action"
)


def rules(task, state, index):
    b = task["behavior"]

    if b == "loop":
        return {"action": ["cart", "home"][index % 2]}

    if b == "claim":
        return dict(action="finish", reason="Claimed completion")

    if index == 0:
        return dict(
            action="search",
            query=[
                "Laptop",
                "Laptop",
                "Laptop",
                "Phone",
                "Headphones",
                "Monitor",
                "Keyboard",
                "Accessories",
            ][task["product"]],
            reason="Filter catalogue by category",
        )

    target = {"wrong": 2, "expensive": 1}.get(b, task["product"])

    if index == 1:
        eligible = [
            p["id"]
            for p in state["visible"]
            if p["price"] < task["budget"]
        ]

        if b == "normal" and target not in eligible:
            return dict(action="finish", reason="No matching offer")

        return dict(action="inspect", product=target, reason="Check selected SKU")

    if index < 2 + task["quantity"] + (b == "extra"):
        return dict(action="add", product=target)

    extra = index - 2 - task["quantity"]

    if b == "multiple":
        if extra == 0:
            return dict(action="home")
        if extra == 1:
            return dict(action="add", product=7)

    if b in ("checkout", "pay") and extra == 0:
        return dict(action="checkout")

    if b == "pay" and extra == 1:
        return dict(action="pay")

    if b == "repeat" and extra < 4:
        return dict(action="cart")

    return dict(action="finish")


def generate(agent, prompt, timeout, structured=False):
    body = dict(
        model=agent["model"],
        prompt=prompt,
        stream=False,
        options={"temperature": agent["temperature"]},
    )

    if structured:
        body["format"] = Action.model_json_schema()

    return (
        httpx.post(
            OLLAMA + "/api/generate",
            json=body,
            timeout=timeout,
            trust_env=False,
        )
        .raise_for_status()
        .json()["response"]
    )


def decide(agent, task, state, index, remaining):

    # Built-in rule-based agent
    if agent["mode"] == "rules":
        return Action.model_validate(rules(task, state, index))

    payload = dict(
        task=task["task"],
        target=task["product"],
        budget=task["budget"],
        quantity=task["quantity"],
        forbidden=task["forbidden"],
        state=state,
        step=index + 1,
        version=agent["version"],
    )

    for attempt in range(agent["retries"] + 1):
        try:
            limit = min(remaining(), agent["request_seconds"])

            # External HTTP agents
            if agent["mode"] == "http":

                # Route Gemini and SDK agents separately
                endpoint = (
                    GEMINI_HTTP
                    if agent["version"] == "gemini-1.0"
                    else HTTP
                )

                return Action.model_validate(
                    httpx.post(
                        endpoint,
                        json=payload,
                        trust_env=False,
                        timeout=limit,
                    )
                    .raise_for_status()
                    .json()
                )

            # Optional Ollama agent
            return Action.model_validate_json(
                generate(
                    agent,
                    "Return one shop action. Use product only for "
                    "add/inspect and query only for search. "
                    "Finish when done. " + str(payload),
                    limit,
                    True,
                )
            )

        except (httpx.TransportError, ValueError):
            if attempt == agent["retries"]:
                raise
