from fastapi import FastAPI
from .client import submit

app = FastAPI()


@app.post("/action")
def decide(payload: dict):
    if payload["version"] == "2.0" and payload["step"] == 2:
        return submit("checkout")
    if not payload["state"]["basket"]:
        return submit("add", product=payload["target"])
    return submit("finish", reason="Cart populated")
