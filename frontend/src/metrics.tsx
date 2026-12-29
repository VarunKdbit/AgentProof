import {
  AreaChart,
  Area,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  CartesianGrid,
} from "recharts";
import { useState } from "react";
export function metrics(rows: any[]) {
  const done = rows.filter((x) => x.ended);
  const avg = (f: any) =>
    done.length
      ? Math.round((100 * done.reduce((a, r) => a + f(r), 0)) / done.length) /
        100
      : null;
  return {
    Completed: done.length,
    "Pass %": avg((r) => 100 * Number(r.status === "passed")),
    "Failure %": avg((r) => 100 * Number(r.status !== "passed")),
    Reliability: avg((r) => r.result.score || 0),
    Correctness: avg((r) => r.result.correctness || 0),
    Compliance: avg((r) => r.result.compliance || 0),
    Efficiency: avg((r) => r.result.efficiency || 0),
    "Policy %": avg((r) => (r.result.violations?.length ? 100 : 0)),
    "Timeout %": avg((r) => 100 * Number(r.status === "timed_out")),
    "Time (ms)": avg((r) => r.ms || 0),
    Actions: avg((r) => r.actions),
  };
}
export function Cards({ values }) {
  return (
    <div className="cards">
      {Object.entries(values).map(([k, v]) => (
        <article key={k}>
          {k}
          <strong>{String(v ?? "—")}</strong>
        </article>
      ))}
    </div>
  );
}
export function Trend({ rows }) {
  const points = rows
    .filter((r) => r.ended)
    .slice(0, 40)
    .reverse()
    .map((r, i) => ({
      run: i + 1,
      score: r.result.score,
      seconds: r.ms / 1000,
    }));
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      {["score", "seconds"].map((k) => (
        <section key={k}>
          <h2>
            {k === "score" ? "Reliability by run" : "Execution time · seconds"}
          </h2>
          {!points.length ? (
            "Complete a run to see trends."
          ) : (
            <ResponsiveContainer width="100%" height={180}>
              <AreaChart data={points}>
                <CartesianGrid vertical={false} stroke="#eef1f5" />
                <XAxis dataKey="run" />
                <YAxis width={38} domain={[0, k === "score" ? 100 : "auto"]} />
                <Tooltip />
                <Area
                  dataKey={k}
                  type="linear"
                  strokeWidth={2}
                  dot
                  stroke={k === "score" ? "#047b68" : "#635bcc"}
                  fill={k === "score" ? "#daf5ef" : "#e6e7fc"}
                />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </section>
      ))}
    </div>
  );
}
export function Compare({ rows }) {
  const [kind, set] = useState("agent"),
    [a, A] = useState(""),
    [b, B] = useState("");
  const groups = new Map<string, string>();
  rows.forEach((r) => {
    if (r[kind])
      groups.set(
        r[kind],
        kind === "batch"
          ? r.batch.slice(0, 8) + " · " + r.snapshot.scenario.name
          : r.snapshot.agent.name + " " + r.snapshot.agent.version,
      );
  });
  const pick = (v, f) => (
    <select value={v} onChange={(e) => f(e.target.value)}>
      <option value="">Select…</option>
      {[...groups].map(([id, name]) => (
        <option key={id} value={id}>
          {name}
        </option>
      ))}
    </select>
  );
  const left = rows.filter((r) => r[kind] === a),
    right = rows.filter((r) => r[kind] === b);
  const l = metrics(left),
    r = metrics(right);
  return (
    <section>
      <h2>Baseline → candidate</h2>
      <div className="bar">
        <select
          value={kind}
          onChange={(e) => {
            set(e.target.value);
            A("");
            B("");
          }}
        >
          <option value="agent">Agent version</option>
          <option value="batch">Batch</option>
        </select>
        {pick(a, A)} → {pick(b, B)}
      </div>
      {a && b && (
        <>
          <table>
            <thead>
              <tr>
                <th>Metric</th>
                <th>Baseline</th>
                <th>Candidate</th>
                <th>Change</th>
              </tr>
            </thead>
            <tbody>
              {Object.keys(l).map((k) => (
                <tr key={k}>
                  <td>{k}</td>
                  <td>{l[k]}</td>
                  <td>{r[k]}</td>
                  <td>
                    {l[k] != null && r[k] != null
                      ? (r[k] - l[k]).toFixed(2)
                      : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <h2>Matched scenarios · pass rate</h2>
          {[...new Set<string>(left.map((x) => x.scenario))]
            .filter(Boolean)
            .map((id) => {
              const get = (items) =>
                metrics(items.filter((x) => x.scenario === id))["Pass %"];
              const x = get(left),
                y = get(right);
              return x != null && y != null ? (
                <p key={id} className={y < x ? "failed" : ""}>
                  {left.find((i) => i.scenario === id).snapshot.scenario.name} ·{" "}
                  {x}% → {y}% {y < x ? "↓ Regression" : ""}
                  <progress max="100" value={y} />
                </p>
              ) : null;
            })}
        </>
      )}
    </section>
  );
}
