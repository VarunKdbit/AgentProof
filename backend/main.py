import asyncio, secrets, csv, io, re
from contextlib import asynccontextmanager
from fastapi import (
    FastAPI,
    APIRouter,
    Depends,
    HTTPException,
    WebSocket,
    WebSocketDisconnect,
    Response,
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.exc import IntegrityError
from .worker import *
from .contracts import *
from .evaluation import stats
from .agents import generate, OLLAMA
import httpx

token = os.environ["TOKEN"]
if len(token) < 24:
    raise RuntimeError("Set a random TOKEN")


@asynccontextmanager
async def lifespan(app):
    with engine.begin() as c:
        c.execute(
            runs.update()
            .where(runs.c.ended == None)
            .values(status="error", error="Server restarted", ended=func.now())
        )
    yield


app = FastAPI(title="AgentProof", lifespan=lifespan)


def auth(h: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    if not secrets.compare_digest(h.credentials, token):
        raise HTTPException(401, "Invalid token")


api = APIRouter(prefix="/api/v1", dependencies=[Depends(auth)])


@app.get("/api/v1/health")
def health():
    return {"ok": True}


@app.get("/api/v1/ready")
def ready():
    with engine.connect() as c:
        c.execute(select(runs.c.id).limit(1))
    return health()


def get(c, t, id):
    item = one(c, t, id)
    if not item:
        raise HTTPException(404, "Record missing")
    return item


def resource(path, t, model, fields):
    def save(body, id=None):
        d = body.model_dump()
        values = {k: d[k] for k in fields}
        try:
            with engine.begin() as c:
                if id:
                    get(c, t, id)
                    c.execute(t.update().where(t.c.id == id).values(**values, data=d))
                else:
                    id = add(c, t, **values, data=d)
                add(c, audit, operation="save " + path, target=id)
                return dict(id=id, **d)
        except IntegrityError:
            raise HTTPException(409, "Duplicate version or missing suite")

    @api.get(path)
    def listing() -> list[dict]:
        with engine.connect() as c:
            return [dict(id=x["id"], **x["data"]) for x in rows(c, t)]

    @api.get(path + "/{id}")
    def detail(id: str) -> dict:
        with engine.connect() as c:
            return dict(id=id, **get(c, t, id)["data"])

    @api.post(path)
    def create(body: model) -> dict:
        return save(body)

    @api.patch(path + "/{id}")
    def update(id: str, body: model) -> dict:
        return save(body, id)

    @api.delete(path + "/{id}")
    def delete(id: str):
        with engine.begin() as c:
            get(c, t, id)
            c.execute(t.delete().where(t.c.id == id))
            add(c, audit, operation="delete " + path, target=id)
        return health()


resource("/agents", agents, Agent, ["name", "version"])
resource("/test-suites", suites, Suite, ["name"])
resource("/scenarios", cases, Scenario, ["name", "suite"])


@api.get("/agents/{id}/versions")
def versions(id: str):
    with engine.connect() as c:
        return rows(c, agents, agents.c.name == get(c, agents, id)["name"])


@api.post("/executions")
def launch(body: Launch):
    with engine.begin() as c:
        a = get(c, agents, body.agent)["data"]
        if not a["active"]:
            raise HTTPException(409, "Inactive agent")
        tasks = (
            [get(c, cases, body.scenario)]
            if body.scenario
            else rows(c, cases, cases.c.suite == body.suite)
        )
        if not 1 <= len(tasks) * body.repeat <= 60:
            raise HTTPException(422, "Choose 1 to 60 runs per batch")
        batch = add(c, batches, data=body.model_dump())
        ids = []
        for t in tasks * body.repeat:
            key = add(
                c,
                runs,
                batch=batch,
                agent=body.agent,
                scenario=t["id"],
                suite=t["suite"],
                snapshot=dict(agent=a, scenario=t["data"]),
                status="queued",
            )
            add(c, events, run=key, status="queued")
            ids.append(key)
    for key in ids:
        pool.submit(execute, key)
    return dict(batch=batch, ids=ids)


def history(c, *where):
    data = rows(c, runs, *where)
    scores = dict(c.execute(select(results.c.run, results.c.data)).all())
    counts = dict(
        c.execute(select(steps.c.run, func.count()).group_by(steps.c.run)).all()
    )
    return [
        dict(**r, result=scores.get(r["id"], {}), actions=counts.get(r["id"], 0))
        for r in data
    ]


@api.get("/executions")
def executions(
    agent: str = "", suite: str = "", batch: str = "", status: str = ""
) -> list[dict]:
    with engine.connect() as c:
        return history(
            c,
            *[
                runs.c[k] == v
                for k, v in locals().copy().items()
                if k in ("agent", "suite", "batch", "status") and v
            ]
        )


@api.get("/executions/{id}")
def detail(id: str):
    with engine.connect() as c:
        get(c, runs, id)
        return dict(
            **history(c, runs.c.id == id)[0],
            events=rows(c, events, events.c.run == id)[::-1],
            steps=rows(c, steps, steps.c.run == id)[::-1]
        )


@api.get("/executions/{id}/traces")
def traces(id: str):
    return detail(id)["steps"]


@api.get("/evaluations/{id}")
@api.get("/executions/{id}/results")
def verdict(id: str):
    return detail(id)["result"]


@api.get("/evaluations")
def evaluations():
    with engine.connect() as c:
        return rows(c, results)


@api.post("/executions/{id}/cancel")
def cancel(id: str):
    with engine.begin() as c:
        if get(c, runs, id)["ended"]:
            raise HTTPException(409, "Already finished")
        c.execute(runs.update().where(runs.c.id == id).values(cancel=True))
    return health()


@api.get("/files/{id}/{name}")
def file(id: str, name: str):
    if (
        not re.fullmatch("[a-f0-9-]{36}", id)
        or not re.fullmatch(r"(trace\.zip|\d+\.png)", name)
        or not (root / id / name).is_file()
    ):
        raise HTTPException(404)
    return FileResponse(root / id / name)


@api.get("/analytics/overview")
def overview():
    return stats(executions())


@api.get("/analytics/trends")
def trends():
    return [
        dict(created=r["created"], score=r["result"].get("score"), ms=r["ms"])
        for r in executions()
        if r["ended"]
    ][::-1]


@api.get("/analytics/agents")
def grouped():
    records = executions()
    return {
        a: stats([r for r in records if r["agent"] == a])
        for a in {x["agent"] for x in records if x["agent"]}
    }


@api.post("/reports")
def report():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(
        [
            "id",
            "agent id",
            "scenario id",
            "batch",
            "status",
            "ms",
            "steps",
            "score",
            "violations",
        ]
    )
    for r in executions():
        w.writerow(
            [
                r[k]
                for k in ("id", "agent", "scenario", "batch", "status", "ms", "actions")
            ]
            + [r["result"].get("score"), len(r["result"].get("violations", []))]
        )
    with engine.begin() as c:
        return {"id": add(c, reports, data=buf.getvalue())}


@api.get("/reports/{id}")
@api.get("/reports/{id}/download")
def download(id: str):
    with engine.connect() as c:
        return Response(get(c, reports, id)["data"], media_type="text/csv")


@api.get("/settings")
def settings():
    try:
        models = [
            m["name"]
            for m in httpx.get(OLLAMA + "/api/tags", timeout=1, trust_env=False).json()[
                "models"
            ]
        ]
    except Exception:
        models = []
    return dict(
        models=models, worker="Serial Chromium", database="PostgreSQL", max_batch=60
    )


@api.post("/executions/{id}/analysis")
def analyze(id: str):
    r = detail(id)
    if not r["result"]:
        raise HTTPException(409, "Wait for evaluation")
    try:
        return generate(
            dict(model=os.getenv("ANALYSIS_MODEL", "qwen2.5:3b"), temperature=0),
            "Explain cause, step numbers, fixes and new tests: "
            + str(
                [r["result"], [(s["number"], s["data"]["action"]) for s in r["steps"]]]
            ),
            90,
        )
    except Exception:
        raise HTTPException(503, "Local model unavailable")


@app.websocket("/api/v1/live/{id}")
async def live(ws: WebSocket, id: str):
    await ws.accept()
    try:
        if not secrets.compare_digest(
            await asyncio.wait_for(ws.receive_text(), 5), token
        ):
            return await ws.close(1008)
        last = None
        while True:
            r = await asyncio.to_thread(detail, id)
            point = [r["status"], r["actions"]]
            if point != last:
                await ws.send_json(point)
            last = point
            if r["ended"]:
                return await ws.close()
            await asyncio.sleep(0.45)
    except (WebSocketDisconnect, TimeoutError, HTTPException):
        return


app.include_router(api)
app.mount("/shop", StaticFiles(directory="demo-shop", html=True))
if Path("frontend/dist").exists():
    app.mount("/", StaticFiles(directory="frontend/dist", html=True))
