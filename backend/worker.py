import time, logging
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright, TimeoutError as BrowserTimeout
from .db import *
from .agents import decide
from .evaluation import evaluate

pool = ThreadPoolExecutor(max_workers=1)
root = Path("storage")
shop = "http://127.0.0.1:8000/shop/"


def transition(key, status, **values):
    with engine.begin() as c:
        c.execute(runs.update().where(runs.c.id == key).values(status=status, **values))
        add(c, events, run=key, status=status)


def execute(key):
    start = time.monotonic()
    elapsed = lambda: round((time.monotonic() - start) * 1000)
    with engine.connect() as c:
        snapshot = one(c, runs, key)["snapshot"]
    task = snapshot["scenario"]
    folder = root / key
    history = []
    state = {}
    status = "failed"
    error = None

    def remaining():
        with engine.connect() as c:
            if one(c, runs, key)["cancel"]:
                raise InterruptedError
        left = task["timeout"] - (time.monotonic() - start)
        if left <= 0:
            raise TimeoutError
        return left

    try:
        transition(key, "initializing", started=func.now())
        remaining()
        folder.mkdir(parents=True)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=os.getenv("CHROME"), timeout=remaining() * 1000
            )
            ctx = browser.new_context(service_workers="block")
            ctx.route(
                "**/*",
                lambda route: (
                    route.continue_()
                    if route.request.url.startswith(shop)
                    else route.abort()
                ),
            )
            ctx.tracing.start(screenshots=True, snapshots=True)
            try:
                page = ctx.new_page()
                page.goto(shop + "?" + task["fault"], timeout=remaining() * 1000)
                transition(key, "running")
                for i in range(task["max_steps"]):
                    before = elapsed()
                    record = dict(action="observe", ok=False)
                    try:
                        (
                            page.wait_for_selector(
                                "#inspect0", timeout=min(5000, remaining() * 1000)
                            )
                            if i == 0
                            else None
                        )
                        state = page.evaluate("inspectState()")
                        action = decide(snapshot["agent"], task, state, i, remaining)
                        record.update(action.model_dump())
                        page.set_default_timeout(min(2500, remaining() * 1000))
                        if action.action == "search":
                            page.fill("#query", action.query)
                        if action.action != "finish":
                            page.click(
                                "#"
                                + action.action
                                + (
                                    str(action.product)
                                    if action.product is not None
                                    else ""
                                )
                            )
                        state = page.evaluate("inspectState()")
                        record["ok"] = not state["message"]
                        if not record["ok"]:
                            record["error"] = state["message"]
                    except Exception as e:
                        record["error"] = type(e).__name__
                        raise
                    finally:
                        image = f"{i+1}.png"
                        try:
                            page.screenshot(path=folder / image, timeout=2000)
                        except Exception:
                            image = None
                        record.update(
                            state=state,
                            url=page.url,
                            ms=elapsed() - before,
                            image=image,
                        )
                        history.append(record)
                        with engine.begin() as c:
                            add(c, steps, run=key, number=i + 1, data=record)
                    remaining()
                    if not record["ok"] or action.action == "finish":
                        break
                else:
                    error = "Step limit reached"
                remaining()
            finally:
                try:
                    ctx.tracing.stop(path=folder / "trace.zip")
                finally:
                    browser.close()
    except InterruptedError:
        status = "cancelled"
    except (TimeoutError, BrowserTimeout) as e:
        status = "timed_out" if elapsed() >= task["timeout"] * 1000 - 25 else "error"
        error = type(e).__name__
    except Exception as e:
        status = "error"
        error = type(e).__name__
        logging.warning("Execution %s: %s", key, error)
    transition(key, "evaluating")
    result = evaluate(task, state, history)
    if status == "failed" and result["passed"]:
        status = "passed"
    with engine.begin() as c:
        if one(c, runs, key)["cancel"]:
            status = "cancelled"
        result["passed"] = status == "passed"
        result["trace"] = (folder / "trace.zip").exists()
        add(c, results, run=key, data=result)
        c.execute(
            runs.update()
            .where(runs.c.id == key)
            .values(status=status, ended=func.now(), ms=elapsed(), error=error)
        )
        add(c, events, run=key, status=status)
