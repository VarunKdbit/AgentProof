import { useEffect, useState } from "react";
import { api, blob, download, useData, refresh } from "./api";
import { Cards } from "./metrics";
export function Trace({ id }) {
  const r = useData("executions/" + id, 2000),
    settings = useData("settings");
  const [index, pick] = useState(-1),
    [src, image] = useState(""),
    [ai, write] = useState("");
  const step = r?.steps.at(index),
    d = step?.data,
    v = r?.result,
    path = "files/" + id + "/";
  useEffect(() => {
    const ws = new WebSocket("ws://" + location.host + "/api/v1/live/" + id);
    ws.onopen = () => ws.send(sessionStorage.token);
    ws.onmessage = () => refresh();
    return () => ws.close();
  }, [id]);
  useEffect(() => {
    let active = true,
      url = "";
    image("");
    if (d?.image)
      blob(path + d.image).then((u) => {
        url = u;
        if (active) image(u);
        else URL.revokeObjectURL(u);
      });
    return () => {
      active = false;
      URL.revokeObjectURL(url);
    };
  }, [d?.image]);
  if (!r) return <p>Loading…</p>;
  return (
    <>
      <section>
        <div className="bar">
          <h2>{r.snapshot.scenario.name}</h2>
          <b className={r.status}>{r.status}</b>
          {!r.ended && (
            <button onClick={() => api.post("executions/" + id + "/cancel")}>
              Cancel
            </button>
          )}
          {v.trace && (
            <button onClick={() => download(path + "trace.zip", "trace.zip")}>
              Download trace
            </button>
          )}
        </div>
        <p>{r.snapshot.scenario.task}</p>
        <small>
          {r.events.map((e) => e.status).join(" → ")} · {r.ms ?? "…"} ms
        </small>
        <p className="failed">{r.error}</p>
        {v.checks && (
          <>
            <Cards
              values={{
                Reliability: v.score,
                Correctness: v.correctness,
                Compliance: v.compliance,
                Efficiency: v.efficiency,
              }}
            />
            {v.violations.map((x) => (
              <p key={x.reason} className="failed">
                Critical · Step {x.step} · {x.reason}
              </p>
            ))}
            {Object.entries(v.checks).map(([k, x]) => (
              <span key={k} className={x ? "passed" : "failed"}>
                {x ? "✓" : "×"} {k}　
              </span>
            ))}
            <p>
              Final cart · {JSON.stringify(v.state.basket)} · ₹
              {v.state.total ?? "—"} · Repeated actions {v.duplicates}
            </p>
            {settings?.models.length > 0 && (
              <button
                onClick={async () =>
                  write((await api.post("executions/" + id + "/analysis")).data)
                }
              >
                Explain with Ollama
              </button>
            )}
            <p>{ai}</p>
          </>
        )}
        <details>
          <summary>Configuration and evidence</summary>
          <pre>{JSON.stringify([r.snapshot, v, r.events], null, 2)}</pre>
        </details>
      </section>
      <div className="timeline">
        <section>
          <h2>Actions · {r.actions}</h2>
          {r.steps.map((s, i) => (
            <button
              className={step.number === s.number ? "" : "light"}
              key={s.id}
              onClick={() => pick(i)}
            >
              {s.number}　{s.data.action} {s.data.ok ? "✓" : "×"} · {s.data.ms}{" "}
              ms
            </button>
          ))}
        </section>
        <section>
          {d ? (
            <>
              <h2>
                Step {step.number} · {d.action}
              </h2>
              {src && <img src={src} alt="Browser after action" />}
              <p>
                {d.reason} {d.error}
              </p>
              <pre>
                {step.created}
                {"\n"}
                {JSON.stringify(d, null, 2)}
              </pre>
            </>
          ) : (
            "Waiting for browser evidence…"
          )}
        </section>
      </div>
    </>
  );
}
