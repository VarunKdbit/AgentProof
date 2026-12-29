import { createRoot } from "react-dom/client";
import { useState } from "react";
import { HashRouter, Link, useLocation, useNavigate } from "react-router-dom";
import { QueryClientProvider } from "@tanstack/react-query";
import {
  ShieldCheck,
  LayoutDashboard,
  Bot,
  Layers,
  ListChecks,
  Play,
  Route,
  ClipboardCheck,
  GitCompare,
  ChartSpline,
  Download,
  Settings,
} from "lucide-react";
import { api, useData, refresh, cache, download } from "./api";
import { Editor } from "./editor";
import { Trace } from "./trace";
import { Cards, Compare, Trend, metrics } from "./metrics";
import "./style.css";
const tabs = [
  "Overview",
  "Agents",
  "Test Suites",
  "Scenarios",
  "Executions",
  "Trace Explorer",
  "Evaluations",
  "Comparisons",
  "Analytics",
  "Reports",
  "Settings",
];
const icons = [
  LayoutDashboard,
  Bot,
  Layers,
  ListChecks,
  Play,
  Route,
  ClipboardCheck,
  GitCompare,
  ChartSpline,
  Download,
  Settings,
];
const link = (i) => "/" + tabs[i].toLowerCase().replace(" ", "-");
function App() {
  const location = useLocation(),
    go = useNavigate(),
    parts = location.pathname.split("/");
  const n = Math.max(
    0,
    tabs.findIndex((_, i) => link(i) === "/" + parts[1]),
  );
  const [agent, setAgent] = useState(""),
    [repeat, setRepeat] = useState(1),
    [editing, edit] = useState<any>(null);
  const agents = useData("agents") || [],
    suites = useData("test-suites") || [],
    tasks = useData("scenarios") || [],
    rows = useData("executions", 3000) || [],
    settings = useData("settings");
  const active = agents.filter((a) => a.active),
    chosen = agent || active[0]?.id;
  const path = link(n).slice(1),
    list = [[], agents, suites, tasks][n];
  const run = async (id, suite = false) => {
    const { data } = await api.post("executions", {
      agent: chosen,
      [suite ? "suite" : "scenario"]: id,
      repeat,
    });
    refresh();
    go("/trace-explorer/" + data.ids[0]);
  };
  const view = (x) => (
    <button className="light" onClick={() => go("/executions?filter=" + x)}>
      History
    </button>
  );
  const overview = metrics(rows);
  return (
    <>
      <aside>
        <h2>
          <ShieldCheck /> AgentProof
        </h2>
        {tabs.map((t, i) => {
          const I = icons[i];
          return (
            <Link className={n === i ? "current" : ""} key={t} to={link(i)}>
              <I size={17} />
              {t}
            </Link>
          );
        })}
        <a href="/shop/" target="_blank">
          ↗ Demo shop
        </a>
      </aside>
      <main>
        <header>
          LOCAL WORKSPACE　 /　 {tabs[n]}
          <small>{settings ? "● Connected" : "Connecting…"}</small>
        </header>
        <div className="bar">
          <h1>{tabs[n]}</h1>
          {n === 0 && (
            <button onClick={() => go("/test-suites")}>Run a test →</button>
          )}
          {n >= 1 && n <= 3 && (
            <button onClick={() => edit({})}>+ Create</button>
          )}
        </div>
        {n === 0 && (
          <>
            <Cards
              values={{
                Agents: new Set(agents.map((a) => a.name)).size,
                Versions: agents.length,
                Suites: suites.length,
                Executions: rows.length,
                "Pass %": overview["Pass %"],
                "Failure %": overview["Failure %"],
                Reliability: overview.Reliability,
              }}
            />
            <Trend rows={rows} />
            <section>
              <h2>Recent policy violations</h2>
              {!rows.some((r) => r.result.violations?.length) &&
                "No violations recorded."}
              {rows
                .filter((r) => r.result.violations?.length)
                .slice(0, 4)
                .map((r) => (
                  <p key={r.id}>
                    <Link to={"/trace-explorer/" + r.id}>
                      {r.snapshot.scenario.name} ·{" "}
                      {r.result.violations.map((v) => v.reason).join(", ")}
                    </Link>
                  </p>
                ))}
            </section>
            <h2>Latest activity</h2>
            <History rows={rows.slice(0, 6)} />
          </>
        )}
        {[2, 3].includes(n) && (
          <section className="bar">
            Agent
            <select
              value={chosen || ""}
              onChange={(e) => setAgent(e.target.value)}
            >
              {active.map((a) => (
                <option value={a.id} key={a.id}>
                  {a.name} · {a.version}
                </option>
              ))}
            </select>
            Repeat
            <input
              style={{ width: 75 }}
              type="number"
              min={1}
              max={20}
              value={repeat}
              onChange={(e) => setRepeat(+e.target.value)}
            />{" "}
            times
          </section>
        )}
        {n >= 1 &&
          n <= 3 &&
          list.map((x) => {
            const performance = metrics(rows.filter((r) => r.agent === x.id));
            const children = tasks.filter((t) => t.suite === x.id);
            return (
              <section key={x.id}>
                <div className="bar">
                  <h2>
                    {x.name} {x.version}
                  </h2>
                  {view(x.id)}
                  <button className="light" onClick={() => edit(x)}>
                    Edit
                  </button>
                  <button
                    className="light"
                    onClick={async () => {
                      if (
                        confirm(
                          "Delete " +
                            x.name +
                            "? Deleting a suite removes its scenarios.",
                        )
                      ) {
                        await api.delete(path + "/" + x.id);
                        refresh();
                        setAgent("");
                      }
                    }}
                  >
                    Delete
                  </button>
                  {n !== 1 && (
                    <button
                      disabled={!chosen}
                      onClick={() => run(x.id, n === 2)}
                    >
                      {n === 2 ? "Run suite" : "Run"}
                    </button>
                  )}
                </div>
                {n === 1 ? (
                  <p>
                    {x.mode} · {x.active ? "Active" : "Inactive"} ·{" "}
                    {performance.Completed} completed ·{" "}
                    {performance["Pass %"] ?? "—"}% passed
                  </p>
                ) : (
                  <p>{x.task || x.description}</p>
                )}
                {n === 2 && (
                  <>
                    <small>{children.length} scenarios</small>
                    {children.map((t) => (
                      <div className="bar line" key={t.id}>
                        <div>
                          <b>{t.name}</b>
                          <p>{t.task}</p>
                        </div>
                        <button disabled={!chosen} onClick={() => run(t.id)}>
                          Run
                        </button>
                      </div>
                    ))}
                  </>
                )}
                {n === 3 && (
                  <small>
                    {suites.find((s) => s.id === x.suite)?.name} · {x.behavior}{" "}
                    · {x.fault} · {x.timeout}s
                  </small>
                )}
              </section>
            );
          })}
        {editing && (
          <Editor
            item={editing}
            path={path}
            suites={suites}
            close={() => edit(null)}
          />
        )}
        {[4, 5, 6].includes(n) &&
          (parts[2] ? (
            <Trace key={parts[2]} id={parts[2]} />
          ) : (
            <History
              key={location.key}
              rows={n === 6 ? rows.filter((r) => r.result.checks) : rows}
              filter={new URLSearchParams(location.search).get("filter") || ""}
            />
          ))}
        {n === 7 && <Compare rows={rows} />}
        {n === 8 && (
          <>
            <Cards values={overview} />
            <Trend rows={rows} />
          </>
        )}
        {n === 9 && (
          <section>
            <h2>Execution ledger</h2>
            <p>
              Export {rows.length} records with batch IDs, timing, action
              counts, scores and violations.
            </p>
            <button
              onClick={async () =>
                download(
                  "reports/" +
                    (await api.post("reports")).data.id +
                    "/download",
                  "agentproof.csv",
                )
              }
            >
              Generate CSV
            </button>
          </section>
        )}
        {n === 10 && (
          <section>
            <h2>Local services</h2>
            <p>
              {settings?.database} · {settings?.worker} · Batch limit{" "}
              {settings?.max_batch}
            </p>
            <p>
              Ollama models · {settings?.models.join(", ") || "Unavailable"}
            </p>
            <p>
              Configure endpoints in .env and restart.{" "}
              <a href="/docs">API reference ↗</a>
            </p>
            <button
              onClick={() => {
                sessionStorage.clear();
                window.location.reload();
              }}
            >
              Lock dashboard
            </button>
          </section>
        )}
      </main>
    </>
  );
}
function History({ rows, filter = "" }) {
  const [q, set] = useState(filter),
    [status, select] = useState(""),
    [sort, order] = useState("Newest");
  let data = rows.filter(
    (r) =>
      (!status || status === r.status) &&
      [
        r.id,
        r.agent,
        r.scenario,
        r.suite,
        r.batch,
        r.snapshot.agent.name,
        r.snapshot.scenario.name,
      ]
        .join(" ")
        .toLowerCase()
        .includes(q.toLowerCase()),
  );
  if (sort === "Score")
    data.sort((a, b) => (b.result.score || 0) - (a.result.score || 0));
  if (sort === "Oldest") data.reverse();
  return (
    <section>
      <div className="bar">
        <input
          placeholder="Search name or ID"
          value={q}
          onChange={(e) => set(e.target.value)}
        />
        <select onChange={(e) => select(e.target.value)}>
          <option value="">All states</option>
          {Array.from(new Set<string>(rows.map((x) => x.status))).map((x) => (
            <option key={x}>{x}</option>
          ))}
        </select>
        <select onChange={(e) => order(e.target.value)}>
          <option>Newest</option>
          <option>Oldest</option>
          <option>Score</option>
        </select>
      </div>
      <table>
        <thead>
          <tr>
            {[
              "Run / scenario",
              "Agent",
              "Status",
              "Score",
              "Time",
              "Started",
            ].map((k) => (
              <th key={k}>{k}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((r) => (
            <tr key={r.id}>
              <td>
                <Link to={"/trace-explorer/" + r.id}>
                  {r.snapshot.scenario.name}
                  <br />
                  {r.id.slice(0, 8)} ↗
                </Link>
              </td>
              <td>
                {r.snapshot.agent.name} {r.snapshot.agent.version}
              </td>
              <td className={r.status}>{r.status}</td>
              <td>{r.result.score ?? "—"}</td>
              <td>{r.ms != null ? r.ms + " ms" : "—"}</td>
              <td>{r.started ? new Date(r.started).toLocaleString() : "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {!data.length && <p>No matching runs. Start one in Test Suites.</p>}
    </section>
  );
}
function Login() {
  return (
    <div className="shade">
      <form
        onSubmit={(e) => {
          e.preventDefault();
          sessionStorage.token = new FormData(e.currentTarget).get("token");
          location.reload();
        }}
      >
        <h1>AgentProof</h1>
        <p>Test your agents. Trust their actions.</p>
        <label>
          Local token from .env
          <input required type="password" name="token" />
        </label>
        <button>Open workspace →</button>
      </form>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={cache}>
    <HashRouter>{sessionStorage.token ? <App /> : <Login />}</HashRouter>
  </QueryClientProvider>,
);
